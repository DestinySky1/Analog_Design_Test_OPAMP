"""Generate a Spectre subcircuit using drawn widths and the BSIM3 card's own XW."""
from pathlib import Path

folder = Path(__file__).resolve().parents[1] / "netlists"
output = ["simulator lang=spectre", "// Include model/Modelfile_180n.scs in the testbench."]
for line in (folder / "ota.cir").read_text().splitlines():
    words = line.split()
    if not words or line.startswith("*"):
        continue
    name = words[0]
    if name.startswith("."):
        output.append(line[1:])
    elif name.startswith("M"):
        d, g, s, b, model, w, l = words[1:]
        width = float(w[2:-1])
        output.append(f"{name} ({d} {g} {s} {b}) {model} {w.lower()} {l.lower()} "
                      f"ad={width*.25:.8g}p as={width*.25:.8g}p "
                      f"pd={2*(width+.25):.8g}u ps={2*(width+.25):.8g}u")
    else:
        a, b, value = words[1:]
        component, parameter = {"R":("resistor","r"), "C":("capacitor","c"), "I":("isource","dc")}[name[0]]
        output.append(f"{name} ({a} {b}) {component} {parameter}={value.replace('K','k')}")
(folder / "ota.scs").write_text("\n".join(output)+"\n")
