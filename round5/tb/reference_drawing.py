"""Build a hand-wired flat RNL figure from the simulated netlist and check its visible nets."""
import argparse
from collections import defaultdict
from pathlib import Path
import subprocess

import reference_layout as layout

TOP = "VDD VIN VIP VON VOP VSS".split()
PANELS = {
    "bias": ("第一级偏置", (0, 0), layout.bias),
    "folded": ("第一级放大", (114, 0), layout.folded),
    "driver": ("第二级偏置", (0, 110), layout.driver),
    "output": ("第二级放大", (55, 110), layout.output),
    "common": ("共模反馈", (189, 110), layout.common),
    "input_shift": ("180 nm 输入电平移位", (0, 208), layout.input_shift),
}
HEADER = '* @RNL(type="header") { @VERSION("0.4"); @USE-PACKAGE(name="rnl-std-all", version="0.4"); }'
BULK = {"M2", "M24", "M33", "M41"}
NS = "http://www.w3.org/2000/svg"
FILES = {"bias":"cascode_bias", "folded":"folded_stage", "driver":"driver_bias",
         "output":"push_pull", "common":"cm_feedback", "input_shift":"input_shift"}


def on(point, edge):
    (x,y),(xx,yy)=edge
    return (min(x,xx)<=point[0]<=max(x,xx) and min(y,yy)<=point[1]<=max(y,yy))


class Panel:
    def __init__(self, rows, key):
        self.rows=rows
        self.key=key
        self.parts={}
        self.pins={}
        self.segments=defaultdict(list)
        self.labels=[]

    def part(self, name,x,y,face):
        r=self.rows[name]
        assert name not in self.parts
        self.parts[name]=(x,y,face)
        if name.startswith("M"):
            sign=1 if r[5]=="pch" else -1
            offsets={"d":(0,2*sign),"g":(3 if face=="R" else -3,0),"s":(0,-2*sign)}
            if name in BULK:
                offsets["b"]=(0,0)
            else:
                assert r[4]==("VDD" if sign==1 else "VSS")
        else:
            dx,dy={"H":(-2,0),"HR":(2,0),"L":(0,-2),"D":(0,2)}[face]
            offsets={"p":(dx,dy),"n":(-dx,-dy)}
        for i,(pin,(dx,dy)) in enumerate(offsets.items()):
            self.pins[name+"."+pin]=((x+dx,y+dy),r[i+1])

    def net(self,pin):return self.pins[pin][1]

    def line(self,net,*path):
        points=[]
        for p in path:
            if isinstance(p,str):
                xy,n=self.pins[p]
                if n!=net:raise ValueError((self.key,p,n,net))
                points.append(xy)
            else:points.append(p)
        for a,b in zip(points,points[1:]):
            if a==b:continue
            if a[0]!=b[0] and a[1]!=b[1]:raise ValueError(("diagonal",self.key,net,a,b))
            self.segments[net].append(tuple(sorted((a,b))))

    def chain(self,pins):
        a,b=pins.split();self.line(self.net(a),a,b)

    def mark(self,net,x,y,align="start",dx=.8,dy=-.65):
        self.labels.append((net,(x,y),align,dx,dy))

    def rail(self,net,y,pins):
        xs=[]
        for pin in pins.split():
            x=self.pins[pin][0][0];xs.append(x);self.line(net,pin,(x,y))
        self.line(net,(min(xs),y),(max(xs),y))
        self.mark(net,(min(xs)+max(xs))/2,y,"middle",0,-.6)

    def stub(self,pin):
        n=self.net(pin);(x,y),_=self.pins[pin]
        cx,cy,_=self.parts[pin.split('.')[0]]
        direction=1 if x>cx else -1
        end=(x+direction*1.8,y)
        self.line(n,pin,end)
        self.mark(n,*end,"start" if direction>0 else "end",direction*.25,.25)

    def gate_bus(self,n,x):
        self.line(self.net(n+".g"),n+".g",(x,self.parts[n][1]))

    def diode(self,n):
        x,y,f=self.parts[n];side=1 if f=="R" else -1
        px,py=self.pins[n+".d"][0];j=y+(4 if py>y else -4)
        self.line(self.net(n+".g"),n+".g",(x+side*4.5,y),(x+side*4.5,j),(x,j))

    def body(self,n):
        x,y,f=self.parts[n];side=-1 if f=="R" else 1
        self.line(self.net(n+".b"),n+".b",(x+side*3.7,y),(x+side*3.7,y-3.5),(x,y-3.5))

    def geometry(self):
        """Split each conductor at every intended electrical junction and check all pin coverage."""
        pins={xy:(pin,net) for pin,(xy,net) in self.pins.items()}
        if len(pins)!=len(self.pins):raise ValueError("coincident terminals")
        drawn=[]
        for net,segs in self.segments.items():
            vertices={p for edge in segs for p in edge}|{p for p,(pin,n) in pins.items() if n==net}
            tags={p for n,p,*_ in self.labels if n==net};vertices|=tags
            for a,b in segs:
                if a[0]!=b[0]:continue
                for c,d in segs:
                    cross=(a[0],c[1])
                    if c[1]==d[1] and on(cross,(a,b)) and on(cross,(c,d)):vertices.add(cross)
            edges=set()
            for a,b in segs:
                visit=sorted(p for p in vertices if on(p,(a,b)))
                edges.update(zip(visit,visit[1:]))
            graph=defaultdict(set)
            for a,b in edges:graph[a].add(b);graph[b].add(a)
            assert tags<=graph.keys(),(self.key,net,tags-graph.keys())
            localpins={p for p,(pin,n) in pins.items() if n==net}
            assert localpins<=graph.keys(),(self.key,net,localpins-graph.keys())
            unseen=set(graph)
            while unseen:
                frontier=[next(iter(unseen))];component=set()
                while frontier:
                    v=frontier.pop()
                    if v in component:continue
                    component.add(v);frontier.extend(graph[v]-component)
                unseen-=component
                external=any(name not in self.parts and net in row[1:(5 if name.startswith("M") else 3)]
                             for name,row in self.rows.items()) or net in TOP
                if (external or not localpins<=component) and not tags&component:
                    raise ValueError(("unnamed wire island",self.key,net,component))
                assert localpins&component,(self.key,net,"wire without pin")
            drawn.append((net,sorted(edges),graph))
        assert {n for _,n in self.pins.values()}<=self.segments.keys()
        return drawn


def emit(panels,rows,title="OTA", offset=None):
    names=[n for g in panels for n in g.parts]
    circuit=["* 180 nm OTA. Hand-wired transistor schematic (RNL 0.4).",HEADER,
             ".subckt "+title+" "+" ".join(TOP)]
    circuit+=[" ".join(rows[n]) for n in names]
    r=[f"&{p} @REMOVE-FROM $PORT_FILL_SET;" for p in TOP]
    for g in panels:
        ox,oy=PANELS[g.key][1] if offset is None else offset
        def coord(x,y):return f"({x+ox:g},{-y-oy:g})"
        if len(panels)>1:
            r.append(f'{coord(1,-6)} @TEXT("{PANELS[g.key][0]}",size=2,halign="start");')
        for n,(x,y,face) in g.parts.items():
            if n.startswith('M'):
                sym=('PMOS' if rows[n][5]=='pch' else 'NMOS')+('_4TERM' if n in BULK else '')
                r.append(f'#{n} @SET-SYMBOL ${sym};')
            orient={"L":"R0","R":"MY","H":"R90","HR":"R270","D":"R180"}[face]
            r.append(f'#{n} @PLACE{coord(x,y)} => @ORIENT("{orient}");')
        for net,edges,graph in g.geometry():
            pin_names={xy:"#"+p.replace(".","::") for p,(xy,n) in g.pins.items() if n==net}
            ids={}
            for i,(xy,neighbors) in enumerate(sorted(graph.items())):
                ids[xy]=pin_names.get(xy,f"%{g.key}_{net}_{i}")
                if xy not in pin_names:r.append(f"{ids[xy]} = {coord(*xy)};")
                if len(neighbors)+(xy in pin_names)>=3:
                    r.append(f"$JUNCTION @ATTACH {ids[xy]} => @PLACE{coord(*xy)};")
            for a,b in edges:
                r.append(f'&{net} @WIRE(mode="straight") {{{ids[a]} {ids[b]}}};')
        for net,(x,y),align,dx,dy in g.labels:
            r.append(f'{coord(x+dx,y+dy)} @TEXT("{net}",size=1.05,halign="{align}");')
    return "\n".join(circuit+["* @RNL {"]+["*   "+x for x in r]+["* }",".ends "+title,".end",""])


def build(design, dest, work, rnl, *, source_dir=None):
    dut=design if design.is_file() else design/"netlists/ota.cir"
    rows={s[0]:s for l in dut.read_text().splitlines() if l[:1] in ("M","R","C") for s in [l.split()]}
    panels=[]
    for k,(_,_,fn) in PANELS.items():
        g=Panel(rows,k);fn(g);panels.append(g)
    ids=[n for g in panels for n in g.parts]
    assert len(ids)==len(set(ids))==len(rows) and set(rows)==set(ids)
    dest.mkdir(parents=True,exist_ok=True);work.mkdir(parents=True,exist_ok=True)
    def render(name,source):
        path=work/(name+".sp");path.write_text(source)
        checked=subprocess.run([rnl,"check",str(path)],capture_output=True,text=True)
        log=checked.stdout+checked.stderr
        (work/(name+".log")).write_text(log)
        if checked.returncode or "0 errors, 0 violations, 0 warnings" not in log:
            raise RuntimeError(f"RNL check failed for {path}: {log}")
        subprocess.run([rnl,"render",str(path),"-o",str(work/"render")],capture_output=True,check=True)
        return (work/"render"/(name+".OTA.svg")).read_bytes()
    source=emit(panels,rows)
    if source_dir is None:
        source_dir = dest
        if dut.parent.name == "netlists" and dest.resolve() == dut.resolve().parent.parent / "schematics":
            source_dir = dut.parent
    source_dir.mkdir(parents=True, exist_ok=True)
    (source_dir / "ota.sp").write_text(source)
    (dest/"ota.svg").write_bytes(render("ota",source))
    for g in panels:
        (dest/(FILES[g.key]+".svg")).write_bytes(render(g.key,emit([g],rows,offset=(0,0))))
    return panels,rows


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("design","dest","work"):p.add_argument(k,type=Path)
    p.add_argument("--rnl",default="rnl")
    args=p.parse_args()
    build(args.design,args.dest,args.work,args.rnl)
