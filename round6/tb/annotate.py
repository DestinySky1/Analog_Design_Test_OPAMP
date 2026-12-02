"""Overlay DC operating points on the checked RNL drawing without changing connectivity."""
import csv
import re
from pathlib import Path
from xml.etree import ElementTree as ET

round_dir = Path(__file__).resolve().parents[1]
sheet = round_dir / "schematics"
data = round_dir / "results"
with (data/"devices.csv").open() as file:
    devices = {r["device"]: r for r in csv.DictReader(file)}
ns = "http://www.w3.org/2000/svg"
ET.register_namespace("", ns)
tree = ET.parse(sheet/"ota.svg")
pos = dict(re.findall(r"#(\w+) @PLACE\(([-\d.]+),", (sheet/"ota.sp").read_text()))
for group in tree.getroot().findall(f"{{{ns}}}g"):
    label=group.get("data-id","")
    if not label.endswith("::name"):
        continue
    name=label[1:-6]
    if name not in devices:
        continue
    r=devices[name]
    container=group.find(f"{{{ns}}}g")
    text=container.find(f"{{{ns}}}text")
    x,y=float(text.get("x")),float(text.get("y"))
    left=x<float(pos[name])*14
    anchor="end" if left else "start"
    edge=x+float(text.get("textLength")) if left else x
    for offset,content in [(15,f"{float(r['W_um']):.3g}/{float(r['L_um']):.3g} µm"),
                           (29,f"|Id| {float(r['Id_abs_uA']):.3g} µA")]:
        note=ET.SubElement(container,f"{{{ns}}}text",{"x":str(edge),"y":str(y+offset),
            "font-size":"12","text-anchor":anchor,"fill":"#15576c","font-family":"sans-serif"})
        note.text=content
tree.write(sheet/"ota_op.svg",encoding="utf-8",xml_declaration=True)
