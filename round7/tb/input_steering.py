"""Matched input-current and compensation experiments on the six-port Round 7 OTA."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from pathlib import Path

import numpy as np

from qualify import NOMINAL, ROUND, STRESS, device_rows, measure, simulate, variant, write_csv
from bench import OPTIONS, PINS, setup
from measure import run_spice, table
from vocref_sizing import sweep
from fold_current import trace
from servo_ab import open_branch


def change_gates(source, p_gate, n_gate):
    lines = []
    for line in source.splitlines():
        words = line.split()
        if words and words[0].startswith(("MPbal", "MNbal")):
            words[2] = p_gate if words[0].startswith("MP") else n_gate
            line = " ".join(words)
        lines.append(line)
    return "\n".join(lines) + "\n"


def cross_mirrors(source, ratio):
    """Route unused pair current through opposite-polarity 0.6 µm mirrors to the active tail."""
    lines = []
    for line in source.splitlines():
        words = line.split()
        if words and words[0].startswith(("MPbal", "MNbal")):
            if words[0].endswith("1"):
                continue
            words[1] = "nmirror" if words[0].startswith("MP") else "pmirror"
            words[6] = f"W={2*float(words[6][2:-1]):g}u"
            line = " ".join(words)
        if line.startswith(".ends"):
            lines.extend(["MsteerPR pmirror pmirror VDD VDD pch W=90u L=0.6u",
                          f"MsteerPO net11 pmirror VDD VDD pch W={90*ratio:g}u L=0.6u",
                          "MsteerNR nmirror nmirror VSS VSS nch W=40u L=0.6u",
                          f"MsteerNO ntail nmirror VSS VSS nch W={40*ratio:g}u L=0.6u"])
        lines.append(line)
    return "\n".join(lines) + "\n"


def drop(source, names):
    return "".join(line for line in source.splitlines(keepends=True)
                   if line.split()[:1] and line.split()[0] not in names)


def transconductance(dut, path):
    """Differential short across first-stage outputs preserves their native common mode."""
    header = ".subckt OTA VDD VIN VIP VON VOP VSS"
    assert dut.count(header) == 1
    setup(path, dut.replace(header, header + " VON1 VOP1"), "tt", None)
    body = f"""{OPTIONS}
.temp 27
Vdd vdd 0 1.1
X1 {PINS} plus minus OTA
Vshort plus minus 0
Vc cm 0 0
Vid id 0 0
Ep ip cm id 0 .5
Em im cm id 0 -.5
Clp op 0 450f
Cln om 0 450f"""
    commands = []
    for name, sign in (("p", 1), ("m", -1)):
        commands.extend([f"alter Vid={sign*1e-7}", "dc Vc 0 1.1 .001",
                         f"wrdata {name}.txt i(Vshort) v(plus)"])
    run_spice(path, "gm", body, "\n".join(commands))
    x, pos, xp = table(path, "p")
    xm, neg, xn = table(path, "m")
    np.testing.assert_allclose(x, xm)
    np.testing.assert_allclose(x, np.linspace(0, 1.1, 1101), atol=1e-10)
    # 2 * bridge current / 0.2 µV, converted to mS.
    return [dict(vic_V=v, gm_diff_mS=(a-b)*1e10, stage1_cm_V=(c+d)/2)
            for v, a, b, c, d in zip(x, pos, neg, xp, xn)]


def operating_regions(dut, folder, vic):
    simulate(dut, folder, vic=vic, dynamic=False)
    op = json.loads((folder / "op.json").read_text())
    return [dict(vic_V=vic, **row) for row in device_rows(dut, op)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--results", required=True, type=Path)
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    out = args.results
    out.mkdir(parents=True, exist_ok=True)
    base = (ROUND / "netlists/ota.cir").read_text()
    final = (ROUND / "netlists/bias_steering/ota.cir").read_text()
    first = (ROUND / "design/bias_steering/first_pass.cir").read_text()
    routed = change_gates(base, "VBP1", "VBN1")
    variants = {"archived_four": base, "mirror_x3": cross_mirrors(routed, 3),
                "mirror_x1": cross_mirrors(routed, 1), "mirror_x035": cross_mirrors(routed, .35),
                "separate_bias": routed, "common_bias": change_gates(base, "VBN1", "VBN1"),
                "resized_first": first, "selected": final}
    for key, dut in variants.items():
        folder = args.work / key
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "source.cir").write_text(dut)
    with ThreadPoolExecutor(args.jobs) as pool:
        def compare(item):
            key, dut = item
            return dict(variant=key, **sweep(dut, args.work/key/"range", NOMINAL[:3]))
        write_csv(out/"input_controls.csv", pool.map(compare, variants.items()))
        cases = [0, .25, .40, .50, .55, .65, .75, .90, 1.1]
        def branches(v):
            return trace(final, args.work/"branches"/str(v), v)
        write_csv(out/"currents.csv", pool.map(branches, cases))
        regions = pool.map(lambda v: operating_regions(final, args.work/"regions"/str(v), v), cases)
        write_csv(out/"regions.csv", (row for group in regions for row in group))
        write_csv(out/"gm.csv", transconductance(final, args.work/"gm"))
        def cross_op(v):
            dut = variants["mirror_x3"]
            folder = args.work/"mirror_x3"/str(v)
            setup(folder, dut, "tt", None)
            body = f"{OPTIONS}\n.temp 27\nVdd vdd 0 1.1\nX1 {PINS} OTA\nVp ip 0 {v}\nVm im 0 {v}"
            names = ["MPbal0","MNbal0","MsteerNR","MsteerNO","MsteerPR","MsteerPO","M12","M70"]
            probes = " ".join(f"@m.x1.{m.lower()}[id]" for m in names)
            run_spice(folder, "mirror", body, f"op\nwrdata branch.txt v(op) v(om) v(x1.vcmfb) {probes}")
            vp, vn, ctrl, *ids = table(folder,"branch")[1:,0]
            return dict(vic_V=v, voc_V=(vp+vn)/2, vcmfb_V=ctrl,
                        **{m+"_uA":i*1e6 for m,i in zip(names,ids)})
        write_csv(out/"mirror_currents.csv",pool.map(cross_op,cases))
        final_loads = {w[0]:w[3] for line in final.splitlines()
                       if (w:=line.split()) and w[0] in ("Rx0", "Rx2")}
        load_only = "\n".join(" ".join(w[:3]+[final_loads[w[0]]]) if w[0] in final_loads else line
                              for line in first.splitlines() if (w:=line.split()))+"\n"
        sizing = {"first_pass":first, "load_only":load_only, "selected":final}
        def performance(item):
            name, case = item
            folder = args.work/"sizing"/name/"-".join(map(str,case))
            return dict(variant=name, **measure(sizing[name], folder, case))
        write_csv(out/"sizing.csv", pool.map(performance, product(sizing, STRESS)))
        # Source R||C and the series shunt to VSS are varied independently.
        ablations = {"selected": final, "source_rc": variant(final, "source_rc"),
                     "source_r": variant(final, "source_r"), "servo_open": open_branch(final),
                     "source_rc_servo_open": open_branch(variant(final, "source_rc")),
                     "no_fold_caps": drop(final, {"Cfold0","Cfold2"}),
                     "no_sense_caps": drop(final, {"Cf0","Cf1"})}
        archived_rc = {line.split()[0]: line for line in base.splitlines()
                       if line.startswith(("Cservo ", "Rservo "))}
        ablations["archived_servo"] = "\n".join(archived_rc.get(line.split()[0], line)
                                                for line in final.splitlines()) + "\n"
        def control(item):
            key, case = item
            folder = args.work/"controls"/key/"-".join(map(str, case))
            result = measure(ablations[key], folder, case)
            op = json.loads((folder/"op.json").read_text())
            devices = {r["device"]: r for r in device_rows(ablations[key], op)}
            result["pullup_idle_uA"] = devices["M44"]["Id_abs_uA"]
            result["pulldown_idle_uA"] = devices["M36"]["Id_abs_uA"]
            with np.load(folder/"curves.npz") as wave:
                output_current = wave["source_A"] - wave["sink_A"]
                result["net_source_peak_uA"] = float(max(output_current)*1e6)
                result["net_sink_peak_uA"] = float(-min(output_current)*1e6)
            return dict(variant=key, **result)
        write_csv(out/"rc_controls.csv", pool.map(control, product(ablations, STRESS)))
        def refined(item):
            key, case = item
            path = args.work/"controls"/key/"-".join(map(str,case))/"kick"
            deck = (path/"kick.cir").read_text()
            body = deck.split(".include dut.lib\n",1)[1].split(".control",1)[0]
            run_spice(path, "fine", body,
                      "tran .1n 5u 0 .1n\nwrdata fine.txt v(op) v(om)")
            ts, vp, vn = table(path,"fine")
            assert ts[-1] >= 4.999e-6
            cm = (vp+vn)/2
            return dict(variant=key,corner=case[0],supply_V=case[1],temp_C=case[2],vic_V=case[3],
                        initial_voc_V=cm[0],peak_mV=max(abs(cm-cm[0]))*1e3,
                        residual_last_us_mV=max(abs(cm[ts>=4e-6]-cm[0]))*1e3)
        write_csv(out/"recovery.csv",pool.map(refined,product(
            ["selected","archived_servo","source_rc","servo_open"],[NOMINAL,("ff",1.2,-25,.6)])))


if __name__ == "__main__":
    main()
