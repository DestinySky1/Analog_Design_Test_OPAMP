"""Differential and common-mode benches for the original six-pin OTA interface."""

import json
from pathlib import Path
import numpy as np
from measure import db, model_text, prepare_ota, run_spice, table

AC = "ac dec 50 1 100G"
LOAD = "Clp op 0 250f\nClm om 0 250f\n"
CAPS = "Csp srcp fp 1p\nCsm srcm fm 1p\nCfp fp om 250f\nCfm fm op 250f\n"
PINS = "vdd im ip om op 0"
OPTIONS = ".options reltol=1e-5 vntol=1e-9 abstol=1e-14 gmin=1e-14 method=gear maxord=2"
BIASES = (
    "vbn1 vbp1 vbn2 vbp2 vbias1 vbias2 vcmfb voc vocref net23 net11 net1 net8 von1 vop1 net17 net18 spair".split()
)
ATTRS = ("id", "gm", "gds", "vds", "vdsat", "vgs", "vbs")


def setup(path, source, corner, seed):
    path.mkdir(parents=True, exist_ok=True)
    dut, mismatch = prepare_ota(source, seed)
    (path / "dut.lib").write_text(dut + "\n")
    (path / "model.lib").write_text(model_text(corner, mismatch))


def crossing(f, z):
    mag = db(z)
    angle = np.rad2deg(np.unwrap(np.angle(z)))
    if angle[0] > 90:
        angle -= 360
    xs = np.flatnonzero(np.diff(mag >= 0))
    downs = [j for j in xs if mag[j] > mag[j + 1]]
    pairs = []
    for j in downs:
        t = mag[j] / (mag[j] - mag[j + 1])
        pm = (180 + angle[j] + t * (angle[j + 1] - angle[j]) + 180) % 360 - 180
        pairs.append((f[j] * (f[j + 1] / f[j]) ** t / 1e6, pm))
    first, pm = pairs[0] if pairs else (None, None)
    return float(mag[0]), first, pm, len(xs)


def step_metrics(t, y, hold_ns=50.0):
    metrics = {}
    for name, on, off, sign in (
        ("rise", 25.0, 25.0 + hold_ns, 1),
        ("fall", 25.01 + hold_ns, 25.01 + 2 * hold_ns, -1),
    ):
        ns = t * 1e9
        base = np.mean(y[(ns >= on - 2) & (ns <= on - 1)])
        final = np.mean(y[(ns >= off - 2) & (ns <= off - 1)])
        delta = (final - base) * sign
        if delta > 0.20:
            times = ns[(ns >= on) & (ns < off)]
            prog = sign * (y[(ns >= on) & (ns < off)] - base)
            edge_times = []
            for fraction in (0.1, 0.9):
                k = np.flatnonzero(prog >= fraction * delta)[0]
                edge_times.append(
                    np.interp(fraction * delta, prog[max(0, k - 1) : k + 1], times[max(0, k - 1) : k + 1])
                )
            interval = edge_times[1] - edge_times[0]
            # An oscillating output can already exceed both thresholds at the first sample.
            metrics[name + "_10_90_V_per_us"] = 0.8 * delta * 1000 / interval if interval > 0 else None
        metrics[name + "_step_V"] = delta
        metrics[name + "_static_pct"] = 100 * abs(1 - delta / 0.25)
        for delay in (10, 40):
            val = np.interp(on + delay, ns, y)
            metrics[f"{name}_dynamic{delay}_pct"] = 100 * abs(val - final) / 0.25
            metrics[f"{name}_ideal{delay}_pct"] = 100 * abs((val - base) * sign - 0.25) / 0.25
        sel = (ns >= on) & (ns <= off - 1)
        error = np.abs(y[sel] - final)
        bad = np.flatnonzero(error > 0.00125)
        if len(bad) == 0:
            settle = 0.0
        elif bad[-1] + 1 == len(error):
            settle = None
        else:
            i = bad[-1]
            settle = np.interp(0.00125, error[i : i + 2][::-1], ns[sel][i : i + 2][::-1]) - on
        metrics[name + "_settle_ns"] = settle
    return metrics


def simulate(source, path, vdd=1.1, vic=0.75, temp=27.0, corner="tt", seed=None, dynamic=True, full=False):
    setup(path, source, corner, seed)
    base = f"{OPTIONS}\n.temp {temp}\nVdd vdd 0 dc {vdd}\n"
    common = base + f"X1 {PINS} OTA\n"
    trim = 0.0
    if seed is not None:
        run_spice(
            path,
            "servo",
            common + f"Bp ip 0 v={vic}-50*v(op,om)\nBm im 0 v={vic}+50*v(op,om)",
            "op\nwrdata offset.txt v(ip,im)",
        )
        trim = table(path, "offset")[1, 0]
    bp, bm = vic + trim / 2, vic - trim / 2
    drive = f"Vic cm 0 {vic}\nVid id 0 dc {trim:.15g} ac 1\nEp ip cm id 0 .5\nEm im cm id 0 -.5\n"
    mos = [l.split()[0].lower() for l in source.splitlines() if l.startswith("M")]
    nodes = {token.lower() for line in source.splitlines() for token in line.split()[1:5]}
    expr = ["v(op)", "v(om)", "i(vdd)"] + [f"v(x1.{n})" for n in BIASES if n in nodes]
    expr += [f"@m.x1.{n}[{a}]" for n in mos for a in ATTRS]
    supply_passives = []
    for line in source.splitlines():
        if not line.startswith(("R", "I")):
            continue
        name, positive, negative, *_ = line.split()
        if "VDD" in (positive, negative):
            kind = name[0].lower()
            field = "i" if kind == "r" else "dc"
            probe = f"@{kind}.x1.{name.lower()}[{field}]"
            supply_passives.append((probe, 1 if positive == "VDD" else -1))
            expr.append(probe)
    control = (
        "op\nwrdata op.txt "
        + " ".join(expr)
        + "\n"
        + AC
        + "\nlet ad=v(op,om)\nlet ax=v(x1.vop1,x1.von1)\nwrdata adm.txt real(ad) imag(ad) real(ax) imag(ax)"
    )
    run_spice(path, "direct", common + drive + "Clp op 0 450f\nClm om 0 450f", control)
    op = dict(zip(expr, table(path, "op")[1:, 0], strict=True))
    top_current = sum(
        op[f"@m.x1.{l.split()[0].lower()}[id]"]
        for l in source.splitlines()
        if l.startswith("M") and "VDD" in (l.split()[1], l.split()[3])
    )
    top_current += sum(sign * op[probe] for probe, sign in supply_passives)
    np.testing.assert_allclose(top_current, -op["i(vdd)"], rtol=0.001, atol=1e-9)
    f, r, b, rx, bx = table(path, "adm")
    adm = r + 1j * b
    results = dict(
        supply_V=vdd,
        vic_V=vic,
        temp_C=temp,
        corner=corner,
        seed=seed,
        trim_mV=trim * 1000,
        voc_V=(op["v(op)"] + op["v(om)"]) / 2,
        power_uW=-vdd * op["i(vdd)"] * 1e6,
        gain_dB=float(db(adm[0])),
        gain_sign=float(np.sign(r[0])),
        stage1_loaded_dB=float(db(rx[0] + 1j * bx[0])),
        stage2_loaded_dB=float(db(adm[0] / (rx[0] + 1j * bx[0]))),
    )
    traces = {"freq_Hz": f, "openloop": adm}
    modes = ["dm", "cm"]
    if "Rtrack " in source:
        modes += ["detector", "track"]
    if full and "R8 " in source:
        modes.append("bias")
    for mode in modes:
        label = mode + "port"
        circuit = common + CAPS + LOAD + "Vsp srcp 0 0\nVsm srcm 0 0\n"
        bench = path
        if mode != "dm":
            bench = path / mode
            sense = {"cm": "VOC", "detector": "VOC", "track": "vtrack", "bias": "VBP1"}[mode]
            receiver = {
                "cm": {"M45", "Ctrack"},
                "detector": {"M45"},
                "track": {"M67", "M68"},
                "bias": {"R8"},
            }[mode]
            port_bias = op["v(x1." + ("vbn1" if mode == "track" else sense.lower()) + ")"]
            cut_lines = []
            for line in source.splitlines():
                words = line.split()
                if line.lower().startswith(".subckt"):
                    line += " vsense vdet"
                elif words and words[0][0] in "MRC":
                    net = "vsense" if words[0] in receiver else "vdet"
                    line = " ".join(net if w == sense else w for w in words)
                cut_lines.append(line)
            cut = "\n".join(cut_lines)
            setup(bench, cut, corner, seed)
            circuit = (
                base
                + f"X1 {PINS} tx rx OTA\n"
                + LOAD
                + f"Vbp ipb 0 {bp:.15g}\nVbm imb 0 {bm:.15g}\nLp ip ipb 1e20\nLm im imb 1e20\nCsp ip 0 1p\nCsm im 0 1p\nCfp ip om 250f\nCfm im op 250f\n"
            )
        cols = []
        for j in (0, 1):
            if mode == "dm":
                drivers = "".join(
                    f"V{k} {node} 0 dc {bias:.15g} ac {sign*.5*int(group==j)}\n"
                    for k, node, bias, sign, group in (
                        ("gp", "ip", bp, 1, 0),
                        ("gm", "im", bm, -1, 0),
                        ("fp", "fp", bp, 1, 1),
                        ("fm", "fm", bm, -1, 1),
                    )
                )
                eq = "let a=(i(vgm)-i(vgp))/2\nlet b=(i(vfm)-i(vfp))/2"
            else:
                drivers = f"Vtx tx 0 dc {port_bias:.15g} ac {1-j}\nVrx rx 0 dc {port_bias:.15g} ac {j}"
                eq = "let a=-i(vtx)\nlet b=-i(vrx)"
            run_spice(
                bench,
                label + str(j),
                circuit + drivers,
                AC + "\n" + eq + f"\nwrdata {label}{j}.txt real(a) imag(a) real(b) imag(b)",
            )
            f, a, b, c, d = table(bench, label + str(j))
            cols.append((a + 1j * b, c + 1j * d))
        (y11, y21), (y12, y22) = cols
        loop = (y21 + y12) / (y11 + y22)
        # Rejoin the physical port and independently measure the impedance.
        # Closed voltage and current must agree with the two-port Y reduction.
        if mode != "dm" and full:
            joined = "Vjoin tx rx 0\nIverify 0 tx ac 1"
            run_spice(bench, "rejoin", circuit + joined, AC + "\nwrdata rejoin.txt real(v(tx)) imag(v(tx))")
            _, zr, zi = table(bench, "rejoin")
            np.testing.assert_allclose(1 / (y11 + y12 + y21 + y22), zr + 1j * zi, rtol=2e-4, atol=1e-6)
        traces[mode] = loop
        gain, fu, pm, count = crossing(f, loop)
        results.update(
            {
                mode + "_loop_dB": gain,
                mode + "_cross_MHz": fu,
                mode + "_pm_deg": pm,
                mode + "_crossings": count,
            }
        )
    if dynamic or full:
        wave = common + LOAD + CAPS.replace(" fp ", " ip ").replace(" fm ", " im ")
        wave += (
            f"Vsp srcp 0 dc {bp:.16g} ac 1 pulse({bp:.16g} {bp+.03125:.16g} 25n 10p 10p 50n 200n)\n"
            f"Vsm srcm 0 dc {bm:.16g} pulse({bm:.16g} {bm-.03125:.16g} 25n 10p 10p 50n 200n)\n"
            "Etp htp 0 srcp ip 1m\nLtp htp 0 1\nFtp srcp ip Etp -1u\nEtm htm 0 srcm im 1m\nLtm htm 0 1\nFtm srcm im Etm -1u"
        )
        output_devices = ["@m.x1.m44[id]", "@m.x1.m36[id]"]
        if "moqn0" in mos:
            output_devices.append("@m.x1.moqn0[id]")
        probes = " ".join(output_devices)
        run_spice(path, "step", wave,
                  f"save all {probes}\ntran 25p 126n 0 25p\nwrdata step.txt v(op,om) v(op) v(om) {probes}")
        t, y, opv, omv, pullup, *sink_currents = table(path, "step")
        pulldown = np.sum(sink_currents, axis=0)
        if t[-1] < 125.999e-9:
            raise ValueError("Truncated step")
        results.update(step_metrics(t, y))
        results.update(
            step_cm_min_V=float(min((opv + omv) / 2)),
            step_cm_max_V=float(max((opv + omv) / 2)),
            source_peak_uA=float(max(pullup) * 1e6),
            sink_peak_uA=float(max(pulldown) * 1e6),
        )
        traces.update(time_s=t, step_V=y, step_cm_V=(opv + omv) / 2, source_A=pullup, sink_A=pulldown)
    if full:
        run_spice(
            path,
            "noise",
            wave,
            "noise v(op,om) Vsp dec 80 100k 100G\nsetplot noise1\nwrdata density.txt onoise_spectrum\nsetplot noise2\nwrdata noise.txt onoise_total",
        )
        results["noise_uVrms"] = table(path, "noise")[1, 0] * 1e6
        run_spice(
            path,
            "noise_resolution",
            wave,
            "noise v(op,om) Vsp dec 320 100k 100G 1\nsetplot noise2\n"
            "wrdata noise_dense.txt onoise_total\nprint all > noise_components.txt",
        )
        results["noise_320_per_decade_uVrms"] = table(path, "noise_dense")[1, 0] * 1e6
        traces["noise_Hz"], traces["noise_VrtHz"] = table(path, "density")
        if results["dm_cross_MHz"] is not None and results["dm_cross_MHz"] < 10:
            slow = wave.replace("50n 200n)", "2500n 6000n)")
            run_spice(path, "long_step", slow, "tran .2n 5030n 0 .2n\nwrdata long_step.txt v(op,om)")
            tl, yl = table(path, "long_step")
            results.update({"long_" + k: v for k, v in step_metrics(tl, yl, 2500).items()})
            traces.update(long_time_s=tl, long_step_V=yl)
    (path / "op.json").write_text(json.dumps(op, indent=2) + "\n")
    (path / "metrics.json").write_text(json.dumps(results, indent=2) + "\n")
    np.savez_compressed(path / "curves.npz", **traces)
    return results


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dut", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--vic", type=float, default=0.75)
    p.add_argument("--vdd", type=float, default=1.1)
    p.add_argument("--quick", action="store_true")
    p.add_argument("--full", action="store_true")
    a = p.parse_args()
    print(
        json.dumps(
            simulate(a.dut.read_text(), a.output, a.vdd, a.vic, dynamic=not a.quick, full=a.full), indent=2
        )
    )
