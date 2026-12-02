"""Typeset parameter and DC views using the transistor geometry rendered by RNL."""
import argparse
import os
import subprocess
from pathlib import Path
from xml.etree import ElementTree as ET

import fitz
from fontTools.ttLib import TTFont
from reference_drawing import build, BULK, FILES, NS, PANELS

SHEETS = {
    "bias": "M14、M16、R8、M19、M18 共用最左一列。中间是产生 VBN2 的支路，右侧 PMOS 梯形支路产生 VBP2。R2/R3 分出 VOCREF。",
    "folded": "M64 与 M11 向 M13/M12 提供电流。沿两只输入管的漏极向下读，可分别追到 M10/M8 和 M1/M9。C4/C5 与串联电阻从折叠节点接至输出。",
    "driver": "左列 M48、M3、M15 产生 VBIAS2，右列 M0、M2、M49 产生 VBIAS1。图中画出了 M2 的体端到源极的局部连线。",
    "output": "左半边由 VON1 驱动，M44/M36 的共漏节点为 VOP。右半边由 VOP1 驱动，M43/M42 的共漏节点为 VON。四条串联 RC 路径分别闭合到对应输出。",
    "common": "R0/R1 的中点 VOC 直接接 M45 栅极，M46 栅极接 VOCREF。M63、M62 各自栅漏短接，VCMFB 回到第一级 M64。Cf0/Cf1 和 Rc/Cc 是适配版的检测补偿。",
    "input_shift": "参考图中的 PMOS 输入对在此版由 vi_lo_p 和 vi_lo_n 驱动。M65/M66 为新增源跟随器，M67/M68 为电流沉。vtrack 可沿连线追到 Ctrack 和 Rtrack。",
}
DETAIL_ORDER = ("bias","folded","driver","output","common","input_shift")
MODES = {"size":"器件参数","op":"直流工作点"}
COL = {"device":"#126554","wire":"#425866","name":"#902c32","value":"#904706","net":"#204c68"}
ET.register_namespace("", NS)

def Q(name):
    return f"{{{NS}}}{name}"


def dress(raw, dest, parts, data, mode):
    root=ET.parse(raw).getroot()
    groups=list(root)
    for el in groups:
        ident=el.get("data-id","")
        if ident.startswith("#M") and ident.endswith("::name"):
            root.remove(el)
            continue
        if ident.startswith("#") and "::" not in ident:
            color=COL["device"]
        elif ident=="a wire" or "JUNCTION" in ident:
            color=COL["wire"]
        elif ident=="a text":
            color=COL["net"]
        else:
            color=COL["value"] if "::value" in ident else COL["name"]
        for it in el.iter():
            for prop in ("fill","stroke"):
                if it.get(prop)=="#1d1d1f":it.set(prop,color)
    graphics=ET.SubElement(root,Q("g"),{"font-family":"DejaVu Sans, sans-serif"})
    limits=[]
    for name,(x,y,face) in parts.items():
        if not name.startswith("M"):continue
        row=data[name]
        left=face=="R"
        side=-1 if left else 1
        offset=4.45 if name in BULK else 1.05
        # Column spacing in the floating stage is staggered vertically.
        ax=14*(x+side*offset);ay=14*y
        def add(text,dy,px,color,bold=False):
            t=ET.SubElement(graphics,Q("text"),{"x":f"{ax:g}","y":f"{ay+dy:g}",
                "text-anchor":"end" if left else "start","font-size":str(px),
                "fill":color,"font-weight":"bold" if bold else "normal"})
            t.text=text
            width=len(text)*px*.63
            limits.extend([(ax-width if left else ax,ay+dy-px),(ax if left else ax+width,ay+dy+3)])
        add(name,-13,20,COL["name"],True)
        if mode=="size":
            add(f"{row['W_um']:.2f} / {row['L_um']:.2f}",8,17.5,COL["value"])
        else:
            lines=[f"|ID| {row['Id_abs_uA']:.2f} µA",f"VGS {row['VGS_mV']:+.1f}",f"VDS {row['VDS_mV']:+.1f}",
                   f"|Vth| {row['Vth_abs_mV']:.1f}",f"|VDSAT| {row['VDSAT_abs_mV']:.1f}"]
            for j,s in enumerate(lines):add(s,5+j*15,14,COL["value"])
    x,y,w,h=map(float,root.get("viewBox").split())
    x0=min(x,min(k[0] for k in limits))-8;y0=min(y,min(k[1] for k in limits))-8
    x1=max(x+w,max(k[0] for k in limits))+8;y1=max(y+h,max(k[1] for k in limits))+8
    root.set("viewBox",f"{x0:g} {y0:g} {x1-x0:g} {y1-y0:g}")
    root.set("width",str(round(x1-x0)));root.set("height",str(round(y1-y0)))
    dest.parent.mkdir(parents=True,exist_ok=True)
    ET.ElementTree(root).write(dest,encoding="utf-8")


def export_labels(drawing,dest,panels,data):
    full={}
    for g in panels:
        ox,oy=PANELS[g.key][1]
        full.update({n:(x+ox,y+oy,face) for n,(x,y,face) in g.parts.items()})
    for mode in MODES:
        for g in panels:
            name=FILES[g.key]+".svg"
            dress(drawing/name,dest/mode/name,g.parts,data,mode)
        dress(drawing/"ota.svg",dest/mode/"ota.svg",full,data,mode)


def atlas(design,work,rnl,ttc):
    from schematic_op import compare
    review=design/"results/review";dest=design/"schematics"
    netlists = design / "netlists"
    panels,_=build(design,dest,work/"geometry",rnl,source_dir=netlists)
    op,note=compare(design,netlists/"ota.sp",review,work/"electrical")
    (review/"rnl_check.txt").write_text((work/"geometry/ota.log").read_text()+"\n"+note)
    values={d["name"]:d for d in op}
    export_labels(dest,dest/"annotated",panels,values)
    plates={}
    for mode in MODES:
        for g in panels:
            svg=dest/"annotated"/mode/(FILES[g.key]+".svg")
            pdf=work/(g.key+"_"+mode+".pdf")
            env=dict(os.environ,XDG_CONFIG_HOME=str(work/"inkconfig"),XDG_CACHE_HOME=str(work/"inkcache"))
            subprocess.run(["inkscape",str(svg),"--export-filename="+str(pdf.resolve())],env=env,check=True,capture_output=True)
            plates[(g.key,mode)]=fitz.open(pdf)
    cn=work/"cn.otf";TTFont(ttc,fontNumber=2).save(cn)
    doc=fitz.open();toc=[]
    def text(p,x,y,s,sz=13,col=(.12,.20,.23)):
        p.insert_text((x,y),s,fontfile=str(cn),fontname="noto",fontsize=sz,color=col)
    def new(title,sub):
        p=doc.new_page(width=1300,height=920)
        text(p,32,40,title,24);text(p,33,67,sub,13)
        p.draw_line((32,81),(1268,81),color=(.77,.81,.80),width=.7)
        text(p,32,902,"第五轮 180 nm OTA      ·      ngspice 44.2      ·      RNL 0.4",11)
        text(p,1192,902,f"{len(doc):02d}  /  14",11)
        toc.append([1,title,len(doc)])
        return p
    rects={"bias":(29,103,548,513),"folded":(559,103,1270,513),"driver":(29,520,273,875),
           "output":(283,520,854,875),"common":(863,520,1270,875)}
    for mode in MODES:
        subtitle=("晶体管标注为总画宽 W / 沟道长 L，单位 µm。五区布局对应参考图 1。180 nm 新增输入移位级见第 13 页。"
                  if mode=="size" else "TT，1.1 V，27 °C，输入共模 0.750 V。|ID| 单位 µA，VGS、VDS、|Vth|、|VDSAT| 单位 mV。器件位置与前页一致。")
        p=new(MODES[mode]+"总图",subtitle)
        for key,(x,y,a,b) in rects.items():
            text(p,x+4,y+9,PANELS[key][0],14,(.05,.36,.31))
            p.show_pdf_page(fitz.Rect(x,y+18,a,b),plates[key,mode],0)
    for key in DETAIL_ORDER:
        for mode in MODES:
            sub=("总画宽 W / 沟道长 L（µm）" if mode=="size" else
                 "TT，1.1 V，27 °C。|ID| 单位 µA，所有电压单位 mV。VGS、VDS 按外部端电压 G−S、D−S 计算。")
            p=new(PANELS[key][0]+"　／　"+MODES[mode],sub)
            p.show_pdf_page(fitz.Rect(45,91,1255,837),plates[key,mode],0)
            text(p,33,864,SHEETS[key],12)
    doc.set_toc(toc);doc.set_metadata({"title":"第五轮 OTA · 原理图与直流工作点","subject":"参考图 1 和图 2 的晶体管级重绘"})
    doc.save(work/"book.pdf",garbage=4,deflate=True)
    subprocess.run(["gs","-q","-dBATCH","-dNOPAUSE","-sDEVICE=pdfwrite","-dSubsetFonts=true",
                    "-dEmbedAllFonts=true","-sOutputFile="+str(design/"reports/rnl_schematics_zh.pdf"),str(work/"book.pdf")],check=True)
    with fitz.open(design/"reports/rnl_schematics_zh.pdf") as pdf:
        assert len(pdf)==14 and len(pdf.get_toc())==14
        pdf[0].get_pixmap(matrix=fitz.Matrix(2,2)).save(dest/"rnl_overview.png")
    return note


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("design",type=Path)
    parser.add_argument("work",type=Path)
    parser.add_argument("--rnl",default="rnl")
    parser.add_argument("--font",default="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
    a=parser.parse_args()
    print(atlas(a.design,a.work,a.rnl,a.font))
