"""Replay 180 nm device sweeps, width convergence and four round-five circuit iterations."""
import argparse
import csv
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np

from bench import OPTIONS, simulate
from measure import model_text, prepare_ota, run_spice, table
from size import size, write_csv


def gate_sweeps(sizing, folder, output, variant):
    with sizing.open() as fp:
        devices = list(csv.DictReader(fp))
    folder.mkdir(parents=True, exist_ok=True)
    (folder/"model.lib").write_text(model_text("tt", {}))
    drivers = [OPTIONS, ".temp 27", "Vmag mag 0 0", "En gn 0 mag 0 1", "Ep gp 0 mag 0 -1"]
    mos = []
    vectors = []
    attrs = ("id", "gm", "gds", "vdsat")
    for r in devices:
        n = r["device"]
        gate = "gn" if r["model"] == "nch" else "gp"
        mos.append(f"{n} d{n} {gate} 0 b{n} {r['model']} W=10u L={r['L_um']}u")
        drivers += [f"Vd{n} d{n} 0 {r['VDS_V']}", f"Vb{n} b{n} 0 {-float(r['VSB_V'])}"]
        vectors.extend(f"@{n.lower()}[{attr}]" for attr in attrs)
    (folder/"dut.lib").write_text(prepare_ota("\n".join(mos), None)[0]+"\n")
    drivers.append(".save v(mag) "+" ".join(vectors))
    run_spice(folder, "gates", "\n".join(drivers),
              "dc Vmag .1 1.1 .005\nwrdata gates.txt "+" ".join(vectors))
    data = table(folder, "gates")
    vg = data[0]
    result = data[1:].reshape(len(devices), len(attrs), len(vg))
    rows = []
    for i,r in enumerate(devices):
        ids,gm,gds,vsat = result[i]
        j = ids*1e5
        point = abs(float(r['VGS_V']))
        if abs(point*200-round(point*200)) < 1e-7 and .1 <= point <= 1.1:
            np.testing.assert_allclose(np.interp(point,vg,j),float(r['unit_J_uA_um']),rtol=1e-4)
        for k in range(len(vg)):
            rows.append(dict(device=r["device"],model=r["model"],L_um=r["L_um"],W_drawn_um=10,
                             VDS_V=r["VDS_V"],VSB_V=r["VSB_V"],abs_VGS_V=vg[k],J_uA_um=j[k],
                             gm_Id=gm[k]/ids[k],gm_gds=gm[k]/gds[k],abs_VDSAT_V=abs(vsat[k])))
    write_csv(output/f"device_sweep_{variant}.csv",rows)


def replay(design, out, work, ref):
    out.mkdir(parents=True,exist_ok=True)
    for variant, cell in (("direct",design/"netlists/direct_port"),("adapted",design/"netlists")):
        target = work/"sizing"/variant
        rebuilt = size(ref,target,adapted=variant=="adapted")
        assert rebuilt.read_text()==(cell/"ota.cir").read_text()
        (out/f"width_iterations_{variant}.csv").write_bytes((target/"width_iterations.csv").read_bytes())
        gate_sweeps(target/"sizing.csv",work/"gates"/variant,out,variant)
    versions = {"direct":design/"netlists/direct_port/ota.cir","follower":design/"design/iterations/follower.cir",
                "series_rc":design/"design/iterations/series_rc.cir","final":design/"netlists/ota.cir"}
    cases = [("tt",1.1,27),("ss",1.1,-25),("ss",1.1,85),("fs",1.2,85)]
    todo = [(v,net,c,s,t) for v,net in versions.items() for c,s,t in cases]
    def measure(args):
        v,net,c,s,t = args
        run = work/"iterations"/v/f"{c}_{s}_{t}"
        r = simulate(net.read_text(),run,vdd=s,temp=t,corner=c,full=(c=="tt" or v=="direct"))
        direct_time = v=="direct" and "long_rise_settle_ns" in r
        row = dict(variant=v,corner=c,supply_V=s,temp_C=t)
        for k in ("gain_dB","voc_V","dm_cross_MHz","dm_pm_deg","cm_pm_deg","noise_uVrms","power_uW"):
            row[k]=r.get(k)
        for edge in ("rise","fall"):
            prefix = "long_" if direct_time else ""
            row[edge+"_step_V"]=r[prefix+edge+"_step_V"]
            row[edge+"_static_pct"]=r[prefix+edge+"_static_pct"]
            # A saturated, zero-gain circuit can "settle" instantly to its own flat output.
            row[edge+"_settle_ns"] = r[prefix+edge+"_settle_ns"] if (
                r["gain_sign"]>0 and r["dm_crossings"]==1 and abs(row[edge+"_step_V"])>.125) else None
        return row
    with ThreadPoolExecutor(4) as pool:
        write_csv(out/"circuit_iterations.csv",list(pool.map(measure,todo)))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("design","out","work","reference"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    replay(a.design,a.out,a.work,a.reference)
