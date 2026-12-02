# Analog_Design_Test_OPAMP

本项目记录全差分运放（OTA）的七轮设计与仿真。Round7 在 180 nm 模型上复现 Hogervorst 图 13 的 1.8 V 核心与传统 Miller 补偿，并保留早期输入辅助支路实验。

[第七轮设计报告](round7/reports/figure13/ota.pdf) · [原理图](round7/schematics/figure13/ota.svg) · [测量与复现](round7/README.md)

## 轮次导航

| 轮次 | 本轮做了什么 | 从哪里看 |
|---|---|---|
| Round1 | 独立设计并冻结初版，提交 `dca5841`，早于首次查阅答案 | [初版记录](round1/design/记录.md) · [冻结网表](round1/netlists/ota.cir) |
| Round2 | 对照参考报告，记录指标与测量精度差异 | [对照记录](round2/design/对照.md) |
| Round3 | 改进初版并完成前三轮对比、PVT 和失配验证 | [设计报告](round3/reports/ota.pdf) · [设计记录与复现](round3/README.md) · [报告源文件](round3/reports/ota.tex) · [绘图脚本](round3/figures/figures.py) |
| Round4 | 按 gm/ID 分级定尺，再验证组合后的整机 | [分级设计记录](round4/README.md) · [报告](round4/reports/design.pdf) |
| Round5 | 在 180 nm 实现互补折叠轨到轨输入，验证输入共模范围与差分输出摆幅 | [本轮入口](round5/README.md) · [轨到轨设计报告](round5/reports/rail_to_rail_design_zh.pdf) |
| Round6 | 单环尾电流共模反馈、五管偏置与 VOCREF 辅助管对照 | [本轮入口](round6/README.md) · [中文报告](round6/reports/ota.pdf) |
| Round7 | 1.8 V 图 13、跨导反推、普通 Miller 补偿及 PVT 实验 | [本轮入口](round7/README.md) · [中文报告](round7/reports/figure13/ota.pdf) |

## 文件放在哪里

先选轮次，再按文件用途进入对应子目录。新一轮沿用下列名称，产生相应材料时建目录。

| 目录 | 内容 |
|---|---|
| `netlists/` | 仿真网表、移植用的参考网表 |
| `schematics/` | 可编辑的 RNL 原理图源文件（如 `ota.rnl.sp`、带 RNL 注释的 `ota.sp`），以及原理图导出图和标注图 |
| `tb/` | 本轮的测试台、设计复算和验证脚本 |
| `results/` | 仿真指标、扫描表、波形、原始验证数据 |
| `figures/` | 性能曲线、对比图 |
| `design/` | 设计过程、迭代网表、定尺实验和决策记录 |
| `reports/` | 仿真报告、报告源文件、审阅说明 |

Round2 是参考对照，材料集中在 [设计过程](round2/design/)。跨轮共用的课程资料在 [REF/](REF/)，模型在 [model/](model/)，通用仿真和原理图核对工具在 [sim/](sim/)，跨轮复核包及原始输入校验清单在 [audit/](audit/)。

Round5 只维护一个方案，文件直接放在各用途目录。同一轮有多个方案时，在分类下再分方案，例如 `round6/netlists/variant_a/ota.cir` 和 `round6/results/variant_a/pvt.csv`。轮次目录顶层可放 `README.md` 作为入口。

每个 PR 都运行 `round-layout`，检查 Git 跟踪的全部文件。检查会指出不合规的路径和可用分类。评审时还需核对材料的实际用途，特别是放入共用目录的文件。若要新增全项目顶层入口，在同一个 PR 中说明用途，并同步更新本约定与路径检查。检查命令为 `python3 .github/scripts/check_round_layout.py`。

查看在办事项和验收条件用 [Issues](https://github.com/DestinySky1/Analog_Design_Test_OPAMP/issues)，查看待审改动用 [Pull requests](https://github.com/DestinySky1/Analog_Design_Test_OPAMP/pulls)。实际检查结果见 [Actions](https://github.com/DestinySky1/Analog_Design_Test_OPAMP/actions)，已发布版本和附件见 [Releases](https://github.com/DestinySky1/Analog_Design_Test_OPAMP/releases)。
