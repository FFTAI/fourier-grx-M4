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

规划器是针对轨迹跟踪任务的一种附属任务，用于生成关节运动轨迹序列，供上位机显示参数和可能的轨迹生成结果。规划器任务使用专用的轻量激活/取消激活流程，不执行普通任务完整的运动激活流程，机器本身并不执行轨迹跟踪运动。4704 轨迹回放规划器复用 4700 的轨迹加载与播放列表流程（见[关节轨迹回放](/fourier-grx-M4/docs/tasks/trajectory_playback)），但激活时同样跳过执行器使能和机器人关节写入。

> ⚠️ **注意**：使用规划器前请先执行执行器失能（TID=36），确保设备处于失能状态，以避免意外伤害。
>
> 规划器虽然不驱动关节，但每个控制周期仍会照常生成轨迹，并按与执行版任务相同的方式并入关节位置保护包络（只放宽、不收窄，复位后恢复）。
>
> 规划器停用时会向上位机回零步频字段（`rehab.step_frequency`）与谐波系数步态的档位回显字段（`rehab.gait_*`）。

## 任务信息

| 任务 | 任务值 (TID) | 控制方式 |
|---|---|---|
| 被动前向行走 | **4401** | 规划预览 |
| 被动原地踏步 | **4402** | 规划预览 |
| 助力前向行走（PD 模式） | **4403** | 规划预览 |
| 助力原地踏步（PD 模式） | **4404** | 规划预览 |
| 助力前向行走（dt 模式） | **4405** | 规划预览 |
| 助力原地踏步（dt 模式） | **4406** | 规划预览 |
| 被动前向行走 谐波拟合 | **4407** | 规划预览 |
| 助力前向行走 谐波拟合（PD 模式） | **4408** | 规划预览 |
| 助力前向行走 谐波拟合（dt 模式） | **4409** | 规划预览 |
| 被动前向行走 高抬腿 | **4410** | 规划预览 |
| 助力前向行走 高抬腿（PD 模式） | **4411** | 规划预览 |
| 助力前向行走 高抬腿（dt 模式） | **4412** | 规划预览 |
| 被动前向行走（膝受限） | **4501** | 规划预览 |
| 被动原地踏步（膝受限） | **4502** | 规划预览 |
| 助力前向行走（膝受限，PD 模式） | **4503** | 规划预览 |
| 助力原地踏步（膝受限，PD 模式） | **4504** | 规划预览 |
| 助力前向行走（膝受限，dt 模式） | **4505** | 规划预览 |
| 助力原地踏步（膝受限，dt 模式） | **4506** | 规划预览 |
| 被动前向行走 高抬腿（膝受限） | **4507** | 规划预览 |
| 助力前向行走 高抬腿（膝受限，PD 模式） | **4508** | 规划预览 |
| 助力前向行走 高抬腿（膝受限，dt 模式） | **4509** | 规划预览 |
| 助力前向行走 谐波拟合（膝受限，PD 模式） | **4510** | 规划预览 |
| 助力前向行走 谐波拟合（膝受限，dt 模式） | **4511** | 规划预览 |
| 轨迹回放（播放列表） | **4704** | 规划预览 |

## 被动前向行走

任务参数：参考 [被动前向行走](/fourier-grx-M4/docs/tasks/forward_walk_passive)

## 被动原地踏步

任务参数：参考 [被动原地踏步](/fourier-grx-M4/docs/tasks/mark_time_passive)

## 助力前向行走（PD 模式）

任务参数：参考 [助力前向行走 (PD 模式)](/fourier-grx-M4/docs/tasks/forward_walk_assist_adjust_pd)

## 助力原地踏步（PD 模式）

任务参数：参考 [助力原地踏步 (PD 模式)](/fourier-grx-M4/docs/tasks/mark_time_assist_adjust_pd)

## 助力前向行走（dt 模式）

任务参数：参考 [助力前向行走 (dt 模式)](/fourier-grx-M4/docs/tasks/forward_walk_assist_adjust_dt)

## 助力原地踏步（dt 模式）

任务参数：参考 [助力原地踏步 (dt 模式)](/fourier-grx-M4/docs/tasks/mark_time_assist_adjust_dt)

## 被动前向行走 谐波拟合

任务参数：参考 [被动前向行走 谐波拟合](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic)

面板三条档位（`param_1` 髋幅度档 / `param_2` 伸膝限制档 / `param_3` 步频档）与执行版 4131 完全一致，且同样每个控制周期生效。除参考轨迹外，该规划器还会回显档位，供上位机在患者开始运动之前预览 4 × 4 = 16 条曲线的关节包络与 6 档节奏：

| 上报字段 | 含义 |
| :--- | :--- |
| `rehab.reference_joint_position_max`<br>`rehab.reference_joint_position_min` | 循环段（不含起步/结束过渡段）内各关节轨迹极值，单位 rad，URDF 帧（髋前屈为负）。<br>**顺序为 [左髋, 左膝, 右髋, 右膝]**，逐关节独立；左右腿相位相反，若要显示"髋的总范围"需自行取两腿并集 |
| `rehab.reference_joint_position`<br>`rehab.reference_joint_velocity` | 当前时刻的参考位置 / 速度（规划器不驱动关节，此值仍随时间推进） |
| `rehab.gait_name` | 当前系数表键名（如 `m4_5x4_land_3`），可反查 m4 来源表；停用后回空串 |
| `rehab.gait_amplitude_level` | `param_1` 轴当前值（1–4） |
| `rehab.gait_knee_restriction_deg` | `param_2` 轴当前值（0 / 5 / 10 / 15°） |
| `rehab.gait_speed_level` | `param_3` 轴当前值（1–6） |
| `rehab.gait_stride_time_s` | 实际一个大步时间（s），已量化到整帧 |
| `rehab.step_frequency` | 步频（步/分钟） |

各档髋、膝轨迹包络（两腿并集，单位 °；每格为「髋前摆峰值 … 髋后摆峰值」，前摆为负）：

| 伸膝限制档 | 髋幅度档 1 | 髋幅度档 2 | 髋幅度档 3 | 髋幅度档 4 | 膝抬摆峰值 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 (0°) | −20.1 … +10.0 | −23.0 … +13.1 | −25.0 … +15.1 | −30.0 … +15.1 | 53.0 / 55.0 |
| 2 (5°) | −25.0 … +5.0 | −26.5 … +8.1 | −27.5 … +10.1 | −30.0 … +10.1 | 53.0 / 55.0 |
| 3 (10°) | −30.0 … 0.0 | −30.0 … +3.1 | −30.0 … +5.1 | −30.0 … +5.1 | 53.0 / 55.0 |
| 4 (15°) | −30.0 … 0.0 | −30.0 … 0.0 | −30.0 … +0.1 | −30.0 … +0.1 | 53.0 / 55.0 |

膝的**伸直底线**即该档伸膝限制值（0 / 5 / 10 / 15°），抬摆峰值 53.0 对应髋幅度档 1，55.0 对应档 2–4。

> 📌 髋前摆峰值在源数据表上以 30°（URDF 帧 −30°）封顶：伸膝限制越大，整条髋曲线越偏前屈，到档 3、4 时顶端已被截平，**髋幅度档 1–4 的角度范围随之趋同**，仍可辨别的差别落在曲线形状（摆腿时序与峰值位置）上。若上位机需要让幅度档直观可辨，建议配合伸膝限制档 1、2 使用。

## 助力前向行走 谐波拟合（PD 模式）

任务参数：参考 [助力前向行走 谐波拟合（PD 模式）](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_pd)

面板参数与执行版 4132 一致：`param_1` 髋幅度档、`param_2` 伸膝限制档、`param_3` 步频档、`param_4` 助力系数。规划器按助力系数计算对应 PD 档位并生成、上报参考轨迹，但不向机器人下发 PD 或位置目标。

## 助力前向行走 谐波拟合（dt 模式）

任务参数：参考 [助力前向行走 谐波拟合（dt 模式）](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_dt)

面板参数与执行版 4133 一致：`param_1` 髋幅度档、`param_2` 伸膝限制档、`param_3` 步频档、`param_4` 助力系数，`switch_1` 控制自动助力。规划器按助力系数调整参考轨迹的播放进度，自动开启时也执行力矩判定，但不向机器人下发控制目标。

## 被动前向行走 高抬腿

任务参数：参考 [被动前向行走 高抬腿](/fourier-grx-M4/docs/tasks/forward_walk_high_lift)。面板映射与执行版 4134 一致，`param_3` 设置最终实际离地峰值目标。

## 助力前向行走 高抬腿（PD 模式）

任务参数：参考 [助力前向行走 高抬腿（PD 模式）](/fourier-grx-M4/docs/tasks/forward_walk_high_lift_assist)。规划器 4411 与执行版 4136 一致，`param_3` 设置抬脚目标，`param_4` 设置助力系数并计算 PD 档位，但不向机器人下发 PD 或位置目标。

## 助力前向行走 高抬腿（dt 模式）

任务参数：参考 [助力前向行走 高抬腿（dt 模式）](/fourier-grx-M4/docs/tasks/forward_walk_high_lift_assist_adjust_dt)。规划器 4412 与执行版 4137 一致，`param_4` 和 `switch_1` 控制参考轨迹播放进度及自动助力判定，但不向机器人下发控制目标。

## 被动前向行走（膝受限）

任务参数：参考 [被动前向行走 (膝受限)](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_passive)

## 被动原地踏步（膝受限）

任务参数：参考 [被动原地踏步 (膝受限)](/fourier-grx-M4/docs/tasks/knee_restriction_mark_time_passive)

## 助力前向行走（膝受限，PD 模式）

任务参数：参考 [助力前向行走 (膝受限, PD 模式)](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_assist_adjust_pd)

## 助力原地踏步（膝受限，PD 模式）

任务参数：参考 [助力原地踏步 (膝受限, PD 模式)](/fourier-grx-M4/docs/tasks/knee_restriction_mark_time_assist_adjust_pd)

## 助力前向行走（膝受限，dt 模式）

任务参数：参考 [助力前向行走 (膝受限, dt 模式)](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_assist_adjust_dt)

## 助力原地踏步（膝受限，dt 模式）

任务参数：参考 [助力原地踏步 (膝受限, dt 模式)](/fourier-grx-M4/docs/tasks/knee_restriction_mark_time_assist_adjust_dt)

## 被动前向行走 高抬腿（膝受限）

任务参数：参考 [被动前向行走 高抬腿（膝受限）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_high_lift)。高抬腿参数与执行版 4307 一致，另读取用户腿长和左右伸膝限制；左右限制取较大值，作为双腿共同的最小膝角。

## 助力前向行走 高抬腿（膝受限，PD 模式）

任务参数：参考 [助力前向行走 高抬腿（膝受限，PD 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_high_lift_assist_adjust_pd)。规划器 4508 与执行版 4308 一致，组合共同膝限、高抬腿目标及 `param_4` PD 助力系数，但不驱动关节。

## 助力前向行走 高抬腿（膝受限，dt 模式）

任务参数：参考 [助力前向行走 高抬腿（膝受限，dt 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_high_lift_assist_adjust_dt)。规划器 4509 与执行版 4309 一致，组合共同膝限、高抬腿目标、`param_4` 回放速度及 `switch_1` 自动助力，但不驱动关节。

## 助力前向行走 谐波拟合（膝受限，PD 模式）

任务参数：参考 [助力前向行走 谐波拟合（膝受限，PD 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_harmonic_assist_adjust_pd)。规划器 4510 与执行版 4310 一致，叠加系数表膝限、虚拟用户额外膝限及 `param_4` PD 助力系数，但不驱动关节。

## 助力前向行走 谐波拟合（膝受限，dt 模式）

任务参数：参考 [助力前向行走 谐波拟合（膝受限，dt 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_harmonic_assist_adjust_dt)。规划器 4511 与执行版 4311 一致，叠加系数表膝限、虚拟用户额外膝限、`param_4` 回放速度及 `switch_1` 自动助力，但不驱动关节。

## 轨迹回放（播放列表）

任务参数：参考 [M4L 关节轨迹回放](/fourier-grx-M4/docs/examples/gait_editor)

规划器 4704 复用执行版 4700 的轨迹目录、picker 播放列表、后台加载和文件校验流程。`param_1` 控制回放速度（0.1–2.0×），`param_2` 控制从当前姿态进入轨迹起点的过渡时长（0.5–5.0 s）；运行中修改 `virtual_panel_command_picker_1` 会像执行版一样后台加载并切换到新文件。播放列表状态仍通过 `robot_task_state_data` 的 `trajectory_playlist`、`trajectory_playlist_count`、`trajectory_playlist_revision`、`trajectory_requested_index`、`trajectory_active_index`、`trajectory_active_file` 和 `trajectory_playback_error` 上报。

规划器只推进模型并上报 `rehab.reference_joint_position/velocity`、`rehab.reference_joint_position_max/min` 和 `rehab.motion_ratio`，不使能执行器、不写关节目标，也不执行跟踪误差中止和任务级力矩保护。轨迹位置/速度/文件校验、位置保护包络并入、暂停/停止语义与 4700 一致；停止后需要重新下发同一 TID 或重新进入任务才能继续或换文件。

4704 不区分 PD/PD_FF/助力模式，只预览文件本身的参考轨迹与播放时序；需要预览助力 DT 的速度变化时，可按 `param_1 × (0.5 + 0.5 × param_3)` 在上位机侧换算。

## 原理解释

### 算法运行原理

规划器通过类继承复用执行任务的算法，而在任务生命周期上切断执行器输出，可理解为“**只运行控制模型的计算与上报部分**”：

1. **复用同一模型**：每种规划器继承对应的执行版任务，因此 DSP/VHIP 的质心与足端生成、逆运动学、谐波相位采样、共同膝限、PD 插值或 dt 播放时钟都走同一套代码，而不是另写一套近似预览公式。
2. **替换激活流程**：激活时只初始化输入输出缓存、机型参数和位置保护包络，不执行普通任务完整的运动激活流程。每个控制周期仍调用 `_function_meta()` 推进算法状态机，所以参考轨迹会随时间前进，dt 自动助力也会读取当前反馈进行判定。
3. **切断机器人写入**：计算得到的 `joint_target_position` 和 Kp/Kd 仅保存在任务模型与上报缓冲区，不按执行任务的路径写入机器人关节。因此 `rehab.reference_joint_position/velocity` 是模型输出，不是编码器实测值；患者与设备不会因规划器本身而跟随运动。
4. **生成预览指标**：循环段的位置逐关节求 `max/min`，步频由生成周期计算，谐波任务额外上报步态键名和档位。规划器退出时清空相关上报并复位位置保护包络。

所以它验证的是“给定输入和当前模型状态会产生什么参考”，不能验证实际跟踪误差、执行器力矩、患者耐受或外部支撑是否足够。

### 康复临床使用建议

- 可在治疗前由医生/治疗师与工程人员预览关节角度范围、步频及左右轨迹，筛查明显超出患者活动范围或目标不合适的参数组合，再决定是否进入空载和受监督的执行测试。
- 使用前按要求失能并保留设备支撑。规划器不输出力矩并不代表整个准备流程无风险，后续使能和切入轨迹仍需独立评估。
- 预览通过不能证明患者能够耐受，也不能验证实际足部间隙、动态平衡、绑带适配或力矩安全。首次执行仍应从保守参数和外部保护开始。
- 不要把规划器的参考极值、步频或助力计算结果直接记录为患者实际关节活动度、步行能力或治疗效果。

> 临床建议仅供专业人员参考，不替代医生/治疗师评估、产品说明书及医疗机构安全规范。

## 更新日志

- `fourier-grx` v4.3.0 版本新增规划器任务（TID 4401–4406）。
- `fourier-grx` v4.4.47 版本起，规划器任务退出时清零步频上报字段。
- `fourier-grx` v4.4.57 内测构建发布（此前经 v4.4.55 ~ v4.4.57 预发布包提供；P1 请使用 v4.4.57 及以上）：新增被动前向行走 谐波拟合规划器（TID 4407），并扩展规划器停用时的清零范围至谐波步态的全部档位回显字段。
- `fourier-grx` v4.4.81 内测构建：新增谐波助力调 PD / 调 dt 规划器（TID 4408 / 4409），面板映射分别与 4132 / 4133 一致。
- `fourier-grx` v4.4.89 内测构建：新增普通高抬腿与伸膝限制高抬腿规划器（TID 4410 / 4507），面板及用户输入映射与执行版 4134 / 4307 一致。
- `fourier-grx` v4.4.90：新增高抬腿 PD / dt 助力规划器 4411 / 4412，以及对应膝受限规划器 4508 / 4509，覆盖执行版 4136 / 4137 / 4308 / 4309 的输入与算法。
- `fourier-grx` v4.4.90：新增谐波膝受限 PD / dt 助力规划器 4510 / 4511，覆盖执行版 4310 / 4311 的系数表膝限、虚拟用户额外膝限及助力输入。
- `fourier-grx` `m4-lfs` 分支：新增轨迹回放规划器 4704，复用 4700 的轨迹目录、播放列表和文件校验，只上报参考轨迹与包络，不驱动关节。
