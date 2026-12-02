"""DC operating ranges and AC rejection measurements."""
import numpy as np
from bench import OPTIONS, PINS, setup
from measure import db, run_spice, table


REF = 0.75
DVID = 1e-7
TRACK_V = 0.010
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


def rejection(dut, work, row, vic=REF):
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
              f"Vcm cm 0 {vic} ac {int(mode=='cm')}\nVid id 0 {trim:.16g} ac {int(mode=='diff')}\n"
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
