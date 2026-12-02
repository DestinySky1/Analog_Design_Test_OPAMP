"""Check all descending loop crossings, step settling, and physically in-rail input signals."""
import argparse
import re
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np
from measure_ranges import HERE, OPTIONS, PINS, run_spice, setup, table, write_table
from bench import simulate


def minimum_margin(directory, name):
    curves=np.load(directory/"curves.npz")
    z=curves[name]
    mag=20*np.log10(abs(z))
    angle=np.rad2deg(np.unwrap(np.angle(z)))
    js=np.flatnonzero((mag[:-1]>=0)&(mag[1:]<0))
    if not len(js):
        return float("nan"), 0
    frac=mag[js]/(mag[js]-mag[js+1])
    pm=(360+angle[js]+frac*(angle[js+1]-angle[js]))%360-180
    return min(pm),len(js)


def operating_point(source,work,case):
    c,v,t,vc=case
    path=work/f"{c}_{v}_{t}_{vc:.4f}"
    result=simulate(source,path,vdd=v,vic=vc,temp=t,corner=c)
    # The shared bench cuts the gate named M45 at VOC. Rename nets and instances
    # bijectively to put exactly that probe on Mx2's first-stage common-mode input.
    names={"M45":"MoutputSense","Mx2":"M45","VOC":"vo_sense","vx":"VOC"}
    local=re.sub(r"\b(?:M45|Mx2|VOC|vx)\b",lambda m:names[m[0]],source)
    simulate(local,path/"stage1",vdd=v,vic=vc,temp=t,corner=c,dynamic=False)
    dm,nd=minimum_margin(path,"dm")
    co,no=minimum_margin(path,"cm")
    ci,ni=minimum_margin(path/"stage1","cm")
    return [c,v,t,vc,result["gain_dB"],result["power_uW"],result["dm_cross_MHz"],
            dm,ci,co,nd,ni,no,result["rise_settle_ns"],result["fall_settle_ns"],
            result["rise_static_pct"],result["fall_static_pct"],
            result["step_cm_min_V"],result["step_cm_max_V"]]


def edge_pulses(source,work):
    rows=[]
    for rail, direction in ((0,1),(1.1,-1)):
        path=work/f"edge_{rail}"
        setup(path,source,"tt",None)
        inner=rail+direction*50e-6
        body=f"""{OPTIONS}
.temp 27
X1 {PINS} OTA
Vdd vdd 0 1.1
Clp op 0 450f
Cln om 0 450f
Vp ip 0 PWL(0 {rail} 10u {rail} 10.01u {inner} 40u {inner} 40.01u {rail})
Vm im 0 PWL(0 {rail} 60u {rail} 60.01u {inner} 90u {inner} 90.01u {rail})"""
        run_spice(path,"edge",body,"tran 3n 120u\nwrdata edge.txt v(ip) v(im) v(op,om) v(op) v(om)")
        ts,ip,im,d,op,on=table(path,"edge")
        assert ts[-1]>=120e-6-1e-15 and min(min(ip),min(im))>=-1e-12 and max(max(ip),max(im))<=1.1+1e-12
        for ns in (39000,89000):
            vid=np.interp(ns*1e-9,ts,ip-im)
            vod=np.interp(ns*1e-9,ts,d)
            assert vod/vid>0 and abs(np.interp(119e-6,ts,d))<1e-5
            rows.append([rail,ns,vid,vod,20*np.log10(vod/vid),
                         np.interp(ns*1e-9,ts,(op+on)/2),np.interp(119e-6,ts,d)])
    return rows


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    p.add_argument("--results",type=Path,required=True)
    args=p.parse_args()
    args.results.mkdir(parents=True,exist_ok=True)
    dut=(HERE/"ota.cir").read_text()
    cases={(c,v,t,round(s*v,5)) for c,v,t,s in product(
        ("tt","ss","ff","fs","sf"),(1.1,1.2),(-25,-20,27,85),(0,.5,1))}
    cases.update(("tt",1.1,27,round(float(vc),5)) for vc in np.arange(0,1.101,.025))
    with ThreadPoolExecutor(4) as pool:
        rows=list(pool.map(lambda case:operating_point(dut,args.work,case),sorted(cases)))
    write_table(args.results/"dynamic.csv",("corner","vdd_V","temp_C","vic_V","gain_dB","power_uW","dm_MHz",
                "dm_min_PM_deg","stage1_cm_min_PM_deg","output_cm_min_PM_deg","dm_down_crossings",
                "stage1_cm_down_crossings","output_cm_down_crossings","rise_ns","fall_ns",
                "rise_static_pct","fall_static_pct","voc_tran_min_V","voc_tran_max_V"),rows)
    write_table(args.results/"rail_pulses.csv",("rail_V","time_ns","vid_V","vod_V","gain_dB","voc_V","recovered_vod_V"),
                edge_pulses(dut,args.work))
