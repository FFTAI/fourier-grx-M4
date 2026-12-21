---
layout: default
title: 助力前向行走（dt 模式）
parent: 任务描述
nav_order: 4.16
has_toc: true
---

# 助力前向行走（dt 模式）

* TOC
{:toc}

本页说明助力前向行走任务（TID 4118）的参数、接口与运行时行为，面向通过上位机或面板下发任务指令的开发者。

## 任务信息

| 任务 | 任务值 (TID) | 控制方式 |
|---|---|---|
| 助力前向行走（dt 模式） | **4118** | 助力（dt 模式） |

适用机型：M4L（P1 / T1 / T2）。

任务在 DSP 前向步态上按步长、步速、腿长等参数生成关节参考轨迹，由执行器跟踪；助力系数缩放轨迹播放速度，不改变 PD 刚度或轨迹角度包络。

## 任务参数

| 接口参数 | 类型 | 默认值 | 参数范围 | 描述 |
|---|---|---|---|---|
| 大腿长度 | `float` | 0.5 | [0.3, 0.6] | 大腿长度，单位 m。左右输入取均值后参与运算。 |
| 小腿长度 | `float` | 0.5 | [0.3, 0.6] | 小腿长度，单位 m。左右输入取均值后参与运算。 |
| 步长长度 | `float` | 0.5 | [0.2, 0.8] | 每一步的长度，单位 m。 |
| 步行速度 | `float` | 0.5 | [0.1, 1.2] | 前进目标速度，单位 m/s。单步持续时间 = 步长 ÷ 步速，例如步长 0.5 m、步速 0.5 m/s 时约 1.0 s。 |
| 助力系数 | `float` | 0.0 | [0.0, 1.0] | 轨迹播放速度的调节系数。映射关系与取值表见[助力系数与播放速度](#助力系数与播放速度)。 |
| 自动助力模式标志位 | `bool` | false | (true, false) | 是否启用自动助力。启用后由算法按实测髋力矩自动调节助力系数，判定条件见[自动助力判定](#自动助力判定)；启用期间 `param_3` 不生效。 |
| 基座高度 | `float` | None | [0.6, 1.2] | 行走时基座（骨盆）离地高度，单位 m。≤ 0 或未发送时取大腿与小腿长度（左右均值）之和；超出范围限幅。下次起步生效，行走中修改不影响当前轨迹。 |
| 抬腿高度 | `float` | 0.1 | [0.05, 0.2] | 摆动脚最大抬升高度，单位 m。≤ 0 或未发送时取默认值 0.1；超出范围限幅。下次起步生效，行走中修改不影响当前轨迹。 |
| 双支撑期占比 | `float` | 0.2 | [0.0, 0.3] | 双支撑期占单步周期的比例。`0.0` 生成零双支撑（纯单支撑）轨迹；大于 0.3 限幅为 0.3；负值（含 `-1`）恢复 0.2；控制器启动后从未收到时取 0.2，之后省略不重置已锁存值；NaN、±Inf 同样恢复 0.2。本任务使用 DSP 步态生成器，参数参与轨迹生成。下次起步生效，行走中修改不影响当前轨迹。 |
| 启动运动标志位 | `bool` | false | (true, false) | true 启动运动；false 不启动，已在行走时不起作用。 |
| 停止运动标志位 | `bool` | false | (true, false) | true 停止运动；false 继续行走。 |

> 建议：步长取步速的 0.5–1.0 倍。例如步速为 0.5 m/s 时，步长建议设置在 0.25–0.5 m。

## 接口信息

### 状态接口

| 接口参数 | 接口映射关系 |
|---|---|
| 任务启动标志 | `task.flag_task_start` |
| 任务结束标志 | `task.flag_task_finish` |
| 运行比例 | `rehab.motion_ratio` |
| 当前助力系数 | `rehab.assist_ratio` |
| 步频（步/分钟） | `rehab.step_frequency` |
| 参考轨迹位置 | `rehab.reference_joint_position` |
| 参考轨迹速度 | `rehab.reference_joint_velocity` |
| 参考轨迹位置最大值 | `rehab.reference_joint_position_max` |
| 参考轨迹位置最小值 | `rehab.reference_joint_position_min` |

`rehab.assist_ratio` 为当前实际生效值：手动模式为限幅后的下发值，自动模式为算法调整后的值；该值不是患者主动用力占比。

`reference_joint_position_max` / `reference_joint_position_min` 仅统计循环段稳态的关节角度范围，不含起步与收尾过渡的瞬态极值。

### 指令接口

| 接口参数 | 接口映射关系 |
|---|---|
| 大腿长度 | `grx.virtual_user_upper_leg_length_left`, `grx.virtual_user_upper_leg_length_right`, 取均值 |
| 小腿长度 | `grx.virtual_user_lower_leg_length_left`, `grx.virtual_user_lower_leg_length_right`, 取均值 |
| 步长长度 | `grx.virtual_panel_command_param_1` |
| 步行速度 | `grx.virtual_panel_command_param_2` |
| 助力系数 | `grx.virtual_panel_command_param_3` |
| 基座高度 | `grx.virtual_panel_command_param_6` |
| 抬腿高度 | `grx.virtual_panel_command_param_7` |
| 双支撑期占比 | `grx.virtual_panel_command_param_8` |
| 自动助力模式标志位 | `grx.virtual_panel_command_switch_1` |
| 启动运动标志位 | `grx.virtual_panel_command_start` |
| 停止运动标志位 | `grx.virtual_panel_command_stop` |

本任务无独立模块指令，不支持通过模块接口进行分关节控制。

## 当前行为与限制

- 轨迹在每次起步时按当前参数重新生成；基座高度、抬腿高度与双支撑期占比在行走中修改不生效，下次起步生效。
- PD 全程固定 medium 档，关闭负载检测与自动刚度爬升。当前数值为 P1 kp `[350×4]` / kd `[25×4]`，T1/T2 kp `[500×4]` / kd `[30×4]`；详见[训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)。
- 停止标志置 true 后逐渐停止，不是立即停机；需要立即退出行走时使用急停或[执行器失能](/fourier-grx-M4/docs/tasks/servo_off)（TID 36）。
- 键盘触发行走时默认步速为 0.5 m/s；面板与上位机设置优先。
- 本任务不读取暂停标志（`grx.virtual_panel_command_pause`）与保护力矩限值（`grx.virtual_panel_command_param_9`），也不执行任务级过力矩保护；`grx.virtual_panel_command_switch_1` 仅用于启用自动助力，不是力矩保护开关。

### 助力系数与播放速度

助力系数 `r` 只改变参考轨迹的时间推进。

- 面板未下发时默认 0.0；仅当面板与手柄均无输入、算法收到 `None` 时回退 1.0。
- `play_speed = 0.5 + 0.5r`，范围 [0.5, 1.0]。
- 每控制周期轨迹时间推进 `Δt_motion = control_period × play_speed`；实际步态周期近似 `T_actual = T_base / play_speed`。
- 起步过渡阶段的 `play_speed` 固定为 0.5；进入循环段后才按 `0.5 + 0.5r` 计算。

| 助力系数 | play_speed | 效果 |
|---|---|---|
| 0.0 | 0.5 | 轨迹以 50% 速度播放，每步用时为正常的 2 倍，适合运动能力较弱的患者 |
| 0.5 | 0.75 | 轨迹以 75% 速度播放，步频适中 |
| 1.0 | 1.0 | 轨迹以正常速度播放，适合运动能力接近正常的患者 |

### 自动助力判定

自动助力开启后，算法在每个控制周期、仅对循环段内的摆动侧按以下规则调整 `r`：

| 判定 | 助力系数变化 |
|---|---|
| 满足门控（该侧处于摆动相、`G > 0`、髋参考速度为负），且 `τ_hip > G + 2.0 Nm` | `r += 1.0/s` |
| 满足门控，且 `τ_hip < G` | `r -= 0.5/s` |
| 其他（不满足门控，或 `G ≤ τ_hip ≤ G + 2.0 Nm`） | 不变 |

`τ_hip` 为该侧实测髋关节力矩；`G` 为该侧重力补偿力矩，由 Pinocchio 按当前关节位姿计算，因此触发门限随姿态变化。

- 50 Hz 下等效每个控制周期 +0.02 / -0.01；速率按时间归一化，跨控制频率一致。
- 左右髋在同一周期都满足条件时各累加一次。
- `r` 始终限幅在 [0.0, 1.0]。

### 康复使用建议

- 本模式适合以节奏匹配促进跟随的训练；“助力增加”指播放加快，不是辅助力矩增大。需要更多反应时间时降低助力系数，耐受后再逐步提高。
- 自动模式的力矩包含患者与设备共同作用，不能区分主动用力、痉挛、碰撞或设备负载。启用初期应低速、短时并连续观察；出现异常加速或节奏波动时应停止任务（当前实现中自动助力一旦启用，运行期间将 `switch_1` 置 false 或退出任务都不会复位该标志）。
- 步长、步行速度与抬腿高度按患者活动范围和耐受设置。自动调节不是平衡控制或安全保护；治疗师应同时评估实际步态、代偿与疲劳。训练流程与停止标准见[治疗师使用指南](/fourier-grx-M4/docs/rehab/therapist_guide)。

> 临床建议仅供专业人员参考，不替代医生/治疗师评估、产品说明书及医疗机构安全规范。

## 失败与异常处理

| 情况 | 系统行为 | 处理 |
|---|---|---|
| 自动助力出现持续加速、左右不对称或节奏抖动 | 算法只按力矩门控调整并限幅，未提供异常节奏的自动退出机制；自动助力标志由 `switch_1` 置位后，运行及任务退出时均不会自动复位（将 `switch_1` 置 false 无效） | 立即停止任务并使用急停或执行器失能；当前实现需重启控制器后以 `switch_1` 为 false 重新进入任务，改用 `param_3` 手动设定 |
| 基座高度、抬腿高度或双支撑期占比越界或未发送 | 基座高度 ≤ 0 / 未发送时取大腿+小腿长度之和；抬腿高度 ≤ 0 / 未发送时取 0.1；其余越界值限幅到边界；双支撑期负值（含 `-1`）恢复 0.2 | 修正参数；相关参数在下次起步生效 |
| 上位机心跳或执行器通信中断、急停触发 | 整机保护路径接管，不依赖本任务停止标志 | 见[高阻尼保护](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)与[心跳与断连保护](/fourier-grx-M4/docs/reference/communication#心跳与断连保护) |

## 相关任务

- [任务描述](/fourier-grx-M4/docs/tasks)：全部任务编号、适用机型与分类。
- [助力前向行走（PD 模式）](/fourier-grx-M4/docs/tasks/forward_walk_assist_adjust_pd)：TID 4116，助力系数在 buttery 与 soft 档之间插值 PD 增益。
- [助力前向行走（膝受限，dt 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_assist_adjust_dt)：TID 4305，叠加共同膝限，`param_6` 不生效。
- [助力前向行走 高抬腿（dt 模式）](/fourier-grx-M4/docs/tasks/forward_walk_high_lift_assist_adjust_dt)：TID 4137，叠加摆动脚抬升补偿。
- [助力前向行走 谐波拟合（dt 模式）](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_dt)：TID 4133，回放预存步态曲线。
- [助力原地踏步（dt 模式）](/fourier-grx-M4/docs/tasks/mark_time_assist_adjust_dt)：TID 4119，原地踏步版本。
- [步态生成算法对比](/fourier-grx-M4/docs/tasks/gait_generation_algorithms)：DSP 轨迹生成流程与参数。
- [训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)：medium 档数值与机型差异。
- [治疗师使用指南](/fourier-grx-M4/docs/rehab/therapist_guide)：训练流程、监护与停止标准。

## 原理解释

### 算法运行原理

本任务在 DSP 前向轨迹上叠加轨迹时间缩放，不通过降低 PD 刚度实现助力：

1. **固定几何轨迹**：步长、步速、腿长和抬腿高度先生成完整的质心、足端与髋膝参考数组，其单支撑/双支撑分段、倒立摆和逆运动学过程与普通 DSP 相同。助力只读取该数组，不重新生成轨迹。
2. **按时间缩放播放**：轨迹时间按 `play_speed` 推进，索引取 `floor(t_motion / control_period)`。慢速播放延长每个参考帧的停留时间，而不是降低原数组中的关节速度后重新规划。
3. **自动模式**：判定条件与增减速率见[自动助力判定](#自动助力判定)；力矩只影响后续播放索引，不会作为附加力矩写入执行器。
4. **控制输出**：位置目标仍经一阶平滑和行程限幅后由固定 PD 增益跟踪，助力不修改该增益。

因此“助力增加”在这里表示参考轨迹播放加快、实际步态周期缩短，不等于 Kp/Kd 增大，也不等于给患者一个固定比例的辅助力。

> 兼容性：本任务自 `fourier-grx` v4.0.0 起提供，本页描述 v4.4.97 及以后版本的默认行为；更早版本在自动助力变化速率（v4.4.96 前按控制周期固定增量）、PD 档位（v4.4.66 起改为 medium，数值于 v4.4.68–v4.4.72 完成整定）与默认步态生成器（v4.4.86 前为 VHIP）上存在差异，版本历史见[更新日志](/fourier-grx-M4/docs/changelog)。
