"""Draw Round6 from the simulated device records using the project's wired RNL emitter."""
import argparse
import subprocess
import sys
from pathlib import Path

ROUND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROUND.parent / "round5/tb"))
from drawing import Panel, emit


def terminal(g, pin, dx=0, dy=0):
    (x, y), net = g.pins[pin]
    end = (x + dx, y + dy)
    g.line(net, pin, end)
    g.mark(net, *end, "end" if dx < 0 else "start", -.4 if dx < 0 else .5, -.5)


def bias(g):
    for name, x, y, face in [
        ("Iref", 8, 10, "L"), ("Rbn", 8, 30, "L"), ("Mbn", 8, 54, "R"),
        ("Mbp", 36, 10, "L"), ("Rbp", 36, 31, "L"), ("Mbc", 36, 54, "L"),
        ("R2", 62, 19, "L"), ("R3", 62, 45, "L")
    ]:
        g.part(name, x, y, face)
    g.rail("VDD", 0, "Iref.p Mbp.s R2.p")
    g.rail("VSS", 66, "Mbn.s Mbc.s R3.n")
    for pair in ["Iref.n Rbn.p", "Rbn.n Mbn.d", "Mbp.d Rbp.p", "Rbp.n Mbc.d", "R2.n R3.p"]:
        g.chain(pair)
    g.diode("Mbn")
    g.diode("Mbp")
    g.stub("Mbc.g")
    for name, x, y in [("VBN2",8,21),("VBN1",8,45),("VBP1",36,20),("VBP2",36,43),("VOCREF",62,32)]:
        g.mark(name,x,y)
    for name,x in [("Madp",84),("Madn",110)]:
        if name in g.rows:
            g.part(name,x,32,"L")
            g.stub(name+".g")
            sign = 1 if name == "Madp" else -1
            terminal(g,name+".s",dy=-8*sign)
            terminal(g,name+".d",dy=8*sign)


def bank(g, ptype):
    rail, fixed, control, res, common, pair, aux, divs = (
        ("VDD","M11","M64","Rtailp","net11",("M12","M13"),"MPbal",("Rbal0","Rbal1"))
        if ptype else ("VSS","M72","M65","Rtailn","ntail",("M70","M71"),"MNbal",("Rbal2","Rbal3"))
    )
    def y(pos):
        return pos if ptype else 82-pos
    step=1 if ptype else -1
    for name,x,face in [(fixed,19,"L"),(control,49,"R")]:
        g.part(name,x,y(11),face)
        g.stub(name+".g")
    g.rail(rail,y(1),fixed+".s "+control+".s")
    joint=g.net(fixed+".d")
    g.line(joint,fixed+".d",(19,y(22)),(49,y(22)),control+".d")
    g.mark(joint,45,y(22))
    g.part(res,34,y(29),"L" if ptype else "D")
    g.line(joint,(34,y(22)),res+".p")
    g.line(common,res+".n",(34,y(39)))
    for name,x,f in [(pair[0],8,"L"),(aux,34,"L"),(pair[1],60,"R")]:
        g.part(name,x,y(49),f)
        g.line(common,(x,y(39)),name+".s")
        g.stub(name+".g")
    g.line(common,(8,y(39)),(60,y(39)))
    g.mark(common,39,y(39))
    g.line(g.net(aux+".d"),aux+".d",(34,y(66)))
    for name,x,k in [(divs[0],20,0),(divs[1],48,1)]:
        g.part(name,x,y(66),"HR" if k==0 else "H")
        side=8 if k==0 else 60
        g.line(g.net(aux+".d"),(34,y(66)),name+".p")
        signal=g.net(name+".n")
        g.line(signal,name+".n",(side,y(66)),pair[k]+".d")
        g.mark(signal,side,y(66),dy=2*step)


def fold(g):
    for x, devices, facing in [(10,("M7","M5","M1","M9"),"L"),(53,("M6","M4","M10","M8"),"R")]:
        for name,y in zip(devices,(10,28,51,71)):
            g.part(name,x,y,facing)
            g.stub(name+".g")
        top, pc, nc, bot=devices
        for path in [(top+".d",pc+".s"),(pc+".d",nc+".d"),(nc+".s",bot+".d")]:
            g.chain(" ".join(path))
        for name,y in [(top,19),(pc,39),(bot,61)]:
            g.mark(g.net(name+".d"),x,y)
    g.rail("VDD",1,"M7.s M6.s")
    g.rail("VSS",81,"M9.s M8.s")


def output(g):
    columns=[("VOP","M44","M36","Moqn0","VON1","Rxs"),("VON","M43","M42","Moqn1","VOP1","Rxt")]
    for i,(out,p,n,q,gate,r) in enumerate(columns):
        x=13+i*60
        for name,y in [(p,21),(n,54)]:
            g.part(name,x,y,"L")
        g.part(q,x+17,54,"R")
        g.stub(q+".g")
        g.chain(p+".d "+n+".d")
        g.line(out,(x,38),(x+17,38),q+".d")
        g.mark(out,x,38)
        g.line(gate,p+".g",(x-8,21),(x-8,54),n+".g")
        g.mark(gate,x-8,31,"end",-.5,-.4)
        g.part(r,x,79,"H")
        g.stub(r+".p")
        g.stub(r+".n")
    if "M44.b" in g.pins:
        for m in ("M44","M43"):
            g.body(m)
    g.part("Rshare",43,5,"L")
    terminal(g,"Rshare.p",dy=-6)
    g.line("spair","Rshare.n",(43,13))
    g.line("spair","M44.s",(13,13),(73,13),"M43.s")
    g.mark("spair",25,13,dy=-.8)
    g.rail("VSS",64,"M36.s Moqn0.s M42.s Moqn1.s")


def cmfb(g):
    for name,x,y,f in [("R0",7,20,"L"),("R1",7,49,"L"),("Cf0",22,20,"L"),("Cf1",22,49,"D"),
                        ("M62",57,12,"R"),("M63",90,12,"L"),("M46",57,37,"L"),("M45",90,37,"R"),
                        ("M59",72,61,"L")]:
        g.part(name,x,y,f)
    for out,r,c,y,rpin in [("VOP","R0","Cf0",10,"p"),("VON","R1","Cf1",58,"n")]:
        g.line(out,r+"."+rpin,(7,y),(22,y),c+".p")
        g.mark(out,14,y)
    g.chain("R0.n R1.p")
    g.chain("Cf0.n Cf1.n")
    g.line("VOC",(7,35),(22,35))
    g.mark("VOC",15,35)
    g.rail("VDD",1,"M62.s M63.s")
    g.chain("M62.d M46.d")
    g.chain("M63.d M45.d")
    g.chain("M62.g M63.g")
    g.diode("M62")
    for n in ("M46","M45","M59"):
        g.stub(n+".g")
    if "Rse45" in g.rows:
        for dev,x,shift in [("M46",57,-13),("M45",90,13)]:
            r,c="Rse"+dev[1:],"Cse"+dev[1:]
            g.part(r,x,48,"L")
            g.part(c,x+shift,48,"L")
            g.chain(dev+".s "+r+".p")
            up=g.net(r+".p")
            g.line(up,(x,42),(x+shift,42),c+".p")
            g.line("net23",r+".n",(x,55),(x+shift,55),c+".n")
        g.line("net23",(57,55),(90,55))
        g.line("net23",(72,55),"M59.d")
    else:
        g.line("net23","M46.s",(57,49),(90,49),"M45.s")
        g.line("net23",(72,49),"M59.d")
    terminal(g,"M59.s",dy=6)
    g.mark("VCMFB",90,25)


def compensation(g):
    branches=[("C"+str(i),"Rz"+str(i)) for i in (0,2,4,5,6,7) if "C"+str(i) in g.rows]
    branches.extend([("Cservo","Rservo"),("Cphase","Rphase")])
    for i,(cap,r) in enumerate(branches):
        y=9+12*i
        g.part(cap,22,y,"H")
        g.part(r,40,y,"H")
        g.stub(cap+".p")
        g.chain(cap+".n "+r+".p")
        g.stub(r+".n")
    share_y=9+12*len(branches)
    g.part("Cshare",22,share_y,"H")
    g.stub("Cshare.p")
    if "Rfeed" in g.rows:
        g.part("Rfeed",40,share_y,"H")
        g.chain("Cshare.n Rfeed.p")
        g.stub("Rfeed.n")
    else:
        g.stub("Cshare.n")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    parser.add_argument("--rnl", default="rnl")
    args=parser.parse_args()
    args.dest.mkdir(parents=True,exist_ok=True)
    records=(ROUND/"netlists/ota.cir").read_text().splitlines()
    rows={s.split()[0]:s.split() for s in records if s.startswith(("M","R","C","I"))}
    ports=next(s.split()[2:] for s in records if s.startswith(".subckt OTA "))
    panels=[]
    for key,func,x,y,caption in [
        ("bias",bias,0,0,"Bias generator and half-supply reference"),
        ("p",lambda g:bank(g,True),130,0,"PMOS input and parallel PMOS tails"),
        ("fold",fold,211,0,"Folded cascodes"),
        ("n",lambda g:bank(g,False),287,0,"NMOS input and parallel NMOS tails"),
        ("cm",cmfb,0,106,"Output average and the global error amplifier"),
        ("out",output,141,106,"Pseudo-differential output branches"),
        ("rc",compensation,284,106,"Differential and common-mode compensation")]:
        panel=Panel(rows,key)
        func(panel)
        panels.append((panel,x,y,caption))
    names=[n for panel,*_ in panels for n in panel.parts]
    assert len(names)==len(set(names)) and set(names)==set(rows),set(rows)-set(names)
    path=args.dest/"ota.sp"
    path.write_text(emit(panels,rows,"OTA",ports))
    subprocess.run([args.rnl,"check",str(path)],check=True)
    subprocess.run([args.rnl,"render",str(path),"-o",str(args.dest)],check=True)
    (args.dest/"ota.OTA.svg").replace(args.dest/"ota.svg")

if __name__=="__main__":
    main()
