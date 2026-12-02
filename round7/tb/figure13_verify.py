"""Check every archived reading and the membership of each PVT pass band."""
import csv
import json
from pathlib import Path
import sys

from verify_steering import compare_row


def records(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def verify(reference, replay):
    for path in sorted(reference.glob('*.csv')):
        a,b=records(path),records(replay/path.name)
        for index,(x,y) in enumerate(zip(a,b,strict=True),2):
            compare_row(x,y,f'{path.name}:{index}')
            if path.name=='dynamic.csv':
                for key,limit,above in [('cm_min_PM_deg',60,True),('dm_min_PM_deg',60,True),
                                        ('rise_settle_relative_ns',10,False),('fall_settle_relative_ns',10,False)]:
                    def passes(row):
                        return bool(row[key]) and (float(row[key])>=limit if above else float(row[key])<=limit)
                    if passes(x)!=passes(y):
                        raise ValueError(f'Changed {key} classification on row {index}')
        print(f'Verified {path.name} ({len(a)} rows)')
    compare_row(json.loads((reference/'swing.json').read_text()),json.loads((replay/'swing.json').read_text()),'swing')
    dc=records(replay/'pvt_dc.csv')
    dyn=records(replay/'dynamic.csv')
    assert len(dc)==20 and all(float(r['vdd_V'])==1.8 for r in dc)
    assert len(records(replay/'mismatch.csv'))==20
    assert len(dyn)==296 and all(float(r['supply_V'])==1.8 for r in dyn)


if __name__=='__main__':
    verify(*map(Path,sys.argv[1:]))
