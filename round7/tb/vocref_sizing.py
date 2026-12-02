"""Compare input VOCREF shunts by resizing the complementary pairs, tails, folds and bias shifts."""
import argparse
import csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from qualify import ROUND, NOMINAL, STRESS, conditions, measure, write_csv
from bench import OPTIONS, PINS, setup
from common_mode_review import bands
from measure import db, run_spice, table

AUX = ('MPbal0', 'MPbal1', 'MNbal0', 'MNbal1')
CASES = ('four_original', 'none_original', 'none_resized', 'n_pair_original', 'n_pair_fast', 'n_pair_resized')
GROUPS = ('M12 M13','M70 M71','M11','M72','M64','M65','M6 M7','M8 M9',
          'M4 M5','M1 M10','MshiftP','MshiftN','MNbal0 MNbal1')


def candidate(source, key, sizes):
    removed = set(AUX if key.startswith('none') else AUX[:2] if key.startswith('n_pair') else ())
    new_width = {}
    if key in sizes:
        for group, width in sizes[key].items():
            for device in group.split():
                new_width[device] = width
    lines = []
    for line in source.splitlines():
        w = line.split()
        if not w or w[0] in removed:
            continue
        if w[0] in new_width:
            w[6] = f'W={new_width[w[0]]:.7g}u'
            line = ' '.join(w)
        lines.append(line)
    return '\n'.join(lines)+'\n'


def sweep(dut, path, pvt):
    c,v,t = pvt
    setup(path,dut,c,None)
    b = (f'{OPTIONS}\n.temp {t}\nVdd vdd 0 {v}\nX1 {PINS} OTA\n'
         'Vc cm 0 0\nVid id 0 0\nEp ip cm id 0 .5\nEm im cm id 0 -.5\n'
         'Cp op 0 450f\nCn om 0 450f')
    cmd=[]
    for sign,f in [(1,'plus'),(-1,'minus')]:
        cmd += [f'alter Vid={sign*1e-7}',f'dc Vc 0 {v} .001',f'wrdata {f}.txt v(op,om) v(op) v(om)']
    run_spice(path,'sweep',b,'\n'.join(cmd))
    x,yp,pp,pn=table(path,'plus')
    xm,ym,mp,mn=table(path,'minus')
    np.testing.assert_allclose(x,xm,atol=1e-11)
    assert len(x)==round(v*1000)+1
    gain=(yp-ym)/2e-7
    mag=db(gain)
    voc=(pp+pn+mp+mn)/4
    cm_dev=abs(voc-v/2)*1000
    margin=np.minimum(mag-max(mag)+3,10-cm_dev)
    margin[gain<=0]=-1000
    segments=bands(x,margin)
    lo,hi=max(segments,key=lambda pair:pair[1]-pair[0],default=(None,None))
    full=bool(np.all(margin>=0))
    return dict(corner=c,vdd_V=v,temp_C=t,low_V=lo,high_V=hi,valid_bands=len(segments),
                rail_to_rail=full,full_rail_ripple_dB=float(np.ptp(mag)),max_cm_error_mV=max(cm_dev))


def currents(dut,path,h):
    setup(path,dut,'tt',None)
    names=[m for m in ['M11','M64','M72','M65','M12','M13','M70','M71',*AUX,'M7','M9','M5','M1']
           if any(line.startswith(m+' ') for line in dut.splitlines())]
    probes=[f'@m.x1.{m.lower()}[id]' for m in names]
    for m in ['m1','m5','m7','m9']:
        probes.extend([f'@m.x1.{m}[vds]',f'@m.x1.{m}[vdsat]'])
    body=f'{OPTIONS}\n.temp 27\nVdd vdd 0 1.1\nX1 {PINS} OTA\nVp ip 0 {h}\nVm im 0 {h}'
    run_spice(path,'currents',body,'op\nwrdata current.txt v(op) v(om) v(x1.vcmfb) '+' '.join(probes))
    op=table(path,'current')[1:,0]
    ids=dict(zip(names,op[3:3+len(names)]*1e6))
    def total(names):
        return sum(ids.get(m,0) for m in names.split())
    itp=total('M11 M64')
    itn=total('M72 M65')
    residuals=[itp-total('M12 M13 MPbal0 MPbal1'),itn-total('M70 M71 MNbal0 MNbal1'),
               ids['M7']-total('M70 MNbal0 M5'),ids['M9']-total('M12 MPbal0 M1')]
    row=dict(vic_V=h,voc_V=(op[0]+op[1])/2,vcmfb_V=op[2],p_tail_uA=itp,n_tail_uA=itn,
             max_branch_kcl_residual_uA=max(abs(val) for val in residuals))
    row.update({m+'_Id_uA':i for m,i in ids.items()})
    margins=abs(op[3+len(names):]).reshape(-1,2)
    row.update({m+'_sat_margin_mV':(v-vsat)*1000 for m,(v,vsat) in zip(['M1','M5','M7','M9'],margins)})
    return row


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('work',type=Path)
    ap.add_argument('--results',type=Path,required=True)
    ap.add_argument('--jobs',type=int,default=4)
    ap.add_argument('--full-grid',action='store_true',help='Also replay the 338-point dynamic grid for the selected two-NMOS candidate')
    args=ap.parse_args()
    out=args.results
    out.mkdir(parents=True,exist_ok=True)
    with (ROUND/'design/vocref_widths.csv').open() as f:
        size_rows=list(csv.DictReader(f))
    sizes={k:{r['devices']:float(r[k]) for r in size_rows if r[k]} for k in ('none_resized','n_pair_fast','n_pair_resized')}
    baseline=(ROUND/'netlists/ota.cir').read_text()
    sources={k:candidate(baseline,k,sizes) for k in CASES}
    args.work.mkdir(parents=True,exist_ok=True)
    for k in sizes:
        (args.work/(k+'.cir')).write_text(sources[k])
    with ThreadPoolExecutor(args.jobs) as pool:
        def run_dc(item):
            k,case=item
            c,v,t=case
            return dict(variant=k,**sweep(sources[k],args.work/k/f'dc-{c}-{v}-{t}',case))
        dc=[(k,case) for k in CASES for case in (conditions() if k in sizes or k=='four_original' else [NOMINAL[:3]])]
        write_csv(out/'vocref_ranges.csv',pool.map(run_dc,dc))
        def run_op(item):
            k,h=item
            return dict(variant=k,**currents(sources[k],args.work/k/f'op-{h}',h))
        write_csv(out/'vocref_currents.csv',pool.map(run_op,[(k,h) for k in CASES for h in (0,.35,.4,.55,.75,1.1)]))
        def run_dynamic(item):
            k,case=item
            c,v,t,h=case
            return dict(variant=k,**measure(sources[k],args.work/k/f'tran-{c}-{v}-{t}-{h}',case))
        points=[(k,case) for k in CASES for case in (STRESS if k=='n_pair_resized' else [NOMINAL])]
        write_csv(out/'vocref_dynamic.csv',pool.map(run_dynamic,points))
        if args.full_grid:
            with (ROUND/'results/dynamic.csv').open() as f:
                cases=[(r['corner'],float(r['supply_V']),int(r['temp_C']),float(r['vic_V'])) for r in csv.DictReader(f)]
            write_csv(out/'vocref_n_pair_grid.csv',pool.map(run_dynamic,[('n_pair_resized',case) for case in cases]))


if __name__=='__main__':
    main()
