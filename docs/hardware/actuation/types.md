---
layout: default
title: 类型与型号
parent: 执行器与传动
nav_order: 1
has_toc: true
---

# 类型与型号

* TOC
{:toc}

本页说明 M4L 三型的 8 关节映射、执行器类型常量和 P1 类型分类，并划清保护阈值与额定扭矩的边界。实现基线为 `fourier-grx` **4.4.100** 源码，不是执行器、减速机或整机规格书。

> ⚠️ 不要从 URDF 质量/惯量、关节保护阈值或 PD 增益反推整机负载、额定扭矩或峰值扭矩，这些量不能互相替代。

## 关节映射与执行器类型

M4L 系列共 8 个关节执行器：

| 索引 | 关节名 | 类型 | 说明 |
|---|---|---|---|
| 0 | `left_hip_pitch_joint` | 旋转 | 左髋 pitch |
| 1 | `left_knee_pitch_joint` | 旋转 | 左膝 pitch |
| 2 | `right_hip_pitch_joint` | 旋转 | 右髋 pitch |
| 3 | `right_knee_pitch_joint` | 旋转 | 右膝 pitch |
| 4 | `left_thigh_length_joint` | 直线 | 左大腿长度 |
| 5 | `left_shank_length_joint` | 直线 | 左小腿长度 |
| 6 | `right_thigh_length_joint` | 直线 | 右大腿长度 |
| 7 | `right_shank_length_joint` | 直线 | 右小腿长度 |

关节索引、名称与 URDF 的对应关系见[机器人关节序列](/fourier-grx-M4/docs/reference/joint_sequence)，各机型的尺寸、质量和关节范围见[机型与设备参数](/fourier-grx-M4/docs/hardware/models)，训练任务的 PD 档位与控制周期差异见[训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)。代码中直线关节使用 `prismatic`，硬件上对应腿长调节机构。

三型机器人装配的执行器类型常量不同：

| 机型 | `fi_fsa.version` | 旋转关节（0–3） | 直线关节（4–7） |
|---|---|---|---|
| M4LP1 | `v2_async` | `FSA_TYPE_60_20_120B` × 4 | `FSA_TYPE_36_11_50` × 4 |
| M4LT1 | `v2_async` | `FSA_TYPE_8029E` × 4 | `FSA_TYPE_36_14_80Z` × 4 |
| M4LT2 | `v3_async` | `FSA_TYPE_8029E` × 4 | `FSA_TYPE_36_14_80Z` × 4 |

P1 在自身机型参数中单独定义这组类型；T1 与 T2 复用 M4L 公共机型的执行器初始化，T2 的机型参数类另注明机械参数与 T1 相同。

`fi_fsa.version` 是 SDK 选择的协议实现版本，不是执行器固件版本；T2 在 `expected_firmware_version` 中单独声明 FSA 固件。类型常量只说明软件下发的类型和协议版本，不构成减速机形式、额定扭矩或机械代际的证据。实机固件/驱动版本见[版本记录](/fourier-grx-M4/docs/hardware/actuation/versions)。

## 类型常量分组与 P1 分类

执行器类型枚举是一个 `IntEnum`，按数值区间和注释分组：

| 数值 | 枚举中的注释分组 | 代表类型 |
|---|---|---|
| 101–106 | 谐波执行器（v1） | `802030`、`802029`、`601750` 等 |
| 111–113 | 行星执行器（v1） | `1307E`、`13014E`、`36B36E` |
| 121–122 | 谐波执行器（v1 -> v2） | `60_20_120B`、`36_11_50` |
| 201–203 | 谐波执行器（v2） | `601780Z`、`45_17_80Z`、`36_14_80Z` |
| 211–215 | 行星执行器（v2） | `10043E`、`8029E`、`8010E` 等 |
| 221–222 | 行星执行器（v2.5） | `10020E`、`6029E` |
| 301–304 | 行星执行器（v3） | `100_20_20E_B` 等 |
| 311 | 谐波执行器（v3） | `601750Z` |

该表只列枚举定义；M4L 实际使用哪些类型、PD 增益换算表是否覆盖全部类型，需另查实现。表中的 v1/v2/v3 是枚举注释的分组标签，与 `fi_fsa.version` 的协议值和整机机械代际无关。

P1 的两个类型落在注释冲突位置：

| 类型 | 类型枚举中的注释 | PD 增益换算表中的小节标题 | 结论 |
|---|---|---|---|
| `FSA_TYPE_60_20_120B`（121） | 谐波执行器（v1 -> v2） | 行星执行器（v3），并带 `TODO: update with actual motor parameters` | 分类待确认，不能判定为谐波或行星 |
| `FSA_TYPE_36_11_50`（122） | 谐波执行器（v1 -> v2） | 行星执行器（v3），并带 `TODO: update with actual motor parameters` | 分类待确认，不能判定为谐波或行星 |

PD 增益换算表把 P1 两个类型的处理函数和分派分支放在 `# 行星执行器 (v3)` 标题下，分派链末尾另有一个空的 `# 谐波执行器 (v3)` 小节；两处注释至少有一处过时或不准确，仅凭仓库无法判断哪一处有效。本页因此只称 P1 的旋转/直线执行器为“类型 121/122”，不写“谐波执行器”或“行星执行器”。该分类问题的确认所需材料见[待确认事项](/fourier-grx-M4/docs/hardware/actuation#待确认事项)第 1 项。

## 保护阈值与额定扭矩

三个概念定义不同：

| 概念 | 定义 | 用途 |
|---|---|---|
| 额定扭矩 | 在规定工作制、温度和寿命条件下允许连续输出的扭矩，由执行器或减速机规格书定义 | 能力参数 |
| 峰值扭矩 | 短时允许的更高输出，通常受时长和热条件限制，由规格书定义 | 能力参数 |
| 保护阈值 | 软件检测到 effort 超限时触发安全停机的门限 | 安全策略参数 |

当前实现中可直接读到的数值：

| 数值 | 出处 | 语义 | 能否当作规格 |
|---|---|---|---|
| `140.0`（旋转关节 × 4） | `joint_protect_effort` | 过力矩保护阈值 | 否 |
| `18.0`（直线关节 × 4） | `joint_protect_effort` | 过力矩保护阈值；单位注释为 `Nm or N` | 否 |
| `5.8 Nm`（36-14-80Z；T1 记录，T2 注释称机械参数相同） | T1 参数类说明 | 代码注释记录的额定扭矩，并注明“近似 5Nm” | **代码注释、非规格书** |
| `约 5 A`、`约 1 A`、`约 1 Nm` | 同一段 T1 类说明 | 限流值与空载观测值 | 代码注释、非规格书 |

`5.8 Nm` 只出现在 T1 的机型参数类说明中，对应腿长调节执行器 `36-14-80Z`。该记录没有测试条件、连续/峰值定义、温升或寿命信息，也未说明是否适用于 T2 或 P1；T2 的“机械参数相同”是代码注释，P1 使用另一组类型，不能套用。

控制器逐关节比较 `abs(joint_group_measured_effort[i])` 与 `joint_protect_effort[i]`，连续超过阈值达到 `joint_protection_debounce_period`（0.1 s）后，置过载标志并切换到 `TASK_SERVO_OFF`。这是“持续超限即停机”的安全策略，不是额定或峰值扭矩测量；表中的阈值均不能反推整机或执行器的能力参数。速度/位置保护见[速度保护与位置保护](/fourier-grx-M4/docs/reference/protection)，供电、急停与 IO Board 链路见[电气与安全链路](/fourier-grx-M4/docs/hardware/electrical_safety)和 [IO Board](/fourier-grx-M4/docs/ioboard)。

## 相关页面

- [执行器与传动](/fourier-grx-M4/docs/hardware/actuation)
- [待确认事项](/fourier-grx-M4/docs/hardware/actuation#待确认事项)
- [传动与换算](/fourier-grx-M4/docs/hardware/actuation/transmission)
- [协议与速度前馈](/fourier-grx-M4/docs/hardware/actuation/protocol)
- [版本记录](/fourier-grx-M4/docs/hardware/actuation/versions)
- [机器人关节序列](/fourier-grx-M4/docs/reference/joint_sequence)
- [机型与设备参数](/fourier-grx-M4/docs/hardware/models)
