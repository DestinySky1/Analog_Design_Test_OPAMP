"""Overlay measured W/L or DC values beside each MOS on the solved RNL drawing."""
import argparse
import csv
from pathlib import Path
from xml.etree import ElementTree as ET
from schematic import MIRRORED

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)


def label_sheets(drawing, device_file, destination):
    with device_file.open() as fp:
        devices = {row["name"]:row for row in csv.DictReader(fp)}
    seen = {"size":set(),"op":set()}
    for mode in seen:
        folder = destination/mode
        folder.mkdir(parents=True,exist_ok=True)
        for src in sorted(drawing.glob("*.svg")):
            tree = ET.parse(src)
            root = tree.getroot()
            overlay = ET.SubElement(root,f"{{{NS}}}g",{"font-family":"DejaVu Sans, sans-serif",
                                    "fill":"#006862" if mode=="size" else "#9b491c"})
            for el in list(root.iter(f"{{{NS}}}text")):
                name=el.text
                if name not in devices:
                    continue
                r=devices[name]
                assert name not in seen[mode]
                seen[mode].add(name)
                left = name in MIRRORED
                x = float(el.get("x")) + (float(el.get("textLength","0")) if left else 0)
                y = float(el.get("y"))
                if mode=="size":
                    labels = [f"{float(r['W_um']):g}/{float(r['L_um']):g}"]
                else:
                    labels = [f"{abs(float(r['Id_uA'])):.1f} µA",f"{abs(float(r['gm_mS'])):.3f} mS"]
                for j,label in enumerate(labels):
                    node = ET.SubElement(overlay,f"{{{NS}}}text",{"x":f"{x:.2f}","y":f"{y+16+14*j:.2f}",
                           "text-anchor":"end" if left else "start","font-size":"12",
                           "style":"paint-order:stroke;stroke:#ffffff;stroke-width:2.2px;stroke-linejoin:round"})
                    node.text=label
            # Allow space for annotations near the original bounding box.
            x,y,w,h=map(float,root.get("viewBox").split())
            pad=45
            root.set("viewBox",f"{x-pad} {y-pad} {w+2*pad} {h+2*pad}")
            root.set("width",str(round(w+2*pad)));root.set("height",str(round(h+2*pad)))
            tree.write(folder/src.name,encoding="utf-8")
        assert seen[mode]==set(devices)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("drawing","devices","destination"): p.add_argument(name,type=Path)
    a=p.parse_args()
    label_sheets(a.drawing,a.devices,a.destination)
