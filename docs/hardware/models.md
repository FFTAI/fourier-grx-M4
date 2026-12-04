---
layout: default
title: 机型与设备参数
parent: 硬件系统
nav_order: 1
has_toc: true
---

# 机型与设备参数

* TOC
{:toc}

本页面向配置机型、核对固件和排查通信的开发者，对照 P1 / T1 / T2 的设备身份、关节布局、执行器常量、FSA 与 IOBoard 基线、保护响应和速度前馈路径。数值取自 `fourier-grx` 4.4.97 的 `Real` 后端和 `config/m4l/config_M4L_*_release.yaml`，以 release 配置为基线；机械规格与额定参数见[待硬件规格书确认](#待硬件规格书确认)。

> ⚠️ 执行器常量、控制周期和期望固件描述软件如何配置与校验，不是整机能力、额定扭矩或机械极限。

## 机型身份

| 名称 | `RobotName` | 后端 | 性质 |
|---|---|---|---|
| P1 | `M4LP1` | `Real` | 实体机型 |
| T1 | `M4LT1` | `Real` | 实体机型 |
| T2 | `M4LT2` | `Real` | 实体机型 |
| — | `M4LZenoh` | `Zenoh` | 远程客户端模型，不是实体机型 |

`M4LZenoh` 使用 `RobotZenoh` 和 `JointUnreal`，出现在 `config_M4L_*_client.yaml` 等客户端配置中。客户端 YAML 按配对机型设置 `robot.control_period`（0.02 / 0.01 / 0.005 s），该值是客户端配置，不是独立的硬件控制周期。

## 8 关节布局

P1 / T1 / T2 均为每腿 4 关节、共 8 关节：2 个旋转关节（髋 pitch、膝 pitch）加 2 个直线关节（大腿长度、小腿长度）。关节顺序见[机器人关节序列](/fourier-grx-M4/docs/reference/joint_sequence)。

| 序号 | 关节名 | 类型 | P1 执行器 IP | T1 / T2 执行器 IP |
|---|---|---|---|---|
| 0 | `left_hip_pitch_joint` | 旋转 | `192.168.137.161` | `192.168.137.70` |
| 1 | `left_knee_pitch_joint` | 旋转 | `192.168.137.162` | `192.168.137.71` |
| 2 | `right_hip_pitch_joint` | 旋转 | `192.168.137.163` | `192.168.137.50` |
| 3 | `right_knee_pitch_joint` | 旋转 | `192.168.137.164` | `192.168.137.51` |
| 4 | `left_thigh_length_joint` | 直线 | `192.168.137.171` | `192.168.137.72` |
| 5 | `left_shank_length_joint` | 直线 | `192.168.137.172` | `192.168.137.73` |
| 6 | `right_thigh_length_joint` | 直线 | `192.168.137.173` | `192.168.137.52` |
| 7 | `right_shank_length_joint` | 直线 | `192.168.137.174` | `192.168.137.53` |

> ℹ️ 关节序列页的 M4L 表格只列 `70–73` / `50–53`（T1 / T2）；P1 关节顺序相同，执行器 IP 见左列。

## 参数矩阵

| 项目 | P1（`M4LP1`） | T1（`M4LT1`） | T2（`M4LT2`） |
|---|---|---|---|
| 旋转执行器常量 | `FSA_TYPE_60_20_120B`（121） | `FSA_TYPE_8029E`（212） | `FSA_TYPE_8029E`（212） |
| 直线执行器常量 | `FSA_TYPE_36_11_50`（122） | `FSA_TYPE_36_14_80Z`（203） | `FSA_TYPE_36_14_80Z`（203） |
| FSA 协议/库版本（`fi_fsa.version`） | `v2_async` | `v2_async` | `v3_async` |
| 控制周期（`robot.control_period`） | 0.02 s（50 Hz） | 0.01 s（100 Hz） | 0.005 s（200 Hz） |
| FSA 数据上传频率 | 200 Hz | 500 Hz | 500 Hz |
| 0.2 s 超时消抖拍数 | 10 | 20 | 40 |
| 1.0 s 超时消抖拍数 | 50 | 100 | 200 |
| FSA 期望固件 | release 配置未声明 | release 配置未声明 | `3.104.225.222` |
| 急停输入（IOBoard `emergency_state`） | `TASK_SERVO_OFF` | `TASK_SERVO_OFF` | `TASK_ROTARY_JOINT_HIGH_DAMPING` |
| 任一执行器连续超时 0.2 s | 切 `TASK_SERVO_OFF`；可达执行器失能，失联执行器不保证收到；部分超时锁存 | 同 P1 | 切高阻尼；仅可达旋转关节收到阻尼指令；部分超时锁存 |
| 全部执行器连续超时 1.0 s | 切 `TASK_SERVO_OFF`；全部失联时不保证命令可达 | 同 P1 | 切高阻尼；全部失联时无阻尼保证 |
| 上位机心跳超时（默认 6 s） | 切 `TASK_SERVO_OFF` | 同 P1 | 切 `TASK_ROTARY_JOINT_HIGH_DAMPING` |
| PD 模式速度前馈（`v_ff`） | 协议层丢弃 | 协议层丢弃 | 可下发速度字段；固件语义与效果待确认 |
| POSITION 模式速度前馈（`v_ff`） | 协议帧携带并下发 | 协议帧携带并下发 | 协议帧携带并下发 |

> ℹ️ 消抖拍数由代码按 `control_period` 折算：秒制确认时长除以周期，至少 1 拍。该值是实现值，不是硬件采样率。

> ℹ️ 控制周期是上层控制环的周期，FSA 上传频率是执行器数据回传频率；上传频率高于控制频率不代表控制环以该频率运行。`*_server.yaml` 中三种机型都把控制周期设为 0.0025 s（400 Hz），属于服务端/特殊运行配置，本页以 `*_release.yaml` 为基线；release 配置中 `communication.period` 与 `record.period` 均为 0.02 s（50 Hz）。

> ℹ️ P1 / T1 的 release 配置未声明 `fi_fsa.expected_firmware_version`，启动时不做 FSA 固件比对；这不表示没有固件版本要求，实际版本以出厂配置和硬件规格书为准。

> ℹ️ T1 / T2 不覆盖 `_init_actuator()`，执行器类型与 IP 继承 `RobotM4L`；P1 覆盖该方法，使用另一组常量和 `161–164` / `171–174` 地址。

> ⚠️ 表中的“切换任务”是 FSM 层动作，不代表执行器收到命令。`SERVO_OFF` 与高阻尼指令仍通过执行器 UDP 链路下发；正在超时或失联的执行器可能保留最后一条模式和目标。执行器自身的通信丢失看门狗行为未确认；全部执行器同时失联时，不能假定任一执行器收到保护命令。

> ⚠️ T2 的高阻尼任务不控制 38 V 通断：仅在 38 V 仍供电且命令可达时，才以 `kp ≈ 0`、较高 `kd` 的 PD 模式对旋转关节施加阻尼，目标位置跟随当前测量值。直线关节不下发高阻尼指令，standalone 路径下为 `NONE`，实际状态取决于先前模式和目标，不能据此断言直线关节没有主动支撑；高阻尼不覆盖全部 8 个关节。P1 / T1 的 `TASK_SERVO_OFF` 是失能流程，命令可达时机器人失去主动支撑。现场处置见[电气与安全链路](/fourier-grx-M4/docs/hardware/electrical_safety)和[高阻尼保护](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)。

## 执行器类型边界

矩阵中的执行器常量是代码事实，不等于完整的机械规格。

| 项目 | P1 | T1 / T2 |
|---|---|---|
| 枚举注释分组 | `60_20_120B`、`36_11_50` 在“谐波执行器”组 | `8029E` 在“行星执行器”组，`36_14_80Z` 在“谐波执行器”组 |

> ⚠️ 分组仅来自 `fourier-core/src/fourier_core/predefine/actuator/fi_actuator_fi_fsa_type.py` 的注释。`fourier-core/src/fourier_core/tool/pd_conversion.py` 又把 P1 的 `60_20_120B` / `36_11_50` 放在“行星执行器 (v3)”标题下，并带有“实际电机参数待更新”的 TODO；两处来源矛盾，不能据此判定减速机形式、级数、减速比或选型动机。详见[执行器与传动](/fourier-grx-M4/docs/hardware/actuation)。

“谐波步态”（harmonic gait）是步态族名称，不表示机型使用谐波减速机；谐波减速机是机械部件，其形式、减速比、精度和寿命以硬件规格书为准。

`RobotM4LParam` 声明 `joint_reduction_ratio = 28.8 / 80.0`，但当前代码未引用该数组；本页不将其解释为机械减速比。实际减速比、传动形式与效率待硬件规格书确认。

## 速度前馈协议路径

速度前馈从任务写入协议帧，链路由三段组成：

1. `TaskM4LRotaryJointVelocityFeedforwardMixin` 对实际下发的位置目标做数值微分得到 `v_ff`，写入关节目标速度。
2. 关节按运动学减速比和方向换算到执行器侧，执行器放入 `output_velocity`。
3. FSA 组按控制模式选择帧格式：
   - POSITION：v2 fast 位置帧打包 `position`、`velocity_ff`、`current_ff`；v3 调用 `SetPositionNoAck(p_rad, v_ff_radps, t_ff_Nm)`。
   - PD：v2 fast PD 帧只打包 `position`，`velocity` 参数被忽略；v3 调用 `SetPDPositionVelocityNoAck(p_rad, v_radps)`。

| 模式 | P1 / T1（v2） | T2（v3） |
|---|---|---|
| POSITION + `v_ff` | 协议帧携带 `velocity_ff` | 协议帧携带 `v_ff_radps` |
| PD + `v_ff` | 协议帧只有位置，速度被丢弃 | 协议帧携带位置和速度 |

> ℹ️ P1 / T1 的 PD + 前馈任务可运行，但速度分量不到达执行器，效果等同无前馈；任务可选不等于前馈生效。POSITION 模式虽携带 `v_ff`，实际跟踪收益仍取决于固件与整机调参，需按机型上台验证。

`robot_param.algo_gait_ff_replica_time` 是另一量：P1 / T1 为 0.10 s，T2 为 0。它只让上位机展示的步态参考轨迹提前，改善可视化时序，不修改关节目标，也不是前馈。

## IOBoard 期望版本

三种机型都初始化 1 块 IOBoard（`192.168.137.131`），使用 `fi_ioboard` 的 `v1_async` 库，数据上传频率 1 Hz。

| 机型 | IOBoard 期望固件 |
|---|---|
| P1 | `1.0.0.2` |
| T1 | `1.0.0.2` |
| T2 | `1.0.0.3` |

期望版本只用于启动时检查，不匹配仅告警；实际固件可能高于或低于期望值，逐台以启动时打印的节点版本、板卡标签和实机急停测试为准。

兼容性：按[固件版本说明](/fourier-grx-M4/docs/ioboard/changelog)，`1.0.0.2` 的急停按钮直接切断 38 V 继电器；`1.0.0.3` 起只上报 `emergency_state`，由上位机软件响应，`1.0.0.4` 延续该行为。若 T2 实机运行 `1.0.0.2`，按下急停会切断 38 V，软件即使切到高阻尼任务，执行器也已失去母线供电，无法输出阻尼力矩。实际继电器驱动、板卡差异和逐台固件版本仍需硬件原理图、设备规格书与实机核对；分机型行为见[电气与安全链路](/fourier-grx-M4/docs/hardware/electrical_safety)，接口与版本差异见 [IO Board](/fourier-grx-M4/docs/ioboard)。

## 待硬件规格书确认

以下字段没有可引用的权威硬件资料，或尚未在实机上逐项核对。本页不根据 URDF、`joint_protect_effort` 或其他软件保护阈值反推这些值。

| 字段 | 状态 | 说明 |
|---|---|---|
| 整机质量、外形尺寸、连杆长度 | 待硬件规格书确认 | 代码和 URDF 不作为硬件规格来源 |
| 质心、转动惯量、动力学参数 | 待硬件规格书确认 | 仿真/控制模型参数不等同实测规格 |
| 减速机形式、级数、机械减速比 | 待硬件规格书确认 | 枚举注释和 `joint_reduction_ratio` 声明不作为机械结论 |
| 额定扭矩、峰值扭矩、额定转速 | 待硬件规格书确认 | 不得由保护阈值或 URDF 反推 |
| 连续电流、峰值电流、工作制 | 待硬件规格书确认 | 配置中的电流/力矩字段是控制参数 |
| 关节机械行程、限位、抱闸配置 | 待硬件规格书确认 | 软件关节范围不等同机械极限 |
| 传动效率、背隙、精度、寿命 | 待硬件规格书确认 | 代码注释中的效率说明不是实测规格 |
| 防护等级、工作温度、噪声、续航 | 待硬件规格书确认 | 以整机规格书和铭牌为准 |

## 实现依据

- 机型与关节：`src/fourier_grx/robot/m4l/fi_robot_m4l.py`、`fi_robot_m4l_p1.py`、`fi_robot_m4l_t2.py`、`fi_robot_m4l_param.py`。
- 参数基线：`config/m4l/config_M4L_P1_release.yaml`、`config/m4l/config_M4L_T1_release.yaml`、`config/m4l/config_M4L_T2_release.yaml`；版本号见 `pyproject.toml`（`4.4.97`）。
- FSA 分派与帧格式：`fourier-core/src/fourier_core/hardware/fi_hardware_import.py`、`fourier-core/src/fourier_core/hardware/fi/fsa/fi_fsa_protocol_fast.py`、`fourier-core/src/fourier_core/hardware/fi/fsa/fi_fsa_v3_0.py`。
- 执行器常量与分组：`fourier-core/src/fourier_core/predefine/actuator/fi_actuator_fi_fsa_type.py`、`fourier-core/src/fourier_core/tool/pd_conversion.py`。
- 控制模式分派：`fourier-core/src/fourier_core/actuator/fi_actuator_fi_fsa_group.py`、`fourier-core/src/fourier_core/actuator/fi_actuator_fi_fsa.py`。
- 速度前馈：`src/fourier_grx/task/m4l/fi_task_m4l_rotary_joint_velocity_feedforward.py`、`fi_task_m4l_rotary_joint_pd_ff.py`、`fi_task_m4l_rotary_joint_position_ff.py`。
- 保护超时、心跳与固件检查：见[电气与安全链路](/fourier-grx-M4/docs/hardware/electrical_safety)，固件查询位于 `src/fourier_grx/robot/robot_real/fi_robot_real.py`。

## 相关页面

- [机器人关节序列](/fourier-grx-M4/docs/reference/joint_sequence)
- [启动配置文件](/fourier-grx-M4/docs/reference/config_file)
- [速度保护与位置保护](/fourier-grx-M4/docs/reference/protection)
- [高阻尼保护（急停响应，M4LT2）](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)
- [执行器与传动](/fourier-grx-M4/docs/hardware/actuation)
- [训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)
- [电气与安全链路](/fourier-grx-M4/docs/hardware/electrical_safety)
- [IO Board](/fourier-grx-M4/docs/ioboard)
