# Round6　全差分 OTA 的全局尾电流反馈

[六页中文报告](reports/ota.pdf) · [工作点标注图](schematics/ota_op.svg) · [矢量原理图](schematics/ota.svg) · [RNL 源](schematics/ota.sp) · [SPICE](netlists/ota.cir) · [Spectre](netlists/ota.scs)

M11 ∥ M64 构成上侧尾管，M72 ∥ M65 构成下侧尾管。两支调节管的栅极直接接 VCMFB。输出级为两支伪差分放大器，输出取平均后由一个误差放大器调节。VOCREF 等于半电源。一级偏置由 Mbn、Mbc、Mbp、Madp、Madn 及一个接 VDD 的 Iref 产生。报告第二页给出器件接法、偏压及 P2 核查。

| 数据 | 测量内容 |
|---|---|
| [定尺和补偿迭代](results/iterations.csv) | 大电流候选、接入参考端补偿前后，在同一标称条件和两个高温交接点复测。两份中间网表收在 design/。 |
| [固定参考辅助管实验](results/balance.csv) | 第五轮四管、去除，以及第六轮等总宽四管、两管分流和去除对照，各测四个输入共模。分别记录各类 MOS 的漏电流和局部耗散、分流电阻耗散、整机电源功耗与噪声。 |
| [输入范围](results/pvt_dc.csv) · [标称输入曲线](results/input.csv) · [输出摆幅](results/swing.json) | 40 组 1 mV 正反直流扫描；输入以正增益、相对峰值 −3 dB 及共模偏差为判据。输出以差分大信号增益相对峰值 −3 dB 定义。 |
| [闭环动态与噪声](results/dynamic.csv) · [标称曲线](results/nominal.npz) · [长阶跃](results/long_step.json) | 真实瞬态、差模及全局共模返回比全部下行交越、输出噪声与共模踢扰。表中每行对应完整 PVT 与 VIC。 |
| [失配](results/mismatch.csv) · [标称抑制比](results/rejection_nominal.csv) | 20 个阈值失配种子以及正电源、负电源与输入共模独立激励。vop 字段使用同一单端输出，legacy 使用差分增益作分子。 |
| [标称工作点](results/operating_point.json) · [器件尺寸与工作区](results/devices.csv) | MOS 的绘制尺寸、漏电流、gm、gm/ID、VDS 及饱和余量。电源端功率含参考源及分压。 |

标称 TT、1.1 V、27 °C、VIC = 0.75 V 的功耗为 875.35 µW，噪声 526.25 µVrms，双边建立时间为 9.02 / 9.37 ns。338 个动态点两环裕度与噪声均通过。双边建立通过 207 个点，10 ns 动态误差通过 208 个点，最慢建立 18.34 ns。20 个阈值失配样本中，PSRR+、PSRR− 分别有 8、7 个达到 60 dB。具体条件见报告表 3 及失配段落。

## 复现

从仓库根目录运行。仿真使用 ngspice 44.2、Python 3 与 NumPy。可以通过环境变量 `NGSPICE` 指定模拟器。RNL 版本为 core-v0.6.3。原理图使用与仿真相同的器件表。Spectre 按项目的原始 180 nm 模型和扩散区几何导出，其输入检查与动态结论使用 SPICE 仿真。

```bash
python3 round6/tb/schematic.py /tmp/r6-drawing --rnl /path/to/rnl
python3 round6/tb/spectre.py
OPENBLAS_NUM_THREADS=1 python3 round6/tb/replay.py /tmp/r6 --results /tmp/r6-results --jobs 4
python3 round6/tb/iterations.py /tmp/r6-iterations --results /tmp/r6-results
python3 round6/tb/verify.py round6/results /tmp/r6-results
```

使用 `--suite nominal` 可单独运行标称点。完整仿真目录含生成的模型卡、每个试验的独立网表、波形与日志。模型文件位于仓库的 `model/`。工艺和失配扰动定义沿用 `sim/measure.py`；公共的六端口、直流和返回比测试台沿用 Round5。GitHub Actions 重跑测量并核对所有归档结果。名为 `round6-measurements` 的附件包含全部汇总、标称原始网表和波形、输出摆幅与辅助管对照的测试台。

绘图使用 Matplotlib。重建报告另需 Chromium、Python Playwright 和 Noto CJK 字体。报告生成器从本轮归档数据表取数。

```bash
python3 round6/tb/annotate.py
python3 round6/figures/plot.py
python3 round6/reports/build.py
```

设计依据包括仓库的 [课程材料](../REF/)、[第五轮](../round5/README.md)、[原始参考网表](../round5/netlists/OTA_schematic.scs) 与 [OPAMP__SKILL](https://github.com/DestinySky1/OPAMP__SKILL)。
