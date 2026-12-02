"""Compare sizing and common-mode compensation changes on the same measured benches."""
import argparse
from pathlib import Path
from replay import ROUND, down_margin, settling, simulate, spectrum, write_csv

p=argparse.ArgumentParser(description=__doc__)
p.add_argument("work",type=Path)
p.add_argument("--results",required=True,type=Path)
args=p.parse_args()
data=[]
for label,source in [("high_current", ROUND/"design/high_current.cir"),
                     ("before_reference_compensation",ROUND/"design/before_reference_compensation.cir"),
                     ("round6", ROUND/"netlists/ota.cir")]:
    for c,t,h in [("tt",27,.75),("sf",85,.363),("ss",85,.55)]:
        path=args.work/label/f"{c}-{t}-{h}"
        m=simulate(source.read_text(),path,vdd=1.1,corner=c,temp=t,vic=h)
        data.append(dict(design=label,corner=c,vdd_V=1.1,temp_C=t,vic_V=h,
                         power_uW=m["power_uW"],noise_uVrms=spectrum(path),
                         dm_pm_deg=down_margin(path,"dm"),cm_pm_deg=down_margin(path,"cm"),**settling(path)))
args.results.mkdir(exist_ok=True,parents=True)
write_csv(args.results/"iterations.csv",data)
