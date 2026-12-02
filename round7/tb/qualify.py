"""Run matched input, source-degeneration and compensation controls on the Class-AB DUT."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np

ROUND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROUND.parent / "round6/tb"))
from replay import (ablation_range, cm_kick, device_rows, down_margin, input_sweep, output_sweep,
                    rejection, settling, simulate, spectrum, write_csv)

NOMINAL = ("tt", 1.1, 27, .75)
STRESS = [NOMINAL, ("tt",1.1,27,.50), ("sf",1.1,85,.4625), ("ss",1.1,85,.495),
          ("ff",1.2,-25,.6), ("fs",1.2,-25,0), ("ff",1.2,85,0)]


def variant(source, key):
    result = []
    for line in source.splitlines():
        w = line.split()
        if not w:
            continue
        name = w[0]
        if key == "no_aux" and name.startswith(("MPbal","MNbal")):
            continue
        if key == "no_fold_caps" and name.startswith("Cfold"):
            continue
        if key in ("source_r", "source_rc") and name in ("M45","M46"):
            node = "sx"+name[1:]
            tail = w[3]
            w[3] = node
            result.append(f"Rse{name[1:]} {node} {tail} 1.12886K")
            if key == "source_rc":
                result.append(f"Cse{name[1:]} {node} {tail} 10.9883p")
        if key == "add_miller" and name in ("Cfold0","Cfold2"):
            i = name[-1]
            gate = "VON1" if i == "0" else "VOP1"
            result.extend([f"C{i} {gate} z{i} 0.031012p",f"Rz{i} z{i} {w[2]} 0.946912K"])
        result.append(" ".join(w))
    return "\n".join(result)+"\n"


def conditions():
    return list(product(("tt","ss","ff","fs","sf"),(1.1,1.2),(-25,-20,27,85)))


def measure(dut, work, case, full=False):
    c,v,t,h = case
    m = simulate(dut, work, vdd=v, temp=t, vic=h, corner=c, full=full)
    m.update(settling(work))
    m.update(cm_kick(dut,work/"kick",c,v,t,h))
    for mode in ("dm","cm"):
        m[mode+"_min_PM_deg"] = down_margin(work,mode)
    if not full:
        m["noise_uVrms"] = spectrum(work)
    return m


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("--results",type=Path,required=True)
    parser.add_argument("--netlist",type=Path,default=ROUND/"netlists/ota.cir")
    parser.add_argument("--jobs",type=int,default=4)
    parser.add_argument("--suite",choices=("all","controls","range","dynamic","mismatch"),default="all")
    args=parser.parse_args()
    out=args.results
    out.mkdir(parents=True,exist_ok=True)
    source=args.netlist.read_text()
    with ThreadPoolExecutor(args.jobs) as pool:
        if args.suite in ("all","controls"):
            def compare(key):
                dut=variant(source,key)
                folder=args.work/"ablation"/key
                lo,hi,ripple=ablation_range(dut,folder/"input")
                rows=[]
                for i,case in enumerate(STRESS):
                    path=folder/str(i)
                    m=measure(dut,path,case)
                    op=json.loads((path/"op.json").read_text())
                    aux=[d for d in device_rows(dut,op) if d["device"].startswith(("MPbal","MNbal"))]
                    m.update(variant=key,tt_low_V=lo,tt_high_V=hi,tt_ripple_dB=ripple,
                             aux_dissipation_uW=sum(d["Id_abs_uA"]*d["Vds_abs_V"] for d in aux))
                    rows.append(m)
                return rows
            groups=pool.map(compare,["source_direct","source_r","source_rc","no_aux","no_fold_caps","add_miller"])
            write_csv(out/"class_ab_controls.csv",[r for group in groups for r in group])
        if args.suite in ("all","range"):
            def sweep(case):
                c,v,t=case
                arrays,row=input_sweep(source,args.work/"dc"/f"{c}_{v}_{t}",c,v,t)
                if case==NOMINAL[:3]:
                    write_csv(out/"input.csv",(dict(zip(["vic_V","gain_dB","voc_V","gm_p_mS","gm_n_mS"],p)) for p in zip(*arrays)))
                return dict(zip(["corner","vdd_V","temp_C","low_V","high_V","min_gain_dB","peak_gain_dB","gain_VSS_dB",
                                 "gain_VDD_dB","ripple_dB","max_voc_error_mV","rail_to_rail"],row))
            write_csv(out/"pvt_dc.csv",pool.map(sweep,conditions()))
            _,swing=output_sweep(source,args.work/"swing")
            (out/"swing.json").write_text(json.dumps(swing,indent=2)+"\n")
        if args.suite in ("all","dynamic"):
            points={(c,v,t,round(h,5)) for c,v,t in conditions() for h in (0,.33*v,.45*v,v/2,.56*v,.75,v)}
            points.update(("tt",1.1,27,round(float(h),5)) for h in np.linspace(0,1.1,45))
            points.update(("sf",1.1,85,round(float(h),5)) for h in np.arange(.30,.501,.0125))
            def dynamic(case):
                c,v,t,h=case
                folder=args.work/"dynamic"/f"{c}-{v}-{t}-{h:.5f}"
                m=measure(source,folder,case,case==NOMINAL)
                if case==NOMINAL:
                    op=json.loads((folder/"op.json").read_text())
                    (out/"operating_point.json").write_text(json.dumps(op,indent=2)+"\n")
                    write_csv(out/"devices.csv",device_rows(source,op))
                    with np.load(folder/"curves.npz") as curves:
                        np.savez_compressed(out/"nominal.npz",**curves)
                    rp=rejection(source,args.work,dict(case="nominal",supply_V=v,trim_mV=0,temp_C=t,corner=c,seed=None))
                    write_csv(out/"rejection_nominal.csv",rp)
                return m
            write_csv(out/"dynamic.csv",pool.map(dynamic,sorted(points)))
        if args.suite in ("all","mismatch"):
            def mismatch(seed):
                folder=args.work/"mismatch"/str(seed)
                m=simulate(source,folder,seed=seed)
                rp=rejection(source,args.work,dict(case=f"rejection_{seed}",supply_V=1.1,trim_mV=m["trim_mV"],temp_C=27,corner="tt",seed=seed))
                return dict(m,**settling(folder)) | next(row for row in rp if row["f_Hz"]==1000)
            write_csv(out/"mismatch.csv",pool.map(mismatch,range(1,21)))


if __name__=="__main__":
    main()
