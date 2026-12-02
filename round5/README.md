# 第五轮 · 180 nm 轨到轨输入 OTA

当前版本使用互补差分对和上下折叠支路。在 1.1 V、27 °C、每侧 450 fF 下，标称输入共模范围为 **0–1.100 V**，差分输出摆幅为 **±1.020 V**。输入共模为 0.75 V 时，250 mV 差分阶跃的上升／下降建立时间为 **14.13／14.44 ns**，超过 10 ns 目标。测试条件和剩余裕度见[设计说明](design/rail_to_rail.md)。

| 要查看的内容 | 文件 |
|---|---|
| 设计推导、单管扫描与仿真迭代 | [中文报告 PDF](reports/rail_to_rail_design_zh.pdf) · [设计说明与复跑命令](design/rail_to_rail.md#复跑) |
| 电路与输入级原理图 | [Spectre 网表](netlists/rail_to_rail/ota.scs) · [SPICE 网表](netlists/rail_to_rail/ota.cir) · [第一级矢量图](schematics/rail_to_rail/stage1.svg) · [可编辑 RNL](schematics/rail_to_rail/stage1.sp) |
| 输入共模范围与差分输出摆幅 | [双图 PNG](figures/rail_to_rail/input_output_ranges.png) · [矢量 PDF](figures/rail_to_rail/input_output_ranges.pdf) |
| 验证数据 | [40 组直流范围](results/rail_to_rail/pvt.csv) · [162 个动态工作点](results/rail_to_rail/dynamic.csv) · [输出共模范围](results/rail_to_rail/output_cm.csv) · [CMRR 与 PSRR](results/rail_to_rail/rejection_1kHz.csv) |

## 参考与复现

移植起点见 [28 nm 原始网表](netlists/OTA_schematic.scs)。四版对照的旧输入级取自固定提交。使用浅克隆或源码 ZIP 时，可在迭代命令后加 `--baseline <下载的网表路径>`。[历史基线网表](https://github.com/DestinySky1/Analog_Design_Test_OPAMP/blob/04bfbb9f524fce285b1fb89f83507b3a1a427985/round5/netlists/ota.cir) · [旧版整机原理图、报告与波形归档](https://github.com/DestinySky1/Analog_Design_Test_OPAMP/tree/04bfbb9f524fce285b1fb89f83507b3a1a427985/round5)
