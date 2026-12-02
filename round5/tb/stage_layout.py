"""Reference-figure floorplan. Coordinates are in RNL grid units, y increases down the page."""

# A chain connects adjacent device terminals. A line ending at a named stub
# continues on the same electrical net elsewhere on the drawing.


def bias(g):
    for name, x, y, face in [
        ("M14", 10, 9, "R"),
        ("M16", 10, 26, "R"),
        ("R8", 10, 45, "L"),
        ("M19", 10, 67, "R"),
        ("M18", 10, 85, "R"),
        ("M17", 37, 9, "L"),
        ("M25", 37, 30, "R"),
        ("M20", 37, 41, "R"),
        ("M21", 37, 52, "R"),
        ("M26", 37, 63, "R"),
        ("M27", 37, 74, "R"),
        ("M28", 37, 85, "R"),
        ("M31", 66, 8, "R"),
        ("M30", 66, 19, "R"),
        ("M24", 66, 30, "R"),
        ("M23", 66, 41, "R"),
        ("M22", 66, 52, "R"),
        ("M32", 66, 63, "R"),
        ("M29", 66, 85, "L"),
        ("R2", 92, 39, "L"),
        ("R3", 92, 59, "L"),
    ]:
        g.part(name, x, y, face)
    g.rail("VDD", 0, "M14.s M17.s M31.s R2.p")
    g.rail("VSS", 95, "M18.s M28.s M29.s R3.n")
    g.chain("M14.d M16.s")
    g.chain("M16.d R8.p")
    g.chain("R8.n M19.d")
    g.chain("M19.s M18.d")
    g.line("VBP1", (10, 34), (22, 34), (22, 9))
    g.line("VBP1", "M14.g", "M17.g")
    g.mark("VBP1", 22, 19)
    g.line("VBN1", (10, 56), (23, 56), (23, 85), "M18.g")
    g.mark("VBN1", 23, 75)
    g.stub("M16.g")
    g.stub("M19.g")
    g.stub("M29.g")
    for a, b in zip("M17 M25 M20 M21 M26 M27".split(), "M25 M20 M21 M26 M27 M28".split()):
        g.chain(f"{a}.{'d' if a=='M17' else 's'} {b}.d")
    g.line("VBN2", (37, 22), (47, 22), (47, 85))
    g.mark("VBN2", 47, 23)
    for n in "M25 M20 M21 M26 M27 M28".split():
        g.gate_bus(n, 47)
    for a, b in zip("M31 M30 M24 M23 M22".split(), "M30 M24 M23 M22 M32".split()):
        g.chain(f"{a}.d {b}.s")
    g.chain("M32.d M29.d")
    g.line("VBP2", (66, 74), (77, 74), (77, 8))
    g.mark("VBP2", 77, 74)
    for n in "M31 M30 M24 M23 M22 M32".split():
        g.gate_bus(n, 77)
    g.body("M24")
    g.chain("R2.n R3.p")
    g.mark("VOCREF", 92, 50)


def driver(g):
    for n, x, y, f in [
        ("M48", 10, 11, "L"),
        ("M3", 10, 36, "R"),
        ("M15", 10, 56, "R"),
        ("M0", 39, 18, "L"),
        ("M2", 39, 40, "L"),
        ("M49", 39, 67, "L"),
    ]:
        g.part(n, x, y, f)
    g.rail("VDD", 2, "M48.s M0.s")
    g.rail("VSS", 77, "M15.s M49.s")
    g.chain("M48.d M3.d")
    g.chain("M3.s M15.d")
    g.chain("M0.d M2.s")
    g.chain("M2.d M49.d")
    for n in ("M0", "M2", "M3", "M15"):
        g.diode(n)
    g.body("M2")
    g.stub("M48.g")
    g.stub("M49.g")
    g.mark("VBIAS2", 10, 22)
    g.mark("VBIAS1", 39, 54)


def output(g):
    for delta, parts in [
        (0, ("M54", "M33", "M34", "M55", "M44", "M36", "C0", "Rz0", "C1", "Rz1")),
        (88, ("M58", "M41", "M40", "M57", "M43", "M42", "C2", "Rz2", "C3", "Rz3")),
    ]:
        up, p, n, down, po, no, c0, r0, c1, r1 = parts
        for name, x, y, f in [
            (up, 18, 9, "L"),
            (p, 12, 33, "L"),
            (n, 23, 43, "R"),
            (down, 18, 71, "L"),
            (po, 52, 21, "L"),
            (no, 52, 59, "L"),
            (c0, 35, 28, "H"),
            (r0, 44, 28, "H"),
            (c1, 35, 52, "H"),
            (r1, 44, 52, "H"),
        ]:
            g.part(name, x + delta, y, f)
        level = g.net(up + ".d")
        bottom = g.net(down + ".d")
        out = g.net(po + ".d")

        def point(x, y):
            return (x + delta, y)

        g.line(level, up + ".d", point(18, 21))
        g.line(level, point(12, 21), po + ".g")
        for pin, x in [(p + ".s", 12), (n + ".d", 23)]:
            g.line(level, point(x, 21), pin)
        g.line(bottom, point(12, 59), no + ".g")
        g.line(bottom, point(18, 59), down + ".d")
        for pin, x in [(p + ".d", 12), (n + ".s", 23)]:
            g.line(bottom, pin, point(x, 59))
        g.chain(po + ".d " + no + ".d")
        g.mark(level, *point(18, 16))
        g.mark(bottom, *point(18, 64))
        g.mark(out, *point(52, 39))
        for cap, r, y, targ in [(c0, r0, 28, 21), (c1, r1, 52, 59)]:
            g.line(g.net(cap + ".p"), point(31, targ), point(31, y), cap + ".p")
            g.chain(cap + ".n " + r + ".p")
            g.line(out, r + ".n", point(52, y))
        for m in [up, p, n, down]:
            g.stub(m + ".g")
        g.body(p)

        idx = 0 if out == "VOP" else 1
        upper, lower = f"Moutp{idx}", f"Moutn{idx}"
        for name, y in ((upper, 21), (lower, 59)):
            g.part(name, *point(67, y), "R")
            g.stub(name + ".g")
        g.chain(upper + ".d " + lower + ".d")
        g.line(out, point(52, 40), point(67, 40))
        feedback = "Rfbp" if idx == 0 else "Rfbn"
        g.part(feedback, *point(37, 37), "HR")
        g.line(level, point(28, 21), point(28, 37), feedback + ".n")
        g.line(out, feedback + ".p", point(52, 37))
        # The cascode compensation starts at the corresponding fold node on sheet one.
        cap, zero = f"C{4+idx}", f"Rz{4+idx}"
        g.part(cap, *point(42, 90), "H")
        g.part(zero, *point(57, 90), "H")
        g.stub(cap + ".p")
        g.chain(cap + ".n " + zero + ".p")
        g.stub(zero + ".n")
    g.rail("VDD", 0, "M54.s M44.s Moutp0.s M58.s M43.s Moutp1.s")
    g.rail("VSS", 80, "M55.s M36.s Moutn0.s M57.s M42.s Moutn1.s")


def common_mode(g, local):
    """Each loop shows its own averaging network, five-transistor detector and compensation."""
    if local:
        top, bottom = "VON1", "VOP1"
        ru, rl, cu, cl = "Rxs0", "Rxs1", "Cxs0", "Cxs1"
        diode, mirror, sense, reference, tail = "Mx3", "Mx4", "Mx2", "Mx1", "Mxt"
        shunt = "Cxloc"
    else:
        top, bottom = "VOP", "VON"
        ru, rl, cu, cl = "R0", "R1", "Cf0", "Cf1"
        diode, mirror, sense, reference, tail = "M62", "M63", "M45", "M46", "M59"
        shunt = "Cservo"
    for name, x, y, face in [
        (ru, 7, 27, "L"),
        (rl, 7, 57, "D" if local else "L"),
        (cu, 22, 27, "L"),
        (cl, 22, 57, "D"),
        (diode, 54, 13, "R"),
        (mirror, 82, 13, "L"),
        (sense, 54, 40, "L"),
        (reference, 82, 40, "R"),
        (tail, 68, 66, "L"),
        (shunt, 99, 55, "L"),
    ]:
        g.part(name, x, y, face)
    g.chain(ru + ".n " + rl + (".n" if local else ".p"))
    g.chain(cu + ".n " + cl + ".n")
    g.line(top, ru + ".p", (7, 18), (22, 18), cu + ".p")
    g.mark(top, 15, 18)
    g.line(bottom, rl + (".p" if local else ".n"), (7, 67), (22, 67), cl + ".p")
    g.mark(bottom, 15, 67)
    feedback = g.net(sense + ".g")
    g.line(feedback, (7, 40), sense + ".g")
    g.mark(feedback, 32, 40)
    g.rail("VDD", 2, diode + ".s " + mirror + ".s")
    g.chain(diode + ".d " + sense + ".d")
    g.chain(mirror + ".d " + reference + ".d")
    g.chain(diode + ".g " + mirror + ".g")
    g.diode(diode)
    current = g.net(tail + ".d")
    g.line(current, sense + ".s", (54, 54), (82, 54), reference + ".s")
    g.line(current, (68, 54), tail + ".d")
    g.stub(reference + ".g")
    g.stub(tail + ".g")
    control = g.net(reference + ".d")
    g.line(control, (82, 27), (99, 27), shunt + ".p")
    g.mark(control, 85, 27)
    if local:
        g.part("Cxcomp", 112, 44, "L")
        g.part("Rxcomp", 112, 66, "L")
        g.line(control, (99, 27), (112, 27), "Cxcomp.p")
        g.chain("Cxcomp.n Rxcomp.p")
        g.rail("VSS", 77, tail + ".s " + shunt + ".n Rxcomp.n")
    else:
        for cap, y in (("Coc0", 20), ("Coc1", 34)):
            g.part(cap, 111, y, "HR")
            g.line(control, (99, 27), (99, y), cap + ".n")
            g.stub(cap + ".p")
        g.rail("VSS", 77, tail + ".s " + shunt + ".n")
