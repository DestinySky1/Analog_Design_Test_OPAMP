"""Label the RNL geometry with sizes and measured DC values from the same netlist."""
import argparse
import csv
from pathlib import Path
from reference_atlas import export_labels
from reference_drawing import PANELS, Panel


def label_sheets(drawing, device_file, destination):
    measurement = device_file
    with device_file.open() as fp:
        if "Vth_abs_mV" not in next(csv.reader(fp)):
            measurement = device_file.parent / "review" / "schematic_op.csv"
    with measurement.open() as fp:
        data = {r["name"]:{k:float(v) for k,v in r.items() if k!="name"} for r in csv.DictReader(fp)}
    source = drawing / "ota.sp"
    if drawing.name == "schematics" and not source.exists():
        source = drawing.parent / "netlists/ota.sp"
    lines = source.read_text().splitlines()
    rows = {r[0]:r for line in lines if line[:1] in ("M","R","C") for r in [line.split()]}
    panels = []
    for key, (_, _, place) in PANELS.items():
        panel = Panel(rows, key)
        place(panel)
        panels.append(panel)
    export_labels(drawing, destination, panels, data)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("drawing","devices","destination"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    label_sheets(a.drawing,a.devices,a.destination)
