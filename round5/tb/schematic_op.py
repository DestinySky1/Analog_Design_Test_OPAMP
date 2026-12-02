"""Verify the drawing as a six-pin SPICE subcircuit and measure signed terminal voltages."""
import csv
from pathlib import Path
import numpy as np
from bench import OPTIONS, setup
from measure import run_spice, table


def compare(design, drawing, dest, work):
    texts=[(design/"netlists/ota.cir").read_text(),drawing.read_text()]
    def parts(s):
        return {r[0]:r for line in s.splitlines() if line[:1] in ("M","R","C") for r in [line.split()]}
    a,b=map(parts,texts)
    assert a==b and len(a)==80
    assert all(next(l.split() for l in s.splitlines() if l.startswith(".subckt"))==
               ".subckt OTA VDD VIN VIP VON VOP VSS".split() for s in texts)
    devices=[r for r in a.values() if r[0].startswith("M")]
    nets=sorted({n for r in devices for n in r[1:5]}-{"VSS"})
    top={"VDD":"vdd","VIN":"im","VIP":"ip","VON":"om","VOP":"op"}
    vs=[f"v({top.get(n,'x1.'+n.lower())})" for n in nets]
    attrs=("id","gm","vth","vdsat")
    acc=[]
    for i,s in enumerate(texts):
        out=work/("simulation" if i==0 else "drawing")
        setup(out,s,"tt",None)
        body=(OPTIONS+"\n.temp 27\nVdd vdd 0 1.1\nX1 vdd im ip om op 0 OTA\n"
              "Vcm cm 0 0.75\nVid id 0 0 ac 1\nEp ip cm id 0 .5\nEm im cm id 0 -.5\n"
              "Clp op 0 450f\nClm om 0 450f")
        devcols=[f"@m.x1.{r[0].lower()}[{attr}]" for r in devices for attr in attrs]
        run_spice(out,"verify",body,"op\nwrdata dc.txt "+" ".join(vs+devcols)+
                  "\nac dec 30 1 1G\nwrdata ac.txt real(v(op,om)) imag(v(op,om))")
        acc.append((table(out,"dc")[1:,0],table(out,"ac")))
    (dc,ac),(dc2,ac2)=acc
    np.testing.assert_allclose(dc2,dc,rtol=5e-7,atol=1e-10)
    np.testing.assert_allclose(ac2,ac,rtol=5e-7,atol=1e-8)
    nodes=dict(zip(nets,dc[:len(nets)],strict=True));nodes["VSS"]=0.
    data=[]
    for r,(current,gm,th,sat) in zip(devices,dc[len(nets):].reshape(-1,4),strict=True):
        d,g,s,b=r[1:5]
        data.append(dict(name=r[0],W_um=float(r[6][2:-1]),L_um=float(r[7][2:-1]),
                         Id_abs_uA=abs(current)*1e6,gm_mS=gm*1e3,VGS_mV=(nodes[g]-nodes[s])*1e3,
                         VDS_mV=(nodes[d]-nodes[s])*1e3,Vth_abs_mV=abs(th)*1e3,VDSAT_abs_mV=abs(sat)*1e3))
    with (dest/"schematic_op.csv").open("w",newline="") as fp:
        w=csv.DictWriter(fp,fieldnames=data[0].keys());w.writeheader();w.writerows(data)
    delta=abs((ac[1]+1j*ac[2])-(ac2[1]+1j*ac2[2]))
    return data,(f"SPICE pins and all 80 element records match round5/netlists/ota.cir (57 MOS, 13 R, 10 C).\n"
                 f"TT 1.1 V 27 C: {len(nets)} node voltages, 57 device operating points and {len(delta)} "
                 f"complex differential AC samples compared between the drawing and simulation netlists.\n"
                 f"Max |delta Vnode| = {max(abs(dc[:len(nets)]-dc2[:len(nets)])):.4g} V; "
                 f"max |delta differential gain| = {max(delta):.4g} V/V.\n")


if __name__ == "__main__":
    import argparse
    from reference_drawing import PANELS, Panel, emit

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("design", type=Path)
    p.add_argument("work", type=Path)
    args = p.parse_args()
    design, work = args.design, args.work
    work.mkdir(parents=True, exist_ok=True)
    source = design / "schematics/ota.sp"
    rows = {r[0]:r for line in (design/"netlists/ota.cir").read_text().splitlines()
            if line[:1] in ("M","R","C") for r in [line.split()]}
    panels = []
    for key, (_, _, place) in PANELS.items():
        panel = Panel(rows, key)
        place(panel)
        panels.append(panel)
    assert emit(panels, rows) == source.read_text(), "RNL geometry differs from the committed drawing"
    actual, note = compare(design, source, work, work/"spice")
    with (design/"results/review/schematic_op.csv").open() as f:
        expected = {r["name"]:r for r in csv.DictReader(f)}
    assert len(expected) == len(actual) == 57
    for r in actual:
        for key, value in r.items():
            if key != "name":
                np.testing.assert_allclose(value, float(expected[r["name"]][key]), rtol=1e-5, atol=1e-5)
    print(note)
