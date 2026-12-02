"""Controlled nominal comparisons of stage sizing and common-mode compensation."""
import argparse
import re
from pathlib import Path
import numpy as np
from measure_ranges import HERE, OPTIONS, PINS, run_spice, setup, table, write_table
from bench import simulate
from common_mode_review import bands
from dynamics import minimum_margin


def variant_lines(source,widths,omit):
    result=[]
    for line in source.splitlines():
        cells=line.split()
        if cells and cells[0] in omit:
            continue
        if cells and cells[0] in widths:
            line=re.sub(r"W=[0-9.]+u", f"W={widths[cells[0]]}u",line)
        result.append(line)
    return "\n".join(result)+"\n"


def main(work,results):
    final=(HERE/"ota.cir").read_text()
    widths={}
    for names,w in [(("M12","M13","MPbal0","MPbal1"),120),(("M70","M71","MNbal0","MNbal1"),78),
                    (("M11",),355),(("M72",),177),(("M6","M7"),43.16),(("M8","M9"),135.4)]:
        widths.update(dict.fromkeys(names,w))
    stages=[("R5-original",(HERE.parent/"ota.cir").read_text()),
            ("dual-unbalanced",variant_lines(final,widths,{"Rfbp","Rfbn"})),
            ("sized-without-lead",variant_lines(final,{},{"Cxcomp","Rxcomp"})),
            ("final",final)]
    rows=[]
    for name,source in stages:
        path=work/name
        setup(path,source,"tt",None)
        body=f"""{OPTIONS}
.temp 27
X1 {PINS} OTA
Vdd vdd 0 1.1
Vcm cm 0 0
Vid id 0 0
Ep ip cm id 0 .5
Em im cm id 0 -.5
Clp op 0 450f
Cln om 0 450f"""
        cmd="dc Vcm 0 1.1 .001\nwrdata"
        run_spice(path,"range",body,f"alter Vid=1e-7\n{cmd} plus.txt v(op,om)\nalter Vid=-1e-7\n{cmd} minus.txt v(op,om)")
        x,yp=table(path,"plus")
        _,ym=table(path,"minus")
        gain=20*np.log10(np.maximum((yp-ym)/2e-7,1e-20))
        peak=max(gain)
        lo,hi=next((lo,hi) for lo,hi in bands(x,gain-peak+3) if lo<=x[np.argmax(gain)]<=hi)
        row=simulate(source,path/"ac",vic=.55,dynamic=False)
        stage1=None
        if name!="R5-original":
            names={"M45":"MoutputSense","Mx2":"M45","VOC":"vo_sense","vx":"VOC"}
            cut=re.sub(r"\b(?:M45|Mx2|VOC|vx)\b",lambda m:names[m[0]],source)
            simulate(cut,path/"inner",vic=.55,dynamic=False)
            stage1=minimum_margin(path/"inner","cm")[0]
        rows.append([name,lo,hi,gain[0],peak,gain[-1],row["dm_pm_deg"],stage1])
    write_table(results/"iterations.csv",("variant","low_V","high_V","gain_VSS_dB","peak_dB","gain_VDD_dB",
                                         "dm_PM_at_0p55_deg","stage1_CM_min_PM_at_0p55_deg"),rows)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    p.add_argument("--results",required=True,type=Path)
    args=p.parse_args()
    main(args.work,args.results)
