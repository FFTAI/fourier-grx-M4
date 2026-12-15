---
layout: default
title: 硬件系统
nav_order: 1.5
has_children: true
has_toc: true
---

# 硬件系统

本栏目说明 M4L 系列（P1 / T1 / T2）的硬件构成、SDK 对硬件的假设，以及这些假设在代码和配置中的落点。它面向需要确认机型差异、执行器协议、训练参数来源和急停链路的开发与现场人员。

> ℹ️ 实现基线为 `fourier-grx` **4.4.100** 与 `config/m4l/config_M4L_*_release.yaml`。硬件规格以对应机型的规格书、图纸和整机铭牌为准；本栏目不是维修手册，也不替代整机说明书。

## 栏目定位

- 把“硬件规格”“代码/配置事实”“设计意图”“待确认项”分开写，避免把代码里的实现值当成硬件额定值。
- 只覆盖 M4L 的 P1 / T1 / T2 三个 `Real` 后端实体机型；`M4LZenoh` 不是实体机型。
- 解释 SDK 为什么会这样配置、换机型时哪些值不能沿用，以及现场需要核对什么。
- 不提供拆装、维修、线束制作或电气改造步骤；这些内容以服务手册和整机说明书为准。

## 适用机型

| 名称 | `RobotName` | 后端 | 性质 |
|---|---|---|---|
| P1 | `M4LP1` | `Real` | 实体机型 |
| T1 | `M4LT1` | `Real` | 实体机型 |
| T2 | `M4LT2` | `Real` | 实体机型 |
| — | `M4LZenoh` | `Zenoh` | 后端/远程客户端模型，不是实体机型 |

`M4LZenoh` 出现在 `config_M4L_*_client.yaml` 等客户端配置中，使用 `RobotZenoh` 与 `JointUnreal`，不直接连接执行器。它不对应独立的整机或执行器型号；客户端 YAML 会为它设置与配对机型相同的 `robot.control_period`（P1/T1/T2 client 配置分别为 0.02/0.01/0.005 s），但这是客户端配置，不是独立的硬件控制周期。看到这个名称时，不要据此推断实机硬件。

## 阅读路径

| 你的目标 | 建议顺序 |
|---|---|
| 第一次确认机型与设备差异 | [机型与设备参数](/fourier-grx-M4/docs/hardware/models) → [执行器与传动](/fourier-grx-M4/docs/hardware/actuation) |
| 对比同一训练任务在不同机型的参数 | [训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters) → [机型与设备参数](/fourier-grx-M4/docs/hardware/models) |
| 现场安全、急停与保护链路 | [电气与安全链路](/fourier-grx-M4/docs/hardware/electrical_safety) → [IO Board](/fourier-grx-M4/docs/ioboard) |
| 更换执行器或排查通信 | [执行器与传动](/fourier-grx-M4/docs/hardware/actuation) → [机型与设备参数](/fourier-grx-M4/docs/hardware/models) → [IO Board](/fourier-grx-M4/docs/ioboard) |
| 核对执行器固件/驱动版本 | [执行器与传动](/fourier-grx-M4/docs/hardware/actuation) → [版本记录](/fourier-grx-M4/docs/hardware/actuation/versions) |

## 快速导航

| 页面 | 回答的问题 | 证据重点 |
|---|---|---|
| [机型与设备参数](/fourier-grx-M4/docs/hardware/models) | P1 / T1 / T2 的 8 关节布局、执行器型号、FSA 协议、控制周期、期望固件、急停/超时响应、速度前馈路径和 IOBoard 配置有什么不同？ | 当前实现 + 配置 |
| [执行器与传动](/fourier-grx-M4/docs/hardware/actuation) | 执行器类型、传动换算、FSA 协议与速度前馈、实机版本记录分别是什么？哪些参数有资料，哪些还没有？ | 当前实现 + 待确认 |
| [训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters) | 同一个任务在 P1 / T1 / T2 上的 PD、步频、前馈和可用性差异是什么？ | 当前实现 + 设计说明 |
| [电气与安全链路](/fourier-grx-M4/docs/hardware/electrical_safety) | 供电、急停、IOBoard、执行器超时和保护任务如何串起来？ | 当前实现 + 规格书 + 待确认 |
| [IO Board](/fourier-grx-M4/docs/ioboard) | IOBoard 的引脚、UDP 接口、电量显示、OTA 和固件版本是什么？ | IO Board 固件与接口文档 |

[执行器与传动](/fourier-grx-M4/docs/hardware/actuation)下设[类型与型号](/fourier-grx-M4/docs/hardware/actuation/types)、[传动与换算](/fourier-grx-M4/docs/hardware/actuation/transmission)、[协议与速度前馈](/fourier-grx-M4/docs/hardware/actuation/protocol)和[版本记录](/fourier-grx-M4/docs/hardware/actuation/versions)四个子页；上表只列栏目入口。

IO Board 保留在 `docs/ioboard.md` 及其子页面，不在 `docs/hardware/` 下复制。本栏目只说明它与机型配置、急停链路的交界。

## 证据口径

本栏目用四类标签组织内容，读者可以据此判断一条信息能不能直接用于选型、维修或安全评估。

| 标签 | 含义 | 使用规则 |
|---|---|---|
| 规格书 | 厂商硬件规格书、图纸、整机铭牌或正式手册 | 只有能引用到具体资料时才作为硬件参数；没有资料就标“待确认” |
| 当前实现 | `fourier-grx` 4.4.100 的代码与 `config/m4l/*_release.yaml` | 描述 SDK 实际读取、下发或校验的值，不代表硬件极限 |
| 设计说明 | 代码注释、任务说明中的设计意图 | 用于解释机制和原因，不自动等于硬件事实或临床结论 |
| 待确认 | 缺少权威资料或尚未上机验证 | 明确写出，不用推测、URDF 或保护阈值反推填充 |

使用本栏目时请注意：

- URDF 和 `joint_protect_effort` 等保护阈值是软件/模型侧的数值，不能用来反推整机质量、额定扭矩或峰值扭矩。
- “谐波步态”是任务/步态族名称，和“谐波减速机”不是一回事；任务名叫 harmonic 不能证明传动形式。
- 执行器枚举里的“谐波/行星”分组是代码元数据，不是对整机减速机形式或选型动机的确认；这类结论以硬件规格书为准。
- 代码里的控制周期、上传频率和期望固件是配置事实；实机是否匹配，要读启动日志、板卡标签并做现场核对。

## 版本与范围

- 代码版本：`pyproject.toml` 中的 `4.4.100`。本文提到的行为均以该版本为准；`4.4.100` 是软件版本，不是硬件版本或机型代号。
- 配置基线：`config/m4l/config_M4L_P1_release.yaml`、`config_M4L_T1_release.yaml`、`config_M4L_T2_release.yaml`。`debug`、`sdk`、`server`、`offline` 等配置可能覆盖控制周期或通信参数，不能直接套用本栏目矩阵。
- 机型范围：M4LP1、M4LT1、M4LT2。其他机器人系列（如 GR3Mini、GRMini3）不在本栏目范围内。
- 硬件范围：只描述与 SDK 配置、通信、保护和任务参数相关的硬件事实；结构强度、电气设计、线束和维修步骤不在本栏目展开。

## 相关参考

- [机器人关节序列](/fourier-grx-M4/docs/reference/joint_sequence)：8 关节的顺序、名称和地址布局。
- [启动配置文件](/fourier-grx-M4/docs/reference/config_file)：`robot.control_period`、`fi_fsa`、`fi_ioboard` 等配置项。
- [速度保护与位置保护](/fourier-grx-M4/docs/reference/protection)：超速、位置越界和执行器通信超时的软件保护。
- [高阻尼保护（急停响应，M4LT2）](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)：T2 急停后尝试对旋转关节保持使能并施加纯阻尼的任务说明；仅在 38V 仍供电且命令可达时有意义。
- [IO Board](/fourier-grx-M4/docs/ioboard)：IOBoard 硬件、UDP 接口、电量显示、OTA 与固件版本。
