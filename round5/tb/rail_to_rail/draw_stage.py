"""Draw the complementary signal paths of stage one using the actual instance lines."""
import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import reference_drawing as drawing


def input_bank(g, pmos):
    names = ("M12","MPbal0","MPbal1","M13") if pmos else ("M70","MNbal0","MNbal1","M71")
    tail = "M11" if pmos else "M72"
    rail = "VDD" if pmos else "VSS"
    # The mirrored banks flank the folded cascodes. Each balanced leg is next to its signal leg.
    xs = [8,27,51,70] if pmos else [157,176,200,219]
    y, ty, sy, dy, ry = (30,8,18,41,0) if pmos else (54,76,66,43,84)
    xt = (xs[0]+xs[-1])/2
    g.part(tail,xt,ty,"L")
    g.line(rail,tail+".s",(xt,ry))
    g.stub(tail+".g")
    n = g.net(tail+".d")
    g.line(n,tail+".d",(xt,sy))
    g.line(n,(xs[0],sy),(xs[-1],sy))
    for name,x,face in zip(names,xs,("L","R","L","R")):
        g.part(name,x,y,face)
        g.line(n,(x,sy),name+".s")
        g.stub(name+".g")
    for idx in (0,2):
        a,b=names[idx:idx+2]
        left,right=xs[idx:idx+2]
        n=g.net(a+".d")
        g.line(n,a+".d",(left,dy),(right,dy),b+".d")


def folding(g):
    for x, devices,face in [(91,("M7","M5","M1","M9","M64"),"L"),
                            (133,("M6","M4","M10","M8","M65"),"R")]:
        a,b,c,d,ctrl=devices
        side = 1 if x==91 else -1
        for name,y in zip((a,b,c,d),(10,32,52,74)):
            g.part(name,x,y,face)
            g.stub(name+".g")
        g.part(ctrl,x+side*13,10, "R" if side==1 else "L")
        g.stub(ctrl+".g")
        g.chain(a+".d "+b+".s")
        g.chain(b+".d "+c+".d")
        g.chain(c+".s "+d+".d")
        g.line(g.net(b+".s"),ctrl+".d",(x+side*13,22),(x,22))
        g.mark(g.net(b+".s"),x,27,"end" if side==1 else "start",-1 if side==1 else 1,-.7)
        g.mark(g.net(c+".s"),x,58,"end" if side==1 else "start",-1 if side==1 else 1,-.7)
        g.mark(g.net(b+".d"),x,42,"end" if side==1 else "start",-1 if side==1 else 1,-.7)
    g.rail("VDD",0,"M7.s M64.s M65.s M6.s")
    g.rail("VSS",84,"M9.s M8.s")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("dest",type=Path)
    p.add_argument("--rnl",default="rnl")
    args=p.parse_args()
    rows={line.split()[0]:line.split() for line in (HERE.parents[1]/"netlists/rail_to_rail/ota.cir").read_text().splitlines()
          if line.startswith(("M","R","C"))}
    diagram=drawing.Panel(rows,"signal")
    input_bank(diagram,True)
    folding(diagram)
    input_bank(diagram,False)
    diagram.line("VDD",(39,0),(91,0))
    diagram.line("VSS",(133,84),(188,84))
    for net, x, start, turn, fold in [
        ("net1",17,41,62,91), ("net3",61,41,69,133),
        ("net8",166,43,19,91), ("net9",209,43,25,133)
    ]:
        diagram.line(net,(x,start),(x,turn),(fold,turn))
    nets={pin[1] for pin in diagram.pins.values()}
    external={n for k,r in rows.items() if k not in diagram.parts for n in r[1:5 if k.startswith("M") else 3]}
    # The extracted view exports each net that connects to a device on another sheet.
    drawing.TOP[:]=sorted((nets&external)|{"VIP","VIN","VDD","VSS"})
    source=drawing.emit([diagram],rows,title="FoldedInput",offset=(0,0))
    dest=args.dest
    dest.mkdir(parents=True,exist_ok=True)
    source_dir = dest
    if dest.resolve() == HERE.parents[1] / "schematics/rail_to_rail":
        source_dir = HERE.parents[1] / "netlists/rail_to_rail"
    path=source_dir/"stage1.sp"
    path.write_text(source)
    subprocess.run([args.rnl,"check",str(path)],check=True)
    subprocess.run([args.rnl,"render",str(path),"-o",str(dest)],check=True)
    (dest/"stage1.FoldedInput.svg").replace(dest/"stage1.svg")


if __name__=="__main__":
    main()
