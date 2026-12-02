"""Isolate the input balancing branches and the first-stage common-mode actuator at TT."""

import argparse
from pathlib import Path

import numpy as np

from measure_ranges import DUT, OPTIONS, PINS, run_spice, setup, table, write_table


def measure(source, work):
    setup(work, source, "tt", None)
    body = f"""{OPTIONS}
.temp 27
X1 {PINS} OTA
Vdd vdd 0 1.1
Vcm cm 0 .55
Vid id 0 0
Ep ip cm id 0 .5
Em im cm id 0 -.5
Clp op 0 450f
Cln om 0 450f
.save all @m.x1.m64[id] @m.x1.m65[id]"""
    signals = "v(op,om) v(x1.von1) v(x1.vop1) v(x1.vxa) v(x1.vocref) @m.x1.m64[id] @m.x1.m65[id]"
    commands = []
    for tag, delta in (("plus", 1e-7), ("minus", -1e-7)):
        commands.extend([f"alter Vid={delta}", "dc Vcm 0 1.1 .001", f"wrdata {tag}.txt {signals}"])
    run_spice(work, "sweep", body, "\n".join(commands))
    plus, minus = (table(work, tag) for tag in ("plus", "minus"))
    vic, _, von1, vop1, vxa, ref, i64, i65 = (plus + minus) / 2
    np.testing.assert_allclose(vic, np.linspace(0, 1.1, 1101), atol=1e-10)
    gain = (plus[1] - minus[1]) / 2e-7
    assert np.isfinite(gain).all() and min(gain) > 0
    return vic, 20 * np.log10(gain), (von1 + vop1) / 2, vxa, ref, abs(i64) * 1e6, abs(i65) * 1e6


def compare(work, results):
    source = DUT.read_text()
    nominal = measure(source, work / "nominal")
    reference_gate = np.interp(0.55, nominal[0], nominal[3])
    removed = {"MPbal0", "MPbal1", "MNbal0", "MNbal1"}
    no_bal = "\n".join(line for line in source.splitlines() if line.split()[0] not in removed)
    frozen = []
    for line in source.splitlines():
        words = line.split()
        if words[0] in {"M64", "M65"}:
            assert words[2] == "vxa"
            words[2] = "gate_fixed"
            line = " ".join(words)
        if words[0] == ".ends":
            frozen.append(f"Vhold gate_fixed VSS {reference_gate:.15g}")
        frozen.append(line)
    rows = []
    for case, data in (
        ("nominal", nominal),
        ("no_balance", measure(no_bal, work / "no_balance")),
        ("fixed_actuator_gate", measure("\n".join(frozen), work / "fixed_gate")),
    ):
        vic, gain, stage_cm, vxa, ref, i64, i65 = data
        for j in (0, 550, 1100):
            gate = reference_gate if case == "fixed_actuator_gate" else vxa[j]
            rows.append(
                (
                    case,
                    vic[j],
                    ref[j],
                    stage_cm[j],
                    gate,
                    i64[j],
                    i65[j],
                    gain[j],
                    min(gain),
                    max(gain),
                    np.ptp(gain),
                    max(abs(stage_cm - ref)) * 1000,
                )
            )
    results.parent.mkdir(parents=True, exist_ok=True)
    write_table(
        results,
        (
            "case",
            "vic_V",
            "vocref_V",
            "stage1_cm_V",
            "gate_M64_M65_V",
            "abs_id64_uA",
            "abs_id65_uA",
            "gain_dB",
            "sweep_min_dB",
            "sweep_peak_dB",
            "sweep_ripple_dB",
            "sweep_max_stage1_cm_error_mV",
        ),
        rows,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    compare(args.work, args.output)
