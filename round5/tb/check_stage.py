"""Compare both extracted RNL stages and the complete drawing with the simulated OTA."""
import argparse
from pathlib import Path

import numpy as np

from measure_ranges import DUT, OPTIONS, PINS, ROUND, run_spice, setup, table


def check(work, sheet):
    source = DUT.read_text().splitlines()
    drawing = (ROUND / "schematics" / (sheet + ".sp")).read_text().splitlines()
    header = next(line.split() for line in drawing if line.startswith(".subckt "))
    name, ports = header[1], header[2:]
    drawn = [line for line in drawing if line.startswith(("M", "R", "C"))]
    parts = {line.split()[0] for line in drawn}
    devices = sorted(n for n in parts if n.startswith("M"))
    assert devices and len(parts) == len(drawn)
    original = [line for line in source if line.startswith(("M", "R", "C"))]
    bare = [line for line in drawing if line.strip().lower() != ".end"]
    if sheet == "ota":
        assert header == next(line.split() for line in source if line.startswith(".subckt "))
        candidate, device_path = bare, "m.x1."
    else:
        original = [line for line in original if line.split()[0] in parts]
        # A missing shared net would otherwise float inside the reinserted subcircuit.
        def nodes(lines):
            return {net for line in lines for net in line.split()[1:5 if line.startswith("M") else 3]}
        other = [line for line in source if line.startswith(("M", "R", "C")) and line not in original]
        top = next(line.split()[2:] for line in source if line.startswith(".subckt "))
        assert set(ports) == nodes(original) & (nodes(other) | set(top))
        rest = [line for line in source if line not in original]
        rest.insert(rest.index(".ends OTA"), "Xstage " + " ".join([*ports, name]))
        candidate, device_path = bare + rest, "m.x1.xstage."
    assert sorted(original) == sorted(drawn), f"{sheet}: device, terminals or value differ"
    body = f"""{OPTIONS}
.temp 27
X1 {PINS} OTA
Vdd vdd 0 1.1
Vcm cm 0 0
Vid id 0 0 ac 1
Ep ip cm id 0 .5
Em im cm id 0 -.5
Clp op 0 450f
Clm om 0 450f"""
    for label, lines, prefix in (("flat", source, "m.x1."), ("drawn", candidate, device_path)):
        path = work / label
        setup(path, "\n".join(lines), "tt", None)
        op = "v(op) v(om) v(x1.vop1) v(x1.von1) " + " ".join(
            f"@{prefix}{dev.lower()}[{quantity}]" for dev in devices for quantity in ("id", "gm")
        )
        for j, common in enumerate((0, .55, 1.1)):
            run_spice(path, f"stage{j}", body, f"alter Vcm={common}\nop\nsetscale v(op)\nwrdata op{j}.txt {op}\n"
                      f"ac dec 30 1 1G\nwrdata ac{j}.txt real(v(op,om)) imag(v(op,om))")
    for j in range(3):
        for kind, atol in (("op", 1e-10), ("ac", 1e-8)):
            result = f"{kind}{j}"
            np.testing.assert_allclose(table(work/"drawn", result), table(work/"flat", result), rtol=5e-7, atol=atol)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    root = parser.parse_args().work
    for sheet in ("stage1", "stage2", "ota"):
        check(root / sheet, sheet)
        print(f"{sheet}: matched OTA records, operating points and complex differential AC response")
