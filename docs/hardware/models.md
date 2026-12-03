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

本页把 P1 / T1 / T2 的设备身份、8 关节布局、执行器型号、FSA 协议、控制周期、期望固件、急停/超时响应、速度前馈路径和 IOBoard 配置放在同一组矩阵中。标为“当前实现”的值来自 `fourier-grx` 4.4.97 的 `Real` 后端代码和 `config/m4l/config_M4L_*_release.yaml`；机械规格与额定参数不在这些矩阵中，见文末[待硬件规格书确认](#待硬件规格书确认)清单。

> ⚠️ 本页是 SDK 侧的机型/配置对照，不是选型表，也不是硬件规格书。执行器常量、控制周期和期望固件描述的是软件如何配置和校验，不等于整机能力、额定扭矩或机械极限。

## 先看结论

- 控制周期：P1 = **50 Hz**（0.02 s），T1 = **100 Hz**（0.01 s），T2 = **200 Hz**（0.005 s）。
- FSA 协议/库版本：P1 / T1 = **`v2_async`**，T2 = **`v3_async`**。
- 旋转执行器：P1 = `FSA_TYPE_60_20_120B`，T1 / T2 = `FSA_TYPE_8029E`。
- 直线执行器：P1 = `FSA_TYPE_36_11_50`，T1 / T2 = `FSA_TYPE_36_14_80Z`。
- 急停/超时响应：P1 / T1 选择 `TASK_SERVO_OFF`（失能流程）；T2 选择 `TASK_ROTARY_JOINT_HIGH_DAMPING`（仅在 38V 仍供电且命令可达时，任务才会使旋转关节保持使能并施加纯阻尼）。任务选择不等于失联执行器收到命令，见下文保护矩阵注。
- PD 模式速度前馈：P1 / T1 的 v2 fast PD 帧不携带速度字段，前馈在协议层被丢弃；T2 的 v3 PD 帧可下发速度字段，固件语义与实际效果待确认。POSITION 模式的 fast 位置帧在 v2 / v3 都携带 `velocity_ff`。

## 机型身份

| 名称 | `RobotName` | 后端 | 性质 |
|---|---|---|---|
| P1 | `M4LP1` | `Real` | 实体机型 |
| T1 | `M4LT1` | `Real` | 实体机型 |
| T2 | `M4LT2` | `Real` | 实体机型 |
| — | `M4LZenoh` | `Zenoh` | 后端/远程客户端模型，不是实体机型 |

`M4LZenoh` 使用 `RobotZenoh` 和 `JointUnreal`，出现在 `config_M4L_*_client.yaml` 等客户端配置中。它不是第三种或第四种整机，也不对应独立的执行器型号或 FSA 协议；客户端 YAML 会设置与配对机型相同的 `robot.control_period`（0.02/0.01/0.005 s），但这是客户端配置，不是独立的硬件控制周期。不要用它推断实机硬件。

## 8 关节布局

P1 / T1 / T2 都使用每腿 4 个关节、共 8 个关节的布局：每腿 2 个旋转关节（髋 pitch、膝 pitch）+ 2 个直线关节（大腿长度、小腿长度）。关节顺序与 [机器人关节序列](/fourier-grx-M4/docs/reference/joint_sequence) 一致。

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

> ℹ️ [机器人关节序列](/fourier-grx-M4/docs/reference/joint_sequence) 的 M4L 表格列出的是 `192.168.137.70–73` / `50–53` 布局，对应 T1 / T2；P1 的关节顺序相同，但执行器 IP 是上表左列的 `161–164` / `171–174`。

## P1 / T1 / T2 并排矩阵

### 身份、布局与执行器

| 项目 | P1（`M4LP1`） | T1（`M4LT1`） | T2（`M4LT2`） |
|---|---|---|---|
| 后端 | `Real` | `Real` | `Real` |
| 整机受控关节数 | 8 | 8 | 8 |
| 旋转关节 | 每腿 2：髋 pitch、膝 pitch | 同 P1 | 同 P1 |
| 直线关节 | 每腿 2：大腿长度、小腿长度 | 同 P1 | 同 P1 |
| 旋转执行器常量 | `FSA_TYPE_60_20_120B`（121） | `FSA_TYPE_8029E`（212） | `FSA_TYPE_8029E`（212） |
| 直线执行器常量 | `FSA_TYPE_36_11_50`（122） | `FSA_TYPE_36_14_80Z`（203） | `FSA_TYPE_36_14_80Z`（203） |
| 执行器 IP 布局 | `161–164`、`171–174` | `70`、`71`、`50`、`51`、`72`、`73`、`52`、`53` | 同 T1 |

> ℹ️ T1 和 T2 没有覆盖 `_init_actuator()`，执行器类型与 IP 继承 `RobotM4L`；P1 覆盖了该方法，所以使用另一组类型常量和 `161–164` / `171–174` 地址。

### 协议、时序与固件

| 项目 | P1 | T1 | T2 |
|---|---|---|---|
| FSA 协议/库版本（`fi_fsa.version`） | `v2_async` | `v2_async` | `v3_async` |
| FSA 数据上传频率 | 200 Hz | 500 Hz | 500 Hz |
| 控制周期（`robot.control_period`） | 0.02 s（50 Hz） | 0.01 s（100 Hz） | 0.005 s（200 Hz） |
| FSA 期望固件 | release 配置未声明 | release 配置未声明 | `3.104.225.222` |
| IOBoard 数量 / 地址 | 1 / `192.168.137.131` | 1 / `192.168.137.131` | 1 / `192.168.137.131` |
| IOBoard 库版本 | `v1_async` | `v1_async` | `v1_async` |
| IOBoard 期望固件 | `1.0.0.2` | `1.0.0.2` | `1.0.0.3` |
| IOBoard 数据上传频率 | 1 Hz | 1 Hz | 1 Hz |

> ℹ️ 控制周期是上层控制环的周期；FSA 上传频率是执行器数据回传频率，两者不是同一指标。`*_server.yaml` 中三种机型都把控制周期设为 0.0025 s（400 Hz），属于服务端/特殊运行配置；本页以 `*_release.yaml` 为基线。三种机型的 `communication.period` 和 `record.period` 在 release 配置中均为 0.02 s（50 Hz）。
>
> ℹ️ P1 / T1 的 release 配置没有 `fi_fsa.expected_firmware_version`，因此启动时不会对 FSA 固件做版本比对；这不等于没有固件版本要求，实际版本以出厂配置和硬件规格书为准。

### 保护与速度前馈

| 项目 | P1 | T1 | T2 |
|---|---|---|---|
| 急停输入（IOBoard `emergency_state`） | 选择 `TASK_SERVO_OFF` | 选择 `TASK_SERVO_OFF` | 选择 `TASK_ROTARY_JOINT_HIGH_DAMPING` |
| 任一执行器连续超时 0.2 s | 任务切 `TASK_SERVO_OFF`；可达执行器失能，失联执行器不保证收到；部分超时会锁存 | 同 P1 | 任务切高阻尼；仅可达旋转关节收到阻尼指令；部分超时会锁存 |
| 全部执行器连续超时 1.0 s | 任务切 `TASK_SERVO_OFF`（全部失联时不能假定命令可达） | 同 P1 | 任务切高阻尼（全部失联时无阻尼保证） |
| 上位机心跳超时（默认 6 s） | 任务切 `TASK_SERVO_OFF` | 同 P1 | 任务切 `TASK_ROTARY_JOINT_HIGH_DAMPING` |
| PD 模式速度前馈（`v_ff`） | 协议层丢弃 | 协议层丢弃 | 可下发速度字段；固件语义与实际效果待确认 |
| POSITION 模式速度前馈（`v_ff`） | 协议帧携带并下发 | 协议帧携带并下发 | 协议帧携带并下发 |

> ⚠️ 表中的“切换任务”是 FSM 层动作，不等于执行器已经收到命令。`SERVO_OFF` 和高阻尼指令仍通过执行器 UDP 链路下发；正在超时/失联的执行器可能收不到，并可能保持最后一条模式和目标。执行器自身的通信丢失看门狗行为未在本文确认；全部执行器同时失联时，不能假定任一执行器收到保护命令。

> ⚠️ T2 的高阻尼任务本身不控制 38V 通断：只有在 38V 仍供电且命令可达时，它才以 `kp ≈ 0`、较高 `kd` 的 PD 模式对旋转关节施加阻尼，目标位置跟随当前测量位置。直线关节未下发高阻尼指令，standalone 路径下为 `NONE`；实际状态取决于先前模式和目标，不能据此断言没有主动支撑。不要把它理解为 8 个关节都获得主动阻尼。P1 / T1 的 `TASK_SERVO_OFF` 是失能流程（同样受命令可达性约束），命令可达时机器人会失去主动支撑。两者的现场处置方式不同，详见 [电气与安全链路](/fourier-grx-M4/docs/hardware/electrical_safety) 和 [高阻尼保护](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)。

## 控制周期、上传频率与消抖拍数

控制周期不仅决定控制环频率，也决定超时/保护消抖的拍数换算：代码把秒制确认时长按当前 `control_period` 折算为拍数，至少 1 拍。因此同一个 0.2 s 超时在 P1 的 50 Hz 下是 10 拍，在 T1 的 100 Hz 下是 20 拍，在 T2 的 200 Hz 下是 40 拍；1.0 s 的全执行器超时同理。

| 项目 | P1 | T1 | T2 |
|---|---|---|---|
| 控制频率 | 50 Hz | 100 Hz | 200 Hz |
| 0.2 s 对应拍数 | 10 | 20 | 40 |
| 1.0 s 对应拍数 | 50 | 100 | 200 |
| FSA 上传频率 | 200 Hz | 500 Hz | 500 Hz |

> ℹ️ 上表的拍数是按 `control_period` 折算的实现值，不是硬件采样率。FSA 上传频率高于控制频率，表示执行器状态回传更快，不等于控制环以该频率运行。

## 执行器型号与传动分类的边界

执行器型号常量是确定的代码事实，但型号常量本身不等于完整的机械规格。

| 项目 | P1 | T1 / T2 |
|---|---|---|
| 旋转执行器 | `ActuatorFIFSAType.FSA_TYPE_60_20_120B`（枚举值 121） | `ActuatorFIFSAType.FSA_TYPE_8029E`（枚举值 212） |
| 直线执行器 | `ActuatorFIFSAType.FSA_TYPE_36_11_50`（枚举值 122） | `ActuatorFIFSAType.FSA_TYPE_36_14_80Z`（枚举值 203） |
| 枚举注释分组 | 两个型号都在枚举注释的“谐波执行器”组 | `8029E` 在“行星执行器”组，`36_14_80Z` 在“谐波执行器”组 |

> ⚠️ 上表的“枚举注释分组”只是 `fourier-core/src/fourier_core/predefine/actuator/fi_actuator_fi_fsa_type.py` 里的注释，不是对整机减速机形式、级数、减速比或选型动机的确认。`fourier-core/src/fourier_core/tool/pd_conversion.py` 的函数小节又把 P1 的 `60_20_120B` / `36_11_50` 放在“行星执行器 (v3)”标题下，并带有“实际电机参数待更新”的 TODO，与枚举注释不一致。不同代码来源互相矛盾，进一步说明不能据此判定传动形式；详见 [执行器与传动](/fourier-grx-M4/docs/hardware/actuation)。

需要特别区分两个“谐波”：

- **谐波步态**（harmonic gait）是任务/步态族的名称，描述步态生成方式，不表示该机型使用谐波减速机。
- **谐波减速机**是机械传动部件，其形式、减速比、精度和寿命必须以硬件规格书为准。

`RobotM4LParam` 中还声明了 `joint_reduction_ratio = 28.8 / 80.0`，但本仓库当前代码没有引用这个数组；本页不把它解释为机械减速比。实际减速比、传动形式和效率待硬件规格书确认。

## 速度前馈的协议路径

速度前馈不是单一开关，而是从任务到协议帧的一条链路：

1. `TaskM4LRotaryJointVelocityFeedforwardMixin` 对实际下发的位置目标做数值微分，得到 `v_ff`，并写入关节的目标速度。
2. 关节按运动学减速比和方向把目标速度换算到执行器侧，执行器再把它放入 `output_velocity`。
3. FSA 组按控制模式选择协议帧：
   - **POSITION 模式**：v2 fast 位置帧打包 `position`、`velocity_ff`、`current_ff`；v3 位置帧调用 `SetPositionNoAck(p_rad, v_ff_radps, t_ff_Nm)`。因此 P1 / T1 / T2 的 POSITION 前馈都在协议层携带 `v_ff`。
   - **PD 模式**：v2 fast PD 帧只打包 `position`，`velocity` 参数被忽略；v3 PD 帧调用 `SetPDPositionVelocityNoAck(p_rad, v_radps)`。因此 P1 / T1 的 PD 前馈在协议层被静默丢弃，T2 的 PD 前馈可以下发。

| 模式 | P1 / T1（v2） | T2（v3） |
|---|---|---|
| POSITION + `v_ff` | 协议帧携带 `velocity_ff` | 协议帧携带 `v_ff_radps` |
| PD + `v_ff` | 协议帧只有位置，速度被丢弃 | 协议帧携带位置和速度 |

> ℹ️ P1 / T1 上的 PD + 前馈任务仍然存在、也可以运行，但速度分量不会到达执行器，效果等同没有前馈；“任务可选”不等于“前馈生效”。POSITION 模式虽然协议层携带 `v_ff`，实际跟踪收益仍取决于执行器固件和整机调参，需要按机型上台验证。

`robot_param.algo_gait_ff_replica_time` 是另一个量：P1 / T1 为 0.10 s，T2 为 0。它只用于把上位机展示的步态参考轨迹提前，改善可视化时序对齐，不修改实际关节目标，也不是前馈本身。

## IOBoard 配置与旧文档口径

当前实现中，P1 / T1 / T2 都会初始化 1 块 IOBoard，地址为 `192.168.137.131`，使用 `fi_ioboard` 的 `v1_async` 库，数据上传频率 1 Hz。release 配置声明的期望固件分别是：

| 机型 | IOBoard 期望固件 |
|---|---|
| P1 | `1.0.0.2` |
| T1 | `1.0.0.2` |
| T2 | `1.0.0.3` |

这里有两个需要分开看的口径问题：

1. **机型覆盖**：较早版本的 IO Board 页面只写“M4LP1 / M4LT1 配备 IO 板”，没有提 T2；当前 `docs/ioboard.md` 已按 4.4.97 实现更新为“M4L 机器人基类固定初始化 1 个 IOBoard”，并列出 P1 / T1 期望 `1.0.0.2`、T2 期望 `1.0.0.3`。因此“T2 没有 IOBoard”不应再作为结论，但实际装配仍需逐台核对。
2. **固件基线**：IO Board 栏目仍以 **v1.0.0.4** 为文档基线，而 release 配置期望 P1 / T1 为 `1.0.0.2`、T2 为 `1.0.0.3`。期望版本只用于启动时的版本检查，不匹配只告警；实际固件可能高于或低于期望，不能假定所有机型都运行 `1.0.0.4`。

在没有逐台核对前，请以启动时打印的节点版本、板卡标签和实机急停测试为准。

这个差异有直接的安全含义：按 IO Board 版本说明，`1.0.0.2` 的急停按钮记录为直接切断 38 V 继电器；`1.0.0.3` 起记录为只上报 `emergency_state`，由上位机软件响应。若 T2 实机确为该版本行为，按下急停会切断 38 V，即使软件切到高阻尼任务，执行器也已失去母线供电，无法输出阻尼力矩。实际继电器驱动方式、板卡差异、逐台固件版本和最终行为仍需硬件原理图、设备规格书和实机核对；版本说明不能替代这些确认。具体分机型行为见 [电气与安全链路](/fourier-grx-M4/docs/hardware/electrical_safety)；IOBoard 本身的接口和版本差异见 [IO Board](/fourier-grx-M4/docs/ioboard) 与 [固件版本说明](/fourier-grx-M4/docs/ioboard/changelog)。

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

## 源码与配置数据来源

| 事实 | 来源 |
|---|---|
| 8 关节数量、顺序、T1/T2 执行器 IP、执行器常量、IOBoard 初始化、急停/超时状态汇总 | `src/fourier_grx/robot/m4l/fi_robot_m4l.py` |
| P1 执行器常量与 IP 布局 | `src/fourier_grx/robot/m4l/fi_robot_m4l_p1.py` |
| T2 对急停和上位机心跳的覆盖（切换高阻尼任务） | `src/fourier_grx/robot/m4l/fi_robot_m4l_t2.py` |
| 机型参数、`algo_gait_ff_replica_time`、`joint_reduction_ratio` 声明 | `src/fourier_grx/robot/m4l/fi_robot_m4l_param.py` |
| 控制周期、FSA / IOBoard 版本、上传频率、期望固件 | `config/m4l/config_M4L_P1_release.yaml`、`config/m4l/config_M4L_T1_release.yaml`、`config/m4l/config_M4L_T2_release.yaml` |
| `fi_fsa.version` 到 v2 / v3 库的分派 | `fourier-core/src/fourier_core/hardware/fi_hardware_import.py` |
| 执行器型号枚举与注释分组 | `fourier-core/src/fourier_core/predefine/actuator/fi_actuator_fi_fsa_type.py` |
| P1 类型在 PD 换算中的分组冲突 | `fourier-core/src/fourier_core/tool/pd_conversion.py` |
| v2 fast PD 帧只有位置、v2 fast 位置帧携带 `velocity_ff` | `fourier-core/src/fourier_core/hardware/fi/fsa/fi_fsa_protocol_fast.py` |
| 控制模式到协议帧的分派、`output_velocity` 传入 `velocity_ff` | `fourier-core/src/fourier_core/actuator/fi_actuator_fi_fsa_group.py`、`fourier-core/src/fourier_core/actuator/fi_actuator_fi_fsa.py` |
| v3 PD / 位置帧的速度字段 | `fourier-core/src/fourier_core/hardware/fi/fsa/fi_fsa_v3_0.py` |
| 速度前馈注入与清理 | `src/fourier_grx/task/m4l/fi_task_m4l_rotary_joint_velocity_feedforward.py`、`fi_task_m4l_rotary_joint_pd_ff.py`、`fi_task_m4l_rotary_joint_position_ff.py` |
| 逐执行器 0.2 s 超时、全执行器 1.0 s 超时、保护切换 | `src/fourier_grx/robot/m4l/fi_robot_m4l.py`、`src/fourier_grx/robot/robot_base/fi_robot_base.py` |
| 上位机心跳默认 6 s 超时 | `src/fourier_grx/comm/fi_dynalink_comm.py` |
| 节点固件版本查询与不匹配告警 | `src/fourier_grx/robot/robot_real/fi_robot_real.py` |
| IO Board 版本说明与文档（继电器实际驱动仍需原理图确认） | `docs/ioboard.md`、`docs/ioboard/changelog.md` |
| 版本基线 | `pyproject.toml`（`4.4.97`） |

## 相关页面

- [机器人关节序列](/fourier-grx-M4/docs/reference/joint_sequence)
- [启动配置文件](/fourier-grx-M4/docs/reference/config_file)
- [速度保护与位置保护](/fourier-grx-M4/docs/reference/protection)
- [高阻尼保护（急停响应，M4LT2）](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)
- [执行器与传动](/fourier-grx-M4/docs/hardware/actuation)
- [训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)
- [电气与安全链路](/fourier-grx-M4/docs/hardware/electrical_safety)
- [IO Board](/fourier-grx-M4/docs/ioboard)
