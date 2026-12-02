"""Inverse-size the Figure 13 first pass from the written 1.8 V design budget."""
import argparse
from pathlib import Path

import numpy as np

from qualify import ROUND, write_csv
from bench import OPTIONS, setup
from measure import run_spice, table


class Sizing:
    """Use one 10 µm-wide BSIM3 device, with the project's diffusion geometry."""
    def __init__(self, work):
        self.work = work
        self.rows = []
        self.lines = []
        self.sweeps = {}

    def device(self, name, kind, length, current, ds, sb=0, *, eta=None, gs=None):
        key = (kind, length, ds, sb)
        if key not in self.sweeps:
            folder = self.work / str(len(self.sweeps))
            bulk = 0 if kind == 'n' else 1.8
            sign = 1 if kind == 'n' else -1
            source = bulk + sign*sb
            dut = f'.subckt UNIT D G S B\nMtest D G S B {kind}ch W=10u L={length}u\n.ends UNIT'
            setup(folder, dut, 'tt', None)
            body = (f'{OPTIONS}\n.temp 27\nXq d g s b UNIT\nVb b 0 {bulk}\n'
                    f'Vs s 0 {source}\nVd d s {sign*ds}\nVg g s 0')
            probes = '@m.xq.mtest[id] @m.xq.mtest[gm] @m.xq.mtest[gds] @m.xq.mtest[vdsat]'
            run_spice(folder,'lookup',body,f'save all {probes}\ndc Vg 0 {sign*1.8} {sign*.001}\nwrdata lut.txt {probes}')
            v, i, gm, gd, vsat = abs(table(folder,'lut'))
            self.sweeps[key] = v, i, gm, gd, vsat
        v, i, gm, gd, vsat = self.sweeps[key]
        if gs is None:
            eff = gm/np.maximum(i,1e-20)
            cuts = np.flatnonzero((eff[:-1]>=eta)&(eff[1:]<eta)&(i[:-1]>1e-10))
            if not len(cuts):
                raise ValueError(f'No gm/Id crossing for {name}, {eta}')
            j=cuts[-1]
            gs=np.interp(eta,eff[j:j+2][::-1],v[j:j+2][::-1])
        if not 0 < gs < 1.8:
            raise ValueError(f'Gate bias outside the LUT for {name}: {gs}')
        id10, gm10, gd10, vdsat=[np.interp(gs,v,col) for col in (i,gm,gd,vsat)]
        density=id10*1e5
        width=round(current/density,3)
        self.rows.append(dict(role=name,model=kind+'ch',L_um=length,Id_target_uA=current,
                              Vds_V=ds,Vsb_abs_V=sb,Vgs_abs_V=gs,eta_target=eta,
                              eta_lookup=gm10/id10,J_uA_um=density,gm_target_mS=current*gm10/id10/1e3,
                              W_um=width,W_over_L=width/length,Vdsat_lut_V=vdsat,gm_gds=gm10/gd10))
        return width,gs

    def mos(self,name,d,g,s,kind,width,length,bulk=None):
        bulk=bulk or ('VSS' if kind=='n' else 'VDD')
        self.lines.append(f'{name} {d} {g} {s} {bulk} {kind}ch W={width:.6g}u L={length:g}u')


def build(work):
    a=Sizing(work)
    lookup,mos=a.device,a.mos
    vdd=1.8
    iref=32
    ipin=400/12
    tail=2*ipin
    ifloat=30
    iout=3500/15
    # Output VGS sets the two gate voltages and, at symmetry, the reference-side gates.
    wo_p,sg_p=lookup('M25 output','p',.18,iout,.9,eta=15)
    wo_n,gs_n=lookup('M26 output','n',.18,iout,.9,eta=15)
    u,l=vdd-sg_p,gs_n
    wp,_=lookup('M1/M2 input','p',.24,ipin,1.25,.3,eta=12)
    wn,_=lookup('M3/M4 input','n',.24,ipin,1.25,.3,eta=12)
    w11,_=lookup('M11/M12','p',.5,ipin+ifloat,.24,gs=sg_p)
    w17,_=lookup('M17/M18','n',.5,ipin+ifloat,.24,gs=gs_n)
    w13,sg13=lookup('M13/M14','p',.3,ifloat,1.56-u,.24,eta=13)
    w15,gs15=lookup('M15/M16','n',.3,ifloat,l-.24,.24,eta=13)
    bpc,bnc=1.56-sg13,.24+gs15
    w27,gs27=lookup('M27/M19','n',.18,ifloat/2,u-l,l,eta=16)
    w28,sg28=lookup('M28/M20','p',.18,ifloat/2,u-l,vdd-u,eta=16)
    abn,abp=l+gs27,u-sg28
    wb_n,bn=lookup('Primary NMOS reference','n',.6,iref,.54,eta=15)
    wb_p,sgb=lookup('Primary PMOS reference','p',.6,iref,.55,eta=15)
    bp=vdd-sgb
    wbc,_=lookup('Mbc','n',.6,iref,bpc,gs=bn)
    wsp,_=lookup('MshiftP','p',.6,iref,bnc-bn,gs=bnc)
    wsn,_=lookup('MshiftN','n',.6,iref,bp-bpc,bpc,gs=vdd-bpc)
    wtp,_=lookup('Ib1 PMOS tail','p',.6,tail,.32,gs=sgb)
    wtn,_=lookup('Ib4 NMOS tail','n',.6,tail,.32,gs=bn)
    w6,_=lookup('M6 PMOS mirror 1x','p',.6,tail,.55,eta=15)
    w9,_=lookup('M9 NMOS mirror 1x','n',.6,tail,.55,eta=15)
    # Vb3 and Vb5/Vb6 are separate nodes in Fig. 13; set M5 and M8 for diverted tail compliance.
    def switch_vgs(kind,width):
        lookup('M5 switch' if kind=='n' else 'M8 switch',kind,.24,tail,.9,.20,eta=12)
        v,i,*_=a.sweeps[(kind,.24,.9,.20)]
        val=np.interp(tail*10e-6/width,i,v)
        a.rows.pop()
        lookup('M5 switch' if kind=='n' else 'M8 switch',kind,.24,tail,.9,.20,gs=val)
        return val
    vswn=.20+switch_vgs('n',2*wn)
    vswp=vdd-.20-switch_vgs('p',2*wp)
    div=(vswn-bn)/(bnc-bn)
    assert 0<div<1,(bn,vswn,bnc)
    det_i=3.
    w31,_=lookup('M31 PMOS diode','p',.6,det_i,vdd-vswp,gs=vdd-vswp)
    wdet,_=lookup('M29/M30','n',.42,det_i,.4,.45,eta=16)
    wdt,_=lookup('Ib6','n',.6,det_i,.5,gs=bn)
    # Stacked AB replica gate drops. Split each total, including upper NMOS body effect.
    rep_i=5.
    vb_pmid=vdd-(vdd-abp)/2
    vb_nmid=abn/2
    w21,_=lookup('M21 upper replica diode','p',.18,rep_i,vdd-vb_pmid,gs=vdd-vb_pmid)
    w22,_=lookup('M22 upper replica diode','p',.18,rep_i,vb_pmid-abp,gs=vb_pmid-abp)
    w23,_=lookup('M23 lower replica diode','n',.18,rep_i,abn-vb_nmid,vb_nmid,gs=abn-vb_nmid)
    w24,_=lookup('M24 lower replica diode','n',.18,rep_i,vb_nmid,gs=vb_nmid)
    wib2,_=lookup('Ib2','p',.6,rep_i,vdd-abn,gs=sgb)
    wib5,_=lookup('Ib5','n',.6,rep_i,abp,gs=bn)
    # CM detector and external common-mode actuators. Unit-current mirror, long channels.
    wcm,gcm=lookup('M45/M46 sense','n',.8,2,.55,.3,eta=17)
    wload,_=lookup('M62/M63 CM mirror','p',1.2,2,.55,eta=17)
    w59,_=lookup('M59 CM tail','n',.6,4,.9-gcm,gs=bn)
    wcp,_=lookup('Common-mode PMOS actuator','p',.6,40,.9,gs=.9)
    wcn,_=lookup('Common-mode NMOS actuator','n',.6,40,.9,gs=.9)

    a.lines=['* Fig. 13 at 1.8 V. Two identical single-ended cores, reversed differential drive.',
             '.subckt OTA VDD VIN VIP VON VOP VSS','* Shared reference, Vb1/Vb4 and switch threshold',
             f'Iref VDD VBN2 {iref}u']
    mos('Mbn','VBN1','VBN1','VSS','n',wb_n,.6)
    mos('Mbc','VBP2','VBN1','VSS','n',wbc,.6)
    mos('Mbp','VBP1','VBP1','VDD','p',wb_p,.6)
    mos('MshiftP','VBN1','VSS','VBN2','p',wsp,.6,'VBN2')
    mos('MshiftN','VBP1','VDD','VBP2','n',wsn,.6)
    a.lines+=['R2 VDD VOCREF 300K','R3 VOCREF VSS 300K',
              f'RswH VBN2 VSWN {400*(1-div):.6g}K',f'RswL VSWN VBN1 {400*div:.6g}K',
              '* Shared M21-M24 diode stacks and Ib2/Ib5']
    mos('M0','net22','net22','VDD','p',w21,.18)
    mos('M2','VBIAS1','VBIAS1','net22','p',w22,.18,'net22')
    mos('M3','VBIAS2','VBIAS2','net19','n',w23,.18)
    mos('M15','net19','net19','VSS','n',w24,.18)
    mos('M48','VBIAS2','VBP1','VDD','p',wib2,.6)
    mos('M49','VBIAS1','VBN1','VSS','n',wib5,.6)
    for side,neg,pos,up,lo,out,po,no in [('A','VIN','VIP','VON1','net17','VOP','M44','M36'),
                                           ('B','VIP','VIN','VOP1','net18','VON','M43','M42')]:
        a.lines.append('* Core '+side+'; numbers follow Fig. 13')
        tp,tn,rp,rn,sw,det,gu,gl,fr,fs,br,bs=[side+s for s in 'tp tn mrp mrn sw det gu gl fnr fns fpr fps'.split()]
        devices=[
            (1,br,neg,tp,'p',wp,.24),(2,bs,pos,tp,'p',wp,.24),
            (3,fr,neg,tn,'n',wn,.24),(4,fs,pos,tn,'n',wn,.24),
            (5,rp,'VSWN',tn,'n',2*wn,.24),(6,rp,rp,'VDD','p',w6,.6),(7,tp,rp,'VDD','p',3*w6,.6),
            (8,rn,sw,tp,'p',2*wp,.24),(9,rn,rn,'VSS','n',w9,.6),(10,tn,rn,'VSS','n',3*w9,.6),
            (11,fr,gu,'VDD','p',w11,.5),(12,fs,gu,'VDD','p',w11,.5),
            (13,gu,'VBP2',fr,'p',w13,.3),(14,up,'VBP2',fs,'p',w13,.3),
            (15,gl,'VBN2',br,'n',w15,.3),(16,lo,'VBN2',bs,'n',w15,.3),
            (17,br,gl,'VSS','n',w17,.5),(18,bs,gl,'VSS','n',w17,.5),
            (19,up,'VBIAS2',lo,'n',w27,.18),(20,lo,'VBIAS1',up,'p',w28,.18),
            (27,gu,'VBIAS2',gl,'n',w27,.18),(28,gl,'VBIAS1',gu,'p',w28,.18),
            (29,'VDD','VBN1',det,'n',wdet,.42),(30,sw,'VBP1',det,'n',wdet,.42),(31,sw,sw,'VDD','p',w31,.6),
            ('DT',det,'VBN1','VSS','n',wdt,.6),('TP',tp,'VBP1','VDD','p',wtp,.6),('TN',tn,'VBN1','VSS','n',wtn,.6)]
        for i,d,g,s,k,w,length in devices:
            mos('M'+side+str(i),d,g,s,k,w,length)
        mos(po,out,up,'VDD','p',wo_p,.18)
        mos(no,out,lo,'VSS','n',wo_n,.18)
        a.lines += [f'CMp{side} {up} {out} 0.19p',f'CMn{side} {lo} {out} 0.19p']
    a.lines+=['* Global output average and symmetric common-mode correction','R0 VOP VOC 150K','R1 VOC VON 150K']
    for name,d,g in [('M62','net21','net21'),('M63','VCMFB','net21')]:
        mos(name,d,g,'VDD','p',wload,1.2)
    for name,d,g in [('M45','net21','VOC'),('M46','VCMFB','VOCREF')]:
        mos(name,d,g,'net23','n',wcm,.8)
    mos('M59','net23','VBN1','VSS','n',w59,.6)
    for side,out in [('A','VOP'),('B','VON')]:
        mos('McP'+side,out,'VCMFB','VDD','p',wcp,.6)
        mos('McN'+side,out,'VCMFB','VSS','n',wcn,.6)
    a.lines.append('.ends OTA')
    budget=dict(upper_gate_V=u,lower_gate_V=l,VBN1_V=bn,VBP1_V=bp,VBN2_V=bnc,VBP2_V=bpc,
                VBIAS1_V=abp,VBIAS2_V=abn,VSWN_V=vswn,M8_gate_V=vswp)
    return '\n'.join(a.lines)+'\n',a.rows,budget


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path)
    args=parser.parse_args()
    dut,rows,budget=build(args.work)
    (args.work/'first_pass.cir').write_text(dut)
    write_csv(args.work/'lookup.csv',rows)
    write_csv(args.work/'voltage_budget.csv',[budget])
