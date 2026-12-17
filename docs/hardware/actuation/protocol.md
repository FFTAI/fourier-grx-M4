---
layout: default
title: 协议与速度前馈
parent: 执行器与传动
nav_order: 3
has_toc: true
---

# 协议与速度前馈

* TOC
{:toc}

本页说明 P1/T1 的 `v2_async` 与 T2 的 `v3_async` 在 fast 控制帧上的字段差异，以及速度前馈能否进入帧。实现基线为 `fourier-grx` **4.4.102** 源码，不是执行器固件或整机性能规格书。

## FSA 帧与速度前馈

P1、T1 使用 `v2_async`，T2 使用 `v3_async`。控制循环默认使用 fast 帧（`ActuatorFIFSAGroup(..., use_fast=True)`）；下表只针对 fast 帧：

| 协议与模式 | fast 帧实际字段 | 速度前馈是否进入帧 | 结果 |
|---|---|---|---|
| v2 POSITION | 命令字 + position + `velocity_ff` + `current_ff`（`>Bfff`） | 是 | 启用前馈的 POSITION 任务可下发 `v_ff` |
| v2 PD | 命令字 + position（`>Bf`） | 否；代码保留 `velocity` 参数但注明 `TODO: add velocity to the command` | 使用该前馈 mixin 的 PD 任务即使算出速度，也会在打包时被丢弃 |
| v3 POSITION | `p_rad` + `v_ff_radps` + `t_ff_Nm` | 是 | 启用前馈的 POSITION 任务可下发 `v_ff` |
| v3 PD | `p_rad` + `v_radps` | 是 | 使用该前馈 mixin 的 PD 任务可下发目标速度 |

v3 POSITION 的第三个字段在 API 中名为 `t_ff_Nm`，调用层传入 `current_ff`；本页只讨论速度字段，不对该字段的固件语义下结论。v2 的 JSON `set_pd_control` 接口定义包含 `velocity`，但不在当前 fast 控制路径上。fast 路径的差别只在 PD 帧：v2 PD 帧没有速度字段，v3 PD 帧有；v2 POSITION 帧一直包含 `velocity_ff`。

任务层把实际下发的位置目标做数值微分得到 `v_ff`，按 `joint_protect_velocity` 限幅（值为 `numpy.inf` 的关节不限幅），写入关节目标速度。POSITION 模式下作为驱动器速度前馈下发：v2 按度/秒，v3 按 `v_ff_radps`（弧度/秒）；PD 模式下任务注释把它视为经 `kd` 加权后的等效前馈力矩。

- 任务层确实计算并设置速度目标；
- v2 PD fast 帧无法携带，使用该 mixin 的 P1/T1 PD 任务在协议打包处丢失前馈；
- v3 PD fast 帧可以携带，使用该 mixin 的 T2 PD 任务能下发速度目标；
- 以上只说明通信帧能力；`v_radps` 的固件语义和实际效果见[待确认事项](/fourier-grx-M4/docs/hardware/actuation#待确认事项)第 8 项，也不代表 v3 执行器扭矩、转速或控制性能更强。

`algo_gait_ff_replica_time` 只影响上位机展示：P1/T1 为 `0.10 s`，T2 为 `0`。注释说明它提前展示的参考轨迹、改善可视化时序对齐，不修改实际关节目标，与执行器响应时间或机械滞后无关。

## 相关页面

- [执行器与传动](/fourier-grx-M4/docs/hardware/actuation)
- [待确认事项](/fourier-grx-M4/docs/hardware/actuation#待确认事项)
- [类型与型号](/fourier-grx-M4/docs/hardware/actuation/types)
- [传动与换算](/fourier-grx-M4/docs/hardware/actuation/transmission)
- [版本记录](/fourier-grx-M4/docs/hardware/actuation/versions)
- [训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)
