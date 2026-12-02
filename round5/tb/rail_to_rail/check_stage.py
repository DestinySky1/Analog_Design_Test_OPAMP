"""Reconnect the committed RNL stage to the rest of the OTA and compare DC and AC responses."""
import argparse
from pathlib import Path

import numpy as np

from measure_ranges import DUT, OPTIONS, PINS, ROUND, run_spice, setup, table


def check(work):
    source = DUT.read_text().splitlines()
    drawing = (ROUND / "schematics/rail_to_rail/stage1.sp").read_text().splitlines()
    header = next(line.split() for line in drawing if line.startswith(".subckt "))
    name, ports = header[1], header[2:]
    drawn = [line for line in drawing if line.startswith("M")]
    devices = {line.split()[0] for line in drawn}
    assert devices and len(devices) == len(drawn)
    original = [line for line in source if line.startswith("M") and line.split()[0] in devices]
    assert sorted(original) == sorted(drawn), "The drawn device records differ from the OTA"

    rest = [line for line in source if line not in original]
    end = rest.index(".ends OTA")
    rest.insert(end, "Xstage " + " ".join([*ports, name]))
    hierarchical = [line for line in drawing if line.strip().lower() != ".end"] + rest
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
    for label, lines, prefix in (("flat", source, "m.x1."), ("drawn", hierarchical, "m.x1.xstage.")):
        path = work / label
        setup(path, "\n".join(lines), "tt", None)
        op = "v(op) v(om) v(x1.vop1) v(x1.von1) " + " ".join(
            f"@{prefix}{dev.lower()}[{quantity}]" for dev in sorted(devices) for quantity in ("id", "gm")
        )
        for j, common in enumerate((0, .55, 1.1)):
            run_spice(path, f"stage{j}", body, f"alter Vcm={common}\nop\nwrdata op{j}.txt {op}\n"
                      f"ac dec 30 1 1G\nwrdata ac{j}.txt real(v(op,om)) imag(v(op,om))")
    for j in range(3):
        for kind, atol in (("op", 1e-10), ("ac", 1e-8)):
            result = f"{kind}{j}"
            np.testing.assert_allclose(table(work/"drawn", result), table(work/"flat", result), rtol=5e-7, atol=atol)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    check(parser.parse_args().work)
