"""Build the Chinese Round 7 report from the qualified netlist and archived measurements."""
import base64
import csv
import io
import json
from pathlib import Path
from statistics import stdev

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROUND = HERE.parents[1]
DATA = ROUND / "results/bias_steering"
SCHEM = ROUND / "schematics/bias_steering/ota.svg"
PAPER = "https://people.eecs.berkeley.edu/~pister/140sp17/resources/HogervorstRail2Rail1994.pdf#page=3"


def rows(name):
    with (DATA / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


def num(row, key):
    return float(row[key]) if row[key] else float("nan")


def f(row, key, places=2):
    x = num(row, key)
    return f"{x:.{places}f}" if np.isfinite(x) else "未建立"


def table(headings, records):
    header = "".join(f"<th>{v}</th>" for v in headings)
    body = "".join("<tr>"+"".join(f"<td>{v}</td>" for v in record)+"</tr>" for record in records)
    return f"<table><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table>"


def case(row):
    return f'{row["corner"].upper()} / {float(row["supply_V"]):g} / {float(row["temp_C"]):g} / {float(row["vic_V"]):g}'


def sides(row, metric, places=2):
    return " / ".join(f(row, edge+"_"+metric, places) for edge in ("rise","fall"))


def chart(draw, height=2.15):
    fig, ax = plt.subplots(1, 2, figsize=(9.5,height), layout="constrained")
    draw(ax)
    for axis in ax:
        axis.grid(alpha=.2)
        axis.spines[["right","top"]].set_visible(False)
    out = io.StringIO()
    fig.savefig(out,format="svg",metadata={"Date":None})
    plt.close(fig)
    return out.getvalue()[out.getvalue().index("<svg"):]


def main():
    dc, dyn, rc, mc = map(rows, ["pvt_dc","dynamic","rc_controls","mismatch"])
    n = next(r for r in dyn if case(r)=="TT / 1.1 / 27 / 0.75")
    nom_ctrl = next(r for r in rc if case(r)==case(n) and r["variant"]=="selected")
    dcn = next(r for r in dc if r["corner"]=="tt" and r["temp_C"]=="27" and r["vdd_V"]=="1.1")
    devices = {r["device"]:r for r in rows("devices")}
    op = json.loads((DATA/"operating_point.json").read_text())
    swing = json.loads((DATA/"swing.json").read_text())
    rej = next(r for r in rows("rejection_nominal") if float(r["f_Hz"])==1000)
    parts = {w[0]:w for l in (ROUND/"netlists/bias_steering/ota.cir").read_text().splitlines()
             if l.startswith(("M","C","I","R")) and (w:=l.split())}
    ab = rows("input_controls")
    cur = rows("currents")
    gm = rows("gm")
    v = np.array([num(r,"vic_V") for r in gm])
    g = np.abs([num(r,"gm_diff_mS") for r in gm])
    cnt = sum(r["rail_to_rail"]=="True" for r in dc)
    with np.load(DATA/"nominal.npz") as waves:
        def nominal_plot(axes):
            axes[0].semilogx(waves["freq_Hz"]/1e6,20*np.log10(abs(waves["dm"])),label="Differential")
            axes[0].semilogx(waves["freq_Hz"]/1e6,20*np.log10(abs(waves["cm"])),label="Common mode")
            axes[0].axhline(0,color="#444",lw=.7)
            axes[0].set(xlabel="Frequency (MHz)",ylabel="Return ratio (dB)",xlim=(.001,1500),ylim=(-60,110))
            axes[0].legend(fontsize=8)
            axes[1].plot(waves["time_s"]*1e9,waves["step_V"]*1e3)
            axes[1].set(xlabel="Time (ns)",ylabel="Differential output (mV)",xlim=(10,120))
        plot1 = chart(nominal_plot)
    first_pass = next(r for r in rows("sizing") if r["variant"]=="first_pass" and case(r)==case(n))
    load_only = next(r for r in rows("sizing") if r["variant"]=="load_only" and case(r)==case(n))
    metrics = table(["标称指标","课程目标","本次实测"], [
        ("直流差模增益、输出共模","共模距 VDD/2 ≤ 10 mV",f'{f(n,"gain_dB")} dB，{f(n,"voc_V",4)} V'),
        ("输入共模、差分输出摆幅","输入全轨，输出至少 ±0.5 V",f'0–1.1 V，{swing["low_V"]:.3f} 至 +{swing["high_V"]:.3f} V'),
        ("静态误差 ↑ / ↓","≤ 0.5%",sides(n,"static_pct",3)+"%"),
        ("10 ns 动态误差 ↑ / ↓","≤ 0.5%",sides(n,"dynamic10_pct",3)+"%"),
        ("10 ns 对理想步幅误差 ↑ / ↓","附列系统总误差",sides(n,"ideal10_pct",3)+"%"),
        ("0.5% 双边建立时间","≤ 10 ns",sides(n,"settle_relative_ns")+" ns"),
        ("差模 / 共模最小相位裕度","各 ≥ 60°",f'{f(n,"dm_min_PM_deg")}° / {f(n,"cm_min_PM_deg")}°'),
        ("输出噪声、静态功耗","≤ 600 µVrms，功耗尽量小",f'{f(n,"noise_uVrms")} µVrms，{f(n,"power_uW")} µW'),
        ("1 kHz CMRR / PSRR+ / PSRR−","各 ≥ 60 dB"," / ".join(f(rej,k,1) for k in ["cm_vop_dB","plus_vop_dB","minus_vop_dB"])+" dB")])
    page1 = f"""<h1>互补折叠 OTA 的输入电流分配与闭环验证</h1>
<p>从合并的 Round 6 和 Round 7 阶段网表（4266b3a）出发，比较跨尾镜像与折叠节点分流。候选四只输入辅助管均接五管偏置的 VBN1，保留单个全局共模环及独立上下拉栅驱动。{cnt}/{len(dc)} 组直流扫描达到全轨输入判据。初次联调标称静态误差为 {f(first_pass,"rise_static_pct",3)}%；只改一级负载后为 {f(load_only,"rise_static_pct",3)}%，上升建立变为 {f(load_only,"rise_settle_relative_ns",2)} ns。再联调输入对、Class-AB 驱动与补偿，得到下表结果。扩展动态工况见第 4 页。</p>
<h2>标称测量</h2><p>TT、1.1 V、27 °C、输入共模 0.75 V。每侧 Cs / Cf / CL 为 1 / 0.25 / 0.25 pF。250 mV 差分输出阶跃以实测终值为建立基准，静态误差以理想步幅为基准。噪声为 100 kHz–100 GHz 差分输出积分值。</p>{metrics}{plot1}
<p class="caption">图 1　标称双端口返回比与同一网表的闭环差分阶跃。所有向下的 0 dB 交越均计入裕度。</p>"""
    names = {"archived_four":"交接版，VOCREF 四管","mirror_x3":"跨尾电流镜 3:1","mirror_x1":"跨尾电流镜 1:1","mirror_x035":"跨尾电流镜 0.35:1",
             "separate_bias":"原尺寸，P→VBP1、N→VBN1","common_bias":"原尺寸，两侧→VBN1","resized_first":"初次联调，两侧→VBN1","selected":"最终定尺，两侧→VBN1"}
    variants = table(["同台标称比较","有效 VIC (V)","最大输出共模偏差 (mV)"],[
        (names[r["variant"]],f'{f(r,"low_V",3)}–{f(r,"high_V",3)}',f(r,"max_cm_error_mV")) for r in ab])
    def inputs(ax):
        for dev,label in [("M12","P input"),("MPbal0","P auxiliary"),("M70","N input"),("MNbal0","N auxiliary")]:
            ax[0].plot([num(r,"vic_V") for r in cur],[num(r,dev+"_Id_uA") for r in cur],".-",label=label)
        ax[0].set(xlabel="Input common mode (V)",ylabel="Drain current per device (µA)")
        ax[0].legend(fontsize=7,ncol=2)
        ax[1].plot(v,g)
        ax[1].set(xlabel="Input common mode (V)",ylabel="Effective first-stage |Gm| (mS)")
    b=rows("mirror_currents")[0]
    branch=table(["VIC (V)","M12 / MPbal0 (µA)","M70 / MNbal0 (µA)","M1 / M5 余量 (mV)"],[
        (f(r,"vic_V"),f'{f(r,"M12_Id_uA",1)} / {f(r,"MPbal0_Id_uA",1)}',f'{f(r,"M70_Id_uA",1)} / {f(r,"MNbal0_Id_uA",1)}',
         f'{f(r,"M1_sat_margin_mV",1)} / {f(r,"M5_sat_margin_mV",1)}') for r in cur if float(r["vic_V"]) in (0,.50,.75,1.1)])
    page2 = f"""<h1>输入对如何交接电流</h1>
<p>Hogervorst 等在 3 V 电路中用电流开关与 3:1 镜将闲置尾电流转给有源输入对。强反型平方律下，四倍尾电流可使单对跨导近似翻倍。论文第 3 页还讨论双开关同时导通时的正反馈。这里以实际 180 nm 模型检验镜像顺从电压与全轨响应。<a href="{PAPER}">论文第 II 节、图 4 及第 3 页</a></p>
{variants}<p>3:1 对照沿用阶段版尺寸，将两侧开关分别接到对侧尾镜，同沟道长度 0.6 µm。在低轨，PMOS 镜参考支路 {f(b,"MsteerPR_uA",1)} µA，镜出 {f(b,"MsteerPO_uA",1)} µA，实测仅 {num(b,"MsteerPO_uA")/num(b,"MsteerPR_uA"):.2f} 倍。低轨 VCMFB 达 {f(b,"vcmfb_V",3)} V。该对照未实现论文的供电检测保护。</p>
{chart(inputs)}<p class="caption">图 2　左图取一侧实际支路；右图在一级差分输出间接 0 V 电流探针，通过 ±0.1 µV 微扰测得短路差分跨导。全轨 |Gm| 为 {g.min():.3f}–{g.max():.3f} mS，峰峰差为均值的 {np.ptp(g)/g.mean()*100:.1f}%。</p>
{branch}<p>net1 满足 I9 = I12 + IPaux + I1，net8 满足 I7 = I70 + INaux + I5。九个共模点的尾端与折叠支路最大 KCL 残差为 {max(num(r,"max_branch_kcl_residual_uA") for r in cur):.2g} µA。各管工作区见 regions.csv。</p>"""
    readback = devices
    def value(name):
        raw = parts[name][3]
        return raw.replace("u"," µ").replace("K"," k").replace("p"," p")
    bias = " / ".join(f'{op["v(x1."+k+")"]:.3f}' for k in ["vbn1","vbn2","vbp1","vbp2"])
    sel = [r for r in rc if case(r) in [case(n),"FF / 1.2 / -25 / 0.6"]]
    choices=[("selected","当前候选"),("archived_servo","换回 92 pF + 1.020 kΩ"),("source_rc","加源极 R∥C"),("source_r","仅加源极 R"),("servo_open","断开 VCMFB 串联 RC"),("source_rc_servo_open","源极 R∥C，断开串联 RC"),("no_sense_caps","去除取样旁路电容"),("no_fold_caps","去除跨级补偿电容")]
    ctlrows=[]
    for k,label in choices:
        rr=[next(r for r in sel if r["variant"]==k and r["corner"]==cc) for cc in ["tt","ff"]]
        ctlrows.append((label, *(f(r,"cm_min_PM_deg",1) for r in rr),f(rr[1],"kick_residual_last_us_mV",2),sides(rr[0],"settle_relative_ns",1)))
    controls=table(["同尺寸独立对照","TT 共模 PM (°)","FF 共模 PM (°)","FF 恢复残差 (mV)","TT 建立 ↑/↓ (ns)"],ctlrows)
    page3 = f"""<h1>偏置、Class-AB 与单环补偿</h1>
<p>Iref = {value("Iref")}A，Mbn 与 Mbc 同长、同宽、共栅，几何比 1:1；标称电流比分别以 Mbc/Mbn 计为 {num(readback["Mbc"],"Id_abs_uA")/num(readback["Mbn"],"Id_abs_uA"):.3f}。Mbp、MshiftP、MshiftN 与上述两管产生 VBN1 / VBN2 / VBP1 / VBP2 = {bias} V。原始 Spectre 中 P2 的 M24 使用 pch_mac，D/G/S/B 为 net14/VBP2/net15/net15。</p>
<p>上尾为 M11∥M64，下尾为 M72∥M65，VCMFB 同时驱动两只调节管。R0/R1 与 Cf0/Cf1 对称取样，M45 接 VOC、M46 接 VOCREF。两侧浮置 Class-AB 驱动的上、下拉栅极各自独立。标称 M44/M36 静态电流为 {f(nom_ctrl,"pullup_idle_uA",1)} / {f(nom_ctrl,"pulldown_idle_uA",1)} µA；在 250 mV 阶跃中，VOP 净拉出／灌入峰值为 {f(nom_ctrl,"net_source_peak_uA",1)} / {f(nom_ctrl,"net_sink_peak_uA",1)} µA。</p>
<h2>两处共模 RC 的独立去留实验</h2>
<p>源极退化对照在 M45、M46 各自源极与 net23 之间加入 1.129 kΩ∥10.988 pF。另一路从 VCMFB 经 {value("Cservo")}F、{value("Rservo")}Ω 串联至 VSS；断开时同时移去两个元件。TT 为标称点，FF 为 1.2 V、−25 °C、VIC = 0.6 V。</p>{controls}
<p>共模扰动对两个输出各注入 5 µA、持续 150 ns。用 0.1 ns 最大步长另行复测两种工况，末 1 µs 最大误差记录于 recovery.csv。FF 点断开串联支路后输出持续大幅振荡；保留支路时可恢复，但共模裕度仍低于 60°。源极退化对照在该点增加约 2°，最终候选保留直接共源接法。</p>
<h2>实际补偿节点</h2><p>Cfold0/Cfold2 各 {value("Cfold0")}F，分别直接跨接 net1–VOP 和 net3–VON。取样电容各 {value("Cf0")}F，分别位于 VOP–VOC 和 VON–VOC。一级高阻节点 VON1、VOP1 经 {value("Rx0")}Ω 接 VBP1。原理图在第 5 页。</p>"""
    def pair_metric(r, names):
        z=[num(r,k) for k in names]
        return max(z) if np.isfinite(z).all() else float("inf")
    tests=[("静态误差 (%)",lambda r:pair_metric(r,["rise_static_pct","fall_static_pct"]),.5,False),
           ("10 ns 动态误差 (%)",lambda r:pair_metric(r,["rise_dynamic10_pct","fall_dynamic10_pct"]),.5,False),
           ("0.5% 双边建立 (ns)",lambda r:pair_metric(r,["rise_settle_relative_ns","fall_settle_relative_ns"]),10,False),
           ("差模 PM (°)",lambda r:num(r,"dm_min_PM_deg"),60,True),
           ("共模 PM (°)",lambda r:num(r,"cm_min_PM_deg"),60,True),
           ("差分输出噪声 (µVrms)",lambda r:num(r,"noise_uVrms"),600,False),
           ("扰动末段残差 (mV)",lambda r:num(r,"kick_residual_last_us_mV"),1,False)]
    evidence=[]
    all_pass=np.ones(len(dyn),dtype=bool)
    for label,fn,lim,minimum in tests:
        vals=np.array([fn(r) for r in dyn])
        ok=(vals>=lim if minimum else vals<=lim)&np.isfinite(vals)
        all_pass &= ok
        idx=(np.argmin if minimum else np.argmax)(vals)
        z=vals[idx]
        evidence.append((label,("≥ " if minimum else "≤ ")+str(lim),f'{sum(ok)}/{len(dyn)}',f"{z:.2f}" if np.isfinite(z) else "未建立",case(dyn[idx])))
    mcitems=[("CMRR","cm_vop_dB"),("PSRR+","plus_vop_dB"),("PSRR−","minus_vop_dB")]
    mctext="，".join(f'{label} 为 {sum(num(r,k)>=60 for r in mc)}/20（最低 {min(num(r,k) for r in mc):.1f} dB）' for label,k in mcitems)
    def corners(ax):
        for corner in ["tt","ff","ss","fs","sf"]:
            subset=[r for r in dyn if r["corner"]==corner]
            x=[num(r,"vic_V") for r in subset]
            ax[0].scatter(x,[num(r,"cm_min_PM_deg") for r in subset],s=7,alpha=.55,label=corner.upper())
            ax[1].scatter([pair_metric(r,["rise_settle_relative_ns","fall_settle_relative_ns"]) for r in subset],
                          [num(r,"noise_uVrms") for r in subset],s=7,alpha=.55)
        ax[0].axhline(60,color="#444",lw=.8,ls="--")
        ax[0].legend(fontsize=6,ncol=3)
        ax[0].set(xlabel="Input common mode (V)",ylabel="CM phase margin (deg)")
        ax[1].axhline(600,color="#444",lw=.8,ls="--")
        ax[1].axvline(10,color="#444",lw=.8,ls="--")
        ax[1].set(xlabel="Slower settling edge (ns)",ylabel="Output noise (µVrms)")
    history = []
    for label, folder in [("Round 6",ROUND.parent/"round6/results"),
                          ("Round 7 交接四管",ROUND/"results"),
                          ("VBN1 初次定尺",ROUND/"results/bias_steering_first_pass"),
                          ("VBN1 最终候选",DATA)]:
        with (folder/"pvt_dc.csv").open() as inp:
            dc_rows=list(csv.DictReader(inp))
        with (folder/"dynamic.csv").open() as inp:
            grid=list(csv.DictReader(inp))
        history.append([label,sum(r["rail_to_rail"]=="True" for r in dc_rows),
                        sum(pair_metric(r,["rise_settle_relative_ns","fall_settle_relative_ns"])<=10 for r in grid),
                        sum(num(r,"dm_min_PM_deg")>=60 for r in grid),
                        sum(num(r,"cm_min_PM_deg")>=60 for r in grid),
                        sum(num(r,"noise_uVrms")<=600 for r in grid)])
    page4=f"""<h1>工艺、电源、温度与阈值失配</h1>
<p>TT、SS、FF、FS、SF 在 1.1/1.2 V 与 −25/−20/27/85 °C 交叉组成 40 组直流扫描，步长 1 mV，双向复查。输入有效要求正差模增益、距全程峰值 ≤ 3 dB、共模偏差 ≤ 10 mV。全组最大增益起伏 {max(num(r,"ripple_dB") for r in dc):.2f} dB，最大共模偏差 {max(num(r,"max_voc_error_mV") for r in dc):.2f} mV。动态复用历史 338 个工作点，同时满足下表七项的有 {sum(all_pass)} 个。</p>
{table(["指标","限值","通过","最差值","模型 / VDD / °C / VIC"],evidence)}
{table(["同台通过数","全轨 /40","双边建立 /338","差模 PM /338","共模 PM /338","噪声 /338"],history)}
{chart(corners)}<p class="caption">图 3　每个点均来自独立工作点的双端口返回比或闭环瞬态、噪声测量。竖线与横线标明课程限值。</p>
<p>20 个独立阈值扰动种子按 σ = 3 mV·µm/√(WL) 生成。标称点先以差模微调恢复工作点，再按同一单端 VOP 测 1 kHz 抑制比。以 60 dB 为限，{mctext}。输入微调样本标准差 {stdev(num(r,"trim_mV") for r in mc):.3f} mV。</p>
<p>验收范围为项目 180 nm BSIM3 晶体管级仿真。工艺角采用迁移率 ±12% 与阈值幅度 ∓25 mV 扰动。版图提取、代工厂统计模型与硅测仍待验证。</p>"""
    schematic_uri="data:image/svg+xml;base64,"+base64.b64encode(SCHEM.read_bytes()).decode("ascii")
    page5=f"""<h1>候选网表的完整晶体管原理图</h1>
<p>按实际器件端口绘制。上行依次为五管偏置、上侧输入和下侧输入；下行为输出取样与误差放大器、Class-AB 偏置、折叠支路与双侧输出。可在 PDF 中放大查看。</p>
<img class="schematic" src="{schematic_uri}" /><p class="caption">图 4　RNL 0.4 / core 0.6.3。仿真文件 netlists/bias_steering/ota.cir，原理图源 schematics/bias_steering/ota.sp。跨区同名节点电气连接，晶体管体端以网表 D/G/S/B 为准。</p>"""
    css="""@page{size:A4;margin:0}@page wide{size:A4 landscape;margin:0}*{box-sizing:border-box}body{margin:0;font:9.8pt/1.6 'Noto Serif CJK SC',serif;color:#182d37}.page{width:210mm;min-height:297mm;padding:13mm 16mm 12mm;page-break-after:always;position:relative}.wide{page:wide;width:297mm;min-height:210mm}.page:last-child{page-break-after:auto}header,footer{font:8pt 'Noto Sans CJK SC',sans-serif;color:#526b73}header{border-bottom:1px solid #81979b;padding-bottom:2mm}footer{position:absolute;bottom:7mm;right:16mm}h1{font-size:19pt;line-height:1.35;margin:5mm 0 3mm}h2{font-size:12pt;color:#254e60;margin:4mm 0 1mm}p{margin:2mm 0 3mm}table{width:100%;border-collapse:collapse;font:8.5pt/1.35 'Noto Sans CJK SC',sans-serif}th,td{padding:1.6mm 1.4mm;text-align:left;border-bottom:.4pt solid #ccd6d9}th{background:#eaf0f2;color:#244957;font-weight:600}.caption{font-size:8.4pt;color:#47606a}svg{max-width:100%;height:auto;display:block;margin-top:3mm}.schematic{width:100%;height:125mm;object-fit:contain}a{color:#1d566b}"""
    pages=[page1,page2,page3,page4,page5]
    doc="<!doctype html><html lang='zh-CN'><meta charset='utf-8'><title>Round 7 输入电流分配实验</title><style>"+css+"</style><body>"
    for i,content in enumerate(pages,1):
        doc+=f'<section class="page {"wide" if i==5 else ""}"><header>模拟集成电路设计　/　全差分 OTA 晶体管级实验</header>{content}<footer>Round 7　·　{i} / 5</footer></section>'
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path="/usr/bin/chromium",args=["--no-sandbox"])
        page=browser.new_page()
        page.set_content(doc+"</body></html>",wait_until="load")
        page.evaluate("document.fonts.ready")
        assert page.locator(".schematic").evaluate("img => img.complete && img.naturalWidth > 0")
        page.pdf(path=str(HERE/"ota.pdf"),prefer_css_page_size=True,print_background=True)
        browser.close()


if __name__=="__main__":
    main()
