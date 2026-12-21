---
layout: default
title: 被动原地踏步（膝受限）
parent: 任务描述
nav_order: 4.238
has_toc: true
---

# 被动原地踏步（膝受限）

* TOC
{:toc}

本页说明被动原地踏步的膝受限变体（TID 4302）相对母版任务 4130 的差异，面向通过面板与虚拟用户接口下发任务的上位机开发者。

## 任务信息

| 任务 | 任务值 (TID) | 控制方式 |
|---|---|---|
| 被动原地踏步（膝受限） | **4302** | PD |

适用机型：M4L。对应规划器 **4502**，只生成和上报参考轨迹，不驱动关节。

本任务复用[被动原地踏步（4130）](/fourier-grx-M4/docs/tasks/mark_time_passive)的轨迹生成与执行流程，面板参数除基座高度外与 4130 相同；差异只有膝限几何：共同膝角 `θ` 决定双腿参考膝角的下限，基座高度由 `θ` 与腿长推导。

## 任务参数

### 膝受限输入

| 接口参数 | 类型 | 默认值 | 参数范围 | 描述 |
|---|---|---|---|---|
| 左腿膝关节受限角度 | `float` | 0.0 | [0.0, 1.0] | 左腿受限输入，单位 rad；0.0 表示不限制。 |
| 右腿膝关节受限角度 | `float` | 0.0 | [0.0, 1.0] | 右腿受限输入，单位 rad；0.0 表示不限制。 |

两路输入不形成左右独立的膝角下限：任务取 `θ=max(θ_left,θ_right)`，再对双腿的参考膝角统一截断到不低于 `θ`。左右临床限制不同时，设备按较大值对双腿生效。

| 受限角度 | 效果 |
|---|---|
| 0.0 | 不限制，膝关节可完全伸直（默认） |
| 0.3 | 膝关节在运动全程至少保持约 17° 的弯曲 |
| 0.5 | 膝关节在运动全程至少保持约 28.6° 的弯曲 |
| 1.0 | 膝关节在运动全程至少保持约 57.3° 的弯曲（限制较强） |

> 输入回退：虚拟用户参数未发送时左右默认均为 0.0；未接入虚拟用户输入源时，任务对缺失值回退为 0.2 rad（约 10°）。

### 与 4130 的参数差异

| 参数 | 4302 | 与 4130 的差异 |
|---|---|---|
| 基座高度 `param_6` | 不生效；由 `θ` 与腿长计算 | 4130 为 [0.6, 1.2] m，≤ 0 或未发送时取大腿 + 小腿长度之和 |
| 大腿长度 / 小腿长度 | 0.5 m，[0.3, 0.6] m，左右取均值 | 相同；同时决定 `θ` 对应的基座高度 |
| 抬腿高度 `param_1` | 0.1 m，[0.1, 0.4] m | 相同 |
| 步行周期 `param_2` | 1.0 s，[0.5, 4.0] s | 相同 |
| 启动 / 停止 / 暂停标志 | false, (true, false) | 相同 |
| 启用力矩保护 `switch_1` | false, (true, false) | 相同 |
| 保护力矩限值 `param_9` | 0.0（面板默认；未接入面板时为 None）, [0.0, 200.0] Nm | 相同 |

参数的语义与生效时机见[被动原地踏步 · 任务参数](/fourier-grx-M4/docs/tasks/mark_time_passive#任务参数)。

> 过力矩保护：启用 `switch_1` 前应显式下发 `param_9`。面板未下发时 `param_9` 为 0.0，任一关节实测力矩超过 0 即会在 0.1 s 后触发保护；未接入虚拟面板时 `param_9` 为 None，保护不生效。

## 接口信息

### 状态接口

| 接口参数 | 接口映射关系 |
|---|---|
| 任务启动 / 结束 / 暂停标志 | `task.flag_task_start` / `task.flag_task_finish` / `task.flag_task_pause` |
| 运行比例 | `rehab.motion_ratio` |
| 步频（步/分钟） | `rehab.step_frequency` |
| 参考轨迹位置 / 速度 | `rehab.reference_joint_position` / `rehab.reference_joint_velocity` |
| 参考轨迹位置最大值 / 最小值 | `rehab.reference_joint_position_max` / `rehab.reference_joint_position_min` |

`reference_joint_position_max` / `_min` 只统计循环段稳态的关节角度范围，不含起步与收尾过渡的瞬态极值；字段定义见[被动原地踏步 · 状态接口](/fourier-grx-M4/docs/tasks/mark_time_passive#状态接口)。

### 指令接口

大腿长度与小腿长度在算法中各只接受一个值：左右接口分别传入，取均值后参与运算。膝限同样来自虚拟用户参数，不经面板下发。

| 接口参数 | 接口映射关系 |
|---|---|
| 左 / 右腿膝关节受限角度 | `grx.virtual_user_knee_restriction_left` / `grx.virtual_user_knee_restriction_right` |
| 大腿长度 | `grx.virtual_user_upper_leg_length_left`, `grx.virtual_user_upper_leg_length_right`, 取均值 |
| 小腿长度 | `grx.virtual_user_lower_leg_length_left`, `grx.virtual_user_lower_leg_length_right`, 取均值 |
| 抬腿高度 | `grx.virtual_panel_command_param_1` |
| 步行周期 | `grx.virtual_panel_command_param_2` |
| 启动 / 停止 / 暂停运动标志位 | `grx.virtual_panel_command_start` / `grx.virtual_panel_command_stop` / `grx.virtual_panel_command_pause` |
| 启用力矩保护开关 / 保护力矩限值 | `grx.virtual_panel_command_switch_1` / `grx.virtual_panel_command_param_9` |

`grx.virtual_panel_command_param_6`（基座高度）对本任务不生效。

本任务无独立模块指令，不支持通过模块接口进行分关节控制。

## 当前行为与限制

执行流程沿用 4130：收到启动标志后以 2.5 s 从当前姿态切入轨迹首帧，循环段按步行周期左右交替踏步，收到停止标志后在完成当前循环窗后停止循环；原地踏步没有独立收尾过渡段，任务在一个控制周期内切到轨迹末帧并进入 `STAGE_FINISH`，随后保持末帧目标。阶段时序见[被动原地踏步 · 当前行为与限制](/fourier-grx-M4/docs/tasks/mark_time_passive#当前行为与限制)，暂停与恢复见[失败与异常处理](#失败与异常处理)。

| 项目 | 行为 |
|---|---|
| 膝限作用点 | `q_knee=max(q_knee,θ)` 只约束生成的参考轨迹，不是对实测位置的反馈钳制，也不构成机械限位 |
| 基座高度 | 由 `θ` 与腿长计算，`θ` 越大几何站立高度通常越低；母版任务的基座高度定义见[被动原地踏步 · 任务参数](/fourier-grx-M4/docs/tasks/mark_time_passive#任务参数) |
| 力矩保护 | 由 `switch_1` 启用、`param_9` 设限，判定与退出见[失败与异常处理](#失败与异常处理) |
| 负载检测 | 步内正功率能量超过 70 J 时 PD 向 hard 档爬升，不重写 `θ` 与已生成轨迹 |

### 康复使用建议

- 用于在限制膝伸展的前提下进行被动踏步，设置依据是临床测得的活动范围并留安全余量，不以诊断名称或默认值代替评估。
- 较大输入同时作用于双腿：一侧受限明显时须确认另一侧也能耐受，不以本任务强行改善伸直受限。
- 从低抬腿、长周期开始，观察实际膝角、左右负重与骨盆代偿；仍须悬吊或防跌倒保护。启用力矩保护，出现疼痛、痉挛、异常抵抗或明显受力不均时停止。训练流程与停止标准见[治疗师使用指南](/fourier-grx-M4/docs/rehab/therapist_guide)。

> 临床建议仅供专业人员参考，不替代医生/治疗师评估、产品说明书及医疗机构安全规范。

## 失败与异常处理

| 情况 | 系统行为 | 恢复方式 |
|---|---|---|
| 力矩保护触发 | 任一关节实测力矩连续超过 `param_9` 达 0.1 s（50 / 100 / 200 Hz 分别为 5 / 10 / 20 拍；任一拍回落至限值及以下即清零）后，立即退出本任务并切换至 `TASK_IDLE`；`flag_robot_torque_protection` 置位并锁存 | 上位机写入 `clear_flag_robot_torque_protection` 清除标志，排查负载与限值后重新下发任务 |
| 暂停运动 | 任务暂停，不会自行恢复 | 切出到其他任务再重新进入本任务（停用复位暂停标志）或重启控制器，然后置启动标志 |

判定与退出行为同母版任务，字段定义与清除方式见[被动原地踏步 · 失败与异常处理](/fourier-grx-M4/docs/tasks/mark_time_passive#失败与异常处理)。

## 相关任务

- [被动原地踏步（4130）](/fourier-grx-M4/docs/tasks/mark_time_passive)：母版任务，参数、状态接口与力矩保护的完整说明。
- [规划器](/fourier-grx-M4/docs/tasks/planner)：规划器 4502 只生成和上报参考轨迹，不驱动关节。
- [助力原地踏步（膝受限，PD 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_mark_time_assist_adjust_pd) / [dt 模式](/fourier-grx-M4/docs/tasks/knee_restriction_mark_time_assist_adjust_dt)：在同一膝限轨迹上叠加助力，TID 4304 / 4306。
- [被动前向行走（膝受限）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_passive)：同一膝限模型的带前进位移版本，TID 4301。
- [治疗师使用指南](/fourier-grx-M4/docs/rehab/therapist_guide)：训练流程、监护与停止标准。
- [任务描述](/fourier-grx-M4/docs/tasks)：全部任务编号与分类。

## 实现原理

### 算法运行原理

膝限在原地踏步的轨迹生成前完成，处理顺序为「共同受限角 → 基座高度 → 足端周期轨迹 → 逆解与裁剪 → PD 播放」：

1. **共同 `θ` 与基座高度 `h`**：按[任务参数](#任务参数)取共同受限角 `θ`，由 `α=atan2(L_s·sinθ,L_t+L_s·cosθ)`、`β=θ−α` 得 `h=L_t·cosα+L_s·cosβ`；左右接口不形成两个独立下限。
2. **原地足端轨迹**：质心相对支撑点不前进，基座高度固定为 `h`；摆动脚垂直轨迹为 `z=h_lift·(1−cos(2πτ))/2`，水平轨迹为 `x=L_max·sin(πτ)`，一步结束回到原水平位置。步行周期决定左右交替节奏。
3. **逆解与膝限**：由 `d=sqrt(dx²+dz²)` 与余弦定理求两连杆角度，转换到 URDF 后执行 `q_knee=max(q_knee,θ)`。参考速度在此前的 IK 位置序列上差分得到，膝限截断后不会重新差分膝参考速度。
4. **循环与停止**：起步进入首帧后循环左右两步，外层一阶平滑与输出限幅照常生效；停止在循环边界切到轨迹末帧并进入 `STAGE_FINISH`（无独立收尾过渡）。力矩保护与停止都不会自动减小 `θ`，也不把关节调整到患者舒适位。

> 兼容性：4302 自 `fourier-grx` v4.2.6 起提供，本页行为对应 v4.4.76 及以后版本；更早版本在步频上报、暂停指令、参考轨迹极值统计口径、切入踏步时长及力矩保护的判定、消抖与标志锁存上存在差异，版本历史见[更新日志](/fourier-grx-M4/docs/changelog)。
