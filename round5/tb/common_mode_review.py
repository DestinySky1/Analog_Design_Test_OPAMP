"""Measure common-mode operating ranges and output-consistent AC rejection ratios."""
import argparse
import csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from bench import OPTIONS, PINS, setup, simulate
from measure import db, run_spice, table
from size import write_csv
from verify import checks


REF = 0.75
DVID = 1e-7
TRACK_V = 0.010
NOMINAL = "tt_1.1_27"
AC = "ac dec 30 1 1G"


def bands(x, margin):
    """Linear interpolation of every contiguous interval with margin >= 0."""
    valid = margin >= 0
    starts = np.flatnonzero(valid & ~np.r_[False, valid[:-1]])
    ends = np.flatnonzero(valid & ~np.r_[valid[1:], False])
    def zero(i, j):
        return x[i] + (x[j] - x[i]) * margin[i] / (margin[i] - margin[j])
    return [(zero(i, i-1) if i else x[i], zero(j, j+1) if j+1 < len(x) else x[j])
            for i, j in zip(starts, ends)]


def dc_sweep(dut, work, corner, vdd, temp, name):
    rows = []
    load = "Clp op 0 450f\nClm om 0 450f\n"
    for mode in ("input", "output"):
        path = work / name / mode
        source = dut
        extra = ""
        drive = "Vcm cm 0 0.75\n"
        pin = PINS
        cmd = "Vcm"
        if mode == "output":
            original = ".subckt OTA VDD VIN VIP VON VOP VSS"
            assert dut.count(original)==1
            source = dut.replace(original, original+" VOCREF")
            pin += " ref"
            # R2||R3 is 100 kohm. Zero added current at the native half-supply.
            extra = f"Vhalf half 0 {vdd/2}\nVcmd cmd 0 {vdd/2}\nGset 0 ref cmd half 10u\n"
            cmd = "Vcmd"
        setup(path,source,corner,None)
        body = (f"{OPTIONS}\n.temp {temp}\nX1 {pin} OTA\nVdd vdd 0 {vdd}\n" + load + drive + extra +
                f"Vid id 0 {DVID}\nEp ip cm id 0 .5\nEm im cm id 0 -.5")
        # In output mode 'ref' is a top-level node reached through the probe pin.
        refnode = "ref" if mode=="output" else "x1.vocref"
        ctrl=[]
        for key,delta,start,stop,step in (("p",DVID,0,vdd,.001),("m",-DVID,0,vdd,.001),("rev",DVID,vdd,0,-.001)):
            ctrl += [f"alter Vid={delta}",f"dc {cmd} {start} {stop} {step}",
                     f"wrdata {key}.txt v(op,om) v(op) v(om) v({refnode})"]
        run_spice(path,"range",body,"\n".join(ctrl))
        x, yp, op, om, ref = table(path,"p")
        xm, ym, mp, mm, _ = table(path,"m")
        xr, yr, rp, rm, _ = table(path,"rev")
        np.testing.assert_allclose(x,xm,atol=1e-11)
        np.testing.assert_allclose(x,xr[::-1],atol=1e-11)
        assert len(x)==round(vdd/.001)+1
        voc=(op+om+mp+mm)/4
        gain=(yp-ym)/(2*DVID)
        gain_db=db(gain)
        center=REF if mode=="input" else vdd/2
        idx=np.argmin(abs(x-center))
        gain_margin=gain_db-gain_db[idx]+3
        gain_margin[gain<=0]=-1000
        if mode=="output":
            np.testing.assert_allclose(ref,x,atol=2e-6)
        # Both criteria must hold. Scale in mV simply conditions interpolation.
        error=voc-ref
        qualified=np.minimum(gain_margin,(TRACK_V-abs(error))*1e3)
        reverse_voc=(rp[::-1]+rm[::-1])/2
        # Save all curves including unconstrained sections and both scan directions.
        np.savez_compressed(path/"sweep.npz",x_V=x,ref_V=ref,voc_V=voc,gain_VV=gain,
                            gain_dB=gain_db,reverse_voc_V=reverse_voc)
        criteria = {"gain_3dB": gain_margin, "gain_3dB_and_track10mV":qualified}
        for criterion,margin in criteria.items():
            for number,interval in enumerate(bands(x,margin) or [(None,None)],1):
                lo,hi=interval
                use=(x>=lo)&(x<=hi) if lo is not None else np.zeros_like(x,dtype=bool)
                vals=np.r_[voc[use], np.interp([lo,hi],x,voc)] if lo is not None else None
                rows.append(dict(case=name,mode=mode,criterion=criterion,segment=number,
                                 cmd_low_V=lo,cmd_high_V=hi,
                                 actual_ocm_low_V=None if vals is None else min(vals),
                                 actual_ocm_high_V=None if vals is None else max(vals),
                                 center_V=center,center_gain_dB=gain_db[idx],center_ocm_V=voc[idx],
                                 center_pass=bool(margin[idx]>=0),
                                 max_reverse_delta_V=None if not use.any() else max(abs(reverse_voc[use]-voc[use]))))
    return rows


def rejection(dut, work, row):
    case=row["case"]
    vdd=float(row["supply_V"])
    trim=float(row["trim_mV"])/1000
    seed=int(row["seed"]) if row["seed"] else None
    path=work/case/"rejection"
    setup(path,dut,row["corner"],seed)
    responses={}
    for mode in ("diff","cm","plus","minus"):
        # Input common mode and load returns referred to the quiet external ground.
        body=(f"{OPTIONS}\n.temp {row['temp_C']}\nX1 vdd im ip om op vss OTA\n"
              f"Vdd vdd 0 {vdd} ac {int(mode=='plus')}\nVss vss 0 0 ac {int(mode=='minus')}\n"
              f"Vcm cm 0 {REF} ac {int(mode=='cm')}\nVid id 0 {trim:.16g} ac {int(mode=='diff')}\n"
              "Ep ip cm id 0 .5\nEm im cm id 0 -.5\nClp op 0 450f\nClm om 0 450f")
        run_spice(path,mode,body,AC+f"\nwrdata {mode}.txt real(v(op)) imag(v(op)) real(v(om)) imag(v(om))")
        f,r,i,m,n=table(path,mode)
        responses[mode]=np.array([r+1j*i,m+1j*n])
    np.savez_compressed(path/"ac.npz",freq_Hz=f,**responses)
    ratios={}
    p,n=responses["diff"]
    for mode,cols in list(responses.items())[1:]:
        xp,xn=cols
        # In matched schematic all common excitations cancel identically at the
        # differential output. Leave that entry blank regardless of round-off.
        with np.errstate(divide="ignore",invalid="ignore"):
            ratios[mode+"_diff_dB"]=20*np.log10(abs((p-n)/(xp-xn))) if seed is not None else np.full_like(f,np.nan)
            ratios[mode+"_vop_dB"]=20*np.log10(abs(p/xp))
            ratios[mode+"_legacy_dB"]=20*np.log10(abs((p-n)/xp))
    samples=[]
    for freq in (1,1e3,1e4,1e5,1e6,1e7,1e8):
        j=np.argmin(abs(f-freq))
        assert np.isclose(f[j],freq)
        samples.append(dict(case=case,seed=row["seed"],f_Hz=freq,
                            **{key:(float(v[j]) if np.isfinite(v[j]) else None) for key,v in ratios.items()}))
    return samples


def scan(dut, work, row):
    seed=row["seed"]
    ranges=[] if seed else dc_sweep(dut,work,row["corner"],float(row["supply_V"]),float(row["temp_C"]),row["case"])
    return ranges,rejection(dut,work,row)


def operating_points(dut,work,rows):
    requests=[]
    for row in rows:
        if row["case"]!=NOMINAL or row["criterion"]!="gain_3dB_and_track10mV" or not row["center_pass"]:
            continue
        # Check the operating region on a 10 mV grid. DC endpoints are tabulated separately.
        for mv in range(int(np.ceil(row["cmd_low_V"]*100))*10,int(np.floor(row["cmd_high_V"]*100))*10+1,10):
            requests.append((row["mode"],mv))
    def measure(point):
        mode,mv=point
        vic=mv/1000 if mode=="input" else REF
        source=dut
        if mode=="output":
            current=(mv/1000-.55)/100000
            source=dut.replace(".ends OTA", f"Itest VSS VOCREF {current:.16g}\n.ends OTA")
        result=simulate(source,work/"nominal_dynamic"/f"{mode}_{mv}",vic=vic)
        failed=checks(result)
        if result["cm_crossings"]!=1 or (result["cm_pm_deg"] or 0)<60:
            failed.append("cm_margin")
        return dict(mode=mode,cmd_V=mv/1000,ocm_V=result["voc_V"],passed=not failed,failed=" ".join(failed),
                    **{k:result[k] for k in ("dm_pm_deg","cm_pm_deg","rise_settle_ns","fall_settle_ns","rise_dynamic10_pct","fall_dynamic10_pct")})
    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(measure,requests))


def joint_and_divider(dut, output, work):
    """Nominal two-axis DC grid and an independent six-pin divider check."""
    path = work / "joint_dc"
    setup(path, dut.replace(".ends OTA", "Gset VSS VOCREF cmd half 10u\n.ends OTA")
          .replace("VOP VSS\n", "VOP VSS cmd half\n"), "tt", None)
    body = (f"{OPTIONS}\n.temp 27\nX1 {PINS} cmd half OTA\nVdd vdd 0 1.1\n"
            "Vcm cm 0 .75\nVcmd cmd 0 .55\nVhalf half 0 .55\nVid id 0 0\n"
            "Ep ip cm id 0 .5\nEm im cm id 0 -.5\nClp op 0 450f\nClm om 0 450f")
    ctrl = []
    for key, delta in (("p", DVID), ("m", -DVID)):
        ctrl.extend([f"alter Vid={delta}", "dc Vcm .50 1.10 .01 Vcmd .40 .80 .01",
                     f"wrdata {key}.txt v(cm) v(cmd) v(op) v(om)"])
    run_spice(path, "joint", body, "\n".join(ctrl))
    _, vi, vr, vp, vn = table(path, "p")
    _, mi, mr, mp, mn = table(path, "m")
    np.testing.assert_allclose([vi, vr], [mi, mr], atol=1e-9)
    gain = (vp-vn-mp+mn)/(2*DVID)
    voc = (vp+vn+mp+mn)/4
    center = np.isclose(vi, REF) & np.isclose(vr, .55)
    assert sum(center) == 1 and len(vi) == 41*61
    valid = (gain >= gain[center][0]*10**(-3/20)) & (abs(voc-vr) <= TRACK_V)
    np.savez_compressed(output/"joint_dc.npz", vic_V=vi, vref_V=vr, voc_V=voc, gain_VV=gain,
                        qualified=valid)
    with np.load(work/NOMINAL/"output/sweep.npz") as raw:
        sample = []
        for target in (.48, .516, .55, .62, .719, .75):
            run = work/"divider"/str(round(target*1000))
            fraction = target/1.1
            physical = dut.replace("R2 VDD VOCREF 200K", f"R2 VDD VOCREF {1e5/fraction:.16g}")
            physical = physical.replace("R3 VOCREF VSS 200K", f"R3 VOCREF VSS {1e5/(1-fraction):.16g}")
            setup(run, physical, "tt", None)
            run_spice(run, "divider", f"{OPTIONS}\n.temp 27\nX1 {PINS} OTA\nVdd vdd 0 1.1\n"
                      "Vip ip 0 .75\nVim im 0 .75\nClp op 0 450f\nClm om 0 450f",
                      "op\nwrdata divider.txt v(x1.vocref) v(op) v(om)")
            _, actual_ref, op, om = table(run, "divider")[:, 0]
            actual = (op+om)/2
            other = np.interp(target, raw["x_V"], raw["voc_V"])
            assert abs(actual - other) < 1e-5 and abs(actual_ref-target) < 2e-6
            sample.append(dict(target_V=target, divider_ref_V=actual_ref, divider_voc_V=actual,
                               injection_voc_V=other, delta_V=actual-other))
    write_csv(output/"divider_crosscheck.csv", sample)


def run(design,output,work):
    output.mkdir(parents=True,exist_ok=True)
    netlists = design / "netlists" if (design / "netlists").is_dir() else design
    results = design / "results" if (design / "results").is_dir() else design
    dut=(netlists/"ota.cir").read_text()
    cases=[]
    for fn in ("pvt.csv","mismatch.csv"):
        with (results/fn).open() as fp: cases.extend(csv.DictReader(fp))
    with ThreadPoolExecutor(4) as pool:
        datasets=list(pool.map(lambda r:scan(dut,work,r),cases))
    ranges=[r for data,_ in datasets for r in data]
    write_csv(output/"dc_ranges.csv",ranges)
    write_csv(output/"rejection.csv",[r for _,data in datasets for r in data])
    write_csv(output/"operating_points.csv",operating_points(dut,work,ranges))
    joint_and_divider(dut,output,work)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("design","output","work"):p.add_argument(name,type=Path)
    a=p.parse_args()
    run(a.design,a.output,a.work)
