"""Verify the input-device sizing, output common-mode tracking and rejection of the revised OTA."""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from pathlib import Path
from measure_ranges import HERE, OPTIONS, run_spice, setup, table, write_table
from bench import simulate
from common_mode_review import dc_sweep, rejection
from measure import prepare_ota


def write_csv(path, rows):
    write_table(path, rows[0].keys(), (r.values() for r in rows))


def devices(source, work):
    samples, sizing=[],[]
    for vc in (0,.55,1.1):
        pt=work/f"devices_{vc}"
        simulate(source,pt,vic=vc,dynamic=False)
        op=json.loads((pt/"op.json").read_text())
        for name,kind in (("M12","pch"),("M70","nch")):
            k="@m.x1."+name.lower()
            attr=lambda a:op[k+"["+a+"]"]
            # Recreate the actual VDS and body bias using the device's source as voltage origin.
            device=next(l.split() for l in source.splitlines() if l.startswith(name+" "))
            gate=vc
            src=op["v(x1.net11)"] if kind=="pch" else vc-attr("vgs")
            drain=op["v(x1."+device[1].lower()+")"]
            bulk=1.1 if kind=="pch" else 0
            path=pt/name
            setup(path,"* stand-alone MOS", "tt",None)
            test=prepare_ota(f"MX d g 0 b {kind} W=10u L=.18u",None)[0]
            body=(f"{OPTIONS}\n.temp 27\n{test}\nVd d 0 {drain-src:.12g}\n"
                  f"Vb b 0 {bulk-src:.12g}\nVg g 0 0\n.save all @mx[id] @mx[gm]")
            run_spice(path,"device",body,
                      "dc Vg -1.1 1.1 .002\nwrdata sweep.txt @mx[id] @mx[gm]")
            v,ids,gms=table(path,"sweep")
            for vg,cur,gm in zip(v,abs(ids),abs(gms)):
                samples.append([vc,name,drain-src,bulk-src,vg,cur*1e6/10,gm/max(cur,1e-30)])
            id_per_um=np.interp(gate-src,v,abs(ids))/10
            sizing.append([vc,name,gate-src,drain-src,bulk-src,abs(attr("id"))*1e6,
                           abs(attr("gm"))*1e3,id_per_um*1e6,
                           abs(attr("id"))/id_per_um if abs(attr("gm"))>1e-6 else None,float(device[6][2:-1])])
    return samples,sizing


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    p.add_argument("--results",required=True,type=Path)
    args=p.parse_args()
    src=(HERE/"ota.cir").read_text()
    args.results.mkdir(parents=True,exist_ok=True)
    samples,sizing=devices(src,args.work)
    write_table(args.results/"mos_sweep.csv",("vic_V","device","vds_V","vbs_V","vgs_V","id_per_um_uA","gm_over_id_Vinv"),samples)
    write_table(args.results/"sizing.csv",("vic_V","device","vgs_V","vds_V","vbs_V","id_uA","gm_mS","id_per_um_uA",
                                          "width_from_lut_um","drawn_width_um"),sizing)
    ranges=dc_sweep(src,args.work,"tt",1.1,27,"nominal")
    write_csv(args.results/"output_cm.csv",[r for r in ranges if r["mode"]=="output"])
    def reject(seed):
        case="matched" if seed is None else f"seed_{seed}"
        row=dict(case=case,supply_V=1.1,corner="tt",temp_C=27,seed=seed,trim_mV=0.)
        if seed is not None:
            m=simulate(src,args.work/case/"offset",vic=.75,seed=seed,dynamic=False)
            row["trim_mV"]=m["trim_mV"]
        return next(r for r in rejection(src,args.work,row) if r["f_Hz"]==1000)
    with ThreadPoolExecutor(4) as pool:
        write_csv(args.results/"rejection_1kHz.csv",list(pool.map(reject,[None,*range(101,121)])))
