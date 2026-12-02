"""Emit a hand-wired RNL sheet and check its visible nets."""
from collections import defaultdict

HEADER = '* @RNL(type="header") { @VERSION("0.4"); @USE-PACKAGE(name="rnl-std-all", version="0.4"); }'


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
            if r[4] != ("VDD" if sign==1 else "VSS"):
                offsets["b"]=(0,0)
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

    def geometry(self, ports):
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
                             for name,row in self.rows.items()) or net in ports
                if (external or not localpins<=component) and not tags&component:
                    raise ValueError(("unnamed wire island",self.key,net,component))
                assert localpins&component,(self.key,net,"wire without pin")
            drawn.append((net,sorted(edges),graph))
        assert {n for _,n in self.pins.values()}<=self.segments.keys()
        return drawn


def emit(panels, rows, title, ports):
    circuit=["* 180 nm OTA. Hand-wired transistor schematic (RNL 0.4).",HEADER,
             ".subckt "+title+" "+" ".join(ports)]
    circuit+=[" ".join(rows[n]) for g, _, _, _ in panels for n in g.parts]
    r=[f"&{p} @REMOVE-FROM $PORT_FILL_SET;" for p in ports]
    for g, ox, oy, caption in panels:
        def coord(x,y):return f"({x+ox:g},{-y-oy:g})"
        if caption:
            r.append(f'{coord(0,-7)} @TEXT("{caption}",size=2.2,halign="start");')
        for n,(x,y,face) in g.parts.items():
            if n.startswith('M'):
                sym=('PMOS' if rows[n][5]=='pch' else 'NMOS')+('_4TERM' if n+'.b' in g.pins else '')
                r.append(f'#{n} @SET-SYMBOL ${sym};')
            orient={"L":"R0","R":"MY","H":"R90","HR":"R270","D":"R180"}[face]
            r.append(f'#{n} @PLACE{coord(x,y)} => @ORIENT("{orient}");')
        for net,edges,graph in g.geometry(ports):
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
