"""Round6 one-change controls for the Round7 topology selection."""
import argparse
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "round6/tb"))
from replay import ablation_range, balance_variant, cm_kick, down_margin, settling, simulate, spectrum, write_csv


def simplify(source, *, tail=False, degeneration="rc"):
    omit, replacements = set(), {}
    if tail:
        omit.update(("Rtailp","Rtailn"))
        replacements.update(ptsrc="net11", ntsrc="ntail")
    if degeneration in ("r","wire"):
        omit.update(("Cse45","Cse46"))
    if degeneration == "wire":
        omit.update(("Rse45","Rse46"))
        replacements.update(sx45="net23", sx46="net23")
    result = []
    for line in source.splitlines():
        words=line.split()
        if words and words[0] not in omit:
            result.append(" ".join(replacements.get(w,w) for w in words))
    return "\n".join(result)+"\n"


def experiment(work, output, jobs):
    src=(ROOT/"round6/netlists/ota.cir").read_text()
    variants={
        "baseline": src,
        "no_aux": balance_variant(src,"removed"),
        "four_no_split_R": balance_variant(src,"original"),
        "short_tail": simplify(src,tail=True),
        "source_R_only": simplify(src,degeneration="r"),
        "source_direct": simplify(src,degeneration="wire"),
        "short_tail_source_direct": simplify(src,tail=True,degeneration="wire"),
        "four_short_tail_source_direct": simplify(balance_variant(src,"original"),tail=True,degeneration="wire"),
        "no_aux_short_tail_source_direct": simplify(balance_variant(src,"removed"),tail=True,degeneration="wire"),
    }
    cases=[("tt",1.1,27,.75),("sf",1.1,85,.363),("sf",1.1,85,.4625),("ss",1.1,85,.55),("ff",1.2,85,0)]
    def run(item):
        name, dut=item
        path=work/name
        lo,hi,ripple=ablation_range(dut,path/"range")
        rows=[]
        for c,v,t,h in cases:
            p=path/f"{c}-{v}-{t}-{h}"
            m=simulate(dut,p,vdd=v,vic=h,temp=t,corner=c)
            rows.append(dict(variant=name,corner=c,vdd_V=v,temp_C=t,vic_V=h,tt_low_V=lo,tt_high_V=hi,tt_ripple_dB=ripple,
                             gain_dB=m["gain_dB"],voc_V=m["voc_V"],power_uW=m["power_uW"],noise_uVrms=spectrum(p),
                             dm_pm_deg=down_margin(p,"dm"),cm_pm_deg=down_margin(p,"cm"),
                             rise_static_pct=m["rise_static_pct"],fall_static_pct=m["fall_static_pct"],
                             **settling(p),**cm_kick(dut,p/"kick",c,v,t,h)))
        return rows
    output.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(jobs) as pool:
        write_csv(output/"controls.csv",[r for group in pool.map(run,variants.items()) for r in group])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    p.add_argument("--results",type=Path,required=True)
    p.add_argument("--jobs",type=int,default=4)
    a=p.parse_args()
    experiment(a.work,a.results,a.jobs)
