---
layout: default
title: 训练任务的机型参数差异
parent: 硬件系统
nav_order: 3
has_toc: true
---

# 训练任务的机型参数差异

* TOC
{:toc}

本页只列 P1 / T1 / T2 在训练任务及与其共用参数的校准任务上的差异，不重复任务语义。任务列表、TID、面板参数和执行流程见[任务描述](/fourier-grx-M4/docs/tasks)及具体任务页。实现基线为 `fourier-grx` **4.4.97**（`pyproject.toml`），配置基线为 `config/m4l/config_M4L_*_release.yaml`。

> **版本基线**：本文数值取自 4.4.97 源码与配置。`docs/changelog.md` 和任务页底部的更新日志记录的是当时版本（例如 hard 档曾有其他整定），不是当前参数真值；以本页表格和 4.4.97 源码为准。

> **读表边界**：本页的 Hz、s、J 与力/力矩数值来自代码或配置。`joint_protect_effort`（旋转 140 Nm；直线 18.0，源码单位注释为 `Nm or N`，当前按执行器扭矩直通，未换算为推力，不能读成 18 N 推力）和校准接触阈值是软件门限，不是额定扭矩或峰值扭矩；URDF 也不用于反推整机质量、惯量或传动形式。机械规格见[机型与设备参数](/fourier-grx-M4/docs/hardware/models)和[执行器与传动](/fourier-grx-M4/docs/hardware/actuation)。

主要任务族的语义、面板参数和 TID 见[被动前向行走](/fourier-grx-M4/docs/tasks/forward_walk_passive)、[被动原地踏步](/fourier-grx-M4/docs/tasks/mark_time_passive)、[被动前向行走 谐波拟合](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic)和[被动前向行走 高抬腿](/fourier-grx-M4/docs/tasks/forward_walk_high_lift)；助力、膝受限和校准任务见对应任务页。

## 差异速查

| 项目 | P1 | T1 | T2 |
|---|---|---|---|
| 默认控制周期 | 0.02 s / 50 Hz | 0.01 s / 100 Hz | 0.005 s / 200 Hz |
| FSA 协议 / 数据上传 | `v2_async` / 200 Hz | `v2_async` / 500 Hz | `v3_async` / 500 Hz |
| 旋转 PD 起步档（kp / kd） | 250 / 25 | 350 / 35·25 | 同 T1 |
| 旋转 PD hard 档（kp / kd） | 500 / 45·30 | 1000 / 60 | 同 T1 |
| POSITION 环 PID（p_kp / v_kp / v_ki） | 6.00 / 0.06 / 0.03 | 10.0 / 0.10 / 0.05 | 同 T1 |
| 前向 / 谐波 / 高抬腿（非助力）负载门限 | 50 J | 30 J | 30 J |
| 踏步（非助力）负载门限 | 70 J | 70 J | 70 J |
| 直线顶限位接触阈值 | 5.5 Nm | 6.0 Nm | 6.0 Nm |
| 急停 / 心跳超时响应 | `TASK_SERVO_OFF`（36） | `TASK_SERVO_OFF`（36） | 高阻尼 4600 |
| PD 模式速度前馈 | 协议层丢弃 | 协议层丢弃 | v3 PD 帧可携带 |
| `algo_gait_ff_replica_time` | 0.10 s | 0.10 s | 0 |

`35·25`、`45·30` 表示同一腿的 [髋, 膝] 两组值；数组顺序为 [左髋, 左膝, 右髋, 右膝]，左右相同。表中未列出的 rock 档见下文。

> **T2 的继承关系**：`RobotM4LT2Param` 继承 `RobotM4LT1Param`，类注释写“机械参数和算法整定与 M4LT1 相同”；但 T2 仍覆写了回传单位换算（`joint_kinematic_reduction_ratio`）和 `algo_gait_ff_replica_time`。本页以实际代码为准；本页涉及的 T2 差异主要是 FSA v3、200 Hz、PD 前馈字段可下发和高阻尼急停，因此多处写“同 T1”。

> **配置例外**：`config/m4l/config_M4L_*_server.yaml` 把三种机型的控制周期都写成 0.0025 s（400 Hz）。本文以 `*_release.yaml` 的 50 / 100 / 200 Hz 为训练默认值，不把服务端配置的周期套到常规训练。

> **术语**：本页的“谐波”指 harmonic gait（Fourier 系数轨迹回放，4131 / 4132 / 4133 / 4127 等），与谐波减速机（harmonic drive）不是同一概念。任务名称不能证明传动形式；传动分类见[执行器与传动](/fourier-grx-M4/docs/hardware/actuation)，并仍待硬件确认。

## 控制周期与秒制参数

三种机型都把 `robot.control_period` 直接作为任务算法的 `dt`（`Algorithm...ControlModel(dt=self.fsm_manager.control_period)`）。因此同一段秒制参数在不同机型下对应不同拍数；代码按 `dt` 积分或折算，而不是写死 50 Hz 的拍数。下表的数值是 `τ / dt` 的等效拍数，9.5 表示时间常数跨 9.5 拍，不是整拍计时器。

### 训练与站立

| 参数 | 秒 | P1（50 Hz） | T1（100 Hz） | T2（200 Hz） |
|---|---:|---:|---:|---:|
| 负载功率低通时间常数 | 0.19 | 9.5 | 19 | 38 |
| 负载 PD 爬升时间常数 | 2.0 | 100 | 200 | 400 |
| 站立插值 `motion_to_stand_period` | 5.0 | 250 | 500 | 1000 |
| 站立 warm-up | 0.2 | 10 | 20 | 40 |
| 站立稳定确认 `settle_period` | 0.2 | 10 | 20 | 40 |
| 站立稳定超时 | 2.5 | 125 | 250 | 500 |
| 站立 PD medium → rock | 1.0 | 50 | 100 | 200 |

谐波步态的起停过渡默认 1.0 s（50 / 100 / 200 Hz 下分别为 50 / 100 / 200 拍）。DSP 前向行走与高抬腿不使用固定 1.0 s：`transition_time = step_length_compensated / walk_velocity`，默认 0.5 m / 0.5 m/s 时约 1.23 s，拍数随步长和步速变化。原地踏步使用 `generate_mark_gait`，起停过渡为 0；其 2.5 s 是从当前姿态到起步位的过渡，不是步态起停过渡，不能套用 1.0 s。

### 直线关节校准

| 参数 | 秒 | P1（50 Hz） | T1（100 Hz） | T2（200 Hz） |
|---|---:|---:|---:|---:|
| 扫掠运动最长时长 | 120 | 6000 | 12000 | 24000 |
| 接触到位累计 | 0.2 | 10 | 20 | 40 |
| 纯速度备用判据 | 25 | 1250 | 2500 | 5000 |

`0.19 s` 和 `2.0 s` 不是固定拍数：代码用 `alpha = 1 - exp(-dt / tau)` 和 `ramp_ratio = 1 - exp(-dt / tau)` 折算。50 Hz 时滤波 `alpha` 约为 0.100，100 Hz 约为 0.051，200 Hz 约为 0.026。代码注释记录了旧实现是 50 Hz 下的每拍 0.1 和每拍 1%，换到 T1 / T2 会改变物理时间；当前实现已改为秒制。

负载 PD 爬升的增益增量按 0.1 取整，并至少步进 0.1（不超过剩余差距）；小差距阶段由取整支配，不是连续指数。

步频档位也是秒制：4131 的 1 档标称 5.25 s/大步，生成器按 `round(stride_time / dt)` 取整帧；50 Hz 下实际为 5.24 s，100 / 200 Hz 下为 5.25 s。2–6 档在三种频率下都能落在整数帧。

> **说明**：FSA 数据上传频率（P1 200 Hz、T1 / T2 500 Hz）不是控制频率，也不代表任务按该频率计算。控制环仍按上表的 50 / 100 / 200 Hz 运行，上传频率只影响状态回传的更新密度。

## 旋转关节 PD 六档

源码中旋转关节有六组应用层 PD 增益：起步 `algo_rotary_pd_kp/kd`、buttery、soft、medium、hard、rock。数组顺序为 [左髋, 左膝, 右髋, 右膝]；表中 `45 / 30` 表示同一条腿的髋 / 膝，左右相同。

| 档位 | P1 kp | P1 kd | T1 / T2 kp | T1 / T2 kd | 使用位置 |
|---|---:|---:|---:|---:|---|
| 起步 base | 250 | 25 | 350 | 35 / 25 | 任务激活后的默认值；普通步态、踏步、标定、测试从此起步 |
| buttery | 100 | 10 | 100 | 10 | PD 助力的下端（`assist_ratio = 0`） |
| soft | 200 | 20 | 200 | 20 | PD 助力的上端（`assist_ratio = 1`） |
| medium | 350 | 25 | 500 | 30 | 站立插值起点；DT 助力全程使用 |
| hard | 500 | 45 / 30 | 1000 | 60 | 负载检测后的爬升目标 |
| rock | 5000 / 2500 | 120 / 60 | 5000 / 2500 | 120 / 60 | 站立稳定后的最终档 |

`TaskM4LBase.function_on_activate()` 的默认激活路径会在每次任务激活时调用 `configure_from_robot_param()`，把 `algo_rotary_pd_*` 复制到算法的 `pd_control_*_real_robot`。这发生在任务注册之后，因此任务类或算法 `__init__` 里的同名赋值会被覆盖；实际生效值以机器人参数类为准。站立任务在覆盖后再把起点固定为 medium，DT 助力任务也固定为 medium。

选择规则：

- 普通步态、踏步、标定扫掠和测试从起步 base 开始。支持负载检测的任务在检测到负载后向 hard 指数爬升。
- 站立先以 medium 插值到站立场，warm-up 阶段 `kp = 0`；停稳后按 1.0 s 从 medium 线性过渡到 rock，最终三机型使用相同的 rock 值。
- PD 助力（4116 / 4117 / 4132 / 4136 / 4303 / 4304 / 4308 / 4310）在 `assist_ratio` 上做线性插值：0 对应 buttery，1 对应 soft。数值上 buttery（100 / 10）低于 soft（200 / 20），档位名称不代表刚度排序，以本表数值为准。
- DT 助力（4118 / 4119 / 4133 / 4137 / 4305 / 4306 / 4309 / 4311）固定使用 medium，并关闭负载检测与 PD 自动爬升。
- rock 档三机型相同；差异集中在起步、medium、hard 和 POSITION 环。源码没有解释这一组合。

> **待硬件确认**：源码没有给出这些档位与反射惯量、减速比、执行器带宽或控制周期的换算关系。把差异解释为“按惯量或减速机补偿”只能是设计假设，不能写成选型动机或已证实结论。

> **单位说明**：`kp` / `kd` 在源码中没有单位注释；本页只复述数值，不用它们换算扭矩、刚度或负载能力。

## POSITION 模式 PID

POSITION + 速度前馈任务（4124–4127）在激活时把机器人参数中的 `algo_rotary_position_control_kp`、`algo_rotary_velocity_control_kp`、`algo_rotary_velocity_control_ki` 写入四个旋转关节的执行器位置环，退出时恢复进入前的值。

| 参数 | P1 | T1 / T2 | 说明 |
|---|---:|---:|---|
| `position_control_kp` | 6.00 | 10.0 | 四个旋转关节相同 |
| `velocity_control_kp` | 0.06 | 0.10 | 四个旋转关节相同 |
| `velocity_control_ki` | 0.03 | 0.05 | 四个旋转关节相同 |

数组按 [左髋, 左膝, 右髋, 右膝] 依次写入。当前 P1 与 T1/T2 两组的四个值都相同，没有髋 / 膝差异；这一点与 PD 表中的 `45 / 30` 不同。

这组 PID 只用于 POSITION FF 任务，普通 PD 任务不使用。T1 参数类注释明确写“继承基类数值，M4LT2 相同”，T2 没有在 `RobotM4LT2Param` 中覆盖这三项。

> **算法类中的未使用字段**：`AlgorithmM4LRotaryJointControlModel` 还定义了 `position_control_kp_real_robot = 1.1667` 和 `velocity_control_kp_real_robot = 0.0394 / 0.0359`（髋 / 膝），但当前代码没有读取这些字段；POSITION FF 实际写入执行器的是上表的机器人参数值。

> **不要与上电默认 PID 混淆**：`RobotM4L._create_component_joint()` 在上电时用旋转关节的 `joint_pd_control_kp/kd`（200 / 20）经 `calculate_position_pseudo_pd_kp_kd()` 换算位置 / 速度环增益。POSITION FF 任务激活时再覆盖为上表，退出时恢复。两条路径的来源和用途不同。

## 速度前馈：POSITION 与 PD

`TaskM4LRotaryJointVelocityFeedforwardMixin` 对实际下发的位置目标做一阶差分：`v_ff = (target[k] - target[k-1]) / control_period`，首拍为 0；再按 `joint_protect_velocity` 限幅（旋转关节 4.5 rad/s）。前馈任务只控制四个旋转关节，因此实际限幅值就是 4.5 rad/s。

| 维度 | POSITION + 速度前馈 | PD + 速度前馈 |
|---|---|---|
| 代表 TID | 4124–4127 | 4110–4113、4135、4701 |
| 下发帧 | 位置帧携带 `velocity_ff`；FSA v2 / v3 都有该字段 | v2 PD 帧只打包位置；v3 PD 帧打包位置和速度 |
| 协议层可下发 | P1 / T1 / T2 | 仅 T2 的 v3 PD 帧 |
| 执行增益 | 执行器位置环 PID（P1 6.00 / 0.06 / 0.03；T1 / T2 10.0 / 0.10 / 0.05） | 应用层 PD 起步档；支持负载检测的任务可爬升到 hard |
| 负载检测 | 不参与 | 前向 / 踏步 / 谐波 / 高抬腿继承父任务；正弦和轨迹回放不涉及 |
| `algo_gait_ff_replica_time` 实际额外量 | 不适用 | 步态类 PD FF（4111–4113、4135）：P1 / T1 为 0.10 s，T2 为 0；正弦 / 回放（4110、4701）没有参考轨迹缓冲，不适用 |

> **协议层与固件语义**：本表“协议层可下发”只表示帧格式是否携带速度字段，不代表执行器固件已按前馈或目标速度使用，也不代表已实测有效。v3 PD `v_radps` 的语义与收益仍待确认。

P1 / T1 上的 PD + 前馈任务仍然可以运行，但 v2 fast PD 帧只打包 `position`，`velocity` 参数在协议层被忽略，效果等同没有速度前馈。POSITION 模式的位置帧在 v2 / v3 都携带 `velocity_ff`，所以三机型都会下发；实际跟踪收益仍取决于执行器固件和整机调参。T2 的 v3 PD 帧可携带 `v_radps`，但固件语义与实际效果同样待确认。

### `algo_gait_ff_replica_time` 与 T2 的 v3 速度字段

`algo_gait_ff_replica_time` 不是前馈强度，也不是控制参数。它只在 PD FF mixin 设置 `flag_gait_ff_replica = True`，且任务算法包含 `gait_trajectory_total_delay_compensation_time` 时，加到该补偿时间上，用于把上报给上位机的参考轨迹索引向前取，不修改实际关节目标。当前只有步态类 PD FF 任务（4111–4113、4135）满足这个条件；正弦轨迹（4110）和轨迹回放（4701）没有该参考轨迹缓冲，不适用。

- 基础参考显示补偿是 0.06 s；按 `round(t / dt)` 折帧，50 / 100 / 200 Hz 下分别为 3 / 6 / 12 拍。
- 步态类 PD FF 任务在 P1 / T1 再加 0.10 s，合计 0.16 s；T2 加 0，仍为 0.06 s。
- 普通步态、POSITION FF 和 Planner 不会加这 0.10 s，只使用基础补偿。

代码注释给出的原因是：P1 / T1 的 v2 fast PD 帧没有速度字段，PD 前馈实际被丢弃，因此把展示用参考曲线额外提前以改善时序对齐；T2 的 v3 PD 帧携带速度字段，代码注释据此不再加额外显示补偿。这个因果关系是代码注释中的设计说明，不是硬件实测结论。不要把它理解成 T2 关闭了速度前馈，也不要把 0.10 s 当作控制环的延迟补偿。

## 负载检测门限

负载检测的能量定义是：`P_i = τ_i · ω_i`，一阶低通（时间常数 0.19 s）后只对正功率求和，按 `dt` 积分到步末；步末若 `E > 门限`，置 `flag_load_detected`，之后 PD 以 2.0 s 时间常数向 hard 爬升。该能量包含设备和患者的共同机械功，不是患者主动做功，也不估计体重。

| 任务 | 代表 TID | P1 | T1 | T2 | 负载检测 |
|---|---|---:|---:|---:|---|
| 前向行走（DSP） | 4129 | 50 J | 30 J | 30 J | 开 |
| 谐波步态 | 4131 | 50 J | 30 J | 30 J | 开 |
| 高抬腿 | 4134 | 50 J | 30 J | 30 J | 开 |
| 膝受限前向 / 高抬腿 | 4301 / 4307 | 50 J | 30 J | 30 J | 开（继承） |
| 原地踏步（含膝受限） | 4130 / 4302 | 70 J | 70 J | 70 J | 开 |
| PD + 前馈（前向 / 踏步 / 谐波 / 高抬腿） | 4111–4113、4135 | 继承父任务门限 | 继承父任务门限 | 继承父任务门限 | 开（继承） |
| POSITION + 前馈（前向 / 踏步 / 谐波） | 4125–4127 | 继承父任务门限 | 继承父任务门限 | 继承父任务门限 | 关，门限不生效 |
| PD 助力、DT 助力、正弦、轨迹回放 | 4110、4124、4116–4119、4132 / 4133、4136 / 4137、4303–4306、4308–4311、4701 等 | 不生效 | 不生效 | 不生效 | 关 |

表中的“父任务门限”按上表取：前向 / 谐波 / 高抬腿族 P1 50 J、T1 / T2 30 J；踏步 70 J。

代码注释记录的空载步内能量约为：P1 前向 35–45 J、T1 / T2 前向 15–25 J、踏步 55–65 J；门限分别取 50 / 30 / 70 J。注释没有给出测试条件、样本量或患者状态，不能当作临床阈值或硬件规格。

`flag_load_detection = False` 的任务即使仍被写入门限，也不会执行能量积分或爬升；POSITION FF、PD 助力和 DT 助力都属于这一类。正弦轨迹和轨迹回放不涉及负载检测。

## 直线关节顶限位判据

4204（MoveMax）、4205（MoveMin）和 4210（自动校准第一步）用 `joint_reach_required_effort` 判定顶到机械限位。4210 的第一步使用对应机型的 MoveMax 子类，因此下面的 5.5 / 6.0 Nm 在自动校准中同样生效。

| 项目 | P1 | T1 / T2 |
|---|---:|---:|
| 接触力矩阈值 `joint_reach_required_effort` | 5.5 Nm | 6.0 Nm |
| 速度阈值 `joint_reach_required_velocity` | 0.001 m/s | 0.001 m/s |
| 力矩 + 低速累计时间 | 0.2 s | 0.2 s |
| 纯速度备用判据 | `r ≥ 0.20` 且 `abs(v) ≤ 0.001 m/s` 持续 25 s | 同 P1 |

主判据是 `|τ| ≥ 阈值` 且 `|v| ≤ 0.001 m/s`，满足的拍累计 0.2 s。代码在条件中断时不清零力矩计时（累计而非连续），纯速度计时则会清零。备用判据用于覆盖力矩建立不足的接触场景。

5.5 / 6.0 Nm 是顶到机械限位的接触判定阈值，不是额定扭矩或峰值扭矩，不能用来反推执行器、丝杠或整机能力。

## 急停与失能

P1 / T1 的 `RobotBase.control_loop_update_command()` 在 `flag_emergent_stop` 或上位机心跳超时时切换到 `TASK_SERVO_OFF`（36）。T2 覆写为 `control_loop_update_command()`，切换到 `TASK_ROTARY_JOINT_HIGH_DAMPING`（4600）。

| 触发 | P1 | T1 | T2 |
|---|---|---|---|
| IOBoard 急停 | 36 | 36 | 4600 |
| 全部执行器超时（默认 1.0 s） | 36 | 36 | 4600 |
| 部分执行器连续超时 0.2 s | 36；超时锁存 | 36；超时锁存 | 4600；超时锁存 |
| 上位机心跳超时（默认 6 s） | 36 | 36 | 4600 |

> **代码路径例外**：急停标志（`flag_emergent_stop`）路径在当前任务为 `TASK_CLEAR_FAULT` 时不切换，其余任务才切到 36 / 4600；上位机心跳超时路径仍会切换。心跳 6 s 计时只在收到第一次心跳后开始；若上位机从未发送心跳，超时保护不会启动。

T2 的高阻尼任务只对四个旋转关节保持 PD：`kp = 0.001`（源码注释称 fourier-grx 中不能直接取 0）、`kd = 20.0`，目标位置每拍跟随实测位置。旋转关节以外的关节不进入高阻尼 PD；在 standalone 路径中控制模式为 `NONE`。`kd = 20` 是控制增益，不是最大阻尼力矩或负载能力，不能替代机械支撑。

4600 只在 M4LT2 的任务表中注册；P1 / T1 未注册 4600。急停链路的电气差异、IOBoard 固件依赖和现场处置见[电气与安全链路](/fourier-grx-M4/docs/hardware/electrical_safety)与[高阻尼保护](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)。

> **保护命令可达性**：TID 在任务枚举中存在，不等于当前机型已注册该任务；未注册的 TID 通常不会切换任务，可能只在日志中报错（见[运行时架构](/fourier-grx-M4/docs/reference/runtime_architecture)）。因此 P1 / T1 不能把手动下发 4600 当作保护路径；自动保护路径与[机型与设备参数](/fourier-grx-M4/docs/hardware/models)和[电气与安全链路](/fourier-grx-M4/docs/hardware/electrical_safety)一致：P1 / T1 走 36 ServoOff，T2 走 4600。
>
> ⚠️ 上表的“切换任务”只是 FSM 层动作，不等于执行器已经收到命令。`SERVO_OFF` 与高阻尼指令仍通过同一条执行器 UDP 链路下发；正在超时/失联的执行器可能收不到，并可能保持最后一条模式和目标。执行器自身的通信丢失看门狗行为未在本文确认；全部执行器同时失联时，不能假定任一执行器收到保护命令。

## TID 可用性

按当前源码的 `TaskRegistry` 注册结果，在 `task/m4l` 范围内，本文涉及的任务号只有 4600 存在机型注册差异；其余任务号在 P1 / T1 / T2 都有注册。注册可用不等于功能一定生效：

| 任务族 | TID | 注册机型 | 实际差异 |
|---|---|---|---|
| 高阻尼保护 | 4600 | 仅 T2 | P1 / T1 走 36 ServoOff |
| PD + 速度前馈 | 4110–4113、4135、4701 | P1 / T1 / T2 | 仅 T2 的 v3 PD 帧携带速度字段；P1 / T1 帧无该字段，固件语义/实际效果待确认 |
| POSITION + 速度前馈 | 4124–4127 | P1 / T1 / T2 | 三机型位置帧都携带 `velocity_ff` |
| 其他本文任务 | 4129、4130、4131、4134、4204、4205、4210 等 | P1 / T1 / T2 | 无按机型的注册差异 |

## 待确认与来源

待硬件或真机确认：

- PD 档位与反射惯量、减速比、执行器带宽的关系。源码只给数值，没有推导；本页不把差异写成选型动机。
- POSITION 模式 `v_ff` 的实际跟踪收益。协议层三机型都携带该字段，但执行器固件是否按同一方式使用、收益多大，需要按机型上台验证。
- 5.5 / 6.0 Nm 与实际机械限位、接触刚度和丝杠状态的关系。该值是软件接触判据，不是机械极限。
- 急停行为与 IOBoard 固件版本相关；v1.0.0.3 起急停按键不再直接切断 38 V，需按实机固件核对。
- 4.4.97 的内测构建说明未声明真机运动或校准写入验证；本页数值是代码基线，不是硬件实测结论。

| 事实 | 来源 |
|---|---|
| 控制周期、FSA 版本与上传频率 | `config/m4l/config_M4L_P1_release.yaml`、`config_M4L_T1_release.yaml`、`config_M4L_T2_release.yaml` |
| PD 六档、POSITION PID、`algo_gait_ff_replica_time` | `src/fourier_grx/robot/m4l/fi_robot_m4l_param.py` |
| PD 参数激活时覆盖、站立 medium → rock、负载检测与爬升 | `src/fourier_grx/task/m4l/fi_task_m4l_base.py`、`src/fourier_grx/algorithm/m4l/fi_algorithm_m4l_base.py`、`fi_algorithm_m4l_rotary_joint_stand.py`、`fi_algorithm_m4l_rotary_joint_forward_walk.py`、`fi_algorithm_m4l_rotary_joint_mark_time.py` |
| 前向 / 谐波 / 高抬腿 / 踏步的负载门限 | `src/fourier_grx/task/m4l/fi_task_m4l_rotary_joint_forward_walk.py`、`fi_task_m4l_rotary_joint_mark_time.py`、`fi_task_m4l_rotary_joint_forward_walk_harmonic.py`、`fi_task_m4l_rotary_joint_forward_walk_high_lift.py` |
| 直线顶限位阈值 | `src/fourier_grx/task/m4l/fi_task_m4l_prismatic_joint_move_max.py`、`fi_task_m4l_prismatic_joint_move_min.py`、`fi_task_m4l_prismatic_joint_auto_calibrate.py` |
| 急停 / 心跳响应与高阻尼 kp / kd | `src/fourier_grx/robot/robot_base/fi_robot_base.py`、`src/fourier_grx/robot/m4l/fi_robot_m4l.py`、`fi_robot_m4l_t2.py`、`src/fourier_grx/task/m4l/fi_task_m4l_rotary_joint_high_damping.py`、`src/fourier_grx/algorithm/m4l/fi_algorithm_m4l_rotary_joint_high_damping.py` |
| v2 / v3 前馈帧字段 | `fourier-core/src/fourier_core/hardware/fi/fsa/fi_fsa_protocol_fast.py`、`fi_fsa_v3_0.py` |
| 速度前馈注入与参考轨迹补偿 | `src/fourier_grx/task/m4l/fi_task_m4l_rotary_joint_velocity_feedforward.py`、`fi_task_m4l_rotary_joint_pd_ff.py`、`fi_task_m4l_rotary_joint_position_ff.py` |
| TID 注册差异 | `src/fourier_grx/task/m4l/` 的 `TaskRegistry.register(...)` 与 `src/fourier_grx/task/menu/fi_task_menu_m4l.py` |
