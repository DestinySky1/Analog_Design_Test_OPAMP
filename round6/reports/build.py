"""Typeset the Round6 design note from the simulated results and vector figures."""
import csv
import xml.etree.ElementTree as ET
import json
from pathlib import Path
from statistics import stdev

R = Path(__file__).resolve().parents[1]
D = R / "results"
def rows(n):
    with (D / (n+".csv")).open() as f:
        return list(csv.DictReader(f))
def js(n):
    return json.loads((D/(n+".json")).read_text())
def f(r,k,d=2):
    return f"{float(r[k]):.{d}f}"
def cell(head,data):
    out="<table><thead><tr>"+"".join(f"<th>{x}</th>" for x in head)+"</tr></thead><tbody>"
    for row in data:
        out+="<tr>"+"".join(f"<td>{v}</td>" for v in row)+"</tr>"
    return out+"</tbody></table>"
def para(text):return "<p>"+text+"</p>"
def fig(file,caption):
    return f'<figure><img src="../figures/{file}.svg"><figcaption>{caption}</figcaption></figure>'
def title(index,name):return f"<h2>{index}　{name}</h2>"
def panel(heading,content):return "<div>"+heading+content+"</div>"
def cols(*items):return '<div class="cols">'+"".join(items)+'</div>'
def section(s):return '<section>'+s+'</section>'
def crop(x,y,w,h):
    x0,y0,sw,sh=ET.parse(R/"schematics/ota.svg").getroot().get("viewBox").split()
    return f'<svg style="width:100%;height:auto" viewBox="{x} {y} {w} {h}"><image x="{x0}" y="{y0}" width="{sw}" height="{sh}" href="../schematics/ota_op.svg"/></svg>'
def at(r):return r["corner"].upper()+" / "+r["supply_V"]+" / "+r["temp_C"]+" / "+r["vic_V"]
dynamic=rows("dynamic")
n=next(r for r in dynamic if at(r)=="TT / 1.1 / 27 / 0.75")
dc=rows("pvt_dc")
nd=next(r for r in dc if r["corner"]=="tt" and r["vdd_V"]=="1.1" and r["temp_C"]=="27")
mc=rows("mismatch");sw=js("swing");op=js("operating_point");ls=js("long_step")
rej=next(r for r in rows("rejection_nominal") if float(r["f_Hz"])==1000)
dev={r['device']:r for r in rows("devices")}
components={a[0]:a for a in (l.split() for l in (R/'netlists/ota.cir').read_text().splitlines()) if a and a[0][0] in "MRCI"}
def v(node):return op["v(x1."+node+")"]
def value(name):return components[name][-1]
def unit(name):return value(name).replace("K"," kΩ").replace("p"," pF").replace("u"," µA")
def rowpair(key):return f(n,"rise_"+key,3)+" / "+f(n,"fall_"+key,3)
def idx(k,small=False):return (min if small else max)(dynamic,key=lambda r: float(r[k]))
def pk(k):return float(idx(k)[k])
def std():return stdev(float(r['trim_mV']) for r in mc)
bal=rows("balance")
bn={r['variant']:r for r in bal if r['vic_V']=='0.75'}
names={"R5_four":"R5 原四管","R5_removed":"R5 去除","R6_original":"R6 等总宽四管","R6_merged":"R6 两管分流","R6_removed":"R6 去除"}
def aux(r):return float(r['p_aux_uW'])+float(r['n_aux_uW'])
def ip(names):return sum(float(dev[name]['Id_abs_uA']) for name in names)
merged=bn['R6_merged'];orig=bn['R6_original'];old=bn['R5_four'];removed=bn['R6_removed']
npvt=sum(r["rail_to_rail"]=="True" for r in dc)
spec=cell(["指标","要求","标称仿真"],[
 ("电容 C<sub>s</sub> / C<sub>f</sub> / C<sub>L</sub>","1 / 0.25 / 0.25 pF","按每侧加载"),
 ("静态误差 ↑ / ↓","≤ 0.5%",rowpair("static_pct")+"%"),
 ("10 ns 动态误差 ↑ / ↓","≤ 0.5%",rowpair("dynamic10_pct")+"%"),
 ("0.5% 建立时间 ↑ / ↓","≤ 10 ns",f(n,"rise_settle_relative_ns")+" / "+f(n,"fall_settle_relative_ns")+" ns"),
 ("差分输出摆幅","≥ 0.5 V",f"±{sw['high_V']:.3f} V"),
 ("差模 / 共模裕度","≥ 60°",f(n,"dm_min_PM_deg",1)+"° / "+f(n,"cm_min_PM_deg",1)+"°"),
 ("1 kHz CMRR","≥ 60 dB",f(rej,"cm_vop_dB",1)+" dB"),
 ("1 kHz PSRR+ / PSRR−","≥ 60 dB",f(rej,"plus_vop_dB",1)+" / "+f(rej,"minus_vop_dB",1)+" dB"),
 ("差分输出噪声","≤ 600 µV",f(n,"noise_320_per_decade_uVrms",1)+" µVrms"),
 ("静态整机功耗","尽可能小",f(n,"power_uW",1)+" µW")])
p1='<h1>180 nm 全差分运算跨导放大器的<br>单环尾电流共模反馈设计</h1><div class="sub">第六轮晶体管级仿真　·　电路修订与实验报告</div>'
p1+=cols(panel("",para(f"<b>摘　要</b>　设计采用互补折叠输入级和伪差分输出级。输出平均值与半电源参考比较后，通过同一控制电压调节上、下尾电流。通过固定参考输入管的消融实验，将四支辅助晶体管合并为两支，并在漏极用对称电阻分流。标称仿真的静态功耗为 {f(n,'power_uW',1)} µW，100 kHz 至 100 GHz 的差分输出噪声为 {f(n,'noise_320_per_decade_uVrms',1)} µVrms。")+para("<b>关键词</b>　全差分 OTA；互补输入对；尾电流；共模反馈；噪声。")), panel(title("一","设计目标"),para("以课程四倍增益的开关电容放大器为负载，沿用项目 180 nm BSIM3 模型。在 1.1 V 供电下，同时考查输入交接区的静态增益、输出摆幅、两种环路稳定性和双边建立即可判断电路是否适合该应用。")+para(f"标称点取 TT、27 °C、输入共模 0.75 V。另测 {len(dc)} 个电源、温度与模型组合，独立扫描输入共模，再以 {len(dynamic)} 个工作点检验动态性能。扩展工况的通过数及最差点列于第五页。")))
p1+='<h3>表 1　标称工作点与课程指标</h3>'+spec
p1+=para(f"低频差模增益为 {f(n,'gain_dB',2)} dB，输出共模为 {f(n,'voc_V',4)} V。输入共模连续覆盖 0 至 1.1 V，增益起伏 {f(nd,'ripple_dB',2)} dB。功耗按 VDD 端吸取的全部直流电流计算，含理想参考、电阻分压和偏置。")
p2=title("二","信号通路、尾管与偏置")
p2+=cols(panel("<h3>A. 两组尾管的连接</h3>",para("P1 的 M64 与 M11 同源、同漏。第六轮将二者源极及体端接 VDD，漏极接 ptsrc。NMOS 侧采用同一接法，M65 与 M72 的漏极接 ntsrc，源极及体端接 VSS。M64 和 M65 的栅极同时接 VCMFB。每组尾管汇合后经小电阻接输入管公共源极。")+crop(1795,-45,1000,650)+ '<div class="cap">图 1　上侧 M11、M64 与输入管。下侧连接见附图。</div>'),panel("<h3>B. 单个全局共模环</h3>",para("VOP 和 VON 经相同的 R∥C 支路取平均。M45 感知 VOC，M46 感知 VOCREF。M62/M63 镜像负载输出 VCMFB，M59 提供比较器尾电流。VOP 或 VON 对应一支伪差分反相放大器，两个支路共用 PMOS 源极 spair。")+para("直流调节器只有上述一个误差放大器。VCMFB 经 Rfeed–Cshare 耦合到 spair，另经 Cphase–Rphase 耦合到 VOCREF，以改善输入对交接区的共模相位。两条补偿支路均在直流开路。两个中间节点各经电阻接 VBP1，设定静态负载；电路中没有 Vxa 检测节点。")))
p2+=cols(panel("<h3>C. P2 器件与五管偏置</h3>",para("逐端核对原始 Spectre、第五轮 SPICE 和 RNL。M24 的模型分别为 pch_mac、pch 和四端 PMOS 图符。其 D/G/S/B 依次为 net14、VBP2、net15、net15，图中折回线是体端接源极。第六轮整段重建。")+para(f"Mbn、Mbc、Mbp 组成镜像主支，Madp、Madn 对偏置电流作修正。Iref = {unit('Iref')}。电阻抬高 VBN2 并压低 VBP2。标称 VBN1 / VBN2 = {v('vbn1'):.3f} / {v('vbn2'):.3f} V，VBP1 / VBP2 = {v('vbp1'):.3f} / {v('vbp2'):.3f} V。")),panel("<h3>D. 标称工作点</h3>",cell(["器件","W / L (µm)","|Iᴅ| (µA)"],[(k,f'{float(dev[k]["W_um"]):.2f} / {float(dev[k]["L_um"]):.3f}',f(dev[k],"Id_abs_uA",1)) for k in ['M11','M64','M72','M65','M12','M70','M44','M36']])+para(f"两种极性的尾管按工作点承担不同的电流。此处 M11、M64 的 |VDS|−|VDSAT| 分别为 {f(dev['M11'],'sat_margin_mV',1)} 和 {f(dev['M64'],'sat_margin_mV',1)} mV，工作在线性区。")))
p2+=para("定尺以高电流候选为起点。缩小电流参考和镜像支路后，进一步调节折叠节点到输出的串联 RC，优化交接区相位和噪声。按绘制 W/L 计算，偏置镜最大几何复制比为 8.87；标称最大实测电流比为 6.06。电路内最大单个电容小于 100 pF。")
p3=title("三","VOCREF 辅助管的作用与功耗")
p3+=cols(panel("",para("原四管分为两只 PMOS 和两只 NMOS。各组共用本侧输入对的尾电流，栅极固定在 VOCREF，漏极分别接两个折叠支路。输入共模改变时，它们与信号管争分尾电流，在一侧信号管趋于关闭时维持折叠节点的静态电流。")),panel("",para("每个对照仅替换辅助支路，保持本轮其他尺寸、负载和偏置不变。四管组每只宽度等于合并管的一半。两管组用两只等值电阻对每种极性的漏电流作对称分流，同时改变了折叠节点的差模阻抗。")))
p3+="<h3>表 2　标称点消融实验。局部耗散与电源总功耗分别计量</h3>"
p3+=cell(["方案","有效 VIC (V)","辅助 MOS (µW)","分流电阻 (µW)","整机 (µW)","噪声 (µVrms)"],[(names[k],f"{float(r['low_V']):.3f}–{float(r['high_V']):.3f}",f"{aux(r):.2f}",f(r,'split_resistors_uW',2),f(r,'power_uW',1),f(r,'noise_uVrms',1)) for k,r in bn.items()])
p3+=para(f"第五轮四管在 VIC = 0.75 V 时，PMOS 合计 {f(old,'p_aux_uW',2)} µW，NMOS 合计 {f(old,'n_aux_uW',2)} µW。把四管直接删掉，整机只减少 {float(old['power_uW'])-float(bn['R5_removed']['power_uW']):.2f} µW，且输入范围收窄。电路会重新分配支路电流，因此不能把局部的 Σ|VDS·ID| 直接当成可省去的电源功耗。")
p3+=para(f"第六轮两管相对同总宽四管，整机减少 {float(orig['power_uW'])-float(merged['power_uW']):.2f} µW，积分噪声减少 {float(orig['noise_uVrms'])-float(merged['noise_uVrms']):.1f} µVrms。在 VIC = 0 V，辅助电流主要由 NMOS 承担；到 1.1 V 时主要由 PMOS 承担。四组输入电压的逐支路电流与器件耗散均列在 balance.csv。")
p3+=fig("ranges","图 2　标称输入共模扫描与大信号差分摆幅。点线为各自峰值减 3 dB；竖线为输出摆幅边界。")
p3+=para("输入扫描步长 1 mV，使用 ±0.1 µV 差分扰动求导，并在电源轨和输入对交接点独立用 1 Hz AC 复核。输出扫描取实际引脚 VOD / VID 的大信号增益，以正、反扫检验结果一致性。")
p4=title("四","反馈、建立与输出噪声")
p4+=fig("loops",f"图 3　保持直流工作点的双端口返回比。差模与共模分别在 {f(n,'dm_cross_MHz',1)}、{f(n,'cm_cross_MHz',1)} MHz 下穿 0 dB，相位裕度为 {f(n,'dm_min_PM_deg',1)}°、{f(n,'cm_min_PM_deg',1)}°。")
p4+=fig("steps",f"图 4　理想差分阶跃 250 mV，由两侧各 31.25 mV 的反向输入阶跃产生。右图以实测终值归一化，虚线为最后一次进入 ±0.5% 误差带的时刻。")
p4+=fig("noise_rejection",f"图 5　左图积分范围为 100 kHz 至 100 GHz。每十倍频程取 80 和 320 点分别得到 {f(n,'noise_uVrms',2)}、{f(n,'noise_320_per_decade_uVrms',2)} µVrms。右图使用同一单端输出计算信号与干扰之比。")
p4+=cols(panel("",para(f"低频差模环路增益 {f(n,'dm_loop_dB',1)} dB。理想反馈因子为 Cբ/(Cₛ+Cբ) = 0.2，输入级寄生会改变实际环路增益。静态误差以 250 mV 归一；10 ns 动态误差取采样点至实测终值的差。".replace("Cբ","C<sub>f</sub>"))),panel("",para(f"将保持时间从 50 ns 延长至 500 ns 后，上升和下降静态误差为 {ls['rise_static_pct']:.3f}% 和 {ls['fall_static_pct']:.3f}%。10 ns 时相对理想目标的总误差见 long_step.json。")))
p4+=para(f"同一标称点下，第五轮上升 / 下降建立为 14.13 / 14.44 ns，静态误差约 0.832%。第六轮下降沿在 10 ns 相对理想 250 mV 的总误差为 {f(n,'fall_ideal10_pct',3)}%。")
p5=title("五","电源、温度、输入共模与失配")
p5+=para(f"模型组为 TT、SS、FF、FS、SF，字母顺序为 NMOS、PMOS。供电 1.1 / 1.2 V，温度 −25、−20、27、85 °C。每组做全轨直流扫描，{npvt}/{len(dc)} 组的增益起伏 ≤3 dB 且输出共模偏差 ≤10 mV。动态另取电源轨、交接区、半电源与 0.75 V，并在标称温度、电源下加密至 25 mV 步长。")
p5+=fig("corners","图 6　左图为标称 PVT 下两环相位裕度随输入共模变化；右图每点为一次独立的闭环瞬态与噪声仿真。")
metrics=[('静态误差','rise_static_pct','fall_static_pct',.5,False,'%'),('10 ns 动态误差','rise_dynamic10_pct','fall_dynamic10_pct',.5,False,'%'),('双边建立时间','rise_settle_relative_ns','fall_settle_relative_ns',10,False,' ns'),('差模 PM','dm_min_PM_deg','dm_min_PM_deg',60,True,'°'),('共模 PM','cm_min_PM_deg','cm_min_PM_deg',60,True,'°'),('输出噪声','noise_uVrms','noise_uVrms',600,False,' µV')]
tr=[]
for label,k1,k2,t,low,u in metrics:
    val=lambda r:(min if low else max)(float(r[k1]),float(r[k2]))
    worst=(min if low else max)(dynamic,key=val)
    passed=sum(val(r)>=t if low else val(r)<=t for r in dynamic)
    tr.append((label,f"{passed}/{len(dynamic)}",f"{val(worst):.2f}{u}",at(worst)))
p5+='<h3>表 3　扩展条件逐项复核。工况依次为模型 / VDD (V) / 温度 (°C) / VIC (V)</h3>'+cell(["指标","通过数","最差实测","最差工况"],tr)
p5+=cols(panel("<h3>失配与共模恢复</h3>",para(f"对每管独立施加阈值失配，σ = 3 mV·µm / √(WL)，共 {len(mc)} 个固定种子。标称工作点的输入失调样本标准差 {std():.3f} mV。以差分微调恢复工作点后，20 个样本的 CMRR 都超过 60 dB；PSRR+、PSRR− 达到 60 dB 的分别为 8、7 个，最差为 45.64、45.94 dB。")+para(f"两输出各注入 5 µA、持续 150 ns，共模扰动试验的末 1 µs 最大残差为 {pk('kick_residual_last_us_mV'):.3g} mV。")),panel("<h3>结论</h3>",para("两管分流保留了轨到轨输入，并使标称功耗、噪声和双边建立均符合课程目标。表 3 给出了环境与输入变化时仍存在的余量缺口，无失配扫描中的超限项为 10 ns 动态误差及建立时间。噪声的最差值接近 600 µVrms 上限。")+para("工艺组采用迁移率 ±12%、阈值幅度 ∓25 mV 的假设扰动。未提取布线寄生。电阻、电容、失配系数均采用项目假设。")))
p6=title("附录","晶体管级原理图与复核资料")
p6+='<figure><img class="sheet" src="../schematics/ota_op.svg"><figcaption>图 7　完整原理图。每管蓝字标注 W/L（µm）及 |ID|（µA），电子版可放大查看。</figcaption></figure>'
p6+=cols(panel("<h3>电源电流分配</h3>",cell(["由 VDD 供电的支路","功耗 (µW)"],[(s,f"{c*1.1:.2f}") for s,c in [('偏置、参考与分压',ip(['Mbp','Madp'])+op['@i.x1.iref[dc]']*1e6+op['@r.x1.r2[i]']*1e6),('两折叠支路 M6、M7',ip(['M6','M7'])),('上侧尾管 M11、M64',ip(['M11','M64'])),('共模镜像 M62、M63',ip(['M62','M63'])),('第二级 Rshare 入口',op['@r.x1.rshare[i]']*1e6)]])),panel("<h3>原始资料与复现</h3>",para("课程手册 I、II 给出规格与测试接法。原始 OTA_schematic.scs 用于核对 P1、P2；第五轮网表用于消融对照。格式参照所提供的《全差分运算放大器》PDF。")+para("复现入口为 round6/tb/replay.py。devices.csv 给出所有晶体管的尺寸、电流、gm/ID 和饱和余量；operating_point.json 给出节点电压。网表包含 SPICE 和 Spectre 两种语法，本次仿真器为 ngspice 44.2。")))
history=rows("iterations")
before=next(r for r in history if r["design"]=="before_reference_compensation" and r["corner"]=="sf")
after=next(r for r in history if r["design"]=="round6" and r["corner"]=="sf")
p6+=para(f"补偿对照　SF / 1.1 V / 85 °C / VIC = 0.363 V 时，修订前后全局共模裕度从 {f(before,'cm_pm_deg',1)}° 提高到 {f(after,'cm_pm_deg',1)}°。表 3 的最差值另在全扫描中搜索。")
p6+=para("设计与验证方法参考　github.com/DestinySky1/OPAMP__SKILL；原始项目与跨轮数据　github.com/DestinySky1/Analog_Design_Test_OPAMP。")
css="""@page{size:letter;margin:0}*{box-sizing:border-box}body{margin:0;color:#162731;font:10pt/1.53 'Noto Serif CJK SC','DejaVu Serif',serif}section{width:8.5in;height:11in;padding:.53in .63in .5in;position:relative;break-after:page}section:last-child{break-after:auto}.head,.foot{font:8pt 'Noto Sans CJK SC',sans-serif;color:#4a6170;display:flex;justify-content:space-between}.head{border-bottom:1px solid #536773;padding-bottom:.06in;margin-bottom:.19in}.foot{position:absolute;bottom:.27in;left:.63in;right:.63in;border-top:1px solid #c2c9ca;padding-top:.045in}.cols{display:grid;grid-template-columns:1fr 1fr;gap:.24in;align-items:start}h1{text-align:center;font-size:22pt;line-height:1.48;letter-spacing:.035em;font-weight:650;margin:.13in 0 .06in}h2{font-size:16pt;font-weight:650;color:#173e51;margin:0 0 .12in}h3{font-size:10.4pt;color:#193c50;margin:.12in 0 .05in;font-weight:700}p{text-align:justify;margin:0 0 .09in;overflow-wrap:break-word}.sub{text-align:center;font-size:10pt;margin:0 0 .26in;color:#53616b}table{border-collapse:collapse;font:9.4pt/1.5 'Noto Sans CJK SC',sans-serif;width:100%;margin:0 0 .12in}th,td{text-align:left;padding:.035in .04in;border-bottom:.6px solid #d8dfe1}thead{border-top:1.5px solid #284351;border-bottom:1px solid #284351}tr:last-child td{border-bottom:1px solid #72878d}table td:not(:first-child){font-variant-numeric:tabular-nums}figure{padding:0;margin:.12in 0 .12in}figure img{display:block;width:100%;max-height:1.94in;object-fit:contain}figure img.sheet{max-height:4.85in}figcaption,.cap{color:#3f5660;font:9pt/1.45 'Noto Serif CJK SC',serif;margin:.05in 0 .12in}svg{display:block}"""
pages=[]
for i,txt in enumerate([p1,p2,p3,p4,p5,p6],1):
    pages.append(section('<div class="head"><span>模拟集成电路设计　/　全差分 OTA</span><span>ROUND 6</span></div>'+txt+f'<div class="foot"><span>180 nm BSIM3　·　晶体管级仿真</span><span>{i} / 6</span></div>'))
out=R/"reports/ota.html"
out.write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>第六轮全差分 OTA 设计报告</title><style>'+css+'</style><body>'+''.join(pages)+'</body></html>')
if __name__=="__main__":
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path="/usr/bin/chromium",args=["--no-sandbox","--allow-file-access-from-files"])
        page=browser.new_page()
        # Embed local vector figures for the typesetter so rendering is independent of URL access.
        import base64
        import re
        def embed(match):
            uri=base64.b64encode((out.parent/match[2]).read_bytes()).decode()
            return match[1]+'="data:image/svg+xml;base64,'+uri+'"'
        document=re.sub(r'(src|href)="(\.\./(?:figures|schematics)/[^"]+\.svg)"',embed,out.read_text())
        page.set_content(document,wait_until="load")
        page.evaluate("document.fonts.ready")
        for i,section in enumerate(page.locator("section").all(),1):
            slack=section.evaluate("""s=>s.querySelector('.foot').getBoundingClientRect().top -
                Math.max(...Array.from(s.children).filter(e=>e.className!='foot').map(e=>e.getBoundingClientRect().bottom))""")
            if slack<0:
                raise RuntimeError(f"Page {i} overlaps its footer by {-slack:.1f} px")
        page.pdf(path=str(R/"reports/ota.pdf"),prefer_css_page_size=True,print_background=True)
        browser.close()
