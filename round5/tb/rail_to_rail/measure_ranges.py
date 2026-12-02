"""Replay the rail-to-rail input sweeps and the differential output swing with ngspice."""
import argparse
import csv
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROUND = HERE.parents[1]
ROOT = ROUND.parent
DUT = ROUND / "netlists/rail_to_rail/ota.cir"
sys.path[:0] = [str(ROOT / "sim"), str(ROUND / "tb")]
from bench import OPTIONS, PINS, setup
from common_mode_review import bands
from measure import bounds, db, run_spice, table


def write_table(path, names, rows):
    with path.open("w", newline="") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(names)
        writer.writerows(rows)


def input_sweep(source, path, corner, vdd, temp):
    setup(path, source, corner, None)
    # Symmetric perturbations about zero VID estimate the differential derivative.
    # AC separately checks both rails at exactly zero DC differential voltage.
    body = f"""{OPTIONS}
.temp {temp}
Vdd vdd 0 {vdd}
X1 {PINS} OTA
Clp op 0 450f
Cln om 0 450f
Vcm cm 0 0
Vid id 0 0 ac 1
Ep ip cm id 0 .5
Em im cm id 0 -.5
.save all @m.x1.m12[gm] @m.x1.m70[gm]"""
    control = []
    for name, delta, begin, end, step in (
        ("plus", 1e-7, 0, vdd, .001), ("minus", -1e-7, 0, vdd, .001),
        ("reverse", 1e-7, vdd, 0, -.001)
    ):
        control += [f"alter Vid={delta}", f"dc Vcm {begin} {end} {step}",
                    f"wrdata {name}.txt v(op,om) v(op) v(om) @m.x1.m12[gm] @m.x1.m70[gm]"]
    run_spice(path, "input", body, "\n".join(control))
    v, dp, op, on, gp, gn = table(path, "plus")
    vm, dm, mp, mn, *_ = table(path, "minus")
    vr, dr, rp, rn, *_ = table(path, "reverse")[:, ::-1]
    np.testing.assert_allclose(v, np.linspace(0, vdd, round(vdd*1000)+1), atol=1e-10)
    np.testing.assert_allclose(v, vr, atol=1e-10)
    np.testing.assert_allclose(v, vm, atol=1e-10)
    np.testing.assert_allclose(dp, dr, atol=1e-7, rtol=.002)
    np.testing.assert_allclose((rp+rn)/2, (op+on)/2, atol=1e-5)
    gain = (dp - dm) / 2e-7
    assert min(gain) > 0, "Differential polarity reversal"
    gain_db = db(gain)
    voc = (op + on + mp + mn) / 4
    threshold = max(gain_db) - 3
    ranges = bands(v, gain_db-threshold)
    lo, hi = next(b for b in ranges if b[0] <= v[np.argmax(gain_db)] <= b[1])
    cm_err = max(abs(voc-vdd/2))
    for name, vc in (("low", 0), ("handoff", v[np.argmin(abs(gp-gn))]), ("high", vdd)):
        run_spice(path, name, body.replace("Vcm cm 0 0", f"Vcm cm 0 {vc}"),
                  "ac lin 1 1 1\nwrdata endpoint.txt real(v(op,om)) imag(v(op,om))")
        _, re, im = table(path, "endpoint")[:, 0]
        np.testing.assert_allclose(db(re+1j*im), np.interp(vc, v, gain_db), atol=.02)
    return (v, gain_db, voc, gp*1e3, gn*1e3), [
        corner, vdd, temp, lo, hi, min(gain_db), max(gain_db), gain_db[0], gain_db[-1],
        max(gain_db)-min(gain_db), cm_err*1000, lo < 1e-8 and hi > vdd-1e-8 and cm_err <= .01]


def output_sweep(source, path, vcm=.75, vdd=1.1):
    setup(path, source, "tt", None)
    # Unity differential DC servo distributes points almost uniformly in VOD.
    # Read actual device pin voltages. The gain is VOD/VID, independent of servo gain.
    body = f"""{OPTIONS}
.temp 27
X1 {PINS} OTA
Vdd vdd 0 {vdd}
Vcm cm 0 {vcm}
Vtarget target 0 0
Eerr err 0 value={{v(target)-v(op,om)}}
Ep ip cm err 0 .5
Em im cm err 0 -.5
Clp op 0 450f
Cln om 0 450f"""
    controls = []
    for name, start, stop, step in (("forward",-1.2,1.2,.001),("back",1.2,-1.2,-.001)):
        controls += [f"dc Vtarget {start} {stop} {step}", f"wrdata {name}.txt v(ip,im) v(op,om) v(op) v(om)"]
    run_spice(path, "output", body, "\n".join(controls))
    _, vi, vo, op, on = table(path, "forward")
    _, ri, ro, *_ = table(path, "back")[:, ::-1]
    np.testing.assert_allclose(vo, ro, atol=1e-6)
    np.testing.assert_allclose(vi, ri, atol=1e-6)
    assert np.all(np.diff(vo)>0) and np.all(np.diff(vi)>0)
    center = np.argmin(abs(vo))
    slope = np.gradient(vo, vi)
    gain = np.divide(vo, vi, out=slope.copy(), where=abs(vi)>1e-10)
    mag = db(gain)
    lower, upper = bounds(vo, mag, center, max(mag)-3)
    assert vo[0]<lower<0<upper<vo[-1]
    return (vo, vi, mag, db(slope), (op+on)/2), dict(
        low_V=lower, high_V=upper, Vpp=upper-lower, peak_dB=float(max(mag)), threshold_dB=float(max(mag)-3),
        input_common_V=vcm, load_fF_per_pin=450)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path)
    p.add_argument("--results", type=Path, required=True)
    args = p.parse_args()
    dest = args.results
    dest.mkdir(parents=True, exist_ok=True)
    dut = DUT.read_text()
    cases = list(product(("tt","ss","ff","fs","sf"), (1.1,1.2), (-25,-20,27,85)))
    def run(case):
        c,v,t = case
        data,row = input_sweep(dut, args.work/f"{c}_{v}_{t}", c,v,t)
        if case==("tt",1.1,27):
            write_table(dest/"input_range.csv", ("vic_V","gain_dB","voc_V","gm_p_mS","gm_n_mS"), zip(*data))
        return row
    with ThreadPoolExecutor(4) as pool:
        rows = list(pool.map(run,cases))
    write_table(dest/"pvt.csv", ("corner","vdd_V","temp_C","low_V","high_V","min_gain_dB","peak_gain_dB",
                                "gain_VSS_dB","gain_VDD_dB","ripple_dB","max_voc_error_mV","rail_to_rail"),rows)
    data, result = output_sweep(dut,args.work/"output")
    write_table(dest/"output_swing.csv", ("vod_V","vid_V","large_signal_dB","incremental_dB","voc_V"), zip(*data))
    (dest/"output.json").write_text(json.dumps(result,indent=2)+"\n")
    print(f"Rail-to-rail at {sum(r[-1] for r in rows)} / {len(rows)} stress cases. Differential swing {result}")
    if not all(r[-1] for r in rows):
        raise SystemExit("One or more rail-to-rail input checks failed")


if __name__=="__main__":
    main()
