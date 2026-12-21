---
layout: default
title: 被动前向行走
parent: 任务描述
nav_order: 4.11
has_toc: true
steps:
  - 上电自检
  - 关节零位校准
  - 站立姿态控制
  - 被动前向行走
current_step: 4
---

# 被动前向行走

* TOC
{:toc}

本页说明被动前向行走任务（TID 4129）及两个速度前馈变体的参数、接口与运行时行为，面向通过上位机或面板下发任务指令的开发者。

## 任务信息

| 任务 | 任务值 (TID) | 控制方式 |
|---|---|---|
| 被动前向行走 | **4129** | PD |
| 被动前向行走 + 速度前馈 | **4111** | PD + 速度前馈 |
| 被动前向行走 · POSITION + 速度前馈 | **4125** | POSITION + 速度前馈 |

任务按步长、步速等参数在线生成前向行走的关节轨迹，由执行器跟踪。三个变体共用轨迹与面板参数，区别仅在执行阶段的速度前馈：4111 在应用层注入参考速度，4125 走执行器位置环。

> ⚠️ **TID 迁移**：自 `fourier-grx` v4.4.69 起，被动前向行走的编号由 **4111** 迁移至 **4129**，**4111** 现指向本任务的 PD + 速度前馈变体。升级固件后须同步上位机任务表，沿用 4111 会调用到前馈变体而非本任务。完整迁移表见[任务描述 · 版本兼容性](/fourier-grx-M4/docs/tasks#版本兼容性)。

> **危险：进入行走状态前的必要准备**
>
> 按下 Y 键进入行走状态前，请确认急停按钮可用、机器人周边无障碍并做好支撑保护。按下 logo 键失能后机器人将瘫软倒下，务必防止磕碰。

{% include components/grx_steps.html steps=page.steps current=page.current_step %}

## 任务参数

| 接口参数 | 类型 | 默认值 | 参数范围 | 描述 |
|----------|------|--------|----------|------|
| 大腿长度 | `float` | 0.5 | [0.3, 0.6] | 大腿长度，单位 m。 |
| 小腿长度 | `float` | 0.5 | [0.3, 0.6] | 小腿长度，单位 m。 |
| 步长长度 | `float` | 0.5 | [0.2, 0.8] | 每一步的长度，单位 m。 |
| 步行速度 | `float` | 0.5 | [0.1, 1.2] | 前进目标速度，单位 m/s。单步持续时间 = 内部补偿步长 ÷ 步速（DSP 下内部步长为输入步长的 2/(1+0.62) ≈ 1.235 倍），例如步长 0.5 m、步速 0.5 m/s 时约 1.23 s。 |
| 基座高度 | `float` | None | [0.6, 1.2] | 行走时基座（骨盆）离地高度，单位 m。≤ 0 或未发送时取大腿与小腿长度之和；超出范围按范围限幅。下次起步（轨迹重新生成）时生效，行走中修改不影响当前轨迹。 |
| 抬腿高度 | `float` | 0.1 | [0.05, 0.2] | 摆动脚最大抬升高度，单位 m。≤ 0 或未发送时取默认值 0.1；超出范围按范围限幅。下次起步时生效，行走中修改不影响当前轨迹。 |
| 双支撑期占比 | `float` | 0.2 | [0.0, 0.3] | `param_8`：双支撑期占单步周期的比例。`0.0` 生成零双支撑（纯单支撑）轨迹，超过 0.3 限幅为 0.3，负值、NaN、±Inf（含面板未设置时的默认 `-1`）恢复默认值 0.2。控制器保留面板字段最近一次写入值：省略字段或切换任务不会重置已保存的值，只有发送新值或重启控制器才会改变；发送 `-1` 用于恢复默认 0.2，不能保留先前设置的其他值，发送 `0` 会将占比置为 0。本任务使用 DSP 步态生成器，参数参与生成；普通 / 助力前向行走及其膝限版本自 v4.4.86 起同样默认使用 DSP，显式选择 VHIP 的开发者配置与仍使用 VHIP 的原地踏步类任务不适用。下次起步时生效，行走中修改不影响当前轨迹。 |
| 启动运动标志位 | `bool` | false | (true, false) | true 启动运动；false 不启动，已在行走时不起作用。 |
| 停止运动标志位 | `bool` | false | (true, false) | true 停止运动；false 继续行走。 |
| 暂停运动标志位 | `bool` | false | (true, false) | true 暂停运动；暂停后需切出到其他任务再重新进入本任务（停用复位）或重启控制器才能继续行走。 |
| 启用力矩保护开关 | `bool` | false | (true, false) | 是否启用力矩保护，默认不启用。 |
| 保护力矩限值 | `float` | None | [0.0, 200.0] | 行走过程中任一关节允许的最大输出力矩，单位 Nm；仅在启用力矩保护时生效。 |

> 建议：步长取步速的 0.5–1.0 倍可获得较好的行走效果。例如步速为 0.5 m/s 时，步长建议设置在 0.25–0.5 m。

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
| 步长长度 | `grx.virtual_panel_command_param_1` |
| 步行速度 | `grx.virtual_panel_command_param_2` |
| 基座高度 | `grx.virtual_panel_command_param_6` |
| 抬腿高度 | `grx.virtual_panel_command_param_7` |
| 双支撑期占比 | `grx.virtual_panel_command_param_8` |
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
| 切入步态 | 以 2.5 s 从当前姿态线性移动至步态首帧 |
| 起步过渡 | 从首帧进入循环步态，过渡时长 = 补偿步长 ÷ 步速 |
| 循环 | 按步长与步速周期行走；4129 / 4111 在此阶段进行负载检测 |
| 收尾 | 收到停止标志后，在循环窗边界进入收尾过渡并逐渐停止；过渡时长同起步过渡 |

- 4111 的参考速度前馈在 P1 / T1 上不生效：FSA v2 fast PD 帧没有速度字段，前馈在协议层被丢弃；T2 的 v3 PD 帧可携带 `v_radps`，固件语义与实际效果待确认。需要三机型均下发前馈时使用 4125，POSITION 帧在 v2 / v3 均携带 `velocity_ff`，实际跟踪收益取决于执行器固件与整机调参。分机型矩阵见[训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)。
- 键盘触发行走时默认步速为 0.5 m/s；需要更慢时用面板或上位机设置「步行速度」。

### 康复使用建议

- 用于治疗师评估患者在低负荷、可重复的被动关节运动下的耐受，不等同于主动步行训练。首次训练宜用较短步长、较低步速与抬腿高度，并保留充分外部支撑，再按疼痛、疲劳与动作质量逐项调整。
- 双支撑期占比增大只在单步周期内延长双脚同时支撑阶段并缩短单支撑阶段，不替代悬吊、防跌倒装置或人工保护。启用并个体化设置力矩保护；`reference_joint_*` 是目标轨迹，不是患者实际步态或疗效指标。
- 出现抵抗、疼痛、痉挛加重、足部触碰或生命体征异常时应停止并重新评估。训练流程、监护与停止标准见[治疗师使用指南](/fourier-grx-M4/docs/rehab/therapist_guide)。

## 失败与异常处理

| 情况 | 系统行为 | 恢复方式 |
|------|----------|----------|
| 力矩保护触发 | 任一关节的实测力矩连续超过「保护力矩限值」达 0.1 s（50 / 100 / 200 Hz 分别为 5 / 10 / 20 拍；任一拍回落至限值及以下即清零）后，立即退出本任务并切换至 `TASK_IDLE`，`flag_robot_torque_protection` 置位并锁存 | 上位机写入 `clear_flag_robot_torque_protection` 清除标志，排查负载与限值后重新下发任务 |
| 暂停运动 | 任务暂停，`flag_task_pause` 置位，不会自行恢复 | 切出到其他任务再重新进入本任务（停用复位暂停标志）或重启控制器，然后置启动标志 |
| 参数越界 | 基座高度、抬腿高度、双支撑期占比按各自范围限幅；负值的双支撑期占比恢复默认值 | 修正参数后重新起步 |

## 实现原理

### 算法运行原理

1. **单/双支撑时序**：生成器先将髋后摆幅度缩放为 0.62（前摆保持 1.0），并以 `2/(1+0.62)` 补偿内部步长，以保持期望足端位移。设内部补偿步长为 `S_g`，则 `T_step=S_g/v`、`T_dsp=r_dsp·T_step`、`T_ssp=T_step−T_dsp`。双支撑参数改变的是时序分配，不是在轨迹末尾追加停顿。
2. **质心与足端轨迹**：单支撑期用线性倒立摆近似质心水平动力学 `ẍ=ω²x`，`ω=sqrt(g/h)`；双支撑期双脚位置固定，质心用三次 Hermite 样条转移，并在边界匹配位置与速度。摆动脚水平方向采用平滑速度剖面，垂直方向为 `z=h_lift·(1−cos(2πτ))/2`，离地与落地高度为零，中段达到抬脚峰值。
3. **足端位置求髋膝角**：每帧计算足端相对质心的 `dx, dz` 与距离 `d=sqrt(dx²+dz²)`，将 `d` 限制在腿长内，再由余弦定理求膝角 `q_knee=π−acos((L_thigh²+L_shank²−d²)/(2L_thighL_shank))`；髋角由 `atan2(dz,dx)` 与另一组余弦关系确定。结果转换到 URDF 符号与零位，经髋角缩放、膝限与平滑后差分得到自洽的参考速度。
4. **状态机播放与滤波**：启动前保持实测位置，启动后依次执行起步过渡、循环段与收尾过渡。每帧位置经 `q_cmd[k]=(1−α)q_cmd[k−1]+αq_ref[k]` 一阶平滑与关节行程限幅后交给 PD。上报的参考轨迹索引按固定延迟补偿折算，补偿值见[训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)。
5. **负载检测调刚度**：PD 变体在循环段计算 `P_i=τ_i·ω_i`，低通后对正功率求和并积分得到步内能量 `E=Σ max(P_i,0)·Δt`；步末 `E` 超过[机型门限](/fourier-grx-M4/docs/hardware/task_parameters#负载检测门限)时判定有负载，Kp/Kd 向 hard 档爬升。该逻辑改变轨迹跟踪刚度，不估计体重，也不改变已生成的步态几何；POSITION 变体不参与负载检测。

## 相关任务

- [任务描述](/fourier-grx-M4/docs/tasks)：全部任务编号与分类，含 v4.4.69 的 TID 迁移表。
- [被动前向行走（膝受限）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_passive)：取左右伸膝限制的较大值作为双腿共同的最小膝角。
- [被动前向行走 高抬腿](/fourier-grx-M4/docs/tasks/forward_walk_high_lift)：在 DSP 轨迹上补偿摆动脚抬升高度。
- [被动前向行走 谐波拟合](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic)：回放预存的步态曲线。
- [助力前向行走（PD 模式）](/fourier-grx-M4/docs/tasks/forward_walk_assist_adjust_pd)：按助力系数在 buttery 与 soft 档之间插值 PD 增益。
- [治疗师使用指南](/fourier-grx-M4/docs/rehab/therapist_guide)：训练流程、监护与停止标准。
- [User 接口](/fourier-grx-M4/docs/reference/user#robotserver-接口协议-状态信息)：`flag_robot_torque_protection` 与清除字段。

> 兼容性：本页行为对应 `fourier-grx` v4.4.76 及以后版本；更早版本在 TID 编号、切入步态时长、力矩保护消抖与保护标志锁存上存在差异，版本历史见[更新日志](/fourier-grx-M4/docs/changelog)。
