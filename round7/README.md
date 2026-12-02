# Round 7 阶段交付

本轮从 Round 6 接回 Class‑AB 输出级及其偏置，使用五管一级偏置和一个全局共模反馈环。下表收录已仿真的对照方案。后续设计要求保留输入级辅助管，上下两侧均可设置，辅助管栅极另选偏置。M46 的 VOCREF 继续设定输出共模目标。新的辅助管接法和整机 PVT 验收尚待完成。

| 已完成的实验 | 原理图 | 数据与结论 |
|---|---|---|
| Class‑AB 输出、镜像偏置、并联尾管及全局 CMFB | [基线原理图](schematics/Round7-原理图.pdf) | [40 组直流扫描](results/pvt_dc.csv)和 [338 个动态点](results/dynamic.csv) |
| M45/M46 源极退化与 VCMFB 串联 RC 分别对照 | [去掉串联 RC 的原理图](schematics/without_servo_rc/Round7-去除RC原理图.pdf) | [源极退化对照](results/class_ab_controls.csv)和 [VCMFB 支路对照](results/servo_rc_sweep.csv) |
| 原四只 VOCREF 辅助管、只留两只 NMOS、全删，以及重新定尺寸 | [两只 NMOS 的对照电路](schematics/n_pair/ota.svg) | [尺寸、输入范围、速度、功耗及噪声](design/VOCREF输入支路定尺.md) |
| 全删辅助管后，独立扫描折叠电流镜及共栅管尺寸 | [全删对照电路](schematics/no_input_ref/ota.svg) | [17 组尺寸和 102 个工作点的电流路径分析](design/无输入参考的折叠支路.md) |

低输入共模时，M9 同时承接 M12 和 M1 的电流。单独将 M8/M9 的宽度增至三倍，TT、1.1 V、27 °C 下的有效输入范围从 0.390–1.100 V 移到 0–0.180 V。后续上下辅助管的定尺寸需同时检查低端、高端和交接区的电流及差模增益。

仿真网表位于 [netlists](netlists/)，可编辑原理图和导出图位于 [schematics](schematics/)，复现脚本位于 [tb](tb/)。测试台复用仓库已有的 ngspice 模型和测量脚本。
