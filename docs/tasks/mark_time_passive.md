---
layout: default
title: 被动原地踏步
parent: 任务描述
nav_order: 4.14
has_toc: true
---

# 被动原地踏步

* TOC
{:toc}

本页说明被动原地踏步任务（TID 4130）及两个速度前馈变体的参数、接口与运行时行为，面向通过上位机或面板下发任务指令的开发者。

## 任务信息

| 任务 | 任务值 (TID) | 控制方式 |
|---|---|---|
| 被动原地踏步 | **4130** | PD |
| 被动原地踏步 + 速度前馈 | **4112** | PD + 速度前馈 |
| 被动原地踏步 · POSITION + 速度前馈 | **4126** | POSITION + 速度前馈 |

任务按抬腿高度、步行周期、基座高度等参数在线生成原地踏步的关节轨迹，由执行器跟踪。三个变体共用轨迹与面板参数，区别仅在执行阶段的速度前馈：4112 在应用层注入参考速度，4126 走执行器位置环。

> ⚠️ **TID 迁移**：自 `fourier-grx` v4.4.69 起，被动原地踏步由 **4112** 迁移至 **4130**，**4112** 现指向本任务的 PD + 速度前馈变体（原 4127）；POSITION 变体由 4125 顺移至 **4126**。升级固件后须同步上位机任务表，沿用 4112 会调用到前馈变体而非本任务。完整对照见[任务描述 · 版本兼容性](/fourier-grx-M4/docs/tasks#版本兼容性)。

## 任务参数

| 接口参数 | 类型 | 默认值 | 参数范围 | 描述 |
|----------|------|--------|----------|------|
| 大腿长度 | `float` | 0.5 | [0.3, 0.6] | 大腿长度，单位 m。 |
| 小腿长度 | `float` | 0.5 | [0.3, 0.6] | 小腿长度，单位 m。 |
| 抬腿高度 | `float` | 0.1 | [0.1, 0.4] | 每一步的抬腿高度，单位 m。 |
| 步行周期 | `float` | 1.0 | [0.5, 4.0] | 单步周期，即一侧支撑、另一侧摆动的一个完整周期，单位 s。值越小步频越高。 |
| 基座高度 | `float` | None | [0.6, 1.2] | 踏步时基座（骨盆）离地高度，单位 m。≤ 0 或未发送时取大腿与小腿长度之和；超出范围按范围限幅。下次起步（轨迹重新生成）时生效，踏步中修改不影响当前轨迹。 |
| 启动运动标志位 | `bool` | false | (true, false) | true 启动运动；false 不启动，已启动时不起作用。 |
| 停止运动标志位 | `bool` | false | (true, false) | true 停止运动；false 继续踏步。 |
| 暂停运动标志位 | `bool` | false | (true, false) | true 暂停运动；暂停后需切出到其他任务再重新进入本任务（停用复位）或重启控制器才能继续踏步。 |
| 启用力矩保护开关 | `bool` | false | (true, false) | 是否启用力矩保护，默认不启用。 |
| 保护力矩限值 | `float` | None | [0.0, 200.0] | 踏步过程中任一关节允许的最大输出力矩，单位 Nm；仅在启用力矩保护时生效。触发条件与恢复见[失败与异常处理](#失败与异常处理)。 |

### 与被动前向行走的参数映射差异

两个任务共用 `param_*` 编号，但 `param_1` / `param_2` 含义不同，切换任务时不能沿用同一组面板值。

| 面板参数 | 被动原地踏步（本页） | 被动前向行走（TID 4129） |
|---|---|---|
| `param_1` | 抬腿高度，m，[0.1, 0.4] | 步长长度，m，[0.2, 0.8] |
| `param_2` | 步行周期，s，[0.5, 4.0] | 步行速度，m/s，[0.1, 1.2] |
| `param_6` | 基座高度，m，[0.6, 1.2] | 基座高度，m，[0.6, 1.2] |
| `param_7` | 不生效 | 抬腿高度，m，[0.05, 0.2] |
| `param_8` | 不生效 | 双支撑期占比，[0.0, 0.3] |
| `param_9` | 保护力矩限值，Nm，[0.0, 200.0] | 保护力矩限值，Nm，[0.0, 200.0] |

本任务不使用 `param_7` / `param_8`，抬腿高度取 `param_1`。把前向行走的步长、步速直接下发给本任务，会分别被解释为抬腿高度与步行周期；例如前向行走默认步长 0.5 m 已超出本任务抬腿高度上限 0.4 m。

## 接口信息

### 状态接口

| 接口参数 | 接口映射关系 |
|----------|--------------|
| 任务启动标志 | `task.flag_task_start` |
| 任务结束标志 | `task.flag_task_finish` |
| 任务暂停标志 | `task.flag_task_pause` |
| 运行比例 | `rehab.motion_ratio` |
| 步频（步/分钟） | `rehab.step_frequency` |
| 参考轨迹位置 | `rehab.reference_joint_position` |
| 参考轨迹速度 | `rehab.reference_joint_velocity` |
| 参考轨迹位置最大值 | `rehab.reference_joint_position_max` |
| 参考轨迹位置最小值 | `rehab.reference_joint_position_min` |

`reference_joint_position_max` / `reference_joint_position_min` 仅统计循环段稳态的关节角度范围，不含起步与收尾过渡的瞬态极值。

### 指令接口

大腿长度与小腿长度在算法中各只接受一个值：左右两个接口分别传入，取均值后参与运算。

| 接口参数 | 接口映射关系 |
|----------|--------------|
| 大腿长度 | `grx.virtual_user_upper_leg_length_left`, `grx.virtual_user_upper_leg_length_right`, 取均值 |
| 小腿长度 | `grx.virtual_user_lower_leg_length_left`, `grx.virtual_user_lower_leg_length_right`, 取均值 |
| 抬腿高度 | `grx.virtual_panel_command_param_1` |
| 步行周期 | `grx.virtual_panel_command_param_2` |
| 基座高度 | `grx.virtual_panel_command_param_6` |
| 启动运动标志位 | `grx.virtual_panel_command_start` |
| 停止运动标志位 | `grx.virtual_panel_command_stop` |
| 暂停运动标志位 | `grx.virtual_panel_command_pause` |
| 启用力矩保护开关 | `grx.virtual_panel_command_switch_1` |
| 保护力矩限值 | `grx.virtual_panel_command_param_9` |

本任务无独立模块指令，不支持通过模块接口进行分关节控制。

## 当前行为与限制

任务激活后保持实测关节位置，收到启动标志后按以下阶段执行：

| 阶段 | 行为 |
|------|------|
| 切入踏步 | 以 2.5 s 从当前姿态移动至轨迹首帧；时长按秒定义，50 / 100 / 200 Hz 机型一致 |
| 循环 | 按步行周期左右交替踏步，步频上报为 `60/周期` 步/分钟；4130 / 4112 在本阶段进行负载检测，4126 不参与 |
| 收尾 | 收到停止标志后，在完成当前循环窗（2 个步行周期）后停止循环；原地踏步没有独立收尾过渡段，任务在一个控制周期内切到轨迹末帧并进入 `STAGE_FINISH`，随后保持末帧目标 |

- 4112 的参考速度前馈在 P1 / T1 上不生效：FSA v2 fast PD 帧没有速度字段，前馈在协议层被丢弃；T2 的 v3 PD 帧可携带 `v_radps`，固件语义与实际效果待确认。需要三机型均下发前馈时使用 4126，POSITION 帧在 v2 / v3 均携带 `velocity_ff`，实际跟踪收益取决于执行器固件与整机调参。分机型矩阵见[训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)。

### 康复使用建议

- 用于在不引入前进位移的前提下进行被动关节活动与步态节奏熟悉；仍需悬吊或可靠支撑，“原地”不消除跌倒风险。
- 从较低抬腿高度与较长步行周期开始，确认髋膝活动范围、负重耐受与足部间隙后再逐步调整；抬腿目标应服从无痛活动范围，不用于强行牵伸。
- 启用力矩保护并观察左右对称性、疼痛、痉挛与疲劳。`motion_ratio` 与步频只描述任务运行，不代表主动参与或功能性步行能力；`reference_joint_*` 是目标轨迹，不是患者实际步态或疗效指标。训练流程与停止标准见[治疗师使用指南](/fourier-grx-M4/docs/rehab/therapist_guide)。

## 失败与异常处理

| 情况 | 系统行为 | 恢复方式 |
|------|----------|----------|
| 力矩保护触发 | 任一关节实测力矩连续超过「保护力矩限值」达 0.1 s（50 / 100 / 200 Hz 分别为 5 / 10 / 20 拍；任一拍回落至限值及以下即清零）后，立即退出本任务并切换至 `TASK_IDLE`，`flag_robot_torque_protection` 置位并锁存 | 上位机写入 `clear_flag_robot_torque_protection` 清除标志，排查负载与限值后重新下发任务 |
| 暂停运动 | 任务暂停，`flag_task_pause` 置位，不会自行恢复 | 切出到其他任务再重新进入本任务（停用复位暂停标志）或重启控制器，然后置启动标志 |
| 基座高度改动未生效 | 基座高度在轨迹重新生成时读取，踏步过程中的修改不影响当前轨迹 | 停止后重新起步 |

## 相关任务

- [任务描述](/fourier-grx-M4/docs/tasks)：全部任务编号与分类，含 v4.4.69 的 TID 迁移表。
- [被动前向行走](/fourier-grx-M4/docs/tasks/forward_walk_passive)：带前进位移的被动步态；`param_1` / `param_2` 语义与本任务不同。
- [被动原地踏步（膝受限）](/fourier-grx-M4/docs/tasks/knee_restriction_mark_time_passive)：取左右受限输入的较大值作为双腿共同的最小弯曲参考角。
- [助力原地踏步（PD 模式）](/fourier-grx-M4/docs/tasks/mark_time_assist_adjust_pd) / [dt 模式](/fourier-grx-M4/docs/tasks/mark_time_assist_adjust_dt)：在同一轨迹上叠加助力。
- [治疗师使用指南](/fourier-grx-M4/docs/rehab/therapist_guide)：训练流程、监护与停止标准。
- [训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)：负载检测门限、参考轨迹延迟补偿与分机型前馈矩阵。
- [User 接口](/fourier-grx-M4/docs/reference/user#robotserver-接口协议-状态信息)：`flag_robot_torque_protection` 与清除字段。

## 实现原理

### 算法运行原理

1. **建立步态时序**：输入步行周期直接作为 `T_step`，每个周期由一侧摆动、另一侧支撑，下一步交换左右角色。与前向行走不同，周期不由步长除以步速计算。
2. **构造足端轨迹**：支撑脚位置保持不变，质心水平位置和基座高度保持设定值。摆动脚垂直方向为 `z=h·(1−cos(2πτ))/2`，前后方向为 `x=L_max·sin(πτ)`，其中 `L_max=min(2h,L_thigh)`。脚在周期末回到原水平位置，只产生抬腿和前后摆动，不形成持续前进位移。
3. **求关节参考**：逐帧计算足端相对质心的距离 `d`，通过余弦定理求膝角，结合 `atan2` 和余弦定理求髋角，再转换到 URDF 坐标。膝限在生成阶段执行，生成器不额外低通，以避免增加原地轨迹延迟；参考速度由位置差分得到。
4. **状态机与平滑**：每帧位置经 `q_cmd[k]=(1−α)q_cmd[k−1]+αq_ref[k]` 一阶平滑与限幅后下发；上报的参考轨迹索引按固定延迟补偿折算，补偿值见[训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)。
5. **负载检测**：以 `P=τω` 的正功率累计步内能量，原地踏步门限为 `70 J`；超过后 PD 逐渐向 hard 档爬升，以提高带载跟踪刚度。该能量包含设备和患者的共同机械功，不能直接作为患者主动做功。

> 兼容性：本页行为对应 `fourier-grx` v4.4.76 及以后版本；更早版本在 TID 编号、步频上报、基座高度与暂停指令支持、参考轨迹极值统计口径、切入踏步时长、力矩保护消抖与标志锁存上存在差异，版本历史见[更新日志](/fourier-grx-M4/docs/changelog)。
