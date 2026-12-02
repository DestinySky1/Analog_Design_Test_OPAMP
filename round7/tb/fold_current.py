"""Trace DC current through the first-stage folds of the OTA without input VOCREF devices."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from qualify import ROUND, write_csv
from bench import OPTIONS, PINS, setup
from measure import run_spice, table
from vocref_sizing import currents, sweep


def resize(source, sink=1., n_cascode=1., p_source=1., p_cascode=1.):
    factors = dict(M8=sink, M9=sink, M1=n_cascode, M10=n_cascode,
                   M6=p_source, M7=p_source, M4=p_cascode, M5=p_cascode)
    lines = []
    for line in source.splitlines():
        w = line.split()
        if w and w[0] in factors and factors[w[0]] != 1.:
            w[6] = f'W={float(w[6][2:-1])*factors[w[0]]:.8g}u'
            line = ' '.join(w)
        lines.append(line)
    return '\n'.join(lines)+'\n'


def trace(dut, path, h):
    row = currents(dut,path,h)
    body = (f'{OPTIONS}\n.temp 27\nVdd vdd 0 1.1\nX1 {PINS} OTA\n'
            f'Vp ip 0 {h}\nVm im 0 {h}')
    probes = ['v(x1.net1)','v(x1.net8)','v(x1.von1)','v(x1.vbp1)',
              '@m.x1.m54[id]','@m.x1.m55[id]','@m.x1.m33[id]','@m.x1.m34[id]']
    run_spice(path,'fold_op',body,'op\nwrdata fold.txt '+' '.join(probes))
    n1,n8,x,bp,i54,i55,i33,i34 = table(path,'fold')[1:,0]
    rx=next(float(w[3][:-1])*1e3 for l in dut.splitlines()
            if l.startswith('Rx0 ') and (w:=l.split()) and w[3].endswith('K'))
    ir=(bp-x)/rx*1e6
    row.update(net1_V=n1,net8_V=n8,VON1_V=x,I54_uA=i54*1e6,I55_uA=i55*1e6,
               I33_uA=i33*1e6,I34_uA=i34*1e6,Rx_VBP1_to_VON1_uA=ir)
    row['VON1_KCL_residual_uA']=row['M5_Id_uA']+i54*1e6+ir-row['M1_Id_uA']-i55*1e6
    assert max(row['max_branch_kcl_residual_uA'],abs(row['VON1_KCL_residual_uA']),abs(i33+i34-i55)*1e6)<.01
    return row


def injected_current(dut,path,h):
    # A diagnostic fixture. Override only the two actuator gates and inject a metered
    # current into each first-stage output to hold the final outputs at 0.55 V.
    lines=[]
    for line in dut.splitlines():
        w=line.split()
        if line.startswith('.subckt OTA '):
            line += ' VON1 VOP1 act'
        elif w and w[0] in ('M64','M65'):
            assert w[2]=='VCMFB'
            w[2]='act'
            line=' '.join(w)
        lines.append(line)
    setup(path,'\n'.join(lines)+'\n','tt',None)
    body=f"""{OPTIONS}
.temp 27
Vdd vdd 0 1.1
Vref ref 0 .55
Vc both 0 {h}
Vact act 0 0
X1 vdd both both om op 0 stp stm act OTA
GkeepP 0 gp op ref 100
VmeasP gp stp 0
GkeepM 0 gm om ref 100
VmeasM gm stm 0"""
    run_spice(path,'hold',body,'dc Vact 0 1.1 .005\nwrdata hold.txt i(vmeasp) i(vmeasm) v(op) v(om)')
    ctrl,ip,im,vp,vm=table(path,'hold')
    assert max(np.max(abs(vp-.55)),np.max(abs(vm-.55)))<1e-5
    np.testing.assert_allclose(ip,im,atol=1e-10)
    i=(ip+im)*.5e6
    return dict(vic_V=h,min_extra_uA=min(i),max_extra_uA=max(i),
                contains_zero=bool(min(i)<=0<=max(i)),nearest_ctrl_V=ctrl[np.argmin(abs(i))])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('work',type=Path)
    p.add_argument('--results',type=Path,required=True)
    p.add_argument('--jobs',type=int,default=4)
    args=p.parse_args()
    src=(ROUND/'netlists/ota_no_input_ref.cir').read_text()
    assert not any(l.startswith(('MPbal','MNbal')) for l in src.splitlines())
    cases={f'sink_{k:g}': dict(sink=k) for k in (.65,1.,1.3,1.6,1.8,2.,2.2,2.3,2.4,2.6,3.,3.5)}
    cases.update({'n_cascode_quarter':dict(n_cascode=.25),'n_cascode_four':dict(n_cascode=4.),
                  'sink_2.4_cascode_2':dict(sink=2.4,n_cascode=2.),
                  'sink_2.4_p_source_0.8':dict(sink=2.4,p_source=.8),
                  'sink_2.4_p_source_1.2':dict(sink=2.4,p_source=1.2)})
    args.results.mkdir(parents=True,exist_ok=True)
    def compare(item):
        tag,factors=item
        dut=resize(src,**factors)
        path=args.work/tag
        points=[dict(variant=tag,**trace(dut,path/f'op-{h}',h)) for h in (0,.2,.4,.55,.75,1.1)]
        span=dict(variant=tag,**sweep(dut,path/'range',('tt',1.1,27)))
        forced=[dict(variant=tag,**injected_current(dut,path/f'hold-{h}',h)) for h in (0,1.1)]
        return points,span,forced
    with ThreadPoolExecutor(args.jobs) as pool:
        runs=list(pool.map(compare,cases.items()))
    write_csv(args.results/'fold_paths.csv',[r for rows,_,_ in runs for r in rows])
    write_csv(args.results/'fold_ranges.csv',[r for _,r,_ in runs])
    write_csv(args.results/'fold_target_current.csv',[r for _,_,rows in runs for r in rows])


if __name__=='__main__':
    main()
