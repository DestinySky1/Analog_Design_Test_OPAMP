"""Create the paired input and output plots from the archived ngspice measurements."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import MultipleLocator


def render(data, dest):
    inputs = np.genfromtxt(data/"input_range.csv", names=True, delimiter=",")
    out = np.genfromtxt(data/"output_swing.csv", names=True, delimiter=",")
    meta = json.loads((data/"output.json").read_text())
    with (data/"pvt.csv").open() as f:
        row = next(r for r in csv.DictReader(f)
                   if r["corner"]=="tt" and float(r["vdd_V"])==1.1 and float(r["temp_C"])==27)
    lo, hi = (float(row[k]) for k in ("low_V","high_V"))
    teal, rust, ink = "#007577", "#B55419", "#243C57"
    plt.rcParams.update({"font.size":11,"axes.spines.right":False,"axes.spines.top":False,
                         "axes.labelcolor":ink,"xtick.color":ink,"ytick.color":ink,"pdf.fonttype":42})
    fig, (left,right) = plt.subplots(1,2,figsize=(11,4.45))
    for ax,x,y,threshold,ends in (
        (left,out["vod_V"],out["large_signal_dB"],meta["threshold_dB"],(meta["low_V"],meta["high_V"])),
        (right,inputs["vic_V"],inputs["gain_dB"],float(row["peak_gain_dB"])-3,(lo,hi))):
        ax.set_axisbelow(True)
        ax.grid(color="#D9E1E5",alpha=.70,linewidth=.7)
        ax.plot(x,y,color=teal,lw=2.4)
        ax.axhline(threshold,color=ink,ls="--",lw=1.2)
        for v in ends:
            ax.axvline(v,color=rust,ls=":",lw=1.8)
            ax.plot(v,np.interp(v,x,y),"o",mfc="white",mec=teal,ms=5,mew=1.5)
        j=np.argmax(y)
        ax.annotate(f"Peak {y[j]:.2f} dB",(x[j],y[j]),xytext=(0,9),textcoords="offset points",
                    ha="center",fontsize=9,color=teal)
        ax.text(.5,threshold-.12,f"{threshold:.2f} dB",ha="center",va="top",color=ink,fontsize=9,
                transform=ax.get_yaxis_transform())
    left.set(title=f"(a)  Differential swing  ±{min(-meta['low_V'], meta['high_V']):.3f} V",
             xlabel="Differential output voltage (V)",ylabel="Large-signal gain (dB)",
             xlim=(-1.13,1.13),ylim=(meta["peak_dB"]-12,meta["peak_dB"]+1.7))
    right.set(title=f"(b)  Input common-mode range  {lo:.3f}–{hi:.3f} V",
              xlabel="Input common-mode voltage (V)",ylabel="DC small-signal gain (dB)",
              xlim=(-.055,1.155),ylim=(float(row["peak_gain_dB"])-4.3,float(row["peak_gain_dB"])+1.1))
    right.set_xticks([0,.2,.4,.6,.8,1,1.1])
    left.xaxis.set_major_locator(MultipleLocator(.5))
    for ax in (left,right):
        ax.title.set_fontsize(13)
    fig.legend(handles=[Line2D([],[],color=teal,lw=2.4,label="180 nm OTA, TT / 1.10 V / 27 °C"),
                        Line2D([],[],color=ink,ls="--",label="Peak − 3 dB"),
                        Line2D([],[],color=rust,ls=":",lw=2,label="Range boundaries")],
               loc="lower center",ncol=3,frameon=False,fontsize=10,bbox_to_anchor=(.5,.005))
    fig.subplots_adjust(left=.08,right=.98,wspace=.32,bottom=.23,top=.87)
    dest.mkdir(parents=True,exist_ok=True)
    for ext in ("png","pdf"):
        fig.savefig(dest/f"input_output_ranges.{ext}",dpi=200,metadata={"Title":"Round 5 input and output ranges"})
    plt.close(fig)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("data",type=Path)
    p.add_argument("dest",type=Path)
    args=p.parse_args()
    render(args.data,args.dest)
