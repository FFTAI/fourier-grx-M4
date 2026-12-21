---
layout: default
title: 被动前向行走（膝受限）
parent: 任务描述
nav_order: 4.232
has_toc: true
---

# 被动前向行走（膝受限）

* TOC
{:toc}

被动前向行走（膝受限，TID 4301）是[被动前向行走（4129）](/fourier-grx-M4/docs/tasks/forward_walk_passive)的膝受限变体，供需要在受限伸展范围内做被动步行的开发者与治疗师使用。它在 DSP 步态上叠加左右伸膝限制，取较大值作为双腿共同的最小膝角，并由该角度与腿长反算基座高度；其余参数、启停状态机、力矩保护与上报接口同 4129。

## 任务信息

| 任务 | 任务值 (TID) | 控制方式 |
|---|---|---|
| 被动前向行走（膝受限） | **4301** | PD |

适用机型：M4L。对应规划器 **4501**，只生成和上报参考轨迹，不驱动关节。

## 任务参数

| 接口参数 | 类型 | 默认值 | 参数范围 | 说明 |
|---|---|---|---|---|
| 大腿长度 | `float` | 0.5 | [0.3, 0.6] m | 左右输入取均值，算法只使用一个值。 |
| 小腿长度 | `float` | 0.5 | [0.3, 0.6] m | 左右输入取均值，算法只使用一个值。 |
| 左腿膝关节受限角度 | `float` | 0.0 | [0.0, 1.0] rad | 候选受限角；与右腿输入取较大值后作为双腿共同的最小膝角。0.0 表示不限制。 |
| 右腿膝关节受限角度 | `float` | 0.0 | [0.0, 1.0] rad | 候选受限角；与左腿输入取较大值后作为双腿共同的最小膝角。0.0 表示不限制。 |
| 步长长度 | `float` | 0.5 | [0.2, 0.8] m | 每一步的长度。 |
| 步行速度 | `float` | 0.5 | [0.1, 1.2] m/s | 前进目标速度；单步持续时间 = 步长 ÷ 步速，步长 0.5 m、步速 0.5 m/s 时约 1.0 s。 |
| 抬腿高度 | `float` | 0.1 | [0.05, 0.2] m | 摆动脚最大抬升高度。 |
| 双支撑期占比 | `float` | 0.2 | [0.0, 0.3] | 双支撑期占单步周期的比例；本任务使用 DSP 步态生成器，参数生效。 |
| 启动运动标志位 | `bool` | false | (true, false) | true 启动；false 不启动，已在行走时不起作用。 |
| 停止运动标志位 | `bool` | false | (true, false) | true 停止；false 继续行走。停止过程为逐渐停止。 |
| 暂停运动标志位 | `bool` | false | (true, false) | true 暂停；暂停后需切出到其他任务再重新进入本任务（停用复位）或重启控制器才能继续行走。 |
| 启用力矩保护开关 | `bool` | false | (true, false) | 是否启用力矩保护，默认不启用。 |
| 保护力矩限值 | `float` | 0.0（面板默认；未接入面板时为 None） | [0.0, 200.0] Nm | 行走过程中任一关节允许的最大输出力矩；仅在启用力矩保护时生效。 |

> 建议：步长取步速的 0.5–1.0 倍可获得较好的行走效果。例如步速为 0.5 m/s 时，步长建议设置在 0.25–0.5 m。

**边界行为与生效时机**

| 参数 | 边界行为 | 生效时机 |
|---|---|---|
| 抬腿高度 | ≤ 0 或未发送时取默认值 0.1；超出 [0.05, 0.2] 时限幅到边界。 | 下次起步（轨迹重新生成）；行走中修改不影响当前轨迹。 |
| 双支撑期占比 | 显式 0.0 生成零双支撑（纯单支撑）；超过 0.3 限幅为 0.3；负值（含 -1）恢复默认 0.2。 | 下次起步（轨迹重新生成）；行走中修改不影响当前轨迹。 |
| 膝关节受限角度 | 未发送时左右均为 0.0；未接入虚拟用户输入源时回退 0.2 rad（约 10°）。 | 轨迹生成时确定；行走中不重新计算 `θ`。 |

双支撑期占比在控制器启动后锁存：启动后从未收到该字段时取 0.2，之后省略不重置已锁存的值。

> 过力矩保护：启用 `switch_1` 前应显式下发 `param_9`。面板未下发时 `param_9` 为 0.0，任一关节实测力矩超过 0 即会在 0.1 s 后触发保护；未接入虚拟面板时 `param_9` 为 None，保护不生效。

## 接口信息

### 状态接口

| 接口参数 | 接口映射关系 |
|---|---|
| 任务启动 / 结束 / 暂停标志 | `task.flag_task_start` / `task.flag_task_finish` / `task.flag_task_pause` |
| 运行比例 | `rehab.motion_ratio` |
| 步频 | `rehab.step_frequency`（步/分钟） |
| 参考轨迹位置 / 速度 | `rehab.reference_joint_position` / `rehab.reference_joint_velocity` |
| 参考轨迹位置范围 | `rehab.reference_joint_position_max` / `rehab.reference_joint_position_min` |

`reference_joint_position_max` / `reference_joint_position_min` 仅统计循环段稳态的关节角度范围，不含起步与收尾过渡的瞬态极值。

### 指令接口

| 接口参数 | 接口映射关系 |
|---|---|
| 大腿长度 | `grx.virtual_user_upper_leg_length_left` / `grx.virtual_user_upper_leg_length_right`，取均值 |
| 小腿长度 | `grx.virtual_user_lower_leg_length_left` / `grx.virtual_user_lower_leg_length_right`，取均值 |
| 左 / 右腿膝关节受限角度 | `grx.virtual_user_knee_restriction_left` / `grx.virtual_user_knee_restriction_right` |
| 步长长度 | `grx.virtual_panel_command_param_1` |
| 步行速度 | `grx.virtual_panel_command_param_2` |
| 抬腿高度 | `grx.virtual_panel_command_param_7` |
| 双支撑期占比 | `grx.virtual_panel_command_param_8` |
| 启动 / 停止 / 暂停 | `grx.virtual_panel_command_start` / `grx.virtual_panel_command_stop` / `grx.virtual_panel_command_pause` |
| 启用力矩保护开关 | `grx.virtual_panel_command_switch_1` |
| 保护力矩限值 | `grx.virtual_panel_command_param_9` |

腿长、启停与保护字段的完整语义同[被动前向行走的接口信息](/fourier-grx-M4/docs/tasks/forward_walk_passive#接口信息)。本任务无独立模块指令，不支持通过模块接口进行分关节控制。

## 当前行为与限制

任务激活后保持实测关节位置；收到启动标志后按 4129 的四个阶段执行：切入步态（2.5 s）→ 起步过渡 → 循环 → 收尾。停止标志在循环窗边界生效，机器人逐渐停止。膝限只改变轨迹生成阶段：

- **共同膝角**：左右输入先取 `θ=max(θ_left,θ_right)`，再同时作用于双腿参考膝角，不形成左右独立的下限。两侧临床限制不同时，设备按较大受限需求运行。
- **基座高度**：由 `θ` 与腿长反算，`grx.virtual_panel_command_param_6` 不生效；`θ` 越大，几何站立高度通常越低。
- **参考轨迹边界**：截断作用于算法参考轨迹，不是实际关节的独立机械限位；实际膝角取决于跟踪、负载与患者受力，不能以参考轨迹代替实测关节角度或临床评估。
- **负载检测**：循环段沿用 4129，步内正机械功率积分超过 P1 50 J、T1 / T2 30 J 后 PD 向 hard 档爬升。

**受限角度与最小膝角**

| 受限角度 | 效果 |
|---|---|
| 0.0 | 不限制，膝关节可完全伸直（默认） |
| 0.3 | 膝关节在运动全程至少保持约 17° 弯曲 |
| 0.5 | 膝关节在运动全程至少保持约 28.6° 弯曲 |
| 1.0 | 膝关节在运动全程至少保持约 57.3° 弯曲（限制较强） |

### 康复使用建议

- 适用于需要避免膝关节过度伸展的被动步行训练；设置依据应是临床测得的活动范围并留安全余量，不以诊断名称或左右统一默认值代替评估。
- 受限后基座高度与支撑姿态改变。首次宜用短步长、低步速、低抬腿和较高双支撑占比，在外部支撑下观察实际膝角、骨盆代偿与支撑稳定性。
- 本任务仍是被动轨迹跟踪，不治疗挛缩，也不保证患者平衡。建议启用力矩保护；出现疼痛、抵抗、异常力矩或实际姿态超出预期时停止并重新评估，不要靠增大限制强行运行。
- 训练流程、监护与停止标准见[治疗师使用指南](/fourier-grx-M4/docs/rehab/therapist_guide)。

> 临床建议仅供专业人员参考，不替代医生/治疗师评估、产品说明书及医疗机构安全规范。

## 失败与异常处理

| 情况 | 系统行为 | 恢复方式 |
|---|---|---|
| 力矩保护触发（`switch_1` 启用，任一关节实测力矩超过 `param_9`） | 连续超过限值 0.1 s 后立即退出本任务并切换至 `TASK_IDLE`；`flag_robot_torque_protection` 置位并锁存，不随任务退出自动清除。 | 上位机写入 `clear_flag_robot_torque_protection` 清除标志（见 [robot/server 状态信息](/fourier-grx-M4/docs/reference/user#robotserver-接口协议-状态信息)），核对负载与限值后重新下发任务。 |
| 暂停标志置位 | 任务暂停，`flag_task_pause` 置位，不自动恢复。 | 切出到其他任务再重新进入本任务（停用复位暂停标志）或重启控制器，然后置启动标志。 |
| 抬腿高度 / 双支撑期占比越界 | 按边界行为表限幅或恢复默认值。 | 修正参数后重新起步。 |

0.1 s 按控制周期折算为 50 Hz 5 拍、100 Hz 10 拍、200 Hz 20 拍；任一拍回落至限值及以下即清零。

## 相关任务

- [被动前向行走](/fourier-grx-M4/docs/tasks/forward_walk_passive)：母版任务（TID 4129），共享步态生成、启停状态机、负载检测与力矩保护。
- [被动前向行走 高抬腿（膝受限）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_high_lift)：在本任务的膝限几何上叠加摆动脚抬升补偿（TID 4307）。
- [助力前向行走（膝受限，PD 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_assist_adjust_pd)：同一膝限输入，叠加 PD 助力（TID 4303）。
- [助力前向行走（膝受限，dt 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_assist_adjust_dt)：同一膝限输入，叠加回放速度助力（TID 4305）。
- [被动原地踏步（膝受限）](/fourier-grx-M4/docs/tasks/knee_restriction_mark_time_passive)：同一膝限输入，无前向位移（TID 4302）。
- [规划器](/fourier-grx-M4/docs/tasks/planner)：4501 只生成和上报参考轨迹。
- [任务描述](/fourier-grx-M4/docs/tasks)：全部任务编号与分类。

## 实现原理

### 膝限几何

膝限几何在 DSP 轨迹生成前计算，并贯穿逆解与输出：

1. **共同受限角**：读取左右输入后取 `θ=max(θ_left,θ_right)`，用于双膝；左右接口不形成两个独立的膝角下限。
2. **基座高度**：`α=atan2(L_s·sinθ,L_t+L_s·cosθ)`、`β=θ−α`，`h=L_t·cosα+L_s·cosβ` 作为 DSP 的基座高度输入。
3. **逆解后截断**：足端与质心先经余弦定理转为 URDF 髋膝角，再执行 `q_knee←max(q_knee,θ)`；随后低通平滑并由位置差分得到速度。上报的参考包络包含膝限与后处理结果，不是未受限的原始 DSP 曲线。
4. **执行阶段**：起步、循环、收尾、外层 EMA 平滑与负载调参同 4129。

DSP 时序、质心动力学与逆解细节见[被动前向行走的实现原理](/fourier-grx-M4/docs/tasks/forward_walk_passive#实现原理)。

> 兼容性：本页描述 `fourier-grx` v4.4.76 及以后版本的默认行为；本任务自 v4.2.6 起提供，`command_switch_1` / `command_param_9` 自 v4.4.54 起恢复生效（v4.4.53 及更早不执行力矩保护判定），保护标志自 v4.4.74 起锁存，力矩保护自 v4.4.75 起带 0.1 s 消抖，切入步态过渡自 v4.4.76 起由 5.0 s 缩短为 2.5 s；版本历史见[更新日志](/fourier-grx-M4/docs/changelog)。
