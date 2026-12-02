"""Independent stage characterization and supplementary full-circuit measurements."""

import json
from pathlib import Path
import numpy as np
from bench import AC, CAPS, LOAD, OPTIONS, PINS, setup
from measure import bounds, db, run_spice, table


def extras(dut, path, op, vdd=1.1, vic=0.75):
    setup(path, dut, "tt", None)
    common = f"{OPTIONS}\n.temp 27\nX1 {PINS} OTA\n"
    drive = f"Vcm cm 0 {vic}\nVid id 0 0 ac 1\nEp ip cm id 0 .5\nEm im cm id 0 -.5\n"
    base = common + f"Vdd vdd 0 {vdd}\n" + drive + "Clp op 0 450f\nClm om 0 450f"
    run_spice(
        path,
        "range",
        base,
        "dc Vid -2m 2m 0.2u\nwrdata swing.txt v(op,om)\nalter Vid=0.1u\ndc Vcm 0 1.1 1m\nwrdata range.txt v(op,om) v(op) v(om)",
    )
    x, y = table(path, "swing")
    mid = np.argmin(abs(x))
    gain = np.divide(y, x, out=np.zeros_like(x), where=abs(x) > 1e-12)
    gain[mid] = (y[mid + 1] - y[mid - 1]) / (x[mid + 1] - x[mid - 1])
    lo, hi = bounds(y, db(gain), mid, db(gain[mid]) - 3)
    cm, small, _, _ = table(path, "range")
    iclo, ichi = bounds(cm, db(small / 1e-7), int(np.argmin(abs(cm - vic))), db(gain[mid]) - 3)
    m = dict(swing_min_V=lo, swing_max_V=hi, swing_span_V=hi - lo, icmr_low_V=iclo, icmr_high_V=ichi)
    for mode in ("cmrr", "psrr"):
        bench = (
            common
            + f"Vdd vdd 0 {vdd} ac {int(mode=='psrr')}\nVcm ip 0 {vic} ac {int(mode=='cmrr')}\nVshort im ip 0\nClp op 0 450f\nClm om 0 450f"
        )
        run_spice(path, mode, bench, AC + f"\nwrdata {mode}.txt real(v(op)) imag(v(op))")
        f, r, i = table(path, mode)
        k = np.argmin(abs(f - 1000))
        fdir, rr, ii, *_ = table(path.parent, "adm")
        m[mode + "_1kHz_dB"] = float(db((rr[k] + 1j * ii[k]) / (r[k] + 1j * i[k])))
    wave = common + f"Vdd vdd 0 {vdd}\n" + LOAD + CAPS.replace(" fp ", " ip ").replace(" fm ", " im ")
    # Equal DC feeds keep DC gate levels defined below the signal band.
    wave += f"Vsp srcp 0 dc {vic} sin({vic} .015625 5Meg)\nVsm srcm 0 dc {vic} sin({vic} -.015625 5Meg)\nL1 srcp ip 1e8\nL2 srcm im 1e8"
    run_spice(path, "distortion", wave, "tran .2n 1.6u 0 .2n\nwrdata sine.txt v(op,om)")
    t, y = table(path, "sine")
    ts = np.arange(4096) / 4096 * 8e-7 + 8e-7
    amp = np.abs(np.fft.rfft(np.interp(ts, t, y))) * 2 / len(ts)
    m["thd_5MHz_h2_h10_pct"] = float(100 * np.linalg.norm(amp[np.arange(2, 11) * 4]) / amp[4])
    m["sine_output_Vpp"] = float(2 * amp[4])
    for rise in (10, 1000):
        stop = rise + 40000
        ramp = (
            common
            + f"Vdd vdd 0 pwl(0 0 {rise}n {vdd})\nVip ip 0 pwl(0 0 {rise}n {vic})\nVim im 0 pwl(0 0 {rise}n {vic})\n"
            + LOAD
        )
        run_spice(
            path,
            "startup" + str(rise),
            ramp,
            f"tran 1n {stop}n 0 1n uic\nwrdata start{rise}.txt v(op) v(om) v(x1.vbn1) v(x1.vcmfb) i(vdd)",
        )
        t, opv, omv, vbn, _, idd = table(path, "start" + str(rise))
        m[f"startup_{rise}ns_voc_V"] = float((opv[-1] + omv[-1]) / 2)
        m[f"startup_{rise}ns_vbn_V"] = float(vbn[-1])
        m[f"startup_{rise}ns_power_uW"] = float(-idd[-1] * vdd * 1e6)
        good = (np.abs((opv + omv) / 2 - op["v(op)"]) < 0.002) & (np.abs(idd / op["i(vdd)"] - 1) < 0.02)
        bad = np.flatnonzero(~good)
        m[f"startup_{rise}ns_recovery_us"] = (
            float(t[bad[-1] + 1] * 1e6) if len(bad) and bad[-1] + 1 < len(t) else None
        )
        m[f"startup_{rise}ns_matches_op"] = bool(
            abs(opv[-1] - op["v(op)"]) < 0.002
            and abs(vbn[-1] - op["v(x1.vbn1)"]) < 0.002
            and abs(idd[-1] / op["i(vdd)"] - 1) < 0.02
        )
    (path / "metrics.json").write_text(json.dumps(m, indent=2) + "\n")
    return m


def stages(dut, path, op, vic=0.75):
    """Keep output drivers and their floating bias network together in the second bench."""
    path.mkdir(parents=True, exist_ok=True)
    rows = [l for l in dut.splitlines() if l[:1] in ("M", "R", "C")]
    ids2 = {"M33", "M34", "M40", "M41", "M36", "M42", "M43", "M44", "M55", "M57"}
    ids1 = {
        "M12",
        "M13",
        "M11",
        "M64",
        "M1",
        "M10",
        "M8",
        "M9",
        "M54",
        "M58",
        "M4",
        "M5",
        "M6",
        "M7",
        "M65",
        "M66",
        "M67",
        "M68",
    }

    def sub(ids):
        return "\n".join(l for l in rows if l.split()[0] in ids)

    bias = "Vdd VDD 0 1.1\nVss VSS 0 0\n"
    for net in ("vbn1", "vbn2", "vbp1", "vbp2", "vbias1", "vbias2", "vcmfb"):
        bias += f"V{net} {net} 0 {op['v(x1.'+net+')']:.16g}\n"
    if "Rtrack " in dut:
        bias += f"Vtrack vtrack 0 {op['v(x1.vbn1)']:.16g}\n"
    xcm = (op["v(x1.von1)"] + op["v(x1.vop1)"]) / 2
    stage2 = path / "second"
    setup(stage2, sub(ids2), "tt", None)
    split = f"Vx1 von1 0 {xcm:.16g} ac -.5\nVx2 vop1 0 {xcm:.16g} ac .5\n"
    sense_r = next(l.split()[-1] for l in rows if l.startswith("R0 "))
    body = bias + split + f"Clp VOP 0 450f\nClm VON 0 450f\nRp VOP 0 {sense_r}\nRm VON 0 {sense_r}\n"
    # Put the resistive CM reference at the measured Q to preserve its zero DC load.
    body = (
        body.replace("Rp VOP 0 ", "Rp VOP vq ").replace("Rm VON 0 ", "Rm VON vq ")
        + f"Vq vq 0 {op['v(op)']:.16g}"
    )
    run_spice(
        stage2,
        "stage2",
        body,
        "op\nwrdata dc.txt i(Vx2) v(vop)\n"
        + AC
        + "\nlet y=i(Vx1)-i(Vx2)\nlet a=v(VOP,VON)\nwrdata ac.txt real(a) imag(a) real(y) imag(y)",
    )
    f, r, i, yr, yi = table(stage2, "ac")
    idc = -table(stage2, "dc")[1, 0]
    cap = yi[np.argmin(abs(f - 1e6))] / (2 * np.pi * 1e6)
    g = yr[0]
    if min(g, cap, idc) <= 0:
        raise ValueError("Measured stage-2 loading cannot use this parallel R/C approximation")
    stage1 = path / "first"
    setup(stage1, sub(ids1), "tt", None)
    load = "".join(
        f"I{n} {n} 0 {idc:.16g}\nR{n} {n} vq {1/g:.16g}\nC{n} {n} 0 {cap:.16g}\n" for n in ("von1", "vop1")
    )
    body = bias + f"Vip VIP 0 {vic} ac .5\nVin VIN 0 {vic} ac -.5\nVq vq 0 {xcm:.16g}\n" + load
    run_spice(
        stage1,
        "stage1",
        body,
        "op\nwrdata dc.txt v(von1) v(vop1)\n" + AC + "\nlet a=v(vop1,von1)\nwrdata ac.txt real(a) imag(a)",
    )
    _, rr, ii = table(stage1, "ac")

    def values(z):
        mag = db(z)
        idx = np.flatnonzero(mag < mag[0] - 3)
        j = idx[0]
        f3 = np.exp(np.interp(mag[0] - 3, mag[j - 1 : j + 1][::-1], np.log(f[j - 1 : j + 1][::-1])))
        return dict(gain_dB=float(mag[0]), bandwidth_MHz=float(f3 / 1e6))

    m = dict(
        stage1=values(rr + 1j * ii),
        stage2=values(r + 1j * i),
        stage2_input_R_ohm=1 / g,
        stage2_input_C_fF=cap * 1e15,
        stage2_input_dc_uA=idc * 1e6,
        stage1_output_cm_V=table(stage1, "dc")[1, 0],
        stage2_output_cm_V=table(stage2, "dc")[2, 0],
    )
    (path / "metrics.json").write_text(json.dumps(m, indent=2) + "\n")
    return m
