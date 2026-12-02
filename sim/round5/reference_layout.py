"""Reference-figure floorplan. Coordinates are in RNL grid units, y increases down the page."""
# A chain connects adjacent device terminals. A line ending at a named stub
# continues on the same electrical net elsewhere on the drawing.


def bias(g):
    for name,x,y,face in [
        ("M14",10,9,"R"),("M16",10,26,"R"),("R8",10,45,"L"),("M19",10,67,"R"),("M18",10,85,"R"),
        ("M17",37,9,"L"),("M25",37,30,"R"),("M20",37,41,"R"),("M21",37,52,"R"),
        ("M26",37,63,"R"),("M27",37,74,"R"),("M28",37,85,"R"),
        ("M31",66,8,"R"),("M30",66,19,"R"),("M24",66,30,"R"),("M23",66,41,"R"),
        ("M22",66,52,"R"),("M32",66,63,"R"),("M29",66,85,"L"),("R2",92,39,"L"),("R3",92,59,"L")]:
        g.part(name,x,y,face)
    g.rail("VDD",0,"M14.s M17.s M31.s R2.p")
    g.rail("VSS",95,"M18.s M28.s M29.s R3.n")
    g.chain("M14.d M16.s");g.chain("M16.d R8.p");g.chain("R8.n M19.d");g.chain("M19.s M18.d")
    g.line("VBP1",(10,34),(22,34),(22,9));g.line("VBP1","M14.g","M17.g")
    g.mark("VBP1",22,19)
    g.line("VBN1",(10,56),(23,56),(23,85),"M18.g");g.mark("VBN1",23,75)
    g.stub("M16.g");g.stub("M19.g");g.stub("M29.g")
    for a,b in zip("M17 M25 M20 M21 M26 M27".split(),"M25 M20 M21 M26 M27 M28".split()):
        g.chain(f"{a}.{'d' if a=='M17' else 's'} {b}.d")
    g.line("VBN2",(37,22),(47,22),(47,85));g.mark("VBN2",47,23)
    for n in "M25 M20 M21 M26 M27 M28".split():g.gate_bus(n,47)
    for a,b in zip("M31 M30 M24 M23 M22".split(),"M30 M24 M23 M22 M32".split()):g.chain(f"{a}.d {b}.s")
    g.chain("M32.d M29.d")
    g.line("VBP2",(66,74),(77,74),(77,8));g.mark("VBP2",77,74)
    for n in "M31 M30 M24 M23 M22 M32".split():g.gate_bus(n,77)
    g.body("M24")
    g.chain("R2.n R3.p");g.mark("VOCREF",92,50)


def folded(g):
    for name,x,y,f in [
        ("M64",8,10,"L"),("M11",30,10,"R"),("M13",12,33,"L"),("M12",50,33,"R"),
        ("M7",79,10,"R"),("M5",79,33,"R"),("M1",79,61,"R"),("M9",79,82,"R"),
        ("M6",112,10,"L"),("M4",112,33,"L"),("M10",112,61,"L"),("M8",112,82,"L"),
        ("C4",86,23,"H"),("Rz4",95,23,"H"),("C5",119,23,"H"),("Rz5",128,23,"H")]:
        g.part(name,x,y,f)
    g.rail("VDD",0,"M64.s M11.s M7.s M6.s");g.rail("VSS",91,"M9.s M8.s")
    g.line("net11","M64.d",(8,21),(50,21),"M12.s")
    g.line("net11","M11.d",(30,21));g.line("net11","M13.s",(12,21))
    for n in ("M64","M11","M13","M12"):g.stub(n+".g")
    for a,b,c,d,n,co,rz in [("M7","M5","M1","M9","VON1","C4","Rz4"),
                                ("M6","M4","M10","M8","VOP1","C5","Rz5")]:
        x=g.parts[a][0]
        g.chain(f"{a}.d {b}.s");g.chain(f"{b}.d {c}.d");g.chain(f"{c}.s {d}.d")
        g.mark(n,x,47)
        g.line(g.net(co+".p"),(x,23),co+".p");g.chain(co+".n "+rz+".p");g.stub(rz+".n")
    for a,b in [("M7","M6"),("M5","M4"),("M1","M10"),("M9","M8")]:
        g.chain(a+".g "+b+".g");g.mark(g.net(a+".g"),96,g.parts[a][1])
    g.line("net1","M12.d",(50,71),(79,71))
    g.line("net3","M13.d",(12,76),(112,76))


def driver(g):
    for n,x,y,f in [("M48",10,11,"L"),("M3",10,36,"R"),("M15",10,56,"R"),
                       ("M0",39,18,"L"),("M2",39,40,"L"),("M49",39,67,"L")]:g.part(n,x,y,f)
    g.rail("VDD",2,"M48.s M0.s");g.rail("VSS",77,"M15.s M49.s")
    g.chain("M48.d M3.d");g.chain("M3.s M15.d");g.chain("M0.d M2.s");g.chain("M2.d M49.d")
    for n in ("M0","M2","M3","M15"):g.diode(n)
    g.body("M2")
    g.stub("M48.g");g.stub("M49.g")
    g.mark("VBIAS2",10,22);g.mark("VBIAS1",39,54)


def output(g):
    for delta,parts in [(0,("M54","M33","M34","M55","M44","M36","C0","Rz0","C1","Rz1")),
                        (65,("M58","M41","M40","M57","M43","M42","C2","Rz2","C3","Rz3"))]:
        up,p,n,down,po,no,c0,r0,c1,r1=parts
        for name,x,y,f in [(up,18,9,"L"),(p,12,33,"L"),(n,23,43,"R"),(down,18,71,"L"),
                (po,52,21,"L"),(no,52,59,"L"),(c0,35,28,"H"),(r0,44,28,"H"),
                (c1,35,52,"H"),(r1,44,52,"H")]:g.part(name,x+delta,y,f)
        level=g.net(up+".d");bottom=g.net(down+".d");out=g.net(po+".d")
        def point(x,y):return (x+delta,y)
        g.line(level,up+".d",point(18,21));g.line(level,point(12,21),po+".g")
        for pin,x in [(p+".s",12),(n+".d",23)]:g.line(level,point(x,21),pin)
        g.line(bottom,point(12,59),no+".g");g.line(bottom,point(18,59),down+".d")
        for pin,x in [(p+".d",12),(n+".s",23)]:g.line(bottom,pin,point(x,59))
        g.chain(po+".d "+no+".d")
        g.mark(level,*point(18,16));g.mark(bottom,*point(18,64));g.mark(out,*point(52,39))
        for cap,r,y,targ in [(c0,r0,28,21),(c1,r1,52,59)]:
            g.line(g.net(cap+".p"),point(31,targ),point(31,y),cap+".p")
            g.chain(cap+".n "+r+".p");g.line(out,r+".n",point(52,y))
        for m in [up,p,n,down]:g.stub(m+".g")
        g.body(p)
    g.rail("VDD",0,"M54.s M44.s M58.s M43.s")
    g.rail("VSS",80,"M55.s M36.s M57.s M42.s")


def common(g):
    for name,x,y,f in [("R0",6,28,"L"),("R1",6,55,"L"),("Cf0",20,28,"L"),("Cf1",20,55,"D"),
                        ("Rc",32,55,"L"),("Cc",32,71,"L"),("M63",54,12,"L"),("M62",84,12,"R"),
                        ("M45",54,44,"L"),("M46",84,44,"R"),("M59",69,70,"L")]:g.part(name,x,y,f)
    g.rail("VDD",3,"M63.s M62.s");g.rail("VSS",81,"Cc.n M59.s")
    g.chain("M63.d M45.d");g.chain("M62.d M46.d");g.diode("M63");g.diode("M62")
    g.mark("VCMFB",54,29);g.stub("M46.g");g.stub("M59.g")
    g.line("net23","M45.s",(54,58),(84,58),"M46.s");g.line("net23",(69,58),"M59.d")
    g.chain("R0.n R1.p");g.chain("Cf0.n Cf1.n")
    g.line("VOP","R0.p",(6,17),(20,17),"Cf0.p");g.mark("VOP",12,17)
    g.line("VON","R1.n",(6,64),(20,64),"Cf1.p");g.mark("VON",12,64)
    g.line("VOC",(6,41),(39,41),(39,44),"M45.g");g.mark("VOC",28,41)
    g.line("VOC",(32,41),"Rc.p");g.chain("Rc.n Cc.p")


def input_shift(g):
    for name,x,y,f in [("M65",15,10,"L"),("M66",46,10,"R"),("M67",15,38,"R"),
                        ("M68",46,38,"L"),("Ctrack",64,28,"HR"),("Rtrack",64,49,"H")]:g.part(name,x,y,f)
    g.rail("VDD",1,"M65.d M66.d");g.rail("VSS",57,"M67.s M68.s")
    g.chain("M65.s M67.d");g.chain("M66.s M68.d");g.stub("M65.g");g.stub("M66.g")
    g.mark("vi_lo_p",15,24);g.mark("vi_lo_n",46,24)
    g.chain("M67.g M68.g");g.mark("vtrack",30,38)
    g.line("vtrack",(30,38),(30,49),"Rtrack.p")
    g.line("vtrack",(57,49),(57,28),"Ctrack.n")
    g.stub("Ctrack.p");g.stub("Rtrack.n")
