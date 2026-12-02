"""Draw the simulated Class-AB OTA, including compensation at its connection points."""
import argparse
from pathlib import Path
import subprocess
import sys

ROUND = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROUND.parent / "round6/tb"), str(ROUND.parent / "round5/tb")]
from drawing import Panel, emit
from schematic import cmfb
from stage_layout import driver


def bias(g):
    for name, x, y, face in [
        ("Iref", 8, 10, "L"), ("MshiftP", 8, 32, "L"), ("Mbn", 8, 55, "R"),
        ("Mbp", 44, 10, "R"), ("MshiftN", 44, 32, "R"), ("Mbc", 44, 55, "L"),
        ("R2", 70, 20, "L"), ("R3", 70, 48, "L"),
    ]:
        g.part(name, x, y, face)
    g.rail("VDD", 0, "Iref.p Mbp.s R2.p")
    g.rail("VSS", 66, "Mbn.s Mbc.s R3.n")
    for pins in ["Iref.n MshiftP.s", "MshiftP.d Mbn.d", "Mbp.d MshiftN.d", "MshiftN.s Mbc.d", "R2.n R3.p"]:
        g.chain(pins)
    for name in ("Mbn", "Mbp"):
        g.diode(name)
    g.line("VBN1", (8, 51), (24, 51), (24, 55), "Mbc.g")
    g.body("MshiftP")
    g.stub("MshiftP.g")
    g.stub("MshiftN.g")
    for node, x, y in [("VBN2",8,20),("VBN1",8,44),("VBP1",44,20),("VBP2",44,44),("VOCREF",70,34)]:
        g.mark(node, x, y)


def inputs(g, pmos):
    a, b, names = ("M11", "M64", ["M12","MPbal0","MPbal1","M13"]) if pmos else (
        "M72", "M65", ["M70","MNbal0","MNbal1","M71"])
    def y(v):
        return v if pmos else 61-v
    for name, x, face in [(a,18,"L"), (b,64,"R")]:
        g.part(name,x,y(12),face)
        g.stub(name+".g")
    g.rail(g.net(a+".s"), y(1), a+".s "+b+".s")
    shared = g.net(a+".d")
    g.line(shared,(8,y(27)),(74,y(27)))
    for name,x in [(a,18),(b,64)]:
        g.line(shared,name+".d",(x,y(27)))
    g.mark(shared,41,y(27))
    for name,x,face in zip(names,(8,30,52,74),("L","L","R","R")):
        if name not in g.rows:
            continue
        g.part(name,x,y(40),face)
        g.stub(name+".g")
        g.line(shared,name+".s",(x,y(27)))
    for a,b,x,xx in [(names[0],names[1],8,30),(names[2],names[3],52,74)]:
        if a in g.rows and b in g.rows:
            net = g.net(a+".d")
            g.line(net,a+".d",(x,y(53)),(xx,y(53)),b+".d")
            g.mark(net,(x+xx)/2,y(53))
        else:
            name, pos = (a,x) if a in g.rows else (b,xx)
            net = g.net(name+".d")
            g.line(net,name+".d",(pos,y(53)))
            g.mark(net,pos,y(53))


def cm(g):
    cmfb(g)
    if "Cservo" not in g.rows:
        return
    g.part("Cservo",113,36,"L")
    g.line("VCMFB",(90,22),(113,22),"Cservo.p")
    g.part("Rservo",113,51,"L")
    g.chain("Cservo.n Rservo.p")
    g.line("VSS","Rservo.n",(113,69),(72,69),"M59.s")


def output(g):
    for side,(up,p,n,down,po,no,i) in enumerate([
        ("M54","M33","M34","M55","M44","M36",0), ("M58","M41","M40","M57","M43","M42",2)
    ]):
        def xy(x,y):
            return (x+side*121,y)
        for name,x,y,f in [(up,18,10,"L"),(p,12,35,"L"),(n,23,45,"R"),(down,18,75,"L"),
                           (po,60,22,"L"),(no,60,60,"L")]:
            g.part(name,*xy(x,y),f)
        level, low, out = g.net(up+".d"), g.net(down+".d"), g.net(po+".d")
        g.line(level,up+".d",xy(18,22))
        g.line(level,xy(12,22),po+".g")
        for pin,x in [(p+".s",12),(n+".d",23)]:
            g.line(level,xy(x,22),pin)
        g.line(low,xy(12,60),no+".g")
        g.line(low,xy(18,60),down+".d")
        for pin,x in [(p+".d",12),(n+".s",23)]:
            g.line(low,pin,xy(x,60))
        g.chain(po+".d "+no+".d")
        for net,x,y in [(level,18,17),(low,18,68),(out,60,41)]:
            g.mark(net,*xy(x,y))
        for name in [p,n,up,down]:
            g.stub(name+".g")
        g.body(p)
        cascodes = ("M7","M5","M1","M9") if i==0 else ("M6","M4","M10","M8")
        top, pc, nc, bottom = cascodes
        for m,y in zip(cascodes,(10,27,44,69)):
            g.part(m,*xy(-23,y),"L")
            g.stub(m+".g")
        g.chain(top+".d "+pc+".s")
        g.chain(pc+".d "+nc+".d")
        g.chain(nc+".s "+bottom+".d")
        g.mark(g.net(top+".d"),*xy(-23,18))
        g.line(level,xy(-23,36),xy(-1,36),xy(-1,22),xy(12,22))
        g.mark(g.net(nc+".s"),*xy(-23,57))
        c,r = f"C{i}", f"Rz{i}"
        if c in g.rows:
            g.part(c,*xy(40,31),"H")
            g.part(r,*xy(51,31),"H")
            g.line(level,xy(34,22),xy(34,31),c+".p")
            g.chain(c+".n "+r+".p")
            g.line(out,r+".n",xy(60,31))
        rd=f"Rx{i}"
        if rd in g.rows:
            g.part(rd,*xy(41,12),"H")
            g.line(level,xy(32,22),xy(32,12),rd+".p")
            g.stub(rd+".n")
        f=f"Cfold{i}"
        if f in g.rows:
            g.part(f,*xy(39,53),"H")
            g.line(g.net(f+".p"),xy(-23,53),f+".p")
            g.line(out,f+".n",xy(60,53))
    g.rail("VDD",1,"M7.s M54.s M44.s M6.s M58.s M43.s")
    g.rail("VSS",84,"M9.s M55.s M36.s M8.s M57.s M42.s")


def draw(dest, rnl, netlist):
    dest.mkdir(parents=True,exist_ok=True)
    records=netlist.read_text().splitlines()
    rows={w[0]:w for line in records if line.startswith(("M","R","C","I")) for w in [line.split()]}
    ports=next(line.split()[2:] for line in records if line.startswith(".subckt OTA "))
    panels=[]
    for key,func,x,y,caption in [
        ("bias",bias,0,0,"Five-MOS mirror bias and common-mode reference"),
        ("p",lambda g:inputs(g,True),99,0,"PMOS input and parallel tails"),
        ("n",lambda g:inputs(g,False),217,0,"NMOS input and parallel tails"),
        ("cm",cm,0,107,"Output average and global common-mode compensation"),
        ("ab",driver,145,107,"Class-AB replica bias"),
        ("out",output,252,107,"Folded nodes to Class-AB outputs and local compensation"),
    ]:
        g=Panel(rows,key)
        func(g)
        panels.append((g,x,y,caption))
    names=[name for panel,*_ in panels for name in panel.parts]
    assert len(names)==len(set(names)) and set(names)==set(rows),set(rows)-set(names)
    path=dest/"ota.sp"
    path.write_text(emit(panels,rows,"OTA",ports))
    subprocess.run([rnl,"check",str(path)],check=True)
    subprocess.run([rnl,"render",str(path),"-o",str(dest)],check=True)
    (dest/"ota.OTA.svg").replace(dest/"ota.svg")


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dest",type=Path)
    ap.add_argument("--rnl",default="rnl")
    ap.add_argument("--netlist",type=Path,default=ROUND/"netlists/ota.cir")
    args=ap.parse_args()
    draw(args.dest,args.rnl,args.netlist)
