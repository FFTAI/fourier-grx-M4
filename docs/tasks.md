---
layout: default
title: 任务描述
nav_order: 4
has_children: true
has_toc: true
---

# 任务描述

* TOC
{:toc}

> ⚠️ **注意**：
>
> 本章中未列出的任务功能，在使用手柄进行机器人控制、选择任务时仍可能会显示，表明该任务可能仍处于开发中，或部分已废弃使用（未及时删去）。
> 因此，建议开发者在使用手柄进行机器人操作时，谨慎选择本章中未列出的任务进行执行，推荐只尝试本技术文档中 [任务描述](/fourier-grx-M4/docs/tasks) 部分列出的任务指令。

## 任务指令

机器人任务指令列表 🎏：

- 任务指令的底层定义是枚举类：M4L 机型为 `fourier_grx.task.menu.TaskMenuM4L`，通用的下电/上电/清错等指令为 `fourier_grx.task.menu.TaskMenuRobotReal`。二次开发时通常通过 User API 提供的别名 `fourier_grx.sdk.user.TaskCommand` 取值（需 `import fourier_grx.sdk.user as fourier_grx` 后写作 `fourier_grx.TaskCommand.TASK_*`），具体定义如下：
- 具体 `任务值 (TID)` 可能会根据机器人的不同，或 `fourier-grx` 版本的不同而有所变化，**具体值以实际任务信息为准**。

M4L 机器人常见任务指令示例：

| 任务指令                                          | 任务值 (TID) | 适用机型 | 任务描述                          |
|------------------------------------------------|-----------|------|-------------------------------|
| TASK_SERVO_OFF                                 | 36        | All  | 机器人全关节下电失能                    |
| TASK_SERVO_ON                                  | 35        | All  | 机器人全关节上电使能                    |
| TASK_SERVO_REBOOT                              | 41        | All  | 机器人全关节重启并重新加载配置               |
| TASK_CLEAR_FAULT                               | 34        | All  | 清除机器人全关节报警                    |
| TASK_STAND_CONTROL                             | 4020      | M4L  | 机器人缓慢移动各关节恢复到站立姿态             |
| TASK_ROTARY_JOINT_SET_HOME                     | 4103      | M4L  | 设置旋转关节当前位置为执行器层零点（含执行器重启）       |
| TASK_ROTARY_JOINT_BORDER_AND_RETURN            | 4104      | M4L  | 旋转关节边界检测：驱动至机械限位后自动回退        |
| TASK_ROTARY_JOINT_SET_HOME_POSITION            | 4105      | M4L  | 采样均值后将当前位置设为旋转关节零点（软件应用层，不重启）  |
| TASK_ROTARY_JOINT_MOVE_BACK                    | 4106      | M4L  | 旋转关节回退到安全位置（仅有枚举定义，当前固件无对应任务实现）   |
| TASK_ROTARY_JOINT_AUTO_CALIBRATE               | 4120      | M4L  | 旋转关节自动校准（边界检测→下电→设置零点，三步连贯）  |
| TASK_ROTARY_JOINT_MANUAL_CALIBRATE             | 4121      | M4L  | 旋转关节手动校准（下电→用户手动摆位→设置零点，两步连贯） |
| TASK_ROTARY_JOINT_MANUAL_CALIBRATE_LEFT_LEG    | 4122      | M4L  | 左腿旋转关节单独手动校准（仅左腿下电与设零点，右腿保持支撑） |
| TASK_ROTARY_JOINT_MANUAL_CALIBRATE_RIGHT_LEG   | 4123      | M4L  | 右腿旋转关节单独手动校准（仅右腿下电与设零点，左腿保持支撑） |
| TASK_PRISMATIC_JOINT_AUTO_CALIBRATE            | 4210      | M4L  | 腿长调节关节自动校准（上电后需首先执行）          |
| TASK_PRISMATIC_JOINT_MOVE_LENGTH               | 4206      | M4L  | 腿长调节（绝对位置指令）                     |
| TASK_PRISMATIC_JOINT_MOVE_OFFSET               | 4207      | M4L  | 腿长相对调节（相对当前位置偏移，无需重新标定）      |
| TASK_ROTARY_JOINT_FORWARD_WALK                 | 4129      | M4L  | 被动前向行走（v4.4.69 前为 4111）        |
| TASK_ROTARY_JOINT_FORWARD_WALK_HARMONIC        | 4131      | M4L  | 被动前向行走 谐波拟合（回放预存步态曲线；幅度档 / 伸膝限制档 / 步频档；v4.4.69 前为 4113） |
| TASK_ROTARY_JOINT_FORWARD_WALK_ASSIST_ADJUST_PD | 4116    | M4L  | 助力前向行走（PD 模式）              |
| TASK_ROTARY_JOINT_FORWARD_WALK_ASSIST_ADJUST_DT | 4118    | M4L  | 助力前向行走（dt 模式）              |
| TASK_ROTARY_JOINT_FORWARD_WALK_HARMONIC_ASSIST_ADJUST_PD | 4132 | M4L | 助力前向行走 谐波拟合（PD 模式；面板三档同 4131，助力系数在 param_4；v4.4.79 新增） |
| TASK_ROTARY_JOINT_FORWARD_WALK_HARMONIC_ASSIST_ADJUST_DT | 4133 | M4L | 助力前向行走 谐波拟合（dt 模式；面板三档同 4131，助力系数在 param_4；v4.4.79 新增） |
| [TASK_ROTARY_JOINT_FORWARD_WALK_HIGH_LIFT](/fourier-grx-M4/docs/tasks/forward_walk_high_lift) | 4134 | M4L | 被动前向行走 高抬腿（`param_3` 设置目标抬脚峰值，单位 cm；v4.4.85 新增） |
| [TASK_ROTARY_JOINT_FORWARD_WALK_HIGH_LIFT_PD_FF](/fourier-grx-M4/docs/tasks/forward_walk_high_lift) | 4135 | M4L | 被动前向行走 高抬腿 + 速度前馈（v4.4.85 新增） |
| [TASK_ROTARY_JOINT_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/tasks/forward_walk_high_lift_assist) | 4136 | M4L | 助力前向行走 高抬腿（PD 模式；v4.4.87 新增） |
| [TASK_ROTARY_JOINT_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/tasks/forward_walk_high_lift_assist_adjust_dt) | 4137 | M4L | 助力前向行走 高抬腿（dt 模式；v4.4.87 新增） |
| [TASK_ROTARY_JOINT_KNEE_RESTRICTION_FORWARD_WALK_HIGH_LIFT](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_high_lift) | 4307 | M4L | 被动前向行走 高抬腿（膝受限；v4.4.89 新增） |
| [TASK_ROTARY_JOINT_KNEE_RESTRICTION_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_high_lift_assist_adjust_pd) | 4308 | M4L | 助力前向行走 高抬腿（膝受限，PD 模式） |
| [TASK_ROTARY_JOINT_KNEE_RESTRICTION_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_high_lift_assist_adjust_dt) | 4309 | M4L | 助力前向行走 高抬腿（膝受限，dt 模式） |
| [TASK_ROTARY_JOINT_KNEE_RESTRICTION_FORWARD_WALK_HARMONIC_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_harmonic_assist_adjust_pd) | 4310 | M4L | 助力前向行走 谐波拟合（膝受限，PD 模式） |
| [TASK_ROTARY_JOINT_KNEE_RESTRICTION_FORWARD_WALK_HARMONIC_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_harmonic_assist_adjust_dt) | 4311 | M4L | 助力前向行走 谐波拟合（膝受限，dt 模式） |
| [TASK_ROTARY_JOINT_PLANNER_FORWARD_WALK_HIGH_LIFT](/fourier-grx-M4/docs/tasks/planner) | 4410 | M4L | 被动前向行走 高抬腿规划器（只上报参考，不驱动关节；v4.4.89 新增） |
| [TASK_ROTARY_JOINT_PLANNER_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/tasks/planner) | 4411 | M4L | 高抬腿 PD 助力规划器（只上报参考，不驱动关节） |
| [TASK_ROTARY_JOINT_PLANNER_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/tasks/planner) | 4412 | M4L | 高抬腿 dt 助力规划器（只上报参考，不驱动关节） |
| [TASK_ROTARY_JOINT_PLANNER_KNEE_RESTRICTION_FORWARD_WALK_HIGH_LIFT](/fourier-grx-M4/docs/tasks/planner) | 4507 | M4L | 膝受限高抬腿规划器（只上报参考，不驱动关节；v4.4.89 新增） |
| [TASK_ROTARY_JOINT_PLANNER_KNEE_RESTRICTION_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/tasks/planner) | 4508 | M4L | 膝受限高抬腿 PD 助力规划器（只上报参考，不驱动关节） |
| [TASK_ROTARY_JOINT_PLANNER_KNEE_RESTRICTION_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/tasks/planner) | 4509 | M4L | 膝受限高抬腿 dt 助力规划器（只上报参考，不驱动关节） |
| [TASK_ROTARY_JOINT_PLANNER_KNEE_RESTRICTION_FORWARD_WALK_HARMONIC_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/tasks/planner) | 4510 | M4L | 膝受限谐波 PD 助力规划器（只上报参考，不驱动关节） |
| [TASK_ROTARY_JOINT_PLANNER_KNEE_RESTRICTION_FORWARD_WALK_HARMONIC_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/tasks/planner) | 4511 | M4L | 膝受限谐波 dt 助力规划器（只上报参考，不驱动关节） |
| [TASK_ROTARY_JOINT_TRAJECTORY_PLAYBACK_PD](/fourier-grx-M4/docs/tasks/trajectory_playback) | 4700 | M4L | 关节轨迹回放（PD；播放列表，v4.4.96 新增） |
| [TASK_ROTARY_JOINT_TRAJECTORY_PLAYBACK_PD_FF](/fourier-grx-M4/docs/tasks/trajectory_playback) | 4701 | M4L | 关节轨迹回放 + 速度前馈（v3 PD 帧可携带；固件语义/效果待确认） |
| [TASK_ROTARY_JOINT_TRAJECTORY_PLAYBACK_ASSIST_PD](/fourier-grx-M4/docs/tasks/trajectory_playback) | 4702 | M4L | 关节轨迹回放 助力（PD 模式，`param_3` 插值 PD 增益） |
| [TASK_ROTARY_JOINT_TRAJECTORY_PLAYBACK_ASSIST_DT](/fourier-grx-M4/docs/tasks/trajectory_playback) | 4703 | M4L | 关节轨迹回放 助力（dt 模式，`param_3` 缩放回放速度） |
| [TASK_ROTARY_JOINT_PLANNER_TRAJECTORY_PLAYBACK](/fourier-grx-M4/docs/tasks/trajectory_playback) | 4704 | M4L | 轨迹回放规划器（只上报参考轨迹，不驱动关节） |
| TASK_ROTARY_JOINT_MARK_TIME                    | 4130      | M4L  | 被动原地踏步（v4.4.69 前为 4112）        |
| TASK_ROTARY_JOINT_MARK_TIME_ASSIST_ADJUST_PD   | 4117      | M4L  | 助力原地踏步（PD 模式）              |
| TASK_ROTARY_JOINT_MARK_TIME_ASSIST_ADJUST_DT   | 4119      | M4L  | 助力原地踏步（dt 模式）              |
| TASK_ROTARY_JOINT_HIGH_DAMPING                 | 4600      | M4LT2 | 急停触发时自动切换的高阻尼保护任务（kp≈0，kd=20，软制动）  |

- All：表示所有傅利叶智能生产机型

### v4.4.69 旋转关节任务编号变更

自 `fourier-grx` v4.4.69 起，旋转关节任务按控制模式重新分族，**同一编号对应的任务发生了变化**，上位机需按下表同步：

| 任务 | v4.4.68 及以前 | v4.4.69 起 |
|------|---------------|-----------|
| 正弦轨迹 | 4110 | **4128** |
| 被动前向行走 | 4111 | **4129** |
| 被动原地踏步 | 4112 | **4130** |
| 被动前向行走 谐波拟合 | 4113 | **4131** |
| 被动前向行走 · POSITION + 速度前馈 | 4124 | **4125** |
| 被动原地踏步 · POSITION + 速度前馈 | 4125 | **4126** |
| 被动前向行走 · PD + 速度前馈 | 4126 | **4111** |
| 被动原地踏步 · PD + 速度前馈 | 4127 | **4112** |
| 正弦轨迹 · POSITION + 速度前馈 | 无（本版新增） | **4124** |
| 正弦轨迹 · PD + 速度前馈 | 无（本版新增） | **4110** |
| 被动前向行走 谐波拟合 · POSITION + 速度前馈 | 无（本版新增） | **4127** |
| 被动前向行走 谐波拟合 · PD + 速度前馈 | 无（本版新增） | **4113** |

- ⚠️ **4110–4113 是语义变更，不是新增**：升级固件后仍用 4111 调用「被动前向行走」的上位机会拿到 PD + 速度前馈变体，被动前向行走请改用 **4129**。
- 助力（4114–4119）与校准（4120–4123）编号保持不变。
- 前馈变体家族由 4 个扩充到 8 个；POSITION 变体走驱动器位置环，POSITION 帧在 v2 / v3 都携带 `velocity_ff`。PD 变体的速度分量在 P1 / T1 的 v2 fast PD 帧中被协议层丢弃；T2 的 v3 PD 帧可携带 `v_radps`，但固件语义与实际效果待确认。
- 完整的分机型差异矩阵（执行器协议、控制周期、任务与前馈支持情况）见 [训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)。

> 说明：
>
> - `TaskMenuM4L` 中还有一批已实现但未在本章展开说明的任务，主要用于标定内部流程和关节级调试：4104（边界检测与回位）、4105（软件层设置零点）、4110（旋转关节正弦波测试）、4100 / 4200（关节 PD 测试）、4203 / 4204 / 4205（直线关节设零点与限位移动，其中 4204 是 4210 自动校准的内部步骤）。
> - 另有若干枚举项在当前固件中没有对应实现，仅作为占位保留：4000、4010、4011、4101、4102、4106、4114、4115、4201、4202。它们在手柄任务列表中仍可能看到，请勿用于生产流程。

## 机器人模块

机器人模块指令列表 🎏：

- 模块任务可以理解为任务下面的子任务模块，但是由于子任务之间可能存在 **互斥、组合** 的关系，因此，我们并不称其为子任务，而是以 **模块** 的形式进行管理。
- 相互互斥的几个模块其中一个被调用时，另一个在程序中自动被挂起。（由控制程序自动管理）
- 相互组合的模块，对方的调用和切换不会互相影响。
- 模块的运行管理全在控制程序中完成，上层无需关心模块的调起切换过程是否有风险。
- `模块值 (MID)` 跟机型绑定关系密切，因此，可能随版本变动。如果发现模块任务未正常执行，建议及时更新到最新固件，并 **以具体任务中关于模块信息的描述为准**。

---

## 任务文档索引

以下页面为当前仓库中已经整理出的主要任务说明，可作为任务说明入口；如需查看任务切换协议，请同时参考 [参考指南 User 接口](/fourier-grx-M4/docs/reference/user) 中的 `task/client 接口协议 (指令信息)` 章节。

### 基础控制任务

- [执行器使能](/fourier-grx-M4/docs/tasks/servo_on)
- [执行器失能](/fourier-grx-M4/docs/tasks/servo_off)
- [执行器重启](/fourier-grx-M4/docs/tasks/servo_reboot)
- [清除错误](/fourier-grx-M4/docs/tasks/clear_fault)
- [设置零点](/fourier-grx-M4/docs/tasks/set_home)

### 零点与校准任务

- [设置零点（旋转关节）](/fourier-grx-M4/docs/tasks/set_home_rotary_joint)
- [自动校准（旋转关节）](/fourier-grx-M4/docs/tasks/rotary_joint_auto_calibrate)
- [手动校准（旋转关节）](/fourier-grx-M4/docs/tasks/rotary_joint_manual_calibrate)
- [校准零点（直线关节）](/fourier-grx-M4/docs/tasks/calibrate_home_prismatic_joint)

### 被动运动控制

- [站立姿态控制](/fourier-grx-M4/docs/tasks/stand_motion_control)
- [被动前向行走](/fourier-grx-M4/docs/tasks/forward_walk_passive)
- [被动前向行走 谐波拟合](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic)
- [被动前向行走 高抬腿](/fourier-grx-M4/docs/tasks/forward_walk_high_lift)
- [被动原地踏步](/fourier-grx-M4/docs/tasks/mark_time_passive)

### 助力运动控制

- [助力前向行走（PD 模式）](/fourier-grx-M4/docs/tasks/forward_walk_assist_adjust_pd)
- [助力前向行走（dt 模式）](/fourier-grx-M4/docs/tasks/forward_walk_assist_adjust_dt)
- [助力前向行走 谐波拟合（PD 模式）](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_pd)
- [助力前向行走 谐波拟合（dt 模式）](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_dt)
- [助力前向行走 高抬腿（PD 模式）](/fourier-grx-M4/docs/tasks/forward_walk_high_lift_assist)
- [助力前向行走 高抬腿（dt 模式）](/fourier-grx-M4/docs/tasks/forward_walk_high_lift_assist_adjust_dt)
- [助力原地踏步（PD 模式）](/fourier-grx-M4/docs/tasks/mark_time_assist_adjust_pd)
- [助力原地踏步（dt 模式）](/fourier-grx-M4/docs/tasks/mark_time_assist_adjust_dt)

### 膝受限任务

- [站立姿态控制（膝受限）](/fourier-grx-M4/docs/tasks/knee_restriction_stand_motion_control)
- [被动前向行走（膝受限）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_passive)
- [被动前向行走 谐波拟合（膝受限）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_harmonic)
- [被动前向行走 高抬腿（膝受限）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_high_lift)
- [被动原地踏步（膝受限）](/fourier-grx-M4/docs/tasks/knee_restriction_mark_time_passive)
- [助力前向行走（膝受限，PD 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_assist_adjust_pd)
- [助力前向行走（膝受限，dt 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_assist_adjust_dt)
- [助力前向行走 谐波拟合（膝受限，PD 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_harmonic_assist_adjust_pd)
- [助力前向行走 谐波拟合（膝受限，dt 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_harmonic_assist_adjust_dt)
- [助力前向行走 高抬腿（膝受限，PD 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_high_lift_assist_adjust_pd)
- [助力前向行走 高抬腿（膝受限，dt 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_high_lift_assist_adjust_dt)
- [助力原地踏步（膝受限，PD 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_mark_time_assist_adjust_pd)
- [助力原地踏步（膝受限，dt 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_mark_time_assist_adjust_dt)

### 腿长调节任务

- [调整长度（直线关节）](/fourier-grx-M4/docs/tasks/move_length_prismatic_joint)
- [相对调节长度（直线关节）](/fourier-grx-M4/docs/tasks/move_offset_prismatic_joint)

### 规划器

- [规划器](/fourier-grx-M4/docs/tasks/planner)

### 轨迹回放

- [关节轨迹回放（4700–4704）](/fourier-grx-M4/docs/tasks/trajectory_playback)

### 急停保护任务

- [高阻尼保护（急停响应，M4LT2）](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)

### 算法专题

- [步态生成算法对比](/fourier-grx-M4/docs/tasks/gait_generation_algorithms)

## 任务切换

在使用不同方式进行机器人控制时，任务切换的方式可能会有所不同，以下是常见的任务切换方式：

|      | 物理手柄    | 物理键盘          | 通信 User 接口                                     | 通信 Developer 接口                                                       |
|------|---------|---------------|------------------------------------------------|-----------------------------------------------------------------------|
| 任务选择 | `L1` 按键 | `up`/`down` 键 | `task.robot_task_command` 发送 `任务值 (TID)`       |                                                                       |
| 任务确认 | `L2` 双击 | `enter` 键     | `task.flag_task_command_update` 发送 1 确认更新      | `control_system.robot_control_set_task_command(TID)` 发送 `任务值 (TID)`   |
| 模块选择 | `R1` 按键 |               | `task.robot_component_command` 发送 `模块值 (MID)`  |                                                                       |
| 模块确认 | `R2` 双击 |               | `task.flag_component_command_update` 发送 1 确认更新 | `control_system.robot_control_set_task_component(MID)` 发送 `模块值 (MID)` |

> ℹ️ 任务注册、切换顺序、回调生命周期和安全覆盖的完整说明，见[任务生命周期与切换](/fourier-grx-M4/docs/reference/task_lifecycle)。
