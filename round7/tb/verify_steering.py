"""Compare the replay with the archived tables, including off-spec measurements."""
import csv
import json
import sys
from pathlib import Path

import numpy as np


def compare_row(expected, actual, label):
    if expected.keys() != actual.keys():
        raise ValueError(f"{label}: fields differ")
    for key, value in expected.items():
        try:
            number = float(value)
        except ValueError:
            if actual[key] != value:
                raise ValueError(f"{label} {key}: {actual[key]!r} != {value!r}")
        else:
            np.testing.assert_allclose(float(actual[key]), number, rtol=.002, atol=2e-5,
                                       err_msg=f"{label} {key}")


def verify(reference, replay):
    for path in sorted(reference.glob("*.csv")):
        with path.open() as a, (replay/path.name).open() as b:
            for line, (expected, actual) in enumerate(zip(csv.DictReader(a), csv.DictReader(b),
                                                          strict=True), start=2):
                compare_row(expected, actual, f"{path.name}:{line}")
        print(f"Verified {path.name}", flush=True)
    for path in sorted(reference.glob("*.json")):
        compare_row(json.loads(path.read_text()), json.loads((replay/path.name).read_text()), path.name)
    with (replay/"pvt_dc.csv").open() as f:
        dc = list(csv.DictReader(f))
    with (replay/"dynamic.csv").open() as f:
        grid = list(csv.DictReader(f))
    assert len(dc) == 40 and all(r["rail_to_rail"] == "True" for r in dc)
    assert len(grid) == 338
    counts = {
        "Both edges settle within 10 ns": sum(
            all(r[k] and float(r[k]) <= 10 for k in ("rise_settle_relative_ns","fall_settle_relative_ns"))
            for r in grid),
        "Common-mode phase margin at least 60 degrees": sum(float(r["cm_min_PM_deg"]) >= 60 for r in grid),
        "Negative common-mode phase margin": sum(float(r["cm_min_PM_deg"]) < 0 for r in grid),
    }
    print("Rail-to-rail DC coverage: 40/40")
    for label, count in counts.items():
        print(f"{label}: {count}/{len(grid)}")
    with (reference/"dynamic.csv").open() as f:
        archived = list(csv.DictReader(f))
    for actual, expected in zip(grid, archived, strict=True):
        for edge in ("rise", "fall"):
            k = edge+"_settle_relative_ns"
            if (bool(actual[k]) and float(actual[k]) <= 10) != (bool(expected[k]) and float(expected[k]) <= 10):
                raise ValueError(f"10 ns settling classification changed: {actual['corner']} {edge}")
        for k, limit in (("cm_min_PM_deg",60), ("dm_min_PM_deg",60), ("cm_min_PM_deg",0)):
            if (float(actual[k]) >= limit) != (float(expected[k]) >= limit):
                raise ValueError(f"{k} classification changed at {limit} degrees")


if __name__ == "__main__":
    verify(*map(Path, sys.argv[1:]))
