---
layout: default
title: 被动前向行走 高抬腿
parent: 任务描述
nav_order: 4.13
has_toc: true
---

# 被动前向行走 高抬腿

## 任务信息

在 DSP 被动前向行走的摆动相上增加足端抬升补偿，供需要更大摆动脚间隙的开发者与治疗师使用。

| 任务 | 任务值 (TID) | 控制方式 |
|---|---|---|
| 被动前向行走 高抬腿 | **4134** | PD |
| 被动前向行走 高抬腿 + 速度前馈 | **4135** | PD + 速度前馈 |

适用机型：M4L（P1 / T1 / T2）。对应规划器 **4410**，只生成和上报参考轨迹，不驱动关节。

- 4134 生成高抬腿参考轨迹，由 PD 跟踪。
- 4135 复用 4134 的轨迹与面板参数，仅在执行阶段叠加速度前馈；前馈能否到达执行器取决于机型 FSA 版本，见[当前行为与限制](#当前行为与限制)。
- 膝受限版本 4307 复用本任务的 DSP 轨迹并叠加共同膝限；助力版本 4136 / 4137 复用本任务的 DSP 轨迹与参数，仅在执行阶段改变 PD 增益或回放速度，差异见[相关任务](#相关任务)。

## 任务参数

| 接口参数 | 类型 | 默认值 | 范围 | 说明 |
|---|---|---|---|---|
| 大腿长度 | `float` | 0.5 m | [0.3, 0.6] m | 左右输入取均值，算法只使用一个值。 |
| 小腿长度 | `float` | 0.5 m | [0.3, 0.6] m | 左右输入取均值，算法只使用一个值。 |
| `param_1` | `float` | 0.5 m | [0.2, 0.8] m | 步长；同普通 DSP 前向行走。 |
| `param_2` | `float` | 0.5 m/s | [0.1, 1.2] m/s | 步行速度；单步周期由内部补偿步长 ÷ 步速决定（与普通 DSP 相同，内部步长约为输入步长的 1.235 倍）。 |
| `param_3` | `float` | 10 cm | [5, 25] cm | 最终实际离地峰值目标。≤0 或未发送时沿用当前值，超出范围限幅到边界；生成器反解原始目标，使平滑后的实际峰值进入目标 ±5 mm 容差。 |
| `param_6` | `float` | `None`（自动） | [0.6, 1.2] m | 基座高度；≤0 或未发送时取大腿 + 小腿长度之和，超出范围限幅。 |
| `param_7` | `float` | 0.10 m | [0.05, 0.2] m | 补偿前 DSP 原始足端抬升高度（`step_height`），与 `param_3` 的最终离地目标不同。 |
| `param_8` | `float` | 0.2 | [0.0, 0.3] | 双支撑期占比。显式 0.0 生成零双支撑（纯单支撑）轨迹；超过 0.3 限幅为 0.3；负值（含 -1）恢复默认 0.2；控制器启动后从未收到该字段时仍取 0.2，之后省略不会重置已锁存的值；仅 DSP 生成参数。 |
| `param_9` | `float` | 未启用 | [0.0, 200.0] Nm | 过力矩保护限值；需配合 `switch_1`。任一关节实测力矩连续 0.1 s 超过限值即触发。 |

`lift_peak_phase`（默认 0.42）与 `lift_smooth_time`（`None` 时自动取 0.10 × T_step）是任务模型上的算法开发参数，分别控制摆动区间内的峰值相位与二项式基础平滑时间，不通过面板下发；最终髋 / 膝轨迹的高斯平滑 sigma 由生成器参数 `lift_smooth_ratio`（默认 0.08 × T_step）决定，任务模型不暴露该参数。

## 接口信息

### 状态接口

| 接口参数 | 接口映射 |
|---|---|
| 任务启动 / 结束 / 暂停标志 | `task.flag_task_start` / `task.flag_task_finish` / `task.flag_task_pause` |
| 运行比例 | `rehab.motion_ratio` |
| 步频 | `rehab.step_frequency`（步/分钟） |
| 参考轨迹位置 / 速度 | `rehab.reference_joint_position` / `rehab.reference_joint_velocity` |
| 参考轨迹位置范围 | `rehab.reference_joint_position_max` / `rehab.reference_joint_position_min` |

### 指令接口

| 接口参数 | 接口映射 |
|---|---|
| 大腿 / 小腿长度 | `grx.virtual_user_upper_leg_length_left` / `grx.virtual_user_upper_leg_length_right`、`grx.virtual_user_lower_leg_length_left` / `grx.virtual_user_lower_leg_length_right`，左右取均值 |
| 步长 | `grx.virtual_panel_command_param_1` |
| 步行速度 | `grx.virtual_panel_command_param_2` |
| 目标抬脚峰值 | `grx.virtual_panel_command_param_3` |
| 基座高度 | `grx.virtual_panel_command_param_6` |
| DSP 原始足端抬升高度 | `grx.virtual_panel_command_param_7` |
| 双支撑期占比 | `grx.virtual_panel_command_param_8` |
| 过力矩保护限值 | `grx.virtual_panel_command_param_9` |
| 启动 / 停止 / 暂停 | `grx.virtual_panel_command_start` / `grx.virtual_panel_command_stop` / `grx.virtual_panel_command_pause` |
| 启用力矩保护 | `grx.virtual_panel_command_switch_1` |

腿长、启停与保护字段的完整语义同[被动前向行走](/fourier-grx-M4/docs/tasks/forward_walk_passive#接口信息)。本任务无独立模块指令，不支持通过模块接口进行分关节控制。

## 当前行为与限制

- 轨迹在每次起步时按当前参数重新生成：任务进入后、启动前的修改生效，行走过程中修改不影响当前轨迹，下次起步生效。
- 二次逆解只修改摆动腿摆动区间的髋 / 膝参考角；随后对双腿最终轨迹统一做零相位平滑与限位，支撑腿在摆动邻域也会受到平滑影响。补偿不承诺基座前进量。
- `param_3` 是目标值，不是实际抬脚高度的测量结果；实际峰值受逆解可达空间限制，可能低于目标。
- 循环段负载检测沿用普通前向行走：步内正机械功率积分超过 P1 50 J、T1 / T2 30 J 后，PD 向 hard 档爬升。阈值与实现见[训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)。
- 4135 仅在执行阶段叠加速度前馈，前馈由实际下发目标的一阶差分生成：P1 / T1 的 FSA v2 fast PD 帧不含速度字段，前馈在协议层被丢弃，效果等同 4134；T2 的 FSA v3 PD 帧可携带 `v_radps`，固件语义与实际效果待确认。相关参考轨迹补偿只影响可视化，不修改实际关节目标。
- 启动、停止与 Dynalink 上报沿用[被动前向行走](/fourier-grx-M4/docs/tasks/forward_walk_passive)；停止标志在循环窗边界生效，机器人逐渐停止。

### 康复使用建议

- 适用于患者已能耐受普通前向行走、需要更大摆动脚间隙的引导训练；抬脚更高不等同于改善独立步行或预防跌倒。
- 从默认或更低目标开始，小幅增加；一次只调整抬脚、步长、步速中的一个，观察实际足部间隙、躯干代偿、骨盆姿态与支撑侧稳定性。
- `param_3` 不是实际抬脚高度的测量值。疼痛、膝髋活动受限、支撑侧不稳或明显不对称时，降低目标或回到普通 DSP 任务，并重新评估适配。
- 4135 的前馈效果依机型协议而异，跨机型比较时不能假设控制作用完全一致。
- 训练流程、监护与停止标准见[治疗师使用指南](/fourier-grx-M4/docs/rehab/therapist_guide)。

> 临床建议仅供专业人员参考，不替代医生/治疗师评估、产品说明书及医疗机构安全规范。

## 失败与异常处理

| 情况 | 系统行为 | 恢复方式 |
|---|---|---|
| 力矩保护触发（`switch_1` 启用，实测力矩超过 `param_9`） | 立即退出本任务并切换至 `TASK_IDLE`；`flag_robot_torque_protection` 置位并锁存 | 上位机写入 `clear_flag_robot_torque_protection` 清除标志（见 [robot/server 状态信息](/fourier-grx-M4/docs/reference/user#robotserver-接口协议-状态信息)），核对负载与限值后重新下发任务 |
| 暂停标志置位 | 任务暂停，`flag_task_pause` 置位，不自动恢复 | 切出到其他任务再重新进入本任务（停用复位暂停标志）或重启控制器，然后置启动标志 |
| `param_3` 目标不可达 | 任务继续运行，实际峰值低于目标 | 降低 `param_3` 或 `param_7`；膝受限版本同时检查共同膝限 |

## 相关任务

- [被动前向行走](/fourier-grx-M4/docs/tasks/forward_walk_passive)：本任务的基础步态、启停状态机与力矩保护。
- [被动前向行走 高抬腿（膝受限）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_high_lift)：叠加左右伸膝限制（取较大值，作为双腿共同的最小膝角）与基座高度联动，`param_6` 不生效；高抬腿逆解与平滑后仍保持该限位；限制未发送时为 0.0，未接入虚拟用户输入源时回退 0.2 rad，TID 4307，规划器 4507。
- [助力前向行走 高抬腿（PD 模式）](/fourier-grx-M4/docs/tasks/forward_walk_high_lift_assist)：`param_4` 助力系数在启动阶段插值 PD 增益，TID 4136。
- [助力前向行走 高抬腿（dt 模式）](/fourier-grx-M4/docs/tasks/forward_walk_high_lift_assist_adjust_dt)：`param_4` 映射为轨迹回放速度，TID 4137。
- [规划器](/fourier-grx-M4/docs/tasks/planner)：高抬腿规划器 4410 只生成和上报参考轨迹。
- [步态生成算法](/fourier-grx-M4/docs/tasks/gait_generation_algorithms)：DSP 与高抬腿 DSP 的生成流程与参数。
- [任务列表](/fourier-grx-M4/docs/tasks)：全部任务编号与分类。

## 原理解释

### 算法运行原理

高抬腿在完整 DSP 轨迹之后增加一次基于实际关节角的足高再补偿，用于补偿髋角缩放与低通平滑造成的实际抬脚损失；不是放大 `param_7`。

```text
原 DSP 输出（质心 / 足端规划 → 两连杆 IK → 髋角缩放 → 低通）
  → 正运动学评估实际足端高度（q_h / q_k 为髋 / 膝角，L_t / L_s 为大腿 / 小腿长度）
      x_ankle = −L_t·sin(q_h) − L_s·sin(q_h+q_k)
      z_ankle = −L_t·cos(q_h) − L_s·cos(q_h+q_k)
  → 构造只抬不压的 Beta 抬升窗（H_raw 为按 param_3 反解出的原始目标）
      clearance = smooth_max(base_clearance, H_raw·w(s))
  → 固定摆动脚 x，抬高 z，重解髋 / 膝角并限幅
  → 零相位平滑（二项式核 → 高斯）
  → 差分求速度、更新实际足高诊断
  → 进入 DSP 起步 / 循环 / 收尾与 PD 控制
```

| 内部参数 | 默认值 | 作用 |
|---|---|---|
| `lift_shape` | 4.0 | Beta 抬升窗形状；0 退回 smootherstep |
| `lift_peak_phase` | 0.42 | 摆动区间内的峰值相位，使足端峰值错开关节速度零点 |
| `smooth_max` 过渡 | 2 mm | 减小抬升窗与原轨迹衔接处的斜率突变 |
| 基础平滑（`lift_smooth_time`） | 自动 0.10 × T_step | 二项式核，消除逐帧逆解折角；`lift_smooth_time=None` 时按 0.10 × T_step 计算，并限制不超过最短摆动区间的 40% |
| 高斯平滑（`lift_smooth_ratio`） | 0.08 × T_step | 最终髋 / 膝轨迹的高斯平滑 sigma（上限 0.25 × T_step）；生成器参数，任务模型未暴露 |
| `lift_acc_limit` | 未设置 | 角加速度硬上限；默认仅作输出诊断 |
| `lift_height_mode` | `actual` | `actual` 反解原始目标，使实际峰值进入 ±5 mm；`peak` 按原始 IK 目标解释 `param_3`（生成器接口可选，高抬腿任务固定使用 `actual`） |

- 以两脚中较低者为地面参考，得到原轨迹的实际摆动脚间隙；原轨迹已高于目标的相位不会被压低。
- 保持该帧摆动脚水平位置 `x` 不变，仅把 `z` 提高到目标后重解髋 / 膝角，并截断到髋 `−90°…40°`、膝 `0°…110°`。
- 接近直腿时 `d→L_t+L_s`，膝角对足高非常敏感且可达空间有限，实际峰值可能低于 `H_lift`。
- `actual` 模式通过二分反解原始目标，使平滑后的实际峰值进入目标 ±5 mm 容差；该容差是生成器判据，不表示实际关节的跟踪精度。

> 兼容性：4134 / 4135 自 `fourier-grx` v4.4.85 起提供，本页描述当前默认行为；版本历史见[更新日志](/fourier-grx-M4/docs/changelog)。
