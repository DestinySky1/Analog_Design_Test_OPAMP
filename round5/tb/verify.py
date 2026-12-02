"""Replay the 180 nm port, retain every case, and compare with the project limits."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path
import json
import shutil
import zipfile
import numpy as np

from bench import CAPS, LOAD, OPTIONS, PINS, setup, simulate, step_metrics
from measure import run_spice, table
from characterize import extras, stages
from size import write_csv


def checks(m):
    passed = {
        "dm_margin": m["dm_crossings"] == 1 and m["dm_pm_deg"] is not None and m["dm_pm_deg"] >= 60,
        "signal_polarity": m["gain_sign"] > 0,
    }
    for edge in ("rise", "fall"):
        for suffix, limit in (
            ("static_pct", 0.5),
            ("dynamic10_pct", 0.5),
            ("dynamic40_pct", 0.5),
            ("settle_ns", 10.0),
        ):
            v = m[f"{edge}_{suffix}"]
            passed[f"{edge}_{suffix}"] = v is not None and v <= limit
    return [k for k, v in passed.items() if not v]


def devices(source, op):
    rows = []
    for l in source.splitlines():
        if not l.startswith("M"):
            continue
        name, d, g, s, b, model, w, length = l.split()[:8]
        vals = {
            a: op[f"@m.x1.{name.lower()}[{a}]"] for a in ("id", "gm", "gds", "vds", "vdsat", "vgs", "vbs")
        }
        rows.append(
            dict(
                name=name,
                D=d,
                G=g,
                S=s,
                B=b,
                model=model,
                W_um=float(w[2:-1]),
                L_um=float(length[2:-1]),
                Id_uA=vals["id"] * 1e6,
                gm_mS=vals["gm"] * 1e3,
                gm_Id=vals["gm"] / vals["id"],
                gm_gds=vals["gm"] / vals["gds"],
                Vgs_V=vals["vgs"],
                Vbs_V=vals["vbs"],
                Vds_V=vals["vds"],
                Vdsat_V=vals["vdsat"],
                margin_mV=(abs(vals["vds"]) - abs(vals["vdsat"])) * 1e3,
            )
        )
    return rows


def transients(source, work, cases):
    validation = []
    for point in cases:
        label = point["case"]
        case = work / label
        path = case / "crosscheck"
        setup(path, source, point["corner"], point["seed"])
        deck = (case / "step.cir").read_text()
        body = deck.split(".include dut.lib\n", 1)[1].split(".control", 1)[0]
        body = body.replace("reltol=1e-5", "reltol=1e-6")
        run_spice(path, "finer", body, "tran 5p 126n 0 5p\nwrdata fine.txt v(op,om)")
        fine = step_metrics(*table(path, "fine"))
        vic = point["vic_V"]
        trim = point["trim_mV"] / 1000
        kick = (
            f"{OPTIONS}\n.temp {point['temp_C']}\nVdd vdd 0 {point['supply_V']}\nX1 {PINS} OTA\n"
            + LOAD
            + CAPS.replace(" fp ", " ip ").replace(" fm ", " im ")
            + f"Vbp srcp 0 {vic+trim/2:.15g}\nVbm srcm 0 {vic-trim/2:.15g}\n"
            "Lp srcp ip 1e9\nLm srcm im 1e9\n"
            "Ikp op 0 pulse(0 30u 30n .1n .1n 5n 20u)\nIkm om 0 pulse(0 30u 30n .1n .1n 5n 20u)"
        )
        run_spice(path, "common_kick", kick, "tran .25n 3u 0 .25n\nwrdata kick.txt v(op) v(om)")
        t, p, m = table(path, "kick")
        cm = (p + m) / 2
        base = np.mean(cm[t < 29e-9])
        residual = abs(cm - base)
        bad = np.flatnonzero((t > 35.2e-9) & (residual > 0.002))
        recovery = (
            0.0 if not len(bad) else ((t[bad[-1] + 1] - 35.2e-9) * 1e9 if bad[-1] + 1 < len(t) else None)
        )
        validation.append(
            dict(
                case=label,
                rise_5ps_ns=fine["rise_settle_ns"],
                fall_5ps_ns=fine["fall_settle_ns"],
                rise_25ps_ns=point["rise_settle_ns"],
                fall_25ps_ns=point["fall_settle_ns"],
                kick_peak_mV=float(np.max(residual) * 1000),
                kick_last_mV=float(residual[-1] * 1000),
                kick_recovery_to_2mV_ns=recovery,
            )
        )
    return validation


def run(design, output, work):
    output.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    netlists = design / "netlists" if (design / "netlists").is_dir() else design
    source = (netlists / "ota.cir").read_text()
    nominal = work / "nominal"
    metrics = simulate(source, nominal, full=True)
    op = json.loads((nominal / "op.json").read_text())
    metrics.update(extras(source, nominal / "extra", op))
    metrics["stage_benches"] = stages(source, nominal / "stages", op)
    metrics["project_nominal_pass"] = (
        not checks(metrics)
        and metrics["noise_uVrms"] <= 600
        and metrics["swing_span_V"] >= 0.5
        and min(metrics["cmrr_1kHz_dB"], metrics["psrr_1kHz_dB"]) >= 60
    )
    (output / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    write_csv(output / "devices.csv", devices(source, op))
    shutil.copyfile(nominal / "curves.npz", output / "nominal.npz")
    ref = work / "direct_port"
    baseline = simulate((netlists / "direct_port/ota.cir").read_text(), ref, full=True)
    (output / "direct_port").mkdir(exist_ok=True)
    (output / "direct_port/metrics.json").write_text(json.dumps(baseline, indent=2) + "\n")
    shutil.copyfile(ref / "curves.npz", output / "direct_port/curves.npz")

    corners = [
        (c, v, t, None) for c, v, t in product(("tt", "ss", "ff", "fs", "sf"), (1.1, 1.2), (-25, -20, 27, 85))
    ]
    samples = [("tt", 1.1, 27, n) for n in range(101, 121)]

    def one(case):
        c, v, t, seed = case
        name = f"{c}_{v}_{t}" if seed is None else f"seed_{seed}"
        path = work / name
        m = simulate(source, path, vdd=v, temp=t, corner=c, seed=seed)
        failures = checks(m)
        results = dict(
            case=name,
            **m,
            project_dynamic_pass=not failures,
            failed_checks=" ".join(failures),
            cm_60deg=m["cm_crossings"] == 1 and m["cm_pm_deg"] is not None and m["cm_pm_deg"] >= 60,
        )
        dev = devices(source, json.loads((path / "op.json").read_text()))
        for n in ("M11", "M12", "M33", "M34", "M36", "M44", "M45", "M48", "M49", "M59", "M64", "M65", "M67"):
            d = next(d for d in dev if d["name"] == n)
            results[n + "_Id_uA"] = d["Id_uA"]
            results[n + "_margin_mV"] = d["margin_mV"]
        return results

    with ThreadPoolExecutor(4) as pool:
        pvt = list(pool.map(one, corners))
        mismatch = list(pool.map(one, samples))
    write_csv(output / "pvt.csv", pvt)
    write_csv(output / "mismatch.csv", mismatch)
    slower = lambda r: max(r["rise_settle_ns"], r["fall_settle_ns"])
    selected = [
        dict(case="nominal", **metrics),
        max(pvt, key=slower),
        min(pvt, key=lambda r: r["cm_pm_deg"]),
        max(mismatch, key=slower),
    ]
    unique = {p["case"]: p for p in selected}
    write_csv(output / "crosschecks.csv", transients(source, work, unique.values()))
    # Raw nominal decks and logs, plus sampled traces and operating points for
    # every stress case. Recreate the complete model/deck set using this script.
    with zipfile.ZipFile(output / "evidence.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=4) as archive:
        for path in sorted(work.rglob("*")):
            if not path.is_file() or path.name == "b3v3_1check.log":
                continue
            rel = path.relative_to(work)
            if (
                rel.parts[0] in ("nominal", "direct_port")
                or "crosscheck" in rel.parts
                or path.name in ("curves.npz", "op.json", "metrics.json")
            ):
                archive.write(path, rel)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("design", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("work", type=Path)
    args = p.parse_args()
    run(args.design, args.output, args.work)
