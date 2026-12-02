"""Compare the actual measurements, including off-spec corners, against the archived run."""
import csv
import json
import sys
from pathlib import Path

import numpy as np

expected, actual = map(Path, sys.argv[1:])
for filename in ("iterations.csv","pvt_dc.csv","dynamic.csv","balance.csv","mismatch.csv","devices.csv","rejection_nominal.csv"):
    def read(folder):
        with (folder / filename).open() as file:
            return list(csv.DictReader(file))
    reference, replay = read(expected), read(actual)
    assert reference and len(reference)==len(replay), filename
    for a,b in zip(reference,replay):
        assert a.keys()==b.keys(), filename
        for k,v in a.items():
            try:
                value = float(v)
            except ValueError:
                assert b[k]==v, (filename,k,v,b[k])
            else:
                # Positive margin in mV, frequency in MHz, and linear operating-point units.
                np.testing.assert_allclose(float(b[k]),value,rtol=.002,atol=2e-5,err_msg=f"{filename} {k}")
for filename in ("long_step.json","swing.json"):
    a,b=[json.loads((p/filename).read_text()) for p in (expected,actual)]
    for k,v in a.items():
        np.testing.assert_allclose(b[k],v,rtol=.002,atol=2e-5,err_msg=k)
print("Verified all tabulated operating points, including the reported specification misses.")
with (actual/"dynamic.csv").open() as f:
    rows=list(csv.DictReader(f))
assert len(rows)==338
nominal=next(r for r in rows if (r["corner"],float(r["supply_V"]),int(r["temp_C"]),float(r["vic_V"]))==("tt",1.1,27,.75))
for edge in ("rise","fall"):
    assert float(nominal[edge+"_settle_relative_ns"])<=10
    for name in ("static_pct","dynamic10_pct","ideal10_pct"):
        assert float(nominal[edge+"_"+name])<=.5
assert all(float(nominal[k])>=60 for k in ("cm_vop_dB","plus_vop_dB","minus_vop_dB"))
for r in rows:
    assert all(float(r[k])>=60 for k in ("dm_min_PM_deg","cm_min_PM_deg"))
    assert float(r["noise_uVrms"])<=600
with (actual/"pvt_dc.csv").open() as f:
    dc=list(csv.DictReader(f))
assert len(dc)==40 and all(r["rail_to_rail"]=="True" for r in dc)
assert json.loads((actual/"swing.json").read_text())["high_V"]>=.5
