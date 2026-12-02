"""Reproduce Round6 with the supplied 180 nm models and the existing handout benches."""
import argparse
import csv
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np

ROUND = Path(__file__).resolve().parents[1]
ROOT = ROUND.parent
sys.path[:0] = [str(ROOT / "sim"), str(ROOT / "round5/tb")]
from bench import CAPS, LOAD, OPTIONS, PINS, setup, simulate, step_metrics
from common_mode_review import rejection
from measure import bounds, db, run_spice, table
from measure_ranges import input_sweep, output_sweep


def write_csv(path, rows):
    rows = list(rows)
    keys = list(dict.fromkeys(k for row in rows for k in row))
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def balance_variant(source, mode):
    """Restore the four separate drains at identical total gate area, or remove the shunts."""
    if mode == "merged":
        return source
    result = []
    for line in source.splitlines():
        words = line.split()
        if not words or words[0].startswith("Rbal"):
            continue
        if words[0] not in ("MPbal","MNbal"):
            result.append(line)
            continue
        if mode == "removed":
            continue
        drains = ("net1","net3") if words[0] == "MPbal" else ("net8","net9")
        width = float(words[6][2:-1]) / 2
        for index, drain in enumerate(drains):
            result.append(" ".join([words[0]+str(index), drain, *words[2:6], f"W={width:.6f}u", words[7]]))
    return "\n".join(result) + "\n"


def ablation_range(source, path):
    # A control with the balancing branches removed can rail or reverse sign.
    # Measure the full sweep even when it no longer passes the design checks.
    setup(path,source,"tt",None)
    body = (f"{OPTIONS}\n.temp 27\nVdd vdd 0 1.1\nX1 {PINS} OTA\n"
            "Vc cm 0 0\nVid id 0 0\nEp ip cm id 0 .5\nEm im cm id 0 -.5\n"
            "Cp op 0 450f\nCn om 0 450f")
    ctrl = []
    for key,sign in (("p",1),("n",-1)):
        ctrl.extend([f"alter Vid={sign*1e-7}","dc Vc 0 1.1 .001",f"wrdata {key}.txt v(op,om) v(op) v(om)"])
    run_spice(path,"sweep",body,"\n".join(ctrl))
    vc,yp,pp,np_ = table(path,"p")
    _,yn,pn,nn = table(path,"n")
    gain=(yp-yn)/2e-7
    mag=db(gain)
    valid=(gain>0)&(abs((pp+np_+pn+nn)/4-.55)<=.01)
    passed=np.where(valid, mag, -600)
    top=int(np.argmax(passed))
    if passed[top]<max(mag)-3:
        lo,hi=None,None
    else:
        lo,hi=bounds(vc,passed,top,max(mag)-3)
    return lo,hi,float(np.ptp(mag))


def device_power(op, devices):
    ids = [abs(op[f"@m.x1.{m}[id]"]) for m in devices]
    diss = [abs(op[f"@m.x1.{m}[vds]"] * i) for m, i in zip(devices, ids)]
    return sum(ids)*1e6, sum(diss)*1e6


def device_rows(source, op):
    for line in source.splitlines():
        if not line.startswith("M"):
            continue
        name, d, g, s, b, model, width, length = line.split()
        def value(k):
            return op[f"@m.x1.{name.lower()}[{k}]"]
        yield dict(device=name, model=model, drain=d, gate=g, source=s, bulk=b,
                   W_um=float(width[2:-1]), L_um=float(length[2:-1]),
                   Id_abs_uA=abs(value("id"))*1e6, gm_mS=value("gm")*1e3,
                   gm_over_Id=abs(value("gm")/value("id")),
                   Vds_abs_V=abs(value("vds")), Vdsat_abs_V=abs(value("vdsat")),
                   sat_margin_mV=(abs(value("vds"))-abs(value("vdsat")))*1e3)


def cm_kick(source, path, c, v, t, vc):
    """Kick both outputs in the actual capacitive feedback network and observe recovery."""
    setup(path,source,c,None)
    body = f"{OPTIONS}\n.temp {t}\nVdd vdd 0 {v}\nX1 {PINS} OTA\n" + LOAD
    body += CAPS.replace(" fp ", " ip ").replace(" fm ", " im ")
    for node, src in (("ip","srcp"),("im","srcm")):
        body += (f"V{src} {src} 0 {vc}\nEdi{src} di{src} 0 {src} {node} 1m\n"
                 f"Ldi{src} di{src} 0 1\nFdi{src} {src} {node} Edi{src} -1u\n")
    body += "Ip 0 op pulse(0 5u 200n 1n 1n 150n 80u)\nIn 0 om pulse(0 5u 200n 1n 1n 150n 80u)"
    run_spice(path,"kick",body,"tran 1n 5u\nwrdata kick.txt v(op) v(om) v(x1.vcmfb) v(ip)")
    ts, vp, vn, *_ = table(path,"kick")
    assert ts[-1] >= 4.999e-6
    cm = (vp + vn)/2
    return dict(kick_peak_error_mV=float(max(abs(cm-cm[0]))*1e3),
                kick_residual_last_us_mV=float(max(abs(cm[ts>=4e-6]-cm[0]))*1e3))


def spectrum(path):
    step = (path/"step.cir").read_text()
    body = step.split(".include dut.lib\n",1)[1].split(".control",1)[0]
    run_spice(path,"noise_r6",body,"noise v(op,om) Vsp dec 80 100k 100G\nsetplot noise2\nwrdata rms.txt onoise_total")
    return float(table(path,"rms")[1,0]*1e6)


def settling(path):
    ts, y, *_ = table(path,"step")
    ns = ts*1e9
    results = {}
    for name, start in (("rise",25.),("fall",75.01)):
        base = y[(ns>=start-2)&(ns<=start-1)].mean()
        final = y[(ns>=start+48)&(ns<=start+49)].mean()
        amplitude = abs(final-base)
        idx = np.flatnonzero((ns>=start)&(ns<=start+49))
        error = abs(y[idx]-final)
        bad = np.flatnonzero(error > .005*amplitude)
        duration = None
        if not len(bad):
            duration = 0.
        elif bad[-1]+1 < len(idx):
            j = bad[-1]
            duration = float(np.interp(.005*amplitude,error[j:j+2][::-1],ns[idx[j:j+2]][::-1])-start)
        results[name+"_settle_relative_ns"] = duration
    return results


def down_margin(path, mode):
    with np.load(path/"curves.npz") as curves:
        z = curves[mode]
    mag = db(z)
    phase = np.rad2deg(np.unwrap(np.angle(z)))
    cuts = np.flatnonzero((mag[:-1]>=0)&(mag[1:]<0))
    if not len(cuts):
        return None
    frac = mag[cuts]/(mag[cuts]-mag[cuts+1])
    return float(np.min((phase[cuts]+frac*(phase[cuts+1]-phase[cuts])+360)%360-180))


def topology(source):
    parts = {l.split()[0]:l.split() for l in source.splitlines() if l.startswith(("M","R","C","I"))}
    for fixed, control, kind, rail in (("M11","M64","pch","VDD"),("M72","M65","nch","VSS")):
        a,b = parts[fixed],parts[control]
        assert a[1] == b[1] and b[2] == "VCMFB"
        assert a[3:6] == b[3:6] == [rail,rail,kind]
    assert "vxa" not in source.lower()
    assert {n for n,b in parts.items() if n.startswith("M") and b[2]=="VCMFB"} == {"M64","M65"}
    assert parts["M45"][2] == "VOC" and parts["M46"][2] == "VOCREF"
    drawn = (ROUND/"schematics/ota.sp").read_text().splitlines()
    assert sorted(" ".join(l.split()) for l in drawn if l.startswith(("M","R","C","I"))) == sorted(" ".join(b) for b in parts.values())


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("work",type=Path)
    ap.add_argument("--results",type=Path,required=True)
    ap.add_argument("--jobs",type=int,default=4)
    ap.add_argument("--suite",choices=["all","dc","dynamic","balance","mismatch","nominal"],default="all")
    args = ap.parse_args()
    out = args.results
    out.mkdir(parents=True,exist_ok=True)
    src = (ROUND/"netlists/ota.cir").read_text()
    topology(src)
    conditions = list(product(("tt","ss","ff","fs","sf"),(1.1,1.2),(-25,-20,27,85)))
    def path(section, c, v, t, vc=None):
        suffix = f"{c}-{v}-{t}"+("" if vc is None else f"-{vc:.5f}")
        return args.work/section/suffix
    with ThreadPoolExecutor(args.jobs) as pool:
        if args.suite in ("all","dc","nominal"):
            points = conditions if args.suite!="nominal" else [("tt",1.1,27)]
            def sweep(case):
                c,v,t = case
                data, row = input_sweep(src,path("dc",c,v,t),c,v,t)
                if case==("tt",1.1,27):
                    write_csv(out/"input.csv",(dict(zip(("vic_V","gain_dB","voc_V","gm_p_mS","gm_n_mS"),r)) for r in zip(*data)))
                fields=("corner","vdd_V","temp_C","low_V","high_V","min_gain_dB","peak_gain_dB","gain_VSS_dB","gain_VDD_dB","ripple_dB","max_voc_error_mV","rail_to_rail")
                return dict(zip(fields,row))
            write_csv(out/"pvt_dc.csv",pool.map(sweep,points))
            data, swing = output_sweep(src,args.work/"swing")
            write_csv(out/"swing.csv",(dict(zip(("vod_V","vid_V","gain_dB","incremental_dB","voc_V"),r)) for r in zip(*data)))
            (out/"swing.json").write_text(json.dumps(swing,indent=2)+"\n")
        if args.suite in ("all","dynamic","nominal"):
            points={(c,v,t,round(h,5)) for c,v,t in conditions for h in (0,.33*v,.45*v,v/2,.56*v,.75,v)}
            points.update(("tt",1.1,27,round(float(h),5)) for h in np.linspace(0,1.1,45))
            points.update(("sf",1.1,85,round(float(h),5)) for h in np.arange(.30,.501,.0125))
            if args.suite=="nominal":
                points={("tt",1.1,27,.75)}
            def dynamic(case):
                c,v,t,h=case
                p=path("dynamic",c,v,t,h)
                nominal=case==("tt",1.1,27,.75)
                m=simulate(src,p,vdd=v,vic=h,temp=t,corner=c,full=nominal)
                m.update(settling(p))
                m["dm_min_PM_deg"]=down_margin(p,"dm")
                m["cm_min_PM_deg"]=down_margin(p,"cm")
                if not nominal:
                    m["noise_uVrms"]=spectrum(p)
                if h == .75:
                    corner_r = rejection(src,p,dict(case="supply_cm",supply_V=v,trim_mV=0,temp_C=t,corner=c,seed=None))
                    m.update({k:val for k,val in next(r for r in corner_r if r["f_Hz"]==1e3).items() if k.endswith("_vop_dB")})
                if nominal:
                    op=json.loads((p/"op.json").read_text())
                    write_csv(out/"devices.csv",device_rows(src,op))
                    (out/"operating_point.json").write_text(json.dumps(op, indent=2)+"\n")
                    step=(p/"step.cir").read_text().split(".include dut.lib\n",1)[1].split(".control",1)[0]
                    step=step.replace("50n 200n)", "500n 1200n)")
                    run_spice(p,"plateau",step,"tran .05n 1030n 0 .05n\nwrdata plateau.txt v(op,om)")
                    tt,yy=table(p,"plateau")
                    extended=step_metrics(tt,yy,500.)
                    (out/"long_step.json").write_text(json.dumps(extended,indent=2)+"\n")
                    rp=rejection(src,args.work,dict(case="nominal",supply_V=v,trim_mV=0,temp_C=t,corner=c,seed=None))
                    write_csv(out/"rejection_nominal.csv",rp)
                    npz=np.load(p/"curves.npz")
                    np.savez_compressed(out/"nominal.npz",**{k:npz[k] for k in npz.files})
                m.update(cm_kick(src,p/"cm_kick",c,v,t,h))
                return m
            rows=list(pool.map(dynamic,sorted(points)))
            write_csv(out/"dynamic.csv",rows)
            for mode in ("dm","cm"):
                worst=min(rows,key=lambda r:r[mode+"_min_PM_deg"])
                case=path("dynamic",worst["corner"],worst["supply_V"],worst["temp_C"],worst["vic_V"])
                with np.load(case/"curves.npz") as curves:
                    np.savez_compressed(out/(mode+"_worst.npz"),freq_Hz=curves["freq_Hz"],loop=curves[mode])

        if args.suite in ("all","balance"):
            original=(ROOT/"round5/netlists/ota.cir").read_text()
            variants={"R5_four":original,"R5_removed":"\n".join(l for l in original.splitlines() if not l.startswith(("MPbal","MNbal")))+"\n"}
            variants.update({"R6_"+s:balance_variant(src,s) for s in ("original","merged","removed")})
            def compare(item):
                name,dut=item
                p=args.work/"balance"/name
                lo,hi,ripple=ablation_range(dut,p/"range")
                rows=[]
                for h in (0,.55,.75,1.1):
                    f=p/f"{h:.2f}"
                    m=simulate(dut,f,vic=h,dynamic=False)
                    op=json.loads((f/"op.json").read_text())
                    names=[l.split()[0].lower() for l in dut.splitlines() if l.startswith(("MPbal","MNbal"))]
                    ip,pp=device_power(op,[n for n in names if n.startswith("mp")])
                    inn,pn=device_power(op,[n for n in names if n.startswith("mn")])
                    gain_ok=m["gain_sign"]>0 and abs(m["voc_V"]-.55)<=.01 and m["gain_dB"]>40
                    noise=None
                    if gain_ok:
                        # Generate the identical capacitive-feedback noise bench, even for the old topology.
                        b=f"{OPTIONS}\n.temp 27\nVdd vdd 0 1.1\nX1 {PINS} OTA\n"+LOAD+CAPS.replace(" fp "," ip ").replace(" fm "," im ")
                        for node,ref,amp in (("ip","srcp",1),("im","srcm",0)):
                            b+=f"V{ref} {ref} 0 {h} ac {amp}\nL{node} {ref} {node} 1e9\n"
                        run_spice(f,"ab_noise",b,"noise v(op,om) Vsrcp dec 80 100k 100G\nsetplot noise2\nwrdata abn.txt onoise_total")
                        noise=float(table(f,"abn")[1,0]*1e6)
                    split_loss = 0.
                    for line in dut.splitlines():
                        if line.startswith("Rbal"):
                            n, _, _, r = line.split()
                            branch_A = (ip if n in ("Rbal0","Rbal1") else inn)*0.5e-6
                            split_loss += branch_A**2 * float(r[:-1])*1e3
                    rows.append(dict(split_resistors_uW=split_loss*1e6,variant=name,vic_V=h,low_V=lo,high_V=hi,ripple_dB=ripple,
                                     voc_V=m["voc_V"],gain_dB=m["gain_dB"],power_uW=m["power_uW"],p_aux_uA=ip,n_aux_uA=inn,
                                     p_aux_uW=pp,n_aux_uW=pn,noise_uVrms=noise,usable_dc=gain_ok))
                return rows
            write_csv(out/"balance.csv",[r for group in pool.map(compare,variants.items()) for r in group])
        if args.suite in ("all","mismatch"):
            def mismatch(seed):
                p=args.work/"mismatch"/str(seed)
                m=simulate(src,p,seed=seed)
                r=rejection(src,args.work,dict(case=f"mismatch/{seed}",supply_V=1.1,trim_mV=m["trim_mV"],temp_C=27,corner="tt",seed=seed))
                r=next(v for v in r if v["f_Hz"]==1e3)
                return {**m,**settling(p),**r}
            write_csv(out/"mismatch.csv",pool.map(mismatch,range(1,21)))

if __name__=="__main__":
    main()
