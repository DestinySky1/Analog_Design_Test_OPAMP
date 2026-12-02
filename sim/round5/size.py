"""Port an uploaded Spectre OTA by preserving terminal order and solving drawn widths at target DC biases."""

import argparse
import csv
import hashlib
import re
from pathlib import Path

from measure import model_text, prepare_ota, run_spice, table

SOURCE_SHA = "c75bf8c1061dfd01be69ef4eea3c8e92468e1e0cccb6246802de75307ee55f58"


def parse(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE_SHA:
        raise ValueError("Expected the reference OTA_schematic.scs; verify the input revision")
    records = []
    source = re.sub(r"\\\s*\n\s*", " ", path.read_text())
    for line in source.splitlines():
        if not line.strip() or line.startswith(("//", "simulator ", "ends ", "subckt ")):
            continue
        name, ports, model, params = re.fullmatch(r"\s*(\w+)\s+\(([^)]+)\)\s+(\w+)\s+(.+)", line).groups()
        records.append((name, ports.split(), model, dict(re.findall(r"(\w+)=([^\s]+)", params))))
    return records


def targets(adapted):
    vic = 0.75
    pair_current = 105.0 if adapted else 32.0
    # Voltages relative to VSS, balanced 1.1 V operation. The intermediate
    # five-device bias ladders are intentional MOS resistors at low VDS.
    nodes = dict(
        VSS=0.0,
        VDD=1.1,
        VIP=vic,
        VIN=vic,
        VOP=0.55,
        VON=0.55,
        VOC=0.55,
        VOCREF=0.55,
        VBN1=0.50,
        VBP1=0.575,
        VBN2=0.68,
        VBP2=0.41,
        VBIAS1=0.040,
        VBIAS2=1.06,
        net22=0.57,
        net19=0.50,
        VON1=0.59,
        VOP1=0.59,
        net17=0.505,
        net18=0.505,
        net1=0.14,
        net3=0.14,
        net8=0.94,
        net9=0.94,
        net11=min(1.065, vic + 0.55),
        net23=0.075,
        VCMFB=0.57,
        net21=0.57,
        net5=0.13,
        net2=0.95,
        net6=0.15,
        net10=0.105,
        D=0.078,
        net7=0.052,
        net12=0.026,
        net13=0.95,
        net4=0.99,
        net14=1.02,
        net15=1.045,
        net16=1.073,
    )
    # (matching group, length in um, |ID| in uA). These targets satisfy node KCL.
    groups = [
        ("14 16 18 19", 0.60, 8),
        ("17 25 20 21 26 27 28", 0.42, 8),
        ("29 32 22 23 24 30 31", 0.42, 8),
        ("12 13", 0.18, pair_current),
        ("11", 0.42, 1.5 * pair_current),
        ("64", 0.42, 0.5 * pair_current),
        ("8 9", 0.60, pair_current + 25),
        ("1 10 4 5 6 7", 0.42, 25),
        ("54 58 55 57", 0.60, 10),
        ("45 46", 0.30, 8),
        ("59", 0.60, 16),
        ("62 63", 0.60, 8),
        ("48 3 15 49 2 0", 0.42, 5),
        ("33 34 40 41", 0.18, 5),
        ("36 42 43 44", 0.30, 95),
    ]
    if adapted:
        # The NMOS followers keep the original external VIC. Their source nodes
        # allow a 180 nm PMOS pair to operate with finite current density.
        nodes.update(
            vi_lo_p=0.18,
            vi_lo_n=0.18,
            net11=0.82,
            VBP2=0.32,
            VON1=0.55,
            VOP1=0.55,
            net17=0.46,
            net18=0.46,
            net22=0.55,
            net19=0.46,
            VBIAS1=0.078,
            VBIAS2=1.022,
            vtrack=0.50,
        )
        groups = [
            ("14 16 18 19", 0.60, 8),
            ("17 25 20 21 26 27 28", 0.42, 8),
            ("29 32 22 23 24 30 31", 0.42, 8),
            ("12 13", 0.18, pair_current),
            ("11", 0.30, 2 * pair_current - 35),
            ("64", 0.30, 35),
            ("8 9", 0.42, pair_current + 25),
            ("1 10 4 5 6 7", 0.30, 25),
            ("54 58 55 57", 0.42, 10),
            ("45 46", 0.30, 8),
            ("59", 0.60, 16),
            ("62 63", 0.60, 8),
            ("48 49", 0.42, 5),
            ("3 15 2 0", 0.18, 5),
            ("33 34 40 41", 0.18, 5),
            ("36 42 43 44", 0.18, 135),
            ("65 66", 0.18, 110),
            ("67 68", 0.30, 110),
        ]
    return nodes, {"M" + i: (length, current) for ids, length, current in groups for i in ids.split()}


def write_csv(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def spectre_cell(lines):
    """Export native drawn W/L; the Spectre model already owns its XW offset."""
    pins = lines[1].split()[2:]
    cell = [
        "simulator lang=spectre",
        "// Load Modelfile_180n.scs in the top-level bench.",
        "subckt OTA " + " ".join(pins),
    ]
    for line in lines[2:]:
        words = line.split()
        name = words[0]
        if name.startswith("M"):
            geometry = prepare_ota(line, None)[0].split()[8:]
            cell.append(
                f"{name} ({' '.join(words[1:5])}) {words[5]} "
                + " ".join(term.lower() for term in words[6:] + geometry)
            )
        else:
            kind, key = ("resistor", "r") if name.startswith("R") else ("capacitor", "c")
            cell.append(f"{name} ({words[1]} {words[2]}) {kind} {key}={words[3].replace('K','k')}")
    return "\n".join(cell + ["ends OTA", ""])


def size(path, out, adapted):
    out.mkdir(parents=True, exist_ok=True)
    bench = out / "sizing"
    bench.mkdir(exist_ok=True)
    records = parse(path)
    if adapted:
        for name, ports, _, _ in records:
            if name in ("M2", "M33", "M41"):
                ports[3] = ports[2]  # isolated PMOS wells track their source
            if name in ("M12", "M13"):
                ports[1] = {"M12": "vi_lo_p", "M13": "vi_lo_n"}[name]
        records.extend(
            (name, nets.split(), "nch", {})
            for name, nets in (
                ("M65", "VDD VIP vi_lo_p VSS"),
                ("M66", "VDD VIN vi_lo_n VSS"),
                ("M67", "vi_lo_p vtrack VSS VSS"),
                ("M68", "vi_lo_n vtrack VSS VSS"),
            )
        )
    nodes, targets_by_name = targets(adapted)
    mos = [r for r in records if r[0].startswith("M")]
    if set(targets_by_name) != {m[0] for m in mos}:
        raise ValueError("Sizing budget differs from reference inventory")
    widths = {name: 10.0 for name, *_ in mos}
    (bench / "model.lib").write_text(model_text("tt", {}))
    sources = "\n".join(f"V{n} {n} 0 {v}" for n, v in nodes.items())
    # Characterize the exact D/G/S/B point of every group, including body bias.
    attrs = ("id", "gm", "gds", "vdsat")
    control = "op\nwrdata units.txt " + " ".join(f"@{n.lower()}[{a}]" for n, *_ in mos for a in attrs)
    rows = []
    width_trace = []
    for iteration in range(5):
        devices = []
        for name, ports, model, _ in mos:
            length = targets_by_name[name][0]
            devices.append(f"{name} {' '.join(ports)} {model[:3]} W={widths[name]:.4f}u L={length}u")
        (bench / "dut.lib").write_text(prepare_ota("\n".join(devices), None)[0] + "\n")
        run_spice(bench, "lookup", sources, control)
        data = table(bench, "units")[1:, 0].reshape(-1, len(attrs))
        for (name, ports, model, _), (i, gm, gds, sat) in zip(mos, data, strict=True):
            length, target = targets_by_name[name]
            width_trace.append(dict(iteration=iteration, device=name, W_um=widths[name],
                                    target_uA=target, measured_uA=1e6*abs(i), gm_Id=abs(gm/i)))
            if iteration == 0:
                rows.append(
                    dict(
                        device=name,
                        source_model=model,
                        model=model[:3],
                        D=ports[0],
                        G=ports[1],
                        S=ports[2],
                        B=ports[3],
                        L_um=length,
                        target_uA=target,
                        VGS_V=nodes[ports[1]] - nodes[ports[2]],
                        VDS_V=nodes[ports[0]] - nodes[ports[2]],
                        VSB_V=nodes[ports[2]] - nodes[ports[3]],
                        unit_J_uA_um=abs(i) * 1e5,
                        unit_gm_Id=abs(gm / i),
                    )
                )
            if iteration < 4:
                widths[name] = max(0.25, round(widths[name] * target / (1e6 * abs(i)), 2))
    write_csv(out / "width_iterations.csv", width_trace)
    write_csv(out / "sizing.csv", [dict(row, W_um=widths[row["device"]]) for row in rows])
    lines = [
        "* 180 nm OTA. Pin order is identical to the Spectre reference.",
        ".subckt OTA VDD VIN VIP VON VOP VSS",
    ]
    for name, ports, model, params in records:
        if name in widths:
            value = f"{model[:3]} W={widths[name]:.2f}u L={targets_by_name[name][0]}u"
        elif name.startswith("C"):
            if adapted:
                i = int(name[1:])
                cap = (35, 65)[i % 2] if i < 4 else 234
                resistor = 12.5 if i < 4 else 0.84
                lines.extend([f"{name} {ports[0]} z{i} {cap}f", f"Rz{i} z{i} {ports[1]} {resistor}K"])
                continue
            value = params["c"]
        elif adapted and name in ("R0", "R1"):
            value = "240K"
        elif adapted and name in ("R2", "R3"):
            value = "200K"
        elif name == "R8":
            value = f"{(nodes['VBP1']-nodes['VBN1'])/8e-6:.10g}"
        else:
            value = params["r"]
        lines.append(f"{name} {' '.join(ports)} {value}")
    if adapted:
        lines.extend(
            [
                "Rc VOC cv 12K",
                "Cc cv VSS 18p",
                "Cf0 VOP VOC 140f",
                "Cf1 VON VOC 140f",
                "Rtrack vtrack VBN1 550K",
                "Ctrack VOC vtrack 70f",
            ]
        )
    (out / "ota.cir").write_text("\n".join(lines) + "\n.ends OTA\n")
    if adapted:
        (out / "ota.scs").write_text(spectre_cell(lines))
    return out / "ota.cir"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    size(args.source, args.output / "direct_port", adapted=False)
    size(args.source, args.output, adapted=True)
