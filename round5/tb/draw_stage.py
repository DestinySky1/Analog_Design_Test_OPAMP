"""Draw the two stages and complete OTA from their simulation device records."""
import argparse
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
import drawing
import stage_layout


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


def first_stage(rows):
    diagram=drawing.Panel(rows,"signal")
    input_bank(diagram,True)
    folding(diagram)
    input_bank(diagram,False)
    diagram.line("VDD",(39,0),(91,0))
    diagram.line("VSS",(133,84),(188,84))
    for net, x, start, turn, fold in [
        ("net1",17,41,62,91), ("net3",61,41,69,133),
        ("net8",166,43,19,104), ("net9",209,43,25,133)
    ]:
        diagram.line(net,(x,start),(x,turn),(fold,turn))
    return diagram


def draw(dest, rnl, filename, title, panels, rows, top_ports):
    selected = [n for g, _, _, _ in panels for n in g.parts]
    assert len(selected) == len(set(selected)), "Repeated schematic instance"
    if filename == "ota":
        assert set(selected) == rows.keys(), rows.keys() - set(selected)
        ports = top_ports
    else:
        # A stage exports every net shared with the remainder of the DUT and its top pins.
        def nets(names):
            return {node for n in names for node in rows[n][1:5 if n.startswith("M") else 3]}
        ports = sorted(nets(selected) & (nets(rows.keys() - set(selected)) | set(top_ports)))
    path = dest / (filename + ".sp")
    path.write_text(drawing.emit(panels, rows, title, ports))
    subprocess.run([rnl, "check", str(path)], check=True)
    subprocess.run([rnl, "render", str(path), "-o", str(dest)], check=True)
    (dest / f"{filename}.{title}.svg").replace(dest / (filename + ".svg"))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dest", type=Path)
    p.add_argument("--rnl", default="rnl")
    args = p.parse_args()
    source = (HERE.parent / "netlists/ota.cir").read_text().splitlines()
    rows = {line.split()[0]: line.split() for line in source if line.startswith(("M", "R", "C"))}
    top_ports = next(line.split()[2:] for line in source if line.startswith(".subckt OTA "))
    first = first_stage(rows)
    bias = drawing.Panel(rows, "bias")
    stage_layout.bias(bias)
    local = drawing.Panel(rows, "local")
    stage_layout.common_mode(local, True)
    driver = drawing.Panel(rows, "driver")
    stage_layout.driver(driver)
    output = drawing.Panel(rows, "output")
    stage_layout.output(output)
    servo = drawing.Panel(rows, "servo")
    stage_layout.common_mode(servo, False)
    driver_label = "Second-stage bias"
    output_label = "Class-AB output  |  VON1 to VOP, VOP1 to VON"
    servo_label = "Output CMFB  |  VOC to VCMFB"
    second = [(output, 5, 0, output_label),
              (driver, 0, 111, driver_label), (servo, 64, 111, servo_label)]
    full = [(bias, 0, 0, "Bias and VOCREF divider"),
            (first, 115, 0, "Complementary folded inputs  |  VIP, VIN to VON1, VOP1"),
            (local, 359, 0, "First-stage CMFB  |  vx to vxa to M64/M65"),
            (driver, 0, 118, driver_label), (output, 115, 118, output_label),
            (servo, 359, 118, servo_label)]
    args.dest.mkdir(parents=True, exist_ok=True)
    draw(args.dest, args.rnl, "stage1", "FoldedInput", [(first,0,0,"")], rows, top_ports)
    draw(args.dest, args.rnl, "stage2", "OutputStage", second, rows, top_ports)
    draw(args.dest, args.rnl, "ota", "OTA", full, rows, top_ports)


if __name__ == "__main__":
    main()
