"""Open the series VCMFB-to-ground RC branch and repeat the Round7 common-mode tests."""
import argparse
import csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from qualify import ROUND, STRESS, cm_kick, down_margin, simulate, write_csv


def open_branch(source):
    parts = {w[0]: w[1:] for line in source.splitlines() if (w := line.split())}
    assert parts['Cservo'][:2] == ['VCMFB','cmz'] and parts['Rservo'][:2] == ['cmz','VSS']
    assert sum('cmz' in pins for pins in parts.values()) == 2
    return ''.join(line for line in source.splitlines(keepends=True)
                   if line.split()[:1] not in (['Cservo'], ['Rservo']))


def run(work, out, jobs):
    source = (ROUND/'netlists/ota.cir').read_text()
    opened = open_branch(source)
    with (ROUND/'results/dynamic.csv').open() as f:
        baseline = {(r['corner'],float(r['supply_V']),int(r['temp_C']),float(r['vic_V'])):r
                    for r in csv.DictReader(f)}
    points = list(dict.fromkeys([*STRESS, *baseline]))
    out.mkdir(parents=True,exist_ok=True)
    (work/'open.cir').write_text(opened)
    def compare(case):
        c,v,t,h = case
        case_dir = work/f'{c}-{v}-{t}-{h:.5f}'
        row = dict(corner=c,vdd_V=v,temp_C=t,vic_V=h)
        for name, dut in [('with_rc',source),('open',opened)]:
            if name=='with_rc' and case not in STRESS:
                m = baseline[case]
            else:
                folder=case_dir/name
                m=simulate(dut,folder,vdd=v,vic=h,temp=t,corner=c,dynamic=False)
                m['cm_min_PM_deg']=down_margin(folder,'cm')
                m.update(cm_kick(dut,folder/'kick',c,v,t,h))
            for k in ['voc_V','power_uW','cm_cross_MHz','cm_min_PM_deg','kick_peak_error_mV','kick_residual_last_us_mV']:
                row[f'{name}_{k}']=m[k]
        return row
    with ThreadPoolExecutor(jobs) as pool:
        stress_rows=list(pool.map(compare,STRESS))
        write_csv(out/'servo_rc_stress.csv',stress_rows)
        extra=list(pool.map(compare,[p for p in points if p not in STRESS]))
    write_csv(out/'servo_rc_sweep.csv',stress_rows+extra)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('work',type=Path)
    ap.add_argument('--results',type=Path,required=True)
    ap.add_argument('--jobs',type=int,default=4)
    args=ap.parse_args()
    args.work.mkdir(parents=True,exist_ok=True)
    run(args.work,args.results,args.jobs)
