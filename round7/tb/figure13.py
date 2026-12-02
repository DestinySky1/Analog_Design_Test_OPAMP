"""Check Figure 13 connectivity, DC steering, and the loaded odd-mode three-port model."""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np

from qualify import ROUND, device_rows, measure, output_sweep, rejection, settling, simulate, write_csv
from bench import AC, OPTIONS, PINS, setup
from measure import run_spice, table


VDD = 1.8
VCM = VDD/2
NOMINAL = ("tt", VDD, 27, VCM)


def check_core(dut):
    parts = {w[0]:w[1:] for line in dut.splitlines() if line.startswith(('M','R','C','I')) and (w:=line.split())}
    caps = {n: p for n,p in parts.items() if n.startswith('C')}
    assert set(caps)=={'CMpA','CMnA','CMpB','CMnB'}
    for side,u,l,out,vp,vm in [('A','VON1','net17','VOP','VIP','VIN'),('B','VOP1','net18','VON','VIN','VIP')]:
        local=lambda suffix: side+suffix
        tp,tn,rp,rn,sw,det,pu,pl,fr,fs,br,bs=map(local,'tp tn mrp mrn sw det gu gl fnr fns fpr fps'.split())
        expected={
            1:(br,vm,tp,'p'),2:(bs,vp,tp,'p'),3:(fr,vm,tn,'n'),4:(fs,vp,tn,'n'),
            5:(rp,'VSWN',tn,'n'),6:(rp,rp,'VDD','p'),7:(tp,rp,'VDD','p'),
            8:(rn,sw,tp,'p'),9:(rn,rn,'VSS','n'),10:(tn,rn,'VSS','n'),
            11:(fr,pu,'VDD','p'),12:(fs,pu,'VDD','p'),13:(pu,'VBP2',fr,'p'),14:(u,'VBP2',fs,'p'),
            15:(pl,'VBN2',br,'n'),16:(l,'VBN2',bs,'n'),17:(br,pl,'VSS','n'),18:(bs,pl,'VSS','n'),
            19:(u,'VBIAS2',l,'n'),20:(l,'VBIAS1',u,'p'),27:(pu,'VBIAS2',pl,'n'),28:(pl,'VBIAS1',pu,'p'),
            29:('VDD','VBN1',det,'n'),30:(sw,'VBP1',det,'n'),31:(sw,sw,'VDD','p'),
            'TP':(tp,'VBP1','VDD','p'),'TN':(tn,'VBN1','VSS','n'),'DT':(det,'VBN1','VSS','n')}
        for key,(d,g,s,k) in expected.items():
            row=parts['M'+side+str(key)]
            assert row[:5]==[d,g,s,'VDD' if k=='p' else 'VSS',k+'ch'],(side,key,row)
            assert row[5:]==parts['MA'+str(key)][5:],(side,key,'dimensions')
        for a,b in [(6,7),(9,10)]:
            ref,copy=[parts['M'+side+str(i)] for i in (a,b)]
            assert ref[6]==copy[6]
            np.testing.assert_allclose(float(copy[5][2:-1]),3*float(ref[5][2:-1]),rtol=5e-6)
        po,no=('M44','M36') if side=='A' else ('M43','M42')
        for name,cap,gate in [(po,'CMp'+side,u),(no,'CMn'+side,l)]:
            assert caps[cap][:2]==[gate,out] and parts[name][:2]==[out,gate]
    assert {n for n,p in parts.items() if n[0] in 'RC' and 'VCMFB' in p}==set()
    assert parts['M46'][1]=='VOCREF' and parts['M45'][1]=='VOC'
    return parts


def sweep(dut, work, vdd, *, supply=False):
    setup(work,dut,'tt',None)
    body=f'{OPTIONS}\n.temp 27\nVdd vdd 0 {vdd}\nX1 {PINS} OTA\nVc cm 0 {VCM}\nEp ip cm 0 0 0\nEm im cm 0 0 0'
    devices=['MA'+str(i) for i in (1,2,3,4,5,6,7,8,9,10,27,28,29,30,31)]+['MATP','MATN','MADT']
    expr=' '.join('@m.x1.'+n.lower()+'[id]' for n in devices)
    command='dc Vdd .85 1.85 .005' if supply else f'dc Vc 0 {vdd} .001'
    probes=expr+' @m.x1.ma1[gm] @m.x1.ma3[gm]'
    run_spice(work,'steering',body,f'save all {probes}\n{command}\nwrdata tails.txt v(x1.Asw) v(x1.VBN1) v(x1.VBP1) {probes}')
    for x,sw,bn,bp,*values in table(work,'tails').T:
        ids=dict(zip(devices,np.abs(values[:-2])*1e6,strict=True))
        p,n=ids['MA1']+ids['MA2'],ids['MA3']+ids['MA4']
        np.testing.assert_allclose(p+ids['MA8'],ids['MATP']+ids['MA7'],rtol=.001,atol=.002)
        np.testing.assert_allclose(n+ids['MA5'],ids['MATN']+ids['MA10'],rtol=.001,atol=.002)
        yield dict(vdd_V=x if supply else vdd,vic_V=VCM if supply else x,switch_gate_V=sw,
                   vbn1_V=bn,vbp1_V=bp,**{k+'_uA':v for k,v in ids.items()},
                   p_pair_uA=p,n_pair_uA=n,pair_sum_gm_mS=1e3*sum(values[-2:]))


def three_port(dut, work, op, *, vic=VCM, direct_path=None):
    # Odd-mode half circuit via physically intact twins driven with opposite port voltages.
    ports=('VON1','net17','VOP1','net18')
    bare='\n'.join(line for line in dut.splitlines() if not line.startswith('CM'))
    header='.subckt OTA VDD VIN VIP VON VOP VSS'
    setup(work,bare.replace(header,header+' '+' '.join(ports)),'tt',None)
    cols=[]
    for drive in range(4):
        body=f'{OPTIONS}\n.temp 27\nVdd vdd 0 {VDD}\nX1 {PINS} u l ub lb OTA\nClp op 0 450f\nCln om 0 450f\n'
        body+=f'Vp ip 0 dc {vic} ac {0.5*(drive==3)}\nVm im 0 dc {vic} ac {-0.5*(drive==3)}\n'
        for i,(a,b,pa,pb) in enumerate([('u','ub','v(x1.von1)','v(x1.vop1)'),
                                           ('l','lb','v(x1.net17)','v(x1.net18)'),('op','om','v(op)','v(om)')]):
            for node,key,sign in [(a,pa,1),(b,pb,-1)]:
                body+=f'V{node} {node} 0 dc {op[key]:.15g} ac {sign*int(i==drive)}\n'
        eq='\n'.join(f'let i{i}=(i(v{b})-i(v{a}))/2' for i,(a,b) in enumerate([('u','ub'),('l','lb'),('op','om')]))
        cols_expr=' '.join(f'real(i{i}) imag(i{i})' for i in range(3))
        name='port'+str(drive)
        run_spice(work,name,body,AC+'\n'+eq+'\nwrdata '+name+'.txt '+cols_expr)
        freq,*ir=table(work,name)
        cols.append(np.array(ir[::2]).T+1j*np.array(ir[1::2]).T)
    Y=np.stack(cols[:3],axis=-1)
    b=cols[3]
    caps={w[0]:float(w[3][:-1])*1e-12 for line in dut.splitlines() if line.startswith('CM') and (w:=line.split())}
    stamp=np.zeros((3,3))
    for i,c in enumerate((caps['CMpA'],caps['CMnA'])):
        a=np.eye(3)[i]-np.eye(3)[2]
        stamp+=c*np.outer(a,a)
    z=Y+2j*np.pi*freq[:,None,None]*stamp
    v=np.linalg.solve(z,-b[:,:,None])[:,:,0]
    with np.load(direct_path or work.parent/'nominal'/'curves.npz') as curves:
        np.testing.assert_allclose(freq,curves['freq_Hz'])
        direct=curves['openloop']
        np.testing.assert_allclose(2*v[:,2],direct,rtol=.003,atol=2e-7)
    h=-Y[0,1,0]/Y[0,1,1]
    gm2=(Y[0,2,0]+h*Y[0,2,1]).real
    # Lower gate is free, while upper gate and output are AC-shorted.
    gm1=(b[0,0]-Y[0,0,1]*b[0,1]/Y[0,1,1]).real
    k=(v[0,1]/v[0,0]).real
    return dict(f_low_Hz=freq[0],gm1_reduced_mS=gm1*1e3,gm2_short_mS=gm2*1e3,
                lower_upper_short_ratio=h.real,lower_upper_open_ratio=k,
                openloop_dc_dB=20*np.log10(abs(2*v[0,2])),
                max_relative_model_error=float(np.max(abs(2*v[:,2]-direct)/np.maximum(abs(2*v[:,2]),1e-8))))


def input_qualification(dut, work, corner, temp):
    """Keep both directions when a takeover point violates the original sweep checks."""
    setup(work,dut,corner,None)
    delta=1e-7
    body=(f'{OPTIONS}\n.temp {temp}\nVdd vdd 0 {VDD}\nX1 {PINS} OTA\n'
          'Clp op 0 450f\nCln om 0 450f\nVc cm 0 0\nVid id 0 0 ac 1\nEp ip cm id 0 .5\nEm im cm id 0 -.5')
    probes='@m.x1.ma1[gm] @m.x1.ma3[gm]'
    commands=['save all '+probes]
    for name,sign,start,stop,step in [('plus',1,0,VDD,.001),('minus',-1,0,VDD,.001),
                                       ('revp',1,VDD,0,-.001),('revm',-1,VDD,0,-.001)]:
        commands.extend([f'alter Vid={sign*delta}',f'dc Vc {start} {stop} {step}',
                         f'wrdata {name}.txt v(op,om) v(op) v(om) {probes}'])
    run_spice(work,'input',body,'\n'.join(commands))
    forward,negative=table(work,'plus'),table(work,'minus')
    back,back_negative=table(work,'revp')[:,::-1],table(work,'revm')[:,::-1]
    x=forward[0]
    for trace in (forward,negative,back,back_negative):
        np.testing.assert_allclose(trace[0],np.linspace(0,VDD,1801),atol=1e-10)
    ad=(forward[1]-negative[1])/(2*delta)
    rev=(back[1]-back_negative[1])/(2*delta)
    voc=(forward[2]+forward[3]+negative[2]+negative[3])/4
    voc_rev=(back[2]+back[3]+back_negative[2]+back_negative[3])/4
    mag=20*np.log10(np.maximum(abs(ad),1e-30))
    rev_mag=20*np.log10(np.maximum(abs(rev),1e-30))
    valid=(ad>0)&(rev>0)&(mag>=max(mag)-3)&(rev_mag>=max(rev_mag)-3)
    valid&=(abs(voc-VCM)<=.01)&(abs(voc_rev-VCM)<=.01)
    valid&=np.isclose(forward[1],back[1],rtol=.002,atol=1e-7)&(abs(voc-voc_rev)<=1e-5)
    endpoints=np.flatnonzero(np.diff(np.r_[False,valid,False]))
    bands=[(x[a],x[b-1]) for a,b in endpoints.reshape(-1,2)]
    rows=[dict(vic_V=v,gain_dB=g,reverse_gain_dB=h,voc_V=y,reverse_voc_V=r,gm_p_mS=gp*1e3,
               gm_n_mS=gn*1e3,passes=bool(ok)) for v,g,h,y,r,gp,gn,ok in zip(x,mag,rev_mag,voc,voc_rev,forward[4],forward[5],valid)]
    return rows,dict(corner=corner,vdd_V=VDD,temp_C=temp,min_gain_dB=min(mag),peak_gain_dB=max(mag),
                     ripple_dB=np.ptp(mag),max_voc_error_mV=1000*max(abs(voc-VCM)),
                     max_reverse_voc_mV=1000*max(abs(voc-voc_rev)),min_signed_gain=min(ad),
                     valid_intervals_V=' | '.join(f'{lo:.3f}..{hi:.3f}' for lo,hi in bands),
                     rail_to_rail=bool(np.all(valid)))


def grid(dut, work, out, jobs):
    conditions=list(product(('tt','ss','ff','fs','sf'),(-25,-20,27,85)))
    points={(c,t,round(v,5)) for c,t in conditions for v in (0,.33*VDD,.45*VDD,VCM,.56*VDD,.75,.75*VDD,VDD)}
    points.update((c,t,round(float(v),5)) for c,t in [('tt',27),('sf',85)] for v in np.linspace(0,VDD,73))

    def dc(case):
        corner,temp=case
        rows,summary=input_qualification(dut,work/'dc'/f'{corner}-{temp}',corner,temp)
        if case==('tt',27):
            write_csv(out/'input.csv',rows)
        return summary

    def dynamic(case):
        corner,temp,vic=case
        condition=(corner,VDD,temp,vic)
        return measure(dut,work/'dynamic'/f'{corner}_{temp}_{vic:g}',condition,full=condition==NOMINAL)

    def mismatch(seed):
        folder=work/'mismatch'/str(seed)
        return dict(simulate(dut,folder,vdd=VDD,vic=VCM,seed=seed),**settling(folder))

    with ThreadPoolExecutor(jobs) as pool:
        write_csv(out/'pvt_dc.csv',pool.map(dc,conditions))
        write_csv(out/'dynamic.csv',pool.map(dynamic,sorted(points)))
        write_csv(out/'mismatch.csv',pool.map(mismatch,range(1,21)))
    _,swing=output_sweep(dut,work/'swing',vcm=VCM,vdd=VDD,span=VDD+.1)
    (out/'swing.json').write_text(json.dumps(swing,indent=2)+'\n')
    write_csv(out/'rejection.csv',rejection(dut,work,dict(case='nominal_rejection',supply_V=VDD,
              trim_mV=0,temp_C=27,corner='tt',seed=None),vic=VCM))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path)
    parser.add_argument('--results',type=Path,required=True)
    parser.add_argument('--jobs',type=int,default=4)
    parser.add_argument('--suite',choices=['physics','grid','all'],default='all')
    args=parser.parse_args()
    dut=(ROUND/'netlists/figure13/ota.cir').read_text()
    check_core(dut)
    out=args.results
    out.mkdir(parents=True,exist_ok=True)
    if args.suite in ('all','grid'):
        grid(dut,args.work,out,args.jobs)
    if args.suite=='grid':
        return
    write_csv(out/'steering.csv',sweep(dut,args.work/'steering',VDD))
    write_csv(out/'supply_detector.csv',sweep(dut,args.work/'supply',VDD,supply=True))
    rows=[]
    for vic in (0,.45,.75,VCM,1.35,VDD):
        path=args.work/('nominal' if vic==VCM else str(vic))
        simulate(dut,path,vdd=VDD,vic=vic,dynamic=False)
        op=json.loads((path/'op.json').read_text())
        for row in device_rows(dut,op):
            rows.append(dict(vic_V=vic,**row,W_over_L=row['W_um']/row['L_um'],
                             J_uA_per_um=row['Id_abs_uA']/row['W_um'],
                             gds_mS=1e3*op[f"@m.x1.{row['device'].lower()}[gds]"]))
    write_csv(out/'transistors.csv',rows)
    op=json.loads((args.work/'nominal/op.json').read_text())
    write_csv(out/'three_port.csv',[three_port(dut,args.work/'ports',op)])
    controls=[]
    for factor in (0,.9,1,1.1):
        lines=[]
        for line in dut.splitlines():
            if line.startswith('CM'):
                if not factor:
                    continue
                w=line.split()
                w[3]=f'{float(w[3][:-1])*factor:.9g}p'
                line=' '.join(w)
            lines.append(line)
        for case in [NOMINAL,("ff",VDD,-25,VCM)]:
            m=measure('\n'.join(lines),args.work/'caps'/str(factor)/case[0],case)
            controls.append(dict(cap_scale=factor,**m))
    write_csv(out/'miller_sweep.csv',controls)


if __name__=='__main__':
    main()
