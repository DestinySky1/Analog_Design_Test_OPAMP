# Round 7　互补输入电流分配与 Class-AB 输出

## 当前方案 · 1.8 V、TT 全轨输入

图 13 的 PMOS/NMOS 输入管按各自活动轨端的 1.50/1.10 mS 定尺。实际 W/L 为 29.728/0.240 与 4.793/0.240 µm/µm。两份核心共用全局 CMFB，每只输出管栅漏之间接 0.252 pF 普通 Miller 电容。以 TT 的四个温度分别验收 1 mV 正反扫描、25 mV 间隔的两环相位裕度、双向 0.5% 建立与噪声。1 kHz 抑制比在两轨和中点测量，输出摆幅在 27 °C、中点测量。独立的 20 个阈值失配样本记录在报告中。

[中文报告](reports/figure13_tt/ota.pdf) · [设计推导](reports/figure13_tt/design.md) · [仿真网表](netlists/figure13_tt/ota.cir) · [原理图](schematics/figure13_tt/ota.svg) · [逐管跨导](results/figure13_tt/transistors.csv) · [验收数据](results/figure13_tt)

```bash
export OPENBLAS_NUM_THREADS=1
python3 round7/tb/figure13_tt.py /tmp/tt --results /tmp/tt-data --jobs 4
python3 round7/tb/figure13_tt_verify.py round7/results/figure13_tt /tmp/tt-data
python3 round7/tb/figure13_draw.py /tmp/tt-draw --netlist round7/netlists/figure13_tt/ota.cir --rnl /path/to/rnl
python3 round7/reports/figure13/render.py --tt
```

## 前版对照 · 1.8 V 论文图 13

前版使用两个反接的图 13 单端核心、四只各 0.21 pF 的普通 Miller 电容和一个外围全局共模环。按指标先确定跨导、电流、宽长比和电压预算，再校正开关偏压、轨端共模驱动与补偿。TT、27 °C、VIC = 0.9 V，差模/共模裕度 68.57°/83.33°，建立 4.83/4.96 ns。20 组 PVT 直流均未达到整段输入验收，296 个动态点中 132 个满足双向 10 ns。架构与原型的供电、尺寸及结果分别归档。

[五页报告](reports/figure13/ota.pdf) · [初始指标和公式](design/figure13/targets.md) · [单管查表及尺寸](design/figure13/lookup.csv) · [最终网表](netlists/figure13/ota.cir) · [电路图](schematics/figure13/ota.svg) · [80 只管的工作点](results/figure13/transistors.csv) · [全套测量](results/figure13)

在仓库根目录复现，使用 ngspice 44.2、Python 3、NumPy 与 RNL 0.6.3。

```bash
export OPENBLAS_NUM_THREADS=1
python3 round7/tb/figure13_iterations.py /tmp/f13/stages --results /tmp/f13/results --jobs 4
python3 round7/tb/figure13.py /tmp/f13/full --results /tmp/f13/results --jobs 4
python3 round7/tb/figure13_verify.py round7/results/figure13 /tmp/f13/results
python3 round7/tb/figure13_draw.py /tmp/f13/draw --rnl /path/to/rnl
```

## 历史对照 · 1.1/1.2 V 输入辅助支路

[五页实验报告](reports/bias_steering/ota.pdf) · [最终候选 SPICE](netlists/bias_steering/ota.cir) · [完整原理图](schematics/bias_steering/ota.svg) · [RNL 源](schematics/bias_steering/ota.sp)

本轮以合并的 Round 6 和交接版 Round 7（提交 4266b3a）为起点。依照 Hogervorst 等人的输入电流转向思路，实测了 3:1、1:1、0.35:1 跨尾镜，以及两种由已有 MOS 偏压驱动的折叠节点辅助支路。最终候选的四只辅助管均接 VBN1，M46 保留 VOCREF 参考，M64 和 M65 仍由同一 VCMFB 直接驱动。[参考论文，第 II 节与图 4](https://people.eecs.berkeley.edu/~pister/140sp17/resources/HogervorstRail2Rail1994.pdf#page=3)

标称 TT、1.1 V、27 °C、VIC = 0.75 V 时，双边静态误差为 0.367%，上升／下降建立为 9.23 / 9.34 ns，功耗 897.30 µW，积分输出噪声 583.50 µVrms。直流覆盖从交接版的 13/40 提高到 40/40，双边建立通过数从 98/338 降到 29/338。最终候选的共模裕度通过 145/338，最低 −14.64°；报告第 4 页给出同台逐项对照。项目模型下的整机 PVT 验收未通过。

- [拓扑对照](results/bias_steering/input_controls.csv)、[跨尾镜支路](results/bias_steering/mirror_currents.csv)、[输入与折叠支路 KCL](results/bias_steering/currents.csv)、[逐管工作区](results/bias_steering/regions.csv)和[一级有效跨导](results/bias_steering/gm.csv)说明电流如何交接。
- [初次定尺网表](design/bias_steering/first_pass.cir)、[初次定尺完整动态](results/bias_steering_first_pass/dynamic.csv)和[定尺迭代](results/bias_steering/sizing.csv)记录同一输入接法下，一级负载、器件尺寸与标称静态精度的关系。
- [40 组直流](results/bias_steering/pvt_dc.csv)、[338 个动态点](results/bias_steering/dynamic.csv)、[20 个失配种子](results/bias_steering/mismatch.csv)及[输出摆幅](results/bias_steering/swing.json)对应最终候选。
- [独立 RC 对照](results/bias_steering/rc_controls.csv)和[细步长扰动恢复](results/bias_steering/recovery.csv)分别记录差模与共模裕度、对称电流脉冲恢复，以及 Class-AB 上拉／下拉净驱动电流。

## 复现最终候选

从仓库根目录执行，使用 ngspice 44.2、Python 3 和 NumPy。每项实验的网表、模型、日志和波形保存在工作目录。报告重建读取归档测量，还需要 Matplotlib、Playwright、Chromium 和 Noto CJK 字体。

```bash
export OPENBLAS_NUM_THREADS=1
dut=round7/netlists/bias_steering/ota.cir
results=/tmp/r7-replay/results
for suite in range dynamic mismatch; do
  python3 round7/tb/qualify.py /tmp/r7-replay --netlist "$dut" --results "$results" --suite "$suite" --jobs 4 || exit 1
done
python3 round7/tb/input_steering.py /tmp/r7-controls --results "$results" --jobs 4
python3 round7/tb/draw.py /tmp/r7-schematic --netlist "$dut" --rnl /path/to/rnl
python3 round7/reports/bias_steering/report.py
```

## 已合并的阶段版与对照

本轮从 Round 6 接回 Class‑AB 输出级及其偏置，使用五管一级偏置和一个全局共模反馈环。下表收录已仿真的对照方案。这些阶段实验沿用 VOCREF 辅助管作为比较基线。

| 已完成的实验 | 原理图 | 数据与结论 |
|---|---|---|
| Class‑AB 输出、镜像偏置、并联尾管及全局 CMFB | [基线原理图](schematics/Round7-原理图.pdf) | [40 组直流扫描](results/pvt_dc.csv)和 [338 个动态点](results/dynamic.csv) |
| M45/M46 源极退化与 VCMFB 串联 RC 分别对照 | [去掉串联 RC 的原理图](schematics/without_servo_rc/Round7-去除RC原理图.pdf) | [源极退化对照](results/class_ab_controls.csv)和 [VCMFB 支路对照](results/servo_rc_sweep.csv) |
| 原四只 VOCREF 辅助管、只留两只 NMOS、全删，以及重新定尺寸 | [两只 NMOS 的对照电路](schematics/n_pair/ota.svg) | [尺寸、输入范围、速度、功耗及噪声](design/VOCREF输入支路定尺.md) |
| 全删辅助管后，独立扫描折叠电流镜及共栅管尺寸 | [全删对照电路](schematics/no_input_ref/ota.svg) | [17 组尺寸和 102 个工作点的电流路径分析](design/无输入参考的折叠支路.md) |

低输入共模时，M9 同时承接 M12 和 M1 的电流。单独将 M8/M9 的宽度增至三倍，TT、1.1 V、27 °C 下的有效输入范围从 0.390–1.100 V 移到 0–0.180 V。后续上下辅助管的定尺寸需同时检查低端、高端和交接区的电流及差模增益。

仿真网表位于 [netlists](netlists/)，可编辑原理图和导出图位于 [schematics](schematics/)，复现脚本位于 [tb](tb/)。测试台复用仓库已有的 ngspice 模型和测量脚本。
