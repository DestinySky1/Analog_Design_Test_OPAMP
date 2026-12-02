"""Render the hand-wired round-five RNL schematic from the six-pin netlist."""
import argparse
from pathlib import Path
from reference_drawing import build


def render(dut, dest, work, rnl):
    return build(dut, dest, work, rnl)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("dut", "out", "work"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--rnl", default="rnl")
    args = parser.parse_args()
    render(args.dut, args.out, args.work, args.rnl)
