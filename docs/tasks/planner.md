---
layout: default
title: 规划器
parent: 任务描述
nav_order: 4.33
has_toc: true
---

# 规划器

* TOC
{:toc}

规划器（Planner）是轨迹跟踪任务的预览版本，面向通过任务接口调试步态参数、在上位机显示参考轨迹的开发者。它复用执行版的轨迹生成模型，输出参考轨迹、包络与档位回显，供参数筛查和界面显示；适用机型为 M4L（P1 / T1 / T2），控制方式为规划预览。

> ⚠️ **注意**：使用规划器前请先执行执行器失能（TID=36），确保设备处于失能状态并保留支撑，以避免意外伤害。

## 任务信息

下表列出全部规划器 TID、对应执行版与参数页。未标注专属字段的任务，面板与输入映射与执行版一致；参数默认值、范围和单位以链接页为准。

| 任务 | TID | 执行版 | 参数页与专属字段 |
|---|---|---|---|
| 被动前向行走 | **4401** | 4129 | [任务参数](/fourier-grx-M4/docs/tasks/forward_walk_passive) |
| 被动原地踏步 | **4402** | 4130 | [任务参数](/fourier-grx-M4/docs/tasks/mark_time_passive) |
| 助力前向行走（PD 模式） | **4403** | 4116 | [任务参数](/fourier-grx-M4/docs/tasks/forward_walk_assist_adjust_pd) |
| 助力原地踏步（PD 模式） | **4404** | 4117 | [任务参数](/fourier-grx-M4/docs/tasks/mark_time_assist_adjust_pd) |
| 助力前向行走（dt 模式） | **4405** | 4118 | [任务参数](/fourier-grx-M4/docs/tasks/forward_walk_assist_adjust_dt) |
| 助力原地踏步（dt 模式） | **4406** | 4119 | [任务参数](/fourier-grx-M4/docs/tasks/mark_time_assist_adjust_dt) |
| 被动前向行走 谐波拟合 | **4407** | 4131 | [任务参数](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic)；`param_1`–`param_3` 映射同 4131，回显 `rehab.gait_*` |
| 助力前向行走 谐波拟合（PD 模式） | **4408** | 4132 | [任务参数](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_pd)；`param_4` 助力系数（计算 PD 档位） |
| 助力前向行走 谐波拟合（dt 模式） | **4409** | 4133 | [任务参数](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_dt)；`param_4` 助力系数（调整回放进度），`switch_1` 自动助力（执行力矩判定） |
| 被动前向行走 高抬腿 | **4410** | 4134 | [任务参数](/fourier-grx-M4/docs/tasks/forward_walk_high_lift)；`param_3` 目标离地峰值 |
| 助力前向行走 高抬腿（PD 模式） | **4411** | 4136 | [任务参数](/fourier-grx-M4/docs/tasks/forward_walk_high_lift_assist)；`param_3` 抬脚目标，`param_4` 助力系数（计算 PD 档位） |
| 助力前向行走 高抬腿（dt 模式） | **4412** | 4137 | [任务参数](/fourier-grx-M4/docs/tasks/forward_walk_high_lift_assist_adjust_dt)；`param_3` 抬脚目标，`param_4` 回放速度，`switch_1` 自动助力（执行力矩判定） |
| 被动前向行走（膝受限） | **4501** | 4301 | [任务参数](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_passive) |
| 被动原地踏步（膝受限） | **4502** | 4302 | [任务参数](/fourier-grx-M4/docs/tasks/knee_restriction_mark_time_passive) |
| 助力前向行走（膝受限，PD 模式） | **4503** | 4303 | [任务参数](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_assist_adjust_pd) |
| 助力原地踏步（膝受限，PD 模式） | **4504** | 4304 | [任务参数](/fourier-grx-M4/docs/tasks/knee_restriction_mark_time_assist_adjust_pd) |
| 助力前向行走（膝受限，dt 模式） | **4505** | 4305 | [任务参数](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_assist_adjust_dt) |
| 助力原地踏步（膝受限，dt 模式） | **4506** | 4306 | [任务参数](/fourier-grx-M4/docs/tasks/knee_restriction_mark_time_assist_adjust_dt) |
| 被动前向行走 高抬腿（膝受限） | **4507** | 4307 | [任务参数](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_high_lift)；另读用户腿长与左右伸膝限制，取较大值作为双腿共同最小膝角 |
| 助力前向行走 高抬腿（膝受限，PD 模式） | **4508** | 4308 | [任务参数](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_high_lift_assist_adjust_pd)；`param_4` 助力系数（计算 PD 档位） |
| 助力前向行走 高抬腿（膝受限，dt 模式） | **4509** | 4309 | [任务参数](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_high_lift_assist_adjust_dt)；`param_4` 回放速度，`switch_1` 自动助力（执行力矩判定） |
| 助力前向行走 谐波拟合（膝受限，PD 模式） | **4510** | 4310 | [任务参数](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_harmonic_assist_adjust_pd)；`param_4` 助力系数（计算 PD 档位）；系数表膝限 + 虚拟用户额外膝限 |
| 助力前向行走 谐波拟合（膝受限，dt 模式） | **4511** | 4311 | [任务参数](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_harmonic_assist_adjust_dt)；`param_4` 回放速度，`switch_1` 自动助力（执行力矩判定）；系数表膝限 + 虚拟用户额外膝限 |
| 轨迹回放（播放列表） | **4704** | 4700 | [任务参数](/fourier-grx-M4/docs/tasks/trajectory_playback)；`param_1` 0.1–2.0×，`param_2` 过渡 0.5–5.0 s，`virtual_panel_command_picker_1` 选文件 |

> 4507–4509 均读取虚拟用户腿长与左右伸膝限制，取较大值作为双腿共同最小膝角。

## 接口信息

步态规划器（4401–4412、4501–4511）以任务 TID 激活，使用轻量激活/取消激活流程，不执行执行版完整的运动激活流程；4704 沿用轨迹回放任务的激活/取消流程，但不使能执行器。所有规划器激活时都不使能执行器、不写关节目标，只推进模型并上报参考；`rehab.reference_joint_position` / `rehab.reference_joint_velocity` 是模型输出，不是编码器实测值。

每个控制周期仍照常推进模型并上报参考，并按与执行版相同的方式并入关节位置保护包络（只放宽、不收窄，停用后复位）；步态模型只在参数变化时重建轨迹，参数不变时复用缓存。步态规划器停用时 `rehab.step_frequency` 回零，`rehab.gait_*` 清空；重新下发 TID 即可恢复预览。

### 步态规划器上报字段

| 字段 | 含义 |
|---|---|
| `rehab.reference_joint_position`<br>`rehab.reference_joint_velocity` | 当前控制周期的参考位置 / 速度（rad、rad/s），数值随时间推进。 |
| `rehab.reference_joint_position_max`<br>`rehab.reference_joint_position_min` | 循环段（不含起步/结束过渡段）内各关节轨迹极值，单位 rad，URDF 帧（髋前屈为负）。**顺序为 [左髋, 左膝, 右髋, 右膝]**，逐关节独立；左右腿相位相反，取两腿并集才是髋部总范围。 |
| `rehab.step_frequency` | 步频（步/分钟）。 |
| `rehab.gait_name` | 当前系数表键名（如 `m4_5x4_land_3`），可反查 m4 来源表；停用后回空串。4407–4409 与 4510–4511。 |
| `rehab.gait_amplitude_level` | `param_1` 髋幅度档（1–4）。4407–4409 与 4510–4511。 |
| `rehab.gait_knee_restriction_deg` | `param_2` 伸膝限制档（0 / 5 / 10 / 15°）。4407–4409 与 4510–4511；4510–4511 仅回显系数表档位，不含虚拟用户额外膝限。 |
| `rehab.gait_speed_level` | `param_3` 步频档（1–6）。4407–4409 与 4510–4511。 |
| `rehab.gait_stride_time_s` | 实际大步时间（s），已量化到整帧。4407–4409 与 4510–4511。 |

### 4704 上报字段

| 字段 | 含义 |
|---|---|
| `rehab.reference_joint_position`<br>`rehab.reference_joint_velocity` | 当前控制周期的参考位置 / 速度。 |
| `rehab.reference_joint_position_max`<br>`rehab.reference_joint_position_min` | 轨迹包络，顺序为 [左髋, 左膝, 右髋, 右膝]。 |
| `rehab.motion_ratio` | 运动进度比例，范围 [0, 1]。 |
| `robot_task_state_data.trajectory_playlist`<br>`trajectory_playlist_count`<br>`trajectory_playlist_revision`<br>`trajectory_requested_index`<br>`trajectory_active_index`<br>`trajectory_active_file`<br>`trajectory_playback_error` | 播放列表与错误状态；语义见[关节轨迹回放](/fourier-grx-M4/docs/tasks/trajectory_playback)。 |

## 当前行为与限制

规划器按任务族复用执行版模型；下表只列族间差异，共同行为见上一节。

| 族 | TID | 轨迹来源 | 面板 / 输入差异 |
|---|---|---|---|
| 基础步态 | 4401–4406 | 与执行版相同的 DSP / VHIP 生成器 | 沿用执行版 |
| 谐波拟合 | 4407–4409 | 系数表回放（4 × 4 曲线 × 6 档步频） | `param_1`–`param_3`（每周期读取）；4408 / 4409 增加 `param_4` 助力系数，4409 增加 `switch_1` 自动助力 |
| 高抬腿 | 4410–4412 | DSP 高抬腿，`param_3` 为目标离地峰值 | 4411 增加 `param_4` 助力系数；4412 增加 `param_4` 回放速度与 `switch_1` 自动助力 |
| 膝受限基础 | 4501–4506 | 执行版模型 + 共同膝限 | 左右膝限取较大值；`param_6` 不生效（基座高度由膝限与腿长计算） |
| 膝受限高抬腿 | 4507–4509 | 高抬腿 + 共同膝限 | 4507–4509 均另读用户腿长与左右伸膝限制；4508 `param_4` 助力系数；4509 `param_4` 回放速度与 `switch_1` |
| 膝受限谐波 | 4510–4511 | 系数表 + 系数表膝限 + 虚拟用户额外膝限 | `param_4` 助力系数（4510）或回放速度（4511）；4511 另有 `switch_1` |

### 谐波拟合档位与包络

谐波拟合规划器按 `param_1` 髋幅度档 × `param_2` 伸膝限制档选择 4 × 4 = 16 条曲线，`param_3` 只改节奏。下表为两腿并集的髋、膝轨迹包络（单位 °，每格为「髋前摆峰值 … 髋后摆峰值」，前摆为负）：

| 伸膝限制档 | 髋幅度档 1 | 髋幅度档 2 | 髋幅度档 3 | 髋幅度档 4 | 膝抬摆峰值 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 (0°) | −20.1 … +10.0 | −23.0 … +13.1 | −25.0 … +15.1 | −30.0 … +15.1 | 53.0 / 55.0 |
| 2 (5°) | −25.0 … +5.0 | −26.5 … +8.1 | −27.5 … +10.1 | −30.0 … +10.1 | 53.0 / 55.0 |
| 3 (10°) | −30.0 … 0.0 | −30.0 … +3.1 | −30.0 … +5.1 | −30.0 … +5.1 | 53.0 / 55.0 |
| 4 (15°) | −30.0 … −5.0 | −30.0 … −1.9 | −30.0 … +0.1 | −30.0 … +0.1 | 53.0 / 55.0 |

膝的伸直底线即该档伸膝限制值（0 / 5 / 10 / 15°）；抬摆峰值 53.0° 对应髋幅度档 1，55.0° 对应档 2–4。

> 📌 髋前摆峰值在源数据表上以 30°（URDF 帧 −30°）封顶：伸膝限制越大，整条髋曲线越偏前屈，较高髋幅度档的顶端在部分系列中会被截平，**髋幅度档 1–4 的角度范围随之趋同**，仍可辨别的差别落在曲线形状（摆腿时序与峰值位置）上。若上位机需要让幅度档直观可辨，建议配合伸膝限制档 1、2 使用。

### 轨迹回放（4704）

4704 复用 4700 的轨迹目录、picker 播放列表、后台加载、轨迹位置 / 速度与文件校验、暂停 / 停止语义；与 4700 的差异是不执行跟踪误差中止和任务级力矩保护，轨迹文件、播放列表字段与切换行为见[关节轨迹回放](/fourier-grx-M4/docs/tasks/trajectory_playback)。

## 实现原理

规划器通过任务类继承复用执行版算法，并在任务生命周期上切断执行器输出：只运行控制模型的计算与上报路径。

1. **复用同一模型**：每种规划器继承对应的执行版任务，DSP/VHIP 的质心与足端生成、逆运动学、谐波相位采样、共同膝限、PD 插值或 dt 播放时钟共用同一套代码，不存在独立的近似预览公式。
2. **替换激活流程**：步态规划器激活时只初始化输入输出缓存、机型参数与位置保护包络，不执行执行版完整的运动激活流程；4704 沿用轨迹回放的装载流程，但仍不使能执行器、不写关节目标。每个控制周期仍调用 `_function_meta()` 推进算法状态机，参考轨迹随时间前进，dt 自动助力也会读取当前反馈进行判定。
3. **保留在模型内**：计算得到的 `joint_target_position` 与 Kp/Kd 只保留在任务模型和上报缓冲区。
4. **生成预览指标**：循环段逐关节求 `max/min`，步频由生成周期计算；谐波规划器（含 4510 / 4511）额外上报步态键名与档位。

### 使用边界

治疗前可由治疗师与工程人员预览关节范围、步频和左右轨迹，筛查明显不合适的参数组合，再进入空载和受监督的执行测试。

规划器只验证“给定输入与当前模型状态会产生什么参考”，不能验证实际跟踪误差、执行器力矩、患者耐受或外部支撑；预览通过也不能验证实际足部间隙、动态平衡、绑带适配或力矩安全。首次执行仍应从保守参数和外部保护开始；参考极值、步频与助力计算不能记录为患者实测关节活动度、步行能力或治疗效果，训练流程与监护要求见[治疗师使用指南](/fourier-grx-M4/docs/rehab/therapist_guide)。

4704 不区分 PD / PD_FF / 助力模式，只预览文件本身的参考轨迹与时序；预览助力 DT 的速度变化时，按 `param_1 × (0.5 + 0.5 × param_3)` 在上位机侧换算。

## 失败与异常处理

| 情况 | 系统行为 | 恢复方式 |
|---|---|---|
| 面板参数非法或越界 | 按对应参数页的默认值、限幅或保持当前值处理 | 修正参数后重新激活 |
| 4704 轨迹文件缺失、格式错误或校验失败 | 经 `trajectory_playback_error` 上报；已有生效轨迹时保留当前轨迹，尚无生效轨迹时保持锁存安全位置；不自动重试 | 修正文件或重新选择 `picker_1` |
| 4704 停止后继续或换文件 | 停止是本次激活的终态 | 重新下发同一 TID 或重新进入任务 |

## 相关任务

- [任务描述](/fourier-grx-M4/docs/tasks)：全部 TID、分类与版本兼容性。
- [关节轨迹回放](/fourier-grx-M4/docs/tasks/trajectory_playback)：4700–4703 执行版，以及 4704 的轨迹文件、播放列表与错误语义。
- [被动前向行走 谐波拟合](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic)：4131 执行版与 4 × 4 包络数据来源。
- [速度保护与位置保护](/fourier-grx-M4/docs/reference/protection)：位置保护包络的并入与复位规则。
- [治疗师使用指南](/fourier-grx-M4/docs/rehab/therapist_guide)：预览、首次执行与监护流程。

> 兼容性：本页描述 `fourier-grx` v4.4.96 及以后版本的规划器行为；4401–4406 自 v4.3.0、4407 自 v4.4.57、4408 / 4409 自 v4.4.81、4410 / 4507 自 v4.4.89、4411 / 4412 / 4508–4511 自 v4.4.90、4704 自 v4.4.96 提供；停用清零自 v4.4.47 起覆盖 `rehab.step_frequency`，自 v4.4.57 起覆盖 `rehab.gait_*`。版本历史见[更新日志](/fourier-grx-M4/docs/changelog)。
