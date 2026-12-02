"""Partition the simulated devices into RNL drawing levels without altering connectivity."""

import argparse
from collections import defaultdict
from pathlib import Path
import shutil
import subprocess

GROUPS = {
    "input_shift": "M65 M66 M67 M68 Rtrack Ctrack",
    "folded_stage": "M1 M4 M5 M6 M7 M8 M9 M10 M11 M12 M13 M54 M58 M64",
    "push_pull": "M33 M34 M36 M40 M41 M42 M43 M44 M55 M57",
    "cm_feedback": "M45 M46 M59 M62 M63 R0 R1 R2 R3 Rc Cc Cf0 Cf1",
    "cascode_bias_n": "M17 M18 M19 M20 M21 M25 M26 M27 M28",
    "cascode_bias_p": "M14 M16 M22 M23 M24 M29 M30 M31 M32 R8",
    "driver_bias": "M0 M2 M3 M15 M48 M49",
    "compensation": "C0 C1 C2 C3 C4 C5 Rz0 Rz1 Rz2 Rz3 Rz4 Rz5",
}
TOP = "VDD VIN VIP VON VOP VSS".split()
HEADER = '* @RNL(type="header") { @VERSION("0.4"); @USE-PACKAGE(name="rnl-std-all", version="0.4"); }'

# Devices on the same vertical branch share an x coordinate. The reference
# report shows bias ladders and amplifier columns separately, read top to bottom.
LAYOUT = {
    "input_shift": {"M65": (0, 18), "M67": (0, 0), "M66": (26, 18), "M68": (26, 0),
                    "Rtrack": (48, 0), "Ctrack": (48, 18)},
    "folded_stage": {"M11": (0, 38), "M64": (20, 38), "M13": (0, 20), "M12": (20, 20),
                     "M7": (48, 38), "M5": (48, 20), "M1": (48, 0), "M9": (48, -18),
                     "M6": (78, 38), "M4": (78, 20), "M10": (78, 0), "M8": (78, -18),
                     "M54": (36, 20), "M58": (90, 20)},
    "push_pull": {"M33": (0, 27), "M34": (0, 5), "M55": (0, -17),
                  "M44": (24, 27), "M36": (24, -17), "M43": (49, 27), "M42": (49, -17),
                  "M41": (73, 27), "M40": (73, 5), "M57": (73, -17)},
    "cm_feedback": {"R2": (-24, 27), "R3": (-24, 0), "M63": (0, 27), "M45": (0, 8),
                    "M62": (24, 27), "M46": (24, 8), "M59": (12, -12),
                    "R0": (48, 27), "R1": (48, 0), "Cf0": (66, 27), "Cf1": (66, 0),
                    "Rc": (84, 15), "Cc": (84, -8)},
    "cascode_bias_n": {"M17": (0, 30), "M25": (0, 14), "M20": (0, -2), "M21": (0, -18),
                       "M26": (0, -34), "M27": (0, -50), "M28": (0, -66),
                       "M19": (24, -50), "M18": (24, -66)},
    "cascode_bias_p": {"M14": (0, 32), "M16": (0, 16), "R8": (0, -2), "M31": (24, 32),
                       "M30": (24, 16), "M24": (24, 0), "M23": (24, -16), "M22": (24, -32),
                       "M32": (24, -48), "M29": (24, -64)},
    "driver_bias": {"M0": (0, 18), "M2": (0, 0), "M49": (0, -18), "M48": (28, 18),
                    "M3": (28, 0), "M15": (28, -18)},
    "compensation": {**{f"C{i}": (16*i, 16) for i in range(6)},
                     **{f"Rz{i}": (16*i, 0) for i in range(6)}},
}
MIRRORED = {"M66", "M68", "M12", "M6", "M4", "M10", "M8", "M58", "M41", "M40", "M57",
            "M43", "M42", "M46", "M62"}
LABEL_NETS = {"VBN1", "VBN2", "VBP1", "VBP2", "VBIAS1", "VBIAS2",
              "VIN", "VIP", "vi_lo_p", "vi_lo_n", "VCMFB"}


def annotate(nodes, rows, group):
    lines = []
    for node, label in (("VDD", "SUPPLY"), ("VSS", "GROUND")):
        if node in nodes:
            lines.append(f"&{node} @ADD-TO ${label}_NET_SET;")
    for pol in ("n", "p"):
        members = [r[0] for r in rows if r[0].startswith("M") and r[5] == pol + "ch"]
        if members:
            lines.append("{" + " ".join("#" + n for n in members) + "} @SET-SYMBOL $" + pol.upper() + "MOS;")
    if group == "OTA":
        # The hierarchy sheet uses the same net names at every module pin.
        # Route the transistor sheets below it; keep the many shared top-level
        # buses as named stubs so they cannot suggest false junctions.
        lines = ["&VDD @REMOVE-FROM $SUPPLY_NET_SET;", "&VSS @REMOVE-FROM $GROUND_NET_SET;"]
        tiles = {
            "input_shift": (0, 46),
            "folded_stage": (32, 46),
            "push_pull": (64, 46),
            "cm_feedback": (0, 21),
            "compensation": (32, 21),
            "driver_bias": (64, 21),
            "cascode_bias_n": (0, 0),
            "cascode_bias_p": (32, 0),
        }
        lines.extend(f"#X_{name} @PLACE({x},{y});" for name, (x, y) in tiles.items())
        lines.extend(
            ["%topnets = # @SELECT-NET;", '%topnets @UNROUTE-NET(priority="high");', "$PORT_LIST @ATTACH;"]
        )
        return ["* @RNL {"] + ["*   " + l for l in lines] + ["* }"]
    for name, (x, y) in LAYOUT[group].items():
        orient = "MY" if name in MIRRORED else "R0"
        lines.append(f'#{name} @PLACE({x},{y}) => @ORIENT("{orient}");')
    lines += ["%nets = # @SELECT-NET;", "%nets @ROUTE-NET;"]
    for net in sorted(LABEL_NETS & nodes):
        lines.append(f'&{net} @UNROUTE-NET(priority="high");')
    lines.append("$PORT_LIST @ATTACH;")
    return ["* @RNL {"] + ["*   " + l for l in lines] + ["* }"]


def render(dut, dest, work, rnl):
    dest.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    raw = [l.split() for l in dut.read_text().splitlines() if l[:1] in "MRC" and l]
    by_id = {r[0]: r for r in raw}
    partition = {n: g for g, names in GROUPS.items() for n in names.split()}
    if set(partition) != by_id.keys() or sum(len(x.split()) for x in GROUPS.values()) != len(raw):
        raise ValueError("Drawing inventory disagrees with the simulated OTA")
    uses = defaultdict(set)
    for row in raw:
        for net in row[1 : 5 if row[0].startswith("M") else 3]:
            uses[net].add(partition[row[0]])
    blocks = []
    instances = []
    for group, ids in GROUPS.items():
        rows = [by_id[n] for n in ids.split()]
        nets = {n for n, groups in uses.items() if group in groups}
        pins = sorted(n for n in nets if len(uses[n]) > 1 or n in TOP)
        instances.append(f"X_{group} {' '.join(pins)} {group}")
        blocks.extend(
            [f".subckt {group} {' '.join(pins)}"]
            + [" ".join(r) for r in rows]
            + annotate(nets, rows, group)
            + [f".ends {group}", ""]
        )
    blocks.extend(
        [".subckt OTA " + " ".join(TOP)] + instances + annotate(set(TOP), [], "OTA") + [".ends OTA", ".end"]
    )
    src = work / "ota.sp"
    src.write_text(
        "\n".join(["* 180 nm. Electrical simulations load the supplied BSIM3 card.", HEADER] + blocks) + "\n"
    )

    def call(*args):
        run = subprocess.run([rnl, *map(str, args)], capture_output=True, text=True)
        with (work / "rnl.log").open("a") as stream:
            stream.write(run.stdout + run.stderr)
        if run.returncode:
            raise RuntimeError(run.stderr[-1500:] or run.stdout[-1500:])

    call("check", src)
    call("solve", src, "-o", work / "solved", "--solver-config", 'limit="time",seconds=8')
    solved = work / "solved/ota.sp"
    call("check", solved)
    call("render", solved, "-o", work / "render")
    shutil.copyfile(solved, dest / "ota.sp")
    for group in [*GROUPS, "ota"]:
        svg = next(p for p in (work / "render").glob("*.svg") if p.name.lower() == f"ota.{group.lower()}.svg")
        shutil.copyfile(svg, dest / (group + ".svg"))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("dut", "out", "work"):
        p.add_argument(n, type=Path)
    p.add_argument("--rnl", default="rnl")
    a = p.parse_args()
    render(a.dut, a.out, a.work, a.rnl)
