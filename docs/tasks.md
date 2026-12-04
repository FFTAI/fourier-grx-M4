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

本页汇总 M4L 机器人的任务指令（TID）、任务模块（MID）与任务切换方式，供上位机开发、调试和系统集成人员查阅。

> ⚠️ **注意**：本章未列出的任务仍可能出现在手柄任务菜单中，表示该任务处于开发中、部分废弃或尚未从菜单移除。使用手柄操作时，只选择本章 [任务描述](/fourier-grx-M4/docs/tasks) 中列出的任务。

## 任务指令

任务指令由枚举类定义：M4L 机型使用 `fourier_grx.task.menu.TaskMenuM4L`，通用的下电、上电、清错指令使用 `fourier_grx.task.menu.TaskMenuRobotReal`。上位机二次开发通过 User API 别名取值：

```python
import fourier_grx.sdk.user as fourier_grx

fourier_grx.TaskCommand.TASK_SERVO_ON
```

`fourier_grx.sdk.user.TaskCommand` 是上述枚举的别名，任务常量写作 `fourier_grx.TaskCommand.TASK_*`。任务值可能随机型或 `fourier-grx` 版本变化，**以机器人实际上报的任务信息为准**。

### 基础与站立控制

| 任务指令 | 任务值 (TID) | 适用机型 | 任务描述 |
|---|---|---|---|
| [TASK_CLEAR_FAULT](/fourier-grx-M4/docs/tasks/clear_fault) | 34 | All | 清除机器人全关节报警 |
| [TASK_SERVO_ON](/fourier-grx-M4/docs/tasks/servo_on) | 35 | All | 机器人全关节上电使能 |
| [TASK_SERVO_OFF](/fourier-grx-M4/docs/tasks/servo_off) | 36 | All | 机器人全关节下电失能 |
| [TASK_SERVO_REBOOT](/fourier-grx-M4/docs/tasks/servo_reboot) | 41 | All | 机器人全关节重启并重新加载配置 |
| [TASK_STAND_CONTROL](/fourier-grx-M4/docs/tasks/stand_motion_control) | 4020 | M4L | 缓慢移动各关节，恢复到站立姿态 |

`All` 表示所有傅利叶智能生产机型。

通用任务表中的设置零点（TID 999）在 `TaskMenuM4L` 中没有实现；M4L 使用 4103、4120、4210 三个专项校准任务，见[设置零点（全部关节）](/fourier-grx-M4/docs/tasks/set_home)。

### 旋转关节校准

| 任务指令 | 任务值 (TID) | 适用机型 | 任务描述 |
|---|---|---|---|
| [TASK_ROTARY_JOINT_SET_HOME](/fourier-grx-M4/docs/tasks/set_home_rotary_joint) | 4103 | M4L | 将当前旋转关节位置设为执行器层零点（含执行器重启） |
| TASK_ROTARY_JOINT_BORDER_AND_RETURN | 4104 | M4L | 旋转关节边界检测：驱动至机械限位后自动回退 |
| TASK_ROTARY_JOINT_SET_HOME_POSITION | 4105 | M4L | 采样均值后将当前位置设为旋转关节零点（软件应用层，不重启） |
| TASK_ROTARY_JOINT_MOVE_BACK | 4106 | M4L | 旋转关节回退至安全位置（仅有枚举定义，当前固件无对应任务实现） |
| [TASK_ROTARY_JOINT_AUTO_CALIBRATE](/fourier-grx-M4/docs/tasks/rotary_joint_auto_calibrate) | 4120 | M4L | 旋转关节自动校准（边界检测 → 下电 → 设零点） |
| [TASK_ROTARY_JOINT_MANUAL_CALIBRATE](/fourier-grx-M4/docs/tasks/rotary_joint_manual_calibrate) | 4121 | M4L | 旋转关节手动校准（下电 → 人工摆位 → 设零点） |
| [TASK_ROTARY_JOINT_MANUAL_CALIBRATE_LEFT_LEG](/fourier-grx-M4/docs/tasks/rotary_joint_manual_calibrate) | 4122 | M4L | 左腿旋转关节单独手动校准；右腿保持支撑 |
| [TASK_ROTARY_JOINT_MANUAL_CALIBRATE_RIGHT_LEG](/fourier-grx-M4/docs/tasks/rotary_joint_manual_calibrate) | 4123 | M4L | 右腿旋转关节单独手动校准；左腿保持支撑 |

### 直线关节（腿长调节）

| 任务指令 | 任务值 (TID) | 适用机型 | 任务描述 |
|---|---|---|---|
| [TASK_PRISMATIC_JOINT_MOVE_LENGTH](/fourier-grx-M4/docs/tasks/move_length_prismatic_joint) | 4206 | M4L | 腿长调节（绝对位置指令） |
| [TASK_PRISMATIC_JOINT_MOVE_OFFSET](/fourier-grx-M4/docs/tasks/move_offset_prismatic_joint) | 4207 | M4L | 腿长相对调节（相对当前位置偏移，无需重新标定） |
| [TASK_PRISMATIC_JOINT_AUTO_CALIBRATE](/fourier-grx-M4/docs/tasks/calibrate_home_prismatic_joint) | 4210 | M4L | 腿长调节关节自动校准（上电后需首先执行） |

### 被动步态

| 任务指令 | 任务值 (TID) | 适用机型 | 任务描述 |
|---|---|---|---|
| [TASK_ROTARY_JOINT_FORWARD_WALK](/fourier-grx-M4/docs/tasks/forward_walk_passive) | 4129 | M4L | 被动前向行走 |
| [TASK_ROTARY_JOINT_MARK_TIME](/fourier-grx-M4/docs/tasks/mark_time_passive) | 4130 | M4L | 被动原地踏步 |
| [TASK_ROTARY_JOINT_FORWARD_WALK_HARMONIC](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic) | 4131 | M4L | 被动前向行走 谐波拟合（回放预存步态曲线；幅度档 / 伸膝限制档 / 步频档） |
| [TASK_ROTARY_JOINT_FORWARD_WALK_HIGH_LIFT](/fourier-grx-M4/docs/tasks/forward_walk_high_lift) | 4134 | M4L | 被动前向行走 高抬腿（`param_3` 设置目标抬脚峰值，单位 cm） |
| [TASK_ROTARY_JOINT_FORWARD_WALK_HIGH_LIFT_PD_FF](/fourier-grx-M4/docs/tasks/forward_walk_high_lift) | 4135 | M4L | 被动前向行走 高抬腿 + 速度前馈 |

### 助力步态

| 任务指令 | 任务值 (TID) | 适用机型 | 任务描述 |
|---|---|---|---|
| [TASK_ROTARY_JOINT_FORWARD_WALK_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/tasks/forward_walk_assist_adjust_pd) | 4116 | M4L | 助力前向行走（PD 模式） |
| [TASK_ROTARY_JOINT_MARK_TIME_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/tasks/mark_time_assist_adjust_pd) | 4117 | M4L | 助力原地踏步（PD 模式） |
| [TASK_ROTARY_JOINT_FORWARD_WALK_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/tasks/forward_walk_assist_adjust_dt) | 4118 | M4L | 助力前向行走（dt 模式） |
| [TASK_ROTARY_JOINT_MARK_TIME_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/tasks/mark_time_assist_adjust_dt) | 4119 | M4L | 助力原地踏步（dt 模式） |
| [TASK_ROTARY_JOINT_FORWARD_WALK_HARMONIC_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_pd) | 4132 | M4L | 助力前向行走 谐波拟合（PD 模式；面板三档同 4131，助力系数在 `param_4`） |
| [TASK_ROTARY_JOINT_FORWARD_WALK_HARMONIC_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_dt) | 4133 | M4L | 助力前向行走 谐波拟合（dt 模式；面板三档同 4131，助力系数在 `param_4`） |
| [TASK_ROTARY_JOINT_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/tasks/forward_walk_high_lift_assist) | 4136 | M4L | 助力前向行走 高抬腿（PD 模式） |
| [TASK_ROTARY_JOINT_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/tasks/forward_walk_high_lift_assist_adjust_dt) | 4137 | M4L | 助力前向行走 高抬腿（dt 模式） |

### 膝受限步态

| 任务指令 | 任务值 (TID) | 适用机型 | 任务描述 |
|---|---|---|---|
| [TASK_ROTARY_JOINT_KNEE_RESTRICTION_FORWARD_WALK_HIGH_LIFT](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_high_lift) | 4307 | M4L | 被动前向行走 高抬腿（膝受限） |
| [TASK_ROTARY_JOINT_KNEE_RESTRICTION_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_high_lift_assist_adjust_pd) | 4308 | M4L | 助力前向行走 高抬腿（膝受限，PD 模式） |
| [TASK_ROTARY_JOINT_KNEE_RESTRICTION_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_high_lift_assist_adjust_dt) | 4309 | M4L | 助力前向行走 高抬腿（膝受限，dt 模式） |
| [TASK_ROTARY_JOINT_KNEE_RESTRICTION_FORWARD_WALK_HARMONIC_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_harmonic_assist_adjust_pd) | 4310 | M4L | 助力前向行走 谐波拟合（膝受限，PD 模式） |
| [TASK_ROTARY_JOINT_KNEE_RESTRICTION_FORWARD_WALK_HARMONIC_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_harmonic_assist_adjust_dt) | 4311 | M4L | 助力前向行走 谐波拟合（膝受限，dt 模式） |

膝受限基础任务的页面入口如下：

| 任务页 | TID | 适用机型 |
|---|---|---|
| [站立姿态控制（膝受限）](/fourier-grx-M4/docs/tasks/knee_restriction_stand_motion_control) | 4300 | M4L |
| [被动前向行走（膝受限）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_passive) | 4301 | M4L |
| [被动原地踏步（膝受限）](/fourier-grx-M4/docs/tasks/knee_restriction_mark_time_passive) | 4302 | M4L |
| [助力前向行走（膝受限，PD 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_assist_adjust_pd) | 4303 | M4L |
| [助力原地踏步（膝受限，PD 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_mark_time_assist_adjust_pd) | 4304 | M4L |
| [助力前向行走（膝受限，dt 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_assist_adjust_dt) | 4305 | M4L |
| [助力原地踏步（膝受限，dt 模式）](/fourier-grx-M4/docs/tasks/knee_restriction_mark_time_assist_adjust_dt) | 4306 | M4L |

[被动前向行走 谐波拟合（膝受限）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_harmonic) 使用 4131，不新增 TID。

### 规划器

规划器只生成并上报参考轨迹，不驱动关节。

| 任务指令 | 任务值 (TID) | 适用机型 | 任务描述 |
|---|---|---|---|
| [TASK_ROTARY_JOINT_PLANNER_FORWARD_WALK_HIGH_LIFT](/fourier-grx-M4/docs/tasks/planner) | 4410 | M4L | 被动前向行走 高抬腿规划器 |
| [TASK_ROTARY_JOINT_PLANNER_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/tasks/planner) | 4411 | M4L | 高抬腿 PD 助力规划器 |
| [TASK_ROTARY_JOINT_PLANNER_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/tasks/planner) | 4412 | M4L | 高抬腿 dt 助力规划器 |
| [TASK_ROTARY_JOINT_PLANNER_KNEE_RESTRICTION_FORWARD_WALK_HIGH_LIFT](/fourier-grx-M4/docs/tasks/planner) | 4507 | M4L | 膝受限高抬腿规划器 |
| [TASK_ROTARY_JOINT_PLANNER_KNEE_RESTRICTION_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/tasks/planner) | 4508 | M4L | 膝受限高抬腿 PD 助力规划器 |
| [TASK_ROTARY_JOINT_PLANNER_KNEE_RESTRICTION_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/tasks/planner) | 4509 | M4L | 膝受限高抬腿 dt 助力规划器 |
| [TASK_ROTARY_JOINT_PLANNER_KNEE_RESTRICTION_FORWARD_WALK_HARMONIC_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/tasks/planner) | 4510 | M4L | 膝受限谐波 PD 助力规划器 |
| [TASK_ROTARY_JOINT_PLANNER_KNEE_RESTRICTION_FORWARD_WALK_HARMONIC_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/tasks/planner) | 4511 | M4L | 膝受限谐波 dt 助力规划器 |

规划器基础族 4401–4409、4501–4506 与轨迹回放规划器 4704 的完整 TID 和执行版映射见[规划器](/fourier-grx-M4/docs/tasks/planner)。

### 轨迹回放

| 任务指令 | 任务值 (TID) | 适用机型 | 任务描述 |
|---|---|---|---|
| [TASK_ROTARY_JOINT_TRAJECTORY_PLAYBACK_PD](/fourier-grx-M4/docs/tasks/trajectory_playback) | 4700 | M4L | 关节轨迹回放（PD；播放列表） |
| [TASK_ROTARY_JOINT_TRAJECTORY_PLAYBACK_PD_FF](/fourier-grx-M4/docs/tasks/trajectory_playback) | 4701 | M4L | 关节轨迹回放 + 速度前馈（v3 PD 帧可携带；固件语义/效果待确认） |
| [TASK_ROTARY_JOINT_TRAJECTORY_PLAYBACK_ASSIST_PD](/fourier-grx-M4/docs/tasks/trajectory_playback) | 4702 | M4L | 关节轨迹回放 助力（PD 模式；`param_3` 插值 PD 增益） |
| [TASK_ROTARY_JOINT_TRAJECTORY_PLAYBACK_ASSIST_DT](/fourier-grx-M4/docs/tasks/trajectory_playback) | 4703 | M4L | 关节轨迹回放 助力（dt 模式；`param_3` 缩放回放速度） |
| [TASK_ROTARY_JOINT_PLANNER_TRAJECTORY_PLAYBACK](/fourier-grx-M4/docs/tasks/trajectory_playback) | 4704 | M4L | 轨迹回放规划器（只上报参考轨迹，不驱动关节） |

### 急停保护

| 任务指令 | 任务值 (TID) | 适用机型 | 任务描述 |
|---|---|---|---|
| [TASK_ROTARY_JOINT_HIGH_DAMPING](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping) | 4600 | M4LT2 | 急停触发时自动切换的高阻尼保护任务（kp≈0，kd=20，软制动） |

### 版本兼容性

自 `fourier-grx` v4.4.69 起，旋转关节任务按控制模式重新分族，4110–4113 由基础动作任务改为 PD + 速度前馈变体；助力（4114–4119）与校准（4120–4123）编号不变。升级旧上位机前，按 [更新日志](/fourier-grx-M4/docs/changelog) 核对 TID。

| 任务 | v4.4.68 及以前 | v4.4.69 起 |
|---|---|---|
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

> ⚠️ **4110–4113 是语义变更，不是新增**：升级后仍用 4111 调用“被动前向行走”的上位机会得到 PD + 速度前馈变体；被动前向行走请改用 **4129**。

4110 在 v4.4.69 前为旋转关节正弦波测试；当前 4110 改为正弦轨迹的 PD + 速度前馈变体。

前馈变体家族由 4 个扩充到 8 个。POSITION 变体走驱动器位置环，POSITION 帧在 v2 / v3 均携带 `velocity_ff`；PD 变体的速度分量在 P1 / T1 的 v2 fast PD 帧中被协议层丢弃，T2 的 v3 PD 帧可携带 `v_radps`，固件语义与实际效果待确认。完整分机型差异见 [训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)。

### 未展开任务与占位枚举

`TaskMenuM4L` 中还有一批已实现但未在本章展开的任务，主要用于标定内部流程和关节级调试；另有若干枚举项在当前固件中没有实现，仅作为占位保留。

| 类别 | TID | 说明 |
|---|---|---|
| 已实现、未展开 | 4100 / 4200 | 关节 PD 测试 |
| 已实现、未展开 | 4203 / 4204 / 4205 | 直线关节设零点与限位移动；4204 是 4210 自动校准的内部步骤 |
| 仅占位 | 4000、4010、4011、4101、4102、4114、4115、4201、4202 | 当前固件无实现；手柄菜单可能可见，请勿用于生产流程 |

## 机器人模块

模块是任务下的子任务单元。由于子任务之间存在互斥或组合关系，控制程序以“模块”为单位管理，而不是按普通子任务处理。

| 关系 | 行为 |
|---|---|
| 互斥模块 | 调用其中一个模块时，控制程序自动挂起其余互斥模块 |
| 组合模块 | 各模块可独立调用和切换，互不影响 |
| 运行管理 | 模块的调起、挂起和切换由控制程序执行；上位机下发 `模块值 (MID)` 并确认更新 |
| MID 稳定性 | MID 与机型绑定，可能随版本变化；模块未按预期执行时，先升级固件，并以对应任务页的模块说明为准 |

## 任务切换

不同控制方式的任务切换操作如下：

|      | 物理手柄    | 物理键盘          | 通信 User 接口                                     | 通信 Developer 接口                                                       |
|------|---------|---------------|------------------------------------------------|-----------------------------------------------------------------------|
| 任务选择 | `L1` 按键 | `up`/`down` 键 | `task.robot_task_command` 发送 `任务值 (TID)`       |                                                                       |
| 任务确认 | `L2` 双击 | `enter` 键     | `task.flag_task_command_update` 发送 1 确认更新      | `control_system.robot_control_set_task_command(TID)` 发送 `任务值 (TID)`   |
| 模块选择 | `R1` 按键 |               | `task.robot_component_command` 发送 `模块值 (MID)`  |                                                                       |
| 模块确认 | `R2` 双击 |               | `task.flag_component_command_update` 发送 1 确认更新 | `control_system.robot_control_set_task_component(MID)` 发送 `模块值 (MID)` |

### 验证

切换后，从 User API 读取 `robot_task_state`（当前 TID）和 `robot_component_state`（当前 MID），并通过 `robot_task_state_data` / `robot_component_state_data` 查看任务或模块的附加状态。字段定义见 [User 接口](/fourier-grx-M4/docs/reference/user#任务状态信息)。

### 故障处理

| 现象 | 处理 |
|---|---|
| 任务未切换 | 确认 TID 已在当前机型注册，并核对固件版本与 TID 语义；v4.4.69 前后的编号差异见[版本兼容性](#版本兼容性)。注册与切换流程见[任务生命周期与切换](/fourier-grx-M4/docs/reference/task_lifecycle)。 |
| 模块未执行 | 核对 MID 与当前机型、固件版本；以对应任务页的模块说明为准；必要时升级固件。 |
| 任务提前退出 | 查看对应任务页的力矩、速度、位置保护说明，以及 `robot_task_state_data` 中的状态字段。 |

## 相关文档

- [User 接口](/fourier-grx-M4/docs/reference/user)：`task/client 接口协议 (指令信息)` 与 `task/server 接口协议 (状态信息)` 中的任务/模块指令与状态字段。
- [任务生命周期与切换](/fourier-grx-M4/docs/reference/task_lifecycle)：任务注册、切换顺序、回调生命周期和安全覆盖。
- [训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)：执行器协议、控制周期与任务/前馈支持情况。
- [更新日志](/fourier-grx-M4/docs/changelog)：TID 变更记录。
- [步态生成算法对比](/fourier-grx-M4/docs/tasks/gait_generation_algorithms)：VHIP、FHIP、DSP、高抬腿 DSP 与谐波系数方案。
