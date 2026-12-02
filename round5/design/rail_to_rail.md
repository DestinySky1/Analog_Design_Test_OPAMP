# 第五轮 · 互补折叠共源共栅轨到轨输入 OTA

在 180 nm 模型、1.10 V 电源、27 °C、每个输出对地 450 fF 下，**输入共模范围为 0.000–1.100 V，差分输出摆幅为 −1.020 至 +1.020 V（2.040 Vpp）**。两项都按各自增益曲线的峰值减 3 dB 取界。输入共模扫过全程时增益变化 1.52 dB。新版在标称输入共模 0.75 V 下的上升／下降建立时间为 14.13／14.44 ns，超过原先的 10 ns 目标。

![左图为增益随差分输出电压变化，右图为直流增益随输入共模电压变化](../figures/rail_to_rail/input_output_ranges.png)

[中文设计说明 PDF](../reports/rail_to_rail_design_zh.pdf) · [双图矢量 PDF](../figures/rail_to_rail/input_output_ranges.pdf) · [SPICE](../netlists/rail_to_rail/ota.cir) · [Spectre](../netlists/rail_to_rail/ota.scs) · [输入曲线数据](../results/rail_to_rail/input_range.csv) · [输出曲线数据](../results/rail_to_rail/output_swing.csv) · [28 nm 参考网表](../netlists/OTA_schematic.scs)

## 两条曲线如何测量

- **左图固定输入共模为 0.75 V。** 令 $V_{OD}=V_{OP}-V_{ON}$，$V_{ID}=V_{IP}-V_{IN}$。直流测试台用差分反馈逐点设置输出，读回 OTA 引脚的实际电压，绘制 $20\log_{10}|V_{OD}/V_{ID}|$。在原点取导数极限。峰值 61.42 dB，横虚线为 58.42 dB，两处交点给出正、负摆幅。正扫与回扫相符。CSV 还提供同一工作点的局部微分增益，便于另行按小信号口径评估。
- **右图固定普通六端 OTA 内部的输出共模参考为半电源。** $V_{ICM}=(V_{IP}+V_{IN})/2$ 从 0 递增到 1.10 V，步长 1 mV，以 ±0.1 µV 差分扰动取中心差分 $A_d=\partial V_{OD}/\partial V_{ID}$。另做反扫，并在两轨和交接点用零差分直流偏置的 1 Hz AC 分析交叉核对。增益峰值 62.36 dB（0.561 V），最低 60.84 dB（0.395 V），3 dB 线为 59.36 dB。橙色竖线位于实际电源轨，两轨的增益仍高于门限。
- 输出共模另测。固定输入共模为 0.75 V，扫描内部共模参考，并要求相对半电源工作点增益下降 ≤3 dB、实际输出均值跟踪误差 ≤10 mV。包含标称工作点的指令范围为 **0.3805–0.5967 V**，该段实测输出共模约 0.3885–0.5867 V。[完整区间](../results/rail_to_rail/output_cm.csv)

## 第一级的电流路径

![RNL 晶体管图，左侧 PMOS 输入对向下折叠，右侧 NMOS 输入对向上折叠，中部两节点驱动第二级](../schematics/rail_to_rail/stage1.svg)

[可编辑 RNL 源文件](../schematics/rail_to_rail/stage1.sp) · [矢量晶体管图](../schematics/rail_to_rail/stage1.svg)

从左侧 M12/M13 和右侧 M70/M71 的栅极都能直接追到 VIP/VIN。**低共模**时，M11 从 VDD 供电，PMOS 输入对的漏电流注入 net1/net3，再经下侧 NMOS 共栅管 M1/M10 折回 VON1/VOP1。**高共模**时，M72 将尾电流引到 VSS，NMOS 输入对从 net8/net9 吸电流，信号经上侧 PMOS 共栅管 M5/M4 折回同一对高阻节点。按图中的差分极性接线后，两条路径给第二级的差分激励同向。在 0.528 V 附近，两种输入管的单管跨导均约 0.714 mS；在 0 V，由 M12 提供约 1.232 mS，在 1.1 V，由 M70 提供约 1.734 mS。

MPbal0/1、MNbal0/1 的栅极接半电源 VOCREF。它们和相应输入管共源、共漏，在交接区重新分配尾电流。图中导线交叉处以实心圆表示电气连接，带同名标签的栅极共网。体端和 W/L 均可在 RNL 的 D/G/S/B 器件行中核对。原 28 nm 报告的 PMOS 输入支路仍可辨认，右侧 NMOS 输入组和两组平衡管是为轨到轨输入所作的拓扑改动。

## 定尺和迭代依据

沿用指定 skill 的规格、单管表、分级定尺、整机反馈验证顺序。小信号一阶估算为 $i_{od,1}\simeq(g_{mp}+g_{mn})v_{id}$，$A_d\simeq G_{m,1}R_{out,1}A_2$。这给出两个独立的定尺条件：两端至少有一对输入管提供足够跨导，且交接时跨导和折叠节点输出电阻的变化不把增益拉出窗口。3 dB 允许的最大增益比为 $10^{3/20}=1.413$，标称实测最大／最小比为 1.191。[OPAMP__SKILL 设计流程](https://github.com/DestinySky1/OPAMP__SKILL/tree/8305966)

用同一张 BSIM3 卡、10 µm 单管、0.18 µm 沟道，在实际源体偏置和漏源电压下，以 2 mV 步长扫描栅压，取 $J_D=|I_D|/W$、$g_m/I_D$，再用 $W=|I_{D,\mathrm{branch}}|/J_D$ 回代。低轨 M12 支路为 53.30 µA，单管电流密度 0.2830 µA/µm，回算约 188 µm；高轨 M70 支路为 67.85 µA，电流密度 0.2615 µA/µm，回算约 259 µm。整机按全程增益起伏选用 **PMOS 200/0.18 µm、NMOS 270/0.18 µm**；平衡管分别取主对宽度的 0.65 倍。单管回算值与最终尺寸分别记录，便于检查宽度效应和模型近似。[单管扫描](../results/rail_to_rail/mos_sweep.csv) · [工作点与宽度回代](../results/rail_to_rail/sizing.csv)

| 同台复跑的网表 | 按峰值 −3 dB 的输入区间 | VSS／VDD 处增益 | 第一级共模环路最小相位裕度，输入 0.55 V |
|---|---:|---:|---:|
| 旧第五轮，电平移位加 PMOS 对 | 0.568–1.094 V | −32.30／−1.13 dB | 旧版环路结构不同 |
| 双折叠，输入和尾管初始尺寸 | 0–0.496 V | 73.73／67.42 dB | −113.2° |
| 配平尺寸并加两条 2.4 MΩ 级间反馈 | 0–1.100 V | 61.79／61.90 dB | 8.9° |
| 级间共模补偿后 | 0–1.100 V | 61.79／61.90 dB | 74.0° |

旧版若再加上输出共模跟踪条件，先前复核给出的有效输入区间更窄，约 0.604–0.861 V。双折叠初值的高轨仍有增益，但比该版峰值低 6.31 dB。两条级间反馈电阻降低了增益对折叠节点输出电阻的敏感度。第一级以 Rxs0/1 检测 VON1/VOP1 的均值，Mx1–Mx4 驱动 M64/M65 修正上下支路电流；30 pF 与 1 kΩ 串联接在级间共模控制节点，改善交越附近的相位。输出级另用 VOC 控制两侧推挽校正管。表中最后两行只相差这条串联 RC。[迭代对照数据](../results/rail_to_rail/iterations.csv) · [可复跑的网表差分](../tb/rail_to_rail/iterations.py)

## 偏置、稳定性与速度

40 组组合覆盖 TT、SS、FF、FS、SF，电源 1.1／1.2 V，温度 −25、−20、27、85 °C。每组独立求本组峰值，并要求全程增益同极性、相对峰值下降 ≤3 dB、输出均值相对半电源的误差 ≤10 mV。40/40 满足；最差增益起伏 **2.18 dB**，最大输出共模误差 **3.24 mV**。SS 等组合沿用仓库对迁移率和阈值的应力扰动，属于模型敏感度测试。[逐组数据](../results/rail_to_rail/pvt.csv)

| 标称输入共模 | 差模增益 | 差模交越 | 差模／第一级共模／输出共模相位裕度 | 250 mV 上升／下降建立 |
|---:|---:|---:|---:|---:|
| 0 V | 61.79 dB | 37.82 MHz | 76.3°／83.5°／68.7° | 16.82／16.76 ns |
| 0.55 V | 62.34 dB | 40.92 MHz | 70.2°／74.0°／72.9° | 10.57／10.56 ns |
| 0.75 V | 61.42 dB | 38.39 MHz | 68.4°／89.6°／68.7° | 14.13／14.44 ns |
| 1.10 V | 61.90 dB | 40.60 MHz | 67.5°／91.1°／68.2° | 14.66／14.78 ns |

建立时间沿用原 1 pF／250 fF 电容反馈测试台、每侧 250 fF 负载，按相对最终值的 0.5% 误差带测量。标称 45 个输入工作点最慢边沿 **18.36 ns**；全部 162 个动态工作点最慢 **28.34 ns**，相对理想 250 mV 的最终幅值误差最高为 **1.15%**。三个环路均检查全部下降交越。162 点中差模和输出共模最低裕度分别为 61.16° 和 61.14°；第一级共模在 SF、1.1 V、85 °C、输入 0.55 V 降至 **21.59°**。上述直流范围成立；原先的 10 ns 建立和全角落 60° 裕度仍有缺口。[动态测试明细](../results/rail_to_rail/dynamic.csv)

另用两个独立理想电压源做了轨边的有限幅度验证。低轨时分别将 VIP 或 VIN 从 0 拉高 50 µV，高轨时分别从 1.1 V 下拉 50 µV，全过程两个输入均在供电区间内。低、高轨输出差分幅度分别为 ±61.44 mV 和 ±62.20 mV，与端点 AC 增益吻合。[双极性轨边脉冲](../results/rail_to_rail/rail_pulses.csv)

1 kHz、输入共模 0.75 V、标称完全匹配时，差分输出对称抵消，单端 VOP 的 CMRR／PSRR+／PSRR− 分别为 132.87／61.33／61.51 dB。20 个阈值失配样本逐例调零后，对差分输出计算，三项样本最低值分别为 **67.10／44.20／44.19 dB**。[匹配与失配明细](../results/rail_to_rail/rejection_1kHz.csv)

## 复跑

从仓库根目录运行，依赖 Python、NumPy、Matplotlib 和 ngspice。RNL 源文件及 SVG 已提交，重绘使用 RNL 0.6.3。

```sh
d=round5/tb/rail_to_rail
python "$d/measure_ranges.py" /tmp/ota-r5-ranges --results /tmp/ota-r5-data
python "$d/plot_ranges.py" /tmp/ota-r5-data /tmp/ota-r5-figures
python "$d/dynamics.py" /tmp/ota-r5-dynamic --results /tmp/ota-r5-data
python "$d/characterize.py" /tmp/ota-r5-devices --results /tmp/ota-r5-data
python "$d/iterations.py" /tmp/ota-r5-iterations --results /tmp/ota-r5-data
python "$d/draw_stage.py" /tmp/ota-r5-rnl --rnl rnl
```

四版对照从 Git 历史读取 R5-original。浅克隆或源码 ZIP 可下载[固定版本的基线网表](https://github.com/DestinySky1/Analog_Design_Test_OPAMP/blob/04bfbb9f524fce285b1fb89f83507b3a1a427985/round5/netlists/ota.cir)，在 `iterations.py` 命令末尾加 `--baseline /path/to/ota.cir`。其余测量直接使用本轮的轨到轨网表。
