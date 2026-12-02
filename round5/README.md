# 第五轮 · 180 nm 轨到轨输入 OTA

当前版本使用互补差分对和上下折叠支路。在 1.1 V、27 °C、每侧 450 fF 下，标称输入共模范围为 **0–1.100 V**，差分输出摆幅为 **±1.020 V**。输入共模为 0.75 V 时，250 mV 差分阶跃的上升／下降建立时间为 **14.13／14.44 ns**，超过 10 ns 目标。测试条件和剩余裕度见[设计说明](design/rail_to_rail.md)。

| 要查看的内容 | 文件 |
|---|---|
| 设计推导、单管扫描与仿真迭代 | [中文报告 PDF](reports/rail_to_rail_design_zh.pdf) · [设计说明与复跑命令](design/rail_to_rail.md#复跑) |
| 整机与分级原理图 | [整机图](schematics/ota.svg) · [RNL Viewer](https://rich-netlist.github.io/rnl/viewer/?url=https%3A%2F%2Fraw.githubusercontent.com%2FDestinySky1%2FAnalog_Design_Test_OPAMP%2Fmain%2Fround5%2Fschematics%2Fota.sp) · [第一级](schematics/stage1.svg) · [第二级与输出共模反馈](schematics/stage2.svg) |
| 可编辑 RNL | [整机](schematics/ota.sp) · [第一级](schematics/stage1.sp) · [第二级](schematics/stage2.sp) |
| 仿真网表 | [Spectre](netlists/ota.scs) · [SPICE](netlists/ota.cir) |
| M64/M65 与 VOCREF 的作用 | [电路解释与单项对照](design/rail_to_rail.md#m64m65-为什么只放在上侧) · [ngspice 结果](results/cm_bias_check.csv) |
| 输入共模范围与差分输出摆幅 | [双图 PNG](figures/input_output_ranges.png) · [矢量 PDF](figures/input_output_ranges.pdf) |
| 验证数据 | [40 组直流范围](results/pvt.csv) · [162 个动态工作点](results/dynamic.csv) · [输出共模范围](results/output_cm.csv) · [CMRR 与 PSRR](results/rejection_1kHz.csv) |

## 参考与复现

移植起点见 [28 nm 原始网表](netlists/OTA_schematic.scs)。四版对照的旧输入级取自固定提交。使用浅克隆或源码 ZIP 时，可在迭代命令后加 `--baseline <下载的网表路径>`。[历史基线网表](https://github.com/DestinySky1/Analog_Design_Test_OPAMP/blob/04bfbb9f524fce285b1fb89f83507b3a1a427985/round5/netlists/ota.cir) · [旧版整机原理图、报告与波形归档](https://github.com/DestinySky1/Analog_Design_Test_OPAMP/tree/04bfbb9f524fce285b1fb89f83507b3a1a427985/round5)
