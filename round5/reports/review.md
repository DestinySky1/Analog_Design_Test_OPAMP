# 第五轮设计与共模复核

[设计说明（7 页 PDF）](design_review_zh.pdf) · [RNL 尺寸与工作点图册（14 页 PDF）](rnl_schematics_zh.pdf) · [五区总图 PNG](../schematics/rnl_overview.png) · [RNL 可编辑源文件](../schematics/ota.sp)

设计说明从反馈和建立误差推导到电流预算、真实体偏下的 180 nm 单管扫描、宽度回代、两级和补偿，再列出四版电路的同台复跑。图册按用户所附报告的图 1、图 2 排列第一级偏置、第一级放大、第二级偏置、第二级放大和共模反馈。第 1、2 页的尺寸图、工作点图共用相同布局。C4/C5 及其串联电阻在第一级，C0–C3 及其串联电阻在第二级。第 3–12 页按五区逐一放大，第 13–14 页为适配版新增的四管输入移位级。MOS 体端以 RNL 源文件中 D/G/S/B 的第四端为准。

## 测量条件与数据

| 测量 | 数据及含义 |
|---|---|
| 单管定尺 | [适配版 VGS 扫描](../results/review/device_sweep_adapted.csv)、[直接版 VGS 扫描](../results/review/device_sweep_direct.csv)。每个设计偏置及长度扫 201 个栅压，共 22,110 个点。[适配版逐次调宽](../results/review/width_iterations_adapted.csv)、[直接版逐次调宽](../results/review/width_iterations_direct.csv) 以及[整机实际工作点](../results/devices.csv)可对照理论初值和回代误差。 |
| 迭代对比 | [四版 × 四个工况](../results/review/circuit_iterations.csv)。完全饱和、差分输出阶跃不足或没有交越的工况将建立时间留空。每版再按同一测试方法重跑。B、C 的原网表在 [iterations](../design/iterations)。 |
| 输入与输出共模 | [40 个压力角逐角 DC 区间](../results/review/dc_ranges.csv)，步长 1 mV，分别报告增益 −3 dB 与附加的 ±10 mV 跟踪判据。空白区间表示全扫描无合格区间。六端接口由片内分压设定输出共模，输出参考扫描仅为表征该内部节点。[6 点等效分压复核](../results/review/divider_crosscheck.csv)。 |
| 交叉范围与动态 | [标称二维 DC](../results/review/joint_dc.npz)，10 mV 网格，键为 vic_V、vref_V、voc_V、gain_VV、qualified。[标称 46 个动态工作点](../results/review/operating_points.csv)分别沿原始参考和原始输入的两条轴向切线测量。 |
| CMRR / PSRR | [40 个匹配压力角和 20 个失配样本](../results/review/rejection.csv)。每例给出 7 个频点。cm、plus、minus 分别激励两输入共模、VDD、VSS。diff 表示信号和干扰均看 VOP−VON，vop 表示均看 VOP，legacy 是原报告的差分信号／单端干扰定义。匹配电路的差分干扰理想抵消，差分抑制列留空。20 个独立阈值失配样本按各自直流失调校正。 |
| 仿真底稿 | [复数频响、扫描、阶跃与测试台](../results/review/review_waveforms.zip)。common_mode/ 每个 AC 文件保存频率和四次激励的复数输出，数组两行依次为 VOP、VON；DC 文件含正扫工作点和反扫共模。design_trace/ 含单管测试台、四版整机波形与逐例指标。 |
| 图纸核对 | [RNL 规则检查和连接核对](../results/review/rnl_check.txt)。平铺 RNL 的六端引脚顺序及全部 80 个器件参数与整机网表一致。逐线核对了引脚、网名和结点。分别运行两份网表，比较了 42 个节点、57 个器件工作点及 271 个交流频点。[标称直流标注数据](../results/review/schematic_op.csv)给出端口有符号 VGS、VDS 以及阈值和饱和电压的绝对值。[尺寸覆盖图](../schematics/annotated/size)和[工作点覆盖图](../schematics/annotated/op)保留矢量。 |

## 复现

在仓库根目录运行。ngspice 44.2 和 Python / NumPy 用于电气仿真，RNL core 0.6.3 用于生成图纸。图册使用 Inkscape、Ghostscript、PyMuPDF、fontTools 和 Noto Sans CJK SC。参考报告 PDF 的 SHA-256 是 `c193b63de6f78e89dcafda88d35b5b4c820319f71407fb8df97e552ea190cb8b`。第五轮目录中保存了[原始 28 nm 输入网表](../netlists/OTA_schematic.scs)。迭代复测从 `round5/design/iterations/` 读取中间版本。

```bash
PYTHONPATH=sim python round5/tb/design_trace.py round5 /tmp/ota5-review /tmp/ota5-trace round5/netlists/OTA_schematic.scs
PYTHONPATH=sim python round5/tb/common_mode_review.py round5 /tmp/ota5-review /tmp/ota5-cm
python round5/tb/schematic.py round5/netlists/ota.cir /tmp/ota5-sheets /tmp/ota5-rnl-work --rnl rnl
PYTHONPATH=sim python round5/tb/schematic_op.py round5 /tmp/ota5-drawing-check
PYTHONPATH=sim python round5/tb/reference_atlas.py round5 /tmp/ota5-atlas --rnl rnl
```
