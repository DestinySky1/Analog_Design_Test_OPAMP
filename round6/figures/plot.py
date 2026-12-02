"""Draw the report figures from the archived ngspice measurements."""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent/"results"
def rows(name):
    with (DATA / (name+".csv")).open() as f:
        return list(csv.DictReader(f))
def vec(data,key):
    return np.array([float(r[key]) for r in data])
def save(fig,name):
    path=HERE/(name+".svg")
    fig.savefig(path,bbox_inches="tight",pad_inches=.05,metadata={"Date":None})
    path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines())+"\n")
    plt.close(fig)
def line(ax,x,y,label=None,color="#164a68"):
    ax.plot(x,y,lw=1.65,label=label,color=color)
def limit(ax,y):
    ax.axhline(y,color="#7f6b50",ls=":",lw=1.0)
def pair():
    return plt.subplots(1,2,figsize=(7.25,2.25),layout="constrained")
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8,"axes.spines.right":False,
                     "axes.spines.top":False,"axes.grid":True,"grid.alpha":.23,"svg.fonttype":"none","svg.hashsalt":"ota-round6"})
n = np.load(DATA/"nominal.npz")
dc=rows("input")
swing=rows("swing")
sw=json.loads((DATA/"swing.json").read_text())
fig,(a,b)=pair()
line(a,vec(dc,"vic_V"),vec(dc,"gain_dB"))
limit(a,max(vec(dc,"gain_dB"))-3)
a.set(xlabel="Input common-mode voltage (V)",ylabel="Differential gain (dB)",xlim=(0,1.1))
line(b,vec(swing,"vod_V"),vec(swing,"gain_dB"),"Large-signal")
limit(b,sw["threshold_dB"])
for v in [sw["low_V"],sw["high_V"]]:b.axvline(v,ls="--",color="#9c5030",lw=1)
b.set(xlabel="Differential output (V)",ylabel="Large-signal gain (dB)",ylim=(sw["peak_dB"]-15,sw["peak_dB"]+1.5))
save(fig,"ranges")
fig,(a,b)=pair()
for key,color,label in [("dm","#164a68","Differential"),("cm","#a74b2a","Common mode")]:
    z=n[key];f=n["freq_Hz"]/1e6
    line(a,f,20*np.log10(np.abs(z)),label,color)
    pm=np.unwrap(np.angle(z))*180/np.pi
    if pm[0]>90:pm-=360
    line(b,f,pm,label,color)
for ax in [a,b]:ax.set_xscale("log");ax.set_xlim(.001,3000);ax.set_xlabel("Frequency (MHz)")
limit(a,0);limit(b,-120)
a.set_ylabel("Return ratio (dB)");b.set_ylabel("Phase (deg)");a.set_ylim(-65,115);b.set_ylim(-270,10);a.legend(frameon=False)
save(fig,"loops")
m=rows("dynamic")
nom=next(r for r in m if r["corner"]=="tt" and float(r["temp_C"])==27 and float(r["supply_V"])==1.1 and float(r["vic_V"])==.75)
t=n["time_s"]*1e9;y=n["step_V"]*1000
fig,(a,b)=pair()
line(a,t,y);a.set(xlabel="Time (ns)",ylabel="Differential output (mV)",xlim=(18,112))
for start,col,edge in [(25,"#164a68","rise"),(75.01,"#a74b2a","fall")]:
    mask=(t>start-.3)&(t<start+25)
    final=y[(t>start+48)&(t<start+49)].mean()
    base=y[(t>start-2)&(t<start-1)].mean()
    e=(y[mask]-final)/(final-base)*100
    line(b,t[mask]-start,e,edge.capitalize(),col)
    b.axvline(float(nom[edge+"_settle_relative_ns"]),ls=":",lw=1,color=col)
b.set(xlabel="Time after edge (ns)",ylabel="Signed error (% of final step)",xlim=(3,18),ylim=(-3,3))
b.axhspan(-.5,.5,alpha=.13,color="#468466");b.legend(frameon=False)
save(fig,"steps")
fig,(a,b)=pair()
line(a,n["noise_Hz"],n["noise_VrtHz"]*1e9)
a.set(xscale="log",yscale="log",xlabel="Frequency (Hz)",ylabel="Output noise (nV/√Hz)")
rej=rows("rejection_nominal")
for key,col,lab in [("cm_vop_dB","#164a68","CMRR"),("plus_vop_dB","#a74b2a","PSRR+"),("minus_vop_dB","#589673","PSRR−")]:
    line(b,vec(rej,"f_Hz"),vec(rej,key),lab,col)
b.set(xscale="log",xlabel="Frequency (Hz)",ylabel="Single-ended rejection (dB)");b.legend(frameon=False)
save(fig,"noise_rejection")
fig,(a,b)=pair()
base=[r for r in m if r["corner"]=="tt" and float(r["temp_C"])==27 and float(r["supply_V"])==1.1]
base.sort(key=lambda r:float(r["vic_V"]))
for k,color,title in [("dm_min_PM_deg","#164a68","Differential"),("cm_min_PM_deg","#a74b2a","Common mode")]:
    line(a,vec(base,"vic_V"),vec(base,k),title,color)
limit(a,60);a.set(xlabel="Input common-mode voltage (V)",ylabel="Phase margin (deg)");a.legend(frameon=False)
colors=["#164a68","#578b78","#df9565","#8f5268"]
for t,col in zip([-25,-20,27,85],colors):
    sub=[r for r in m if int(r["temp_C"])==t]
    b.scatter(np.maximum(vec(sub,"rise_settle_relative_ns"),vec(sub,"fall_settle_relative_ns")),vec(sub,"noise_uVrms"),label=f"{t} °C",s=9,alpha=.56,color=col)
limit(b,600);b.axvline(10,ls=":",color="#7f6b50");b.set(xlabel="Slower edge settling (ns)",ylabel="Integrated noise (µVrms)");b.legend(frameon=False,ncol=2,fontsize=6)
save(fig,"corners")
