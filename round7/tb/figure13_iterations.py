"""Replay each forward design decision in order, starting with the inverse-sized netlist."""
import argparse
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from figure13 import NOMINAL, OPTIONS, PINS, ROUND, VCM, VDD, check_core, measure, run_spice, setup, table, write_csv
from figure13_sizing import Sizing, build


def replace_values(dut, values):
    changed=set()
    lines=[]
    for line in dut.splitlines():
        words=line.split()
        if words and words[0] in values:
            name=words[0]
            index=6 if name.startswith('M') else 3
            words[index]=values[name]
            line=' '.join(words)
            changed.add(name)
        lines.append(line)
    assert changed==set(values)
    return '\n'.join(lines)+'\n'


def clamp(dut, work):
    core='\n'.join(line for line in dut.splitlines() if not line.startswith(('McPA','McNA','McPB','McNB')))
    setup(work,core,'tt',None)
    body=(f'{OPTIONS}\n.temp 27\nVdd vdd 0 {VDD}\nX1 {PINS} OTA\nVc cm 0 {VCM}\n'
          f'Ep ip cm 0 0 0\nEm im cm 0 0 0\nVp op 0 {VCM}\nVm om 0 {VCM}')
    run_spice(work,'clamp',body,'dc Vc 0 1.8 .001\nwrdata currents.txt i(Vp) i(Vm)')
    x,p,n=table(work,'currents')
    return [dict(vic_V=v,core_excess_p_uA=ip*1e6,core_excess_n_uA=im*1e6) for v,ip,im in zip(x,p,n)]


def iterations(work, results, jobs):
    base,lookup,budget=build(work/'lookup')
    first=ROUND/'design/figure13'
    assert base==(first/'first_pass.cir').read_text()
    write_csv(work/'lookup.csv',lookup)
    write_csv(work/'voltage_budget.csv',[budget])
    a=Sizing(work/'adjustments')
    def window(dut,high,low,sg):
        width,_=a.device('M31','p',.6,3,sg,gs=sg)
        return replace_values(dut,{'RswH':high,'RswL':low,'MA31':f'W={width:g}u','MB31':f'W={width:g}u'})
    shifted=window(base,'145K','255K',.78)
    requirements=clamp(shifted,work/'clamp')
    write_csv(results/'clamp.csv',requirements)
    # 25% above the measured maximum, rounded up to the next 25 µA.
    max_core_current=max(abs(r['core_excess_p_uA']) for r in requirements)
    target=25*math.ceil(1.25*max_core_current/25)
    assert target==825
    reserve={}
    for suffix,kind in [('P','p'),('N','n')]:
        width,_=a.device('common-mode actuator',kind,.6,target,.9,gs=1.62)
        for side in ('A','B'):
            reserve['Mc'+suffix+side]=f'W={width:g}u'
    driven=replace_values(shifted,reserve)
    compensated=replace_values(driven,{n:'0.21p' for n in ('CMpA','CMnA','CMpB','CMnB')})
    final=window(compensated,'194K','206K',.735)
    assert final==(ROUND/'netlists/figure13/ota.cir').read_text()
    variants={'first':base,'bias_window':shifted,'dc_drive':driven,'miller_021':compensated,'handoff_trim':final}
    cases=[NOMINAL,('ff',VDD,-25,VCM),('ss',VDD,85,VCM),('tt',VDD,27,0),('tt',VDD,27,VDD)]
    def test(item):
        key,case=item
        dut=variants[key]
        check_core(dut)
        path=work/key/'-'.join(map(str,case))
        return dict(iteration=key,**measure(dut,path,case))
    with ThreadPoolExecutor(jobs) as pool:
        write_csv(results/'iterations.csv',pool.map(test,[(key,case) for key in variants for case in cases]))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('work',type=Path)
    p.add_argument('--results',required=True,type=Path)
    p.add_argument('--jobs',default=4,type=int)
    args=p.parse_args()
    args.results.mkdir(parents=True,exist_ok=True)
    iterations(args.work,args.results,args.jobs)
