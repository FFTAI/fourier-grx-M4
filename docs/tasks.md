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

本页汇总 M4L 机器人的任务指令（TID）、内部组件结构与任务切换方式，供上位机开发、调试和系统集成人员查阅。

> ⚠️ **注意**：手柄任务选择会遍历当前机型注册的任务表，因此本章未展开的任务仍可能被选中；它们可能处于开发中、部分废弃或仅作内部/调试用途。使用手柄操作时，只选择本章 [任务描述](/fourier-grx-M4/docs/tasks) 中列出的任务。

## 任务指令

任务指令由枚举类定义：M4L 机型任务使用 `fourier_grx.task.menu.TaskMenuM4L`，通用执行器指令使用 `fourier_grx.task.menu.TaskMenuRobotReal`（注册在 `RobotName.Base`，M4L 机型通过基类初始化获得）。User SDK 还提供 `fourier_grx.sdk.user.TaskCommand`（`GRXTaskCommand` 的别名），它只是少部分常用常量的映射（如 `TASK_SERVO_ON`、`TASK_SERVO_OFF`、`TASK_SERVO_REBOOT`、`TASK_CLEAR_FAULT`、`TASK_READY_STATE`、`TASK_WALK` 等），不包含全部 M4L 任务编号；M4L 任务请直接使用 `TaskMenuM4L` 或下表中的数值。示例：

```python
import fourier_grx.sdk.user as fourier_grx

fourier_grx.TaskCommand.TASK_SERVO_ON
```

`TASK_*` 的具体数值可能随版本变化，**以机器人实际上报的任务状态和对应版本说明为准**。

### 基础与站立控制

| 任务指令 | 任务值 (TID) | 适用机型 | 任务描述 |
|---|---|---|---|
| [TASK_CLEAR_FAULT](/fourier-grx-M4/docs/tasks/clear_fault) | 34 | All | 清除全部执行器错误状态 |
| [TASK_SERVO_ON](/fourier-grx-M4/docs/tasks/servo_on) | 35 | All | 全部执行器上电使能 |
| [TASK_SERVO_OFF](/fourier-grx-M4/docs/tasks/servo_off) | 36 | All | 全部执行器下电失能 |
| [TASK_SERVO_REBOOT](/fourier-grx-M4/docs/tasks/servo_reboot) | 41 | All | 全部执行器重启并重新加载配置 |
| [TASK_STAND_CONTROL](/fourier-grx-M4/docs/tasks/stand_motion_control) | 4020 | M4L | 缓慢移动四个旋转关节，恢复到站立姿态 |

`All` 表示注册在 `RobotName.Base` 的通用 `TaskMenuRobotReal` 指令，在 M4L 各机型可用；表中 `M4L` 表示在 M4LP1 / M4LT1 / M4LT2 注册（部分任务还注册到 `M4LZenoh` 仿真后端）；`M4LT2` 仅在该机型注册。34 / 35 / 36 / 41 这组通用任务激活时只清除 `flag_task_finish`，不写入 `task.flag_task_start` / `flag_task_finish`；它们会在数个控制周期后自动切回 `TASK_IDLE`。

通用任务表中的设置零点（TID 999）在 `TaskMenuM4L` 中没有实现；通用 `TaskMenuRobotReal` 的 `TASK_SET_HOME`（32）在 M4L 的 FSA 执行器上也没有对应的控制模式映射。M4L 使用 4103、4120、4210 三个专项校准任务，见[设置零点（全部关节）](/fourier-grx-M4/docs/tasks/set_home)。

### 旋转关节校准

| 任务指令 | 任务值 (TID) | 适用机型 | 任务描述 |
|---|---|---|---|
| [TASK_ROTARY_JOINT_SET_HOME](/fourier-grx-M4/docs/tasks/set_home_rotary_joint) | 4103 | M4L | 将当前旋转关节位置设为执行器层零点（含执行器重启） |
| TASK_ROTARY_JOINT_BORDER_AND_RETURN | 4104 | M4L | 旋转关节边界检测：驱动至机械限位后退回安全位置（可独立运行，也是 4120 的第一步） |
| TASK_ROTARY_JOINT_SET_HOME_POSITION | 4105 | M4L（仅内部组件） | 采样约 1 s 均值后将当前位置写为应用层零点；未单独注册为任务，仅作为 4120 / 4121–4123 的内部 SetHome 步骤，直接下发 4105 会被拒绝 |
| TASK_ROTARY_JOINT_MOVE_BACK | 4106 | M4L | 旋转关节回退至安全位置（仅有枚举定义，当前固件无对应任务实现） |
| [TASK_ROTARY_JOINT_AUTO_CALIBRATE](/fourier-grx-M4/docs/tasks/rotary_joint_auto_calibrate) | 4120 | M4L | 旋转关节自动校准（边界检测 → 下电 → 设零点） |
| [TASK_ROTARY_JOINT_MANUAL_CALIBRATE](/fourier-grx-M4/docs/tasks/rotary_joint_manual_calibrate) | 4121 | M4L | 四个旋转关节手动校准（全部 8 个执行器下电 → 人工摆位 → 旋转关节设零点） |
| [TASK_ROTARY_JOINT_MANUAL_CALIBRATE_LEFT_LEG](/fourier-grx-M4/docs/tasks/rotary_joint_manual_calibrate) | 4122 | M4L | 仅对左腿旋转执行器下发 `SERVO_OFF` 并校准左腿旋转关节；任务激活时仍对全部执行器下发 `SERVO_ON`，右腿可能输出力矩 |
| [TASK_ROTARY_JOINT_MANUAL_CALIBRATE_RIGHT_LEG](/fourier-grx-M4/docs/tasks/rotary_joint_manual_calibrate) | 4123 | M4L | 仅对右腿旋转执行器下发 `SERVO_OFF` 并校准右腿旋转关节；任务激活时仍对全部执行器下发 `SERVO_ON`，左腿可能输出力矩 |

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

### 正弦轨迹与前馈变体

前馈变体的轨迹与面板参数沿用各自父任务；POSITION 变体走执行器位置环并携带 `velocity_ff`，PD 变体在应用层叠加速度前馈（P1 / T1 的 v2 PD 帧无速度字段，前馈在协议层被丢弃；T2 的 v3 PD 帧可携带）。详见[版本兼容性](#版本兼容性)与[训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)。

| 任务指令 | 任务值 (TID) | 适用机型 | 任务描述 |
|---|---|---|---|
| TASK_ROTARY_JOINT_SIN_WAVE | 4128 | M4L | 旋转关节正弦波测试（正弦轨迹；PD） |
| TASK_ROTARY_JOINT_SIN_WAVE_PD_FF | 4110 | M4L | 正弦轨迹 · PD + 速度前馈 |
| TASK_ROTARY_JOINT_SIN_WAVE_POSITION_FF | 4124 | M4L | 正弦轨迹 · POSITION + 速度前馈 |
| TASK_ROTARY_JOINT_FORWARD_WALK_PD_FF | 4111 | M4L | 被动前向行走 · PD + 速度前馈（轨迹/参数同 4129） |
| TASK_ROTARY_JOINT_FORWARD_WALK_POSITION_FF | 4125 | M4L | 被动前向行走 · POSITION + 速度前馈（轨迹/参数同 4129） |
| TASK_ROTARY_JOINT_MARK_TIME_PD_FF | 4112 | M4L | 被动原地踏步 · PD + 速度前馈（轨迹/参数同 4130） |
| TASK_ROTARY_JOINT_MARK_TIME_POSITION_FF | 4126 | M4L | 被动原地踏步 · POSITION + 速度前馈（轨迹/参数同 4130） |
| TASK_ROTARY_JOINT_FORWARD_WALK_HARMONIC_PD_FF | 4113 | M4L | 被动前向行走 谐波拟合 · PD + 速度前馈（轨迹/参数同 4131） |
| TASK_ROTARY_JOINT_FORWARD_WALK_HARMONIC_POSITION_FF | 4127 | M4L | 被动前向行走 谐波拟合 · POSITION + 速度前馈（轨迹/参数同 4131） |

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

自 `fourier-grx` v4.4.69 起，旋转关节任务按控制模式重新分族，4110–4113 由基础动作任务改为 PD + 速度前馈变体；已实现的助力 4116–4119（4114 / 4115 为占位枚举）与校准（4120–4123）编号不变。升级旧上位机前，按 [更新日志](/fourier-grx-M4/docs/changelog) 核对 TID。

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

除本章表格列出的任务外，注册表中还有以下已实现但未展开的任务，以及仅有枚举的占位项：

| 类别 | TID | 说明 |
|---|---|---|
| 已实现、未展开 | 4100 / 4200 | 旋转 / 直线关节 PD 测试 |
| 已实现、未展开 | 4203 / 4204 / 4205 | 直线关节设零点与限位移动；4204 和 4203 也分别作为 4210 自动校准的 MoveMax 与 SetHome 内部步骤 |
| 已实现、仅内部组件 | 4105 | `TaskM4LRotaryJointSetHomePosition` 未注册为独立任务，只作为 4120 / 4121–4123 的内部 SetHome 组件；直接下发 4105 会被 `set_task_command` 拒绝 |
| 已实现、未展开（别名） | 960 / 965 | `TaskMenuGRX` 应用端别名：960 复用 4020 站立，965 复用 4129 被动前向行走（注册到 M4L 各机型） |
| 仅占位 | 4000、4010、4011、4101、4102、4106、4114、4115、4201、4202 | `TaskMenuM4L` 枚举有定义但当前无任务实现；下发不会切换任务，请勿用于生产流程 |

`RobotName.Base` 还注册了 `TaskMenuRobotReal` 的 31（`TASK_FIND_HOME`）、32（`TASK_SET_HOME`）、33（`TASK_CLEAR_ALARM`）、37（`TASK_PAUSE_MOTION`）、42（`TASK_SERVO_ZERO`）、44（`TASK_FIX_POSITION`）、45（`TASK_WAIT`）等未展开任务；其中 `TASK_SET_HOME` / `TASK_FIND_HOME` 在 FSA 执行器控制模式映射中没有对应项，不能作为 M4L 校准入口。`TaskMenuGRX.TASK_SET_HOME`（999）以及 `TaskMenuGRX` 中未在 M4L 注册的任务同样不可用。

## 机器人模块

任务下的子任务单元在代码中称为 `task_component`（组件/模块）。当前 M4L 中只有组合校准任务声明了组件：

- 4210：内部依次运行 4204（MoveMax）、36（ServoOff）、4203（SetHome）；
- 4120：内部依次运行 4104（BorderAndReturn）、36（ServoOff）、4105（SetHomePosition）；
- 4121–4123：内部依次运行 36（ServoOff）与 4105（SetHomePosition）；4121 的 ServoOff 覆盖全部 8 个执行器，4122 / 4123 仅目标腿旋转执行器。

组件由父任务自己的状态机依次推进，不需要上位机选择或确认；任务切换时会清空当前组件表。控制程序也会把这些组件注册到 FSM 组件表（共享父任务 `task_component` 的同一批对象），使手柄 `R1` / `R2` 和 `task.robot_component_command` 等接口更新 FSM 的 `component_execute`，并调用 `_handle_task_model_stage_update` 把所选组件的 `task_model.stage` 重置为 `STAGE_INIT`。父任务逻辑不读取 `component_execute`，且没有写入 `flag_component_start` / `flag_component_in_process` / `flag_component_finish` 或 `robot_component_state`。因此不要在 4210 / 4120 / 4121–4123 等组合校准任务运行期间发送组件指令，否则可能把当前内部步骤（如 4204 / 4105）重置为 `INIT`，导致重新开始或清空采样；实际操作请直接下发任务 TID，并按各任务页核对任务状态与标志。

## 任务切换

不同控制方式的任务切换操作如下：

|      | 物理手柄    | 物理键盘          | 通信 User 接口                                     | 通信 Developer 接口                                                       |
|------|---------|---------------|------------------------------------------------|-----------------------------------------------------------------------|
| 任务选择 | `L1` 按键 | `up`/`down` 键 | `task.robot_task_command` 发送 `任务值 (TID)`       |                                                                       |
| 任务确认 | `L2` 双击 | `enter` 键     | `task.flag_task_command_update` 发送 1 确认更新      | `control_system.robot_control_set_task_command(TID)` 发送 `任务值 (TID)`   |
| 模块选择 | `R1` 按键 |               | `task.robot_component_command` 发送 `模块值 (MID)`  |                                                                       |
| 模块确认 | `R2` 双击 |               | `task.flag_component_command_update` 发送 1 确认更新 | `control_system.robot_control_set_task_component(MID)` 发送 `模块值 (MID)` |

> 模块选择/确认（手柄 `R1` / `R2` 或上述接口）会更新 FSM 的 `component_execute`，并把所选组件的 `task_model.stage` 重置为 `STAGE_INIT`；当前 M4L 组合任务由父任务状态机自动推进，不读取外部组件选择，运行组合校准（4210 / 4120 / 4121–4123）期间请勿发送模块指令，见[机器人模块](#机器人模块)。键盘任务确认（`enter`）为单击触发，手柄 `L2` / `R2` 需在 0.3 s 内双击。

### 验证

切换后，从 User API 读取 `robot_task_state`（当前 TID；控制程序由 `task_execute` 每通信周期更新），`flag_task_running` 在当前为普通任务时为 SET、回到 `TASK_IDLE` 后为 CLEAR。`flag_task_start` / `flag_task_finish` 由各任务自行写入（如 4020、4120、4129、4210 等；通用执行器任务 34 / 35 / 36 / 41 不写入），具体语义以对应任务页为准。`robot_task_state_data` 当前仅轨迹回放任务（4700–4704）写入播放列表与错误字段，其他任务为空；`robot_component_state` / `robot_component_state_data` 当前未由控制程序写入，不能用于确认模块状态。字段定义见 [User 接口](/fourier-grx-M4/docs/reference/user#任务状态信息)。

### 故障处理

| 现象 | 处理 |
|---|---|
| 任务未切换 | 确认 TID 已在当前机型注册，并核对固件版本与 TID 语义；v4.4.69 前后的编号差异见[版本兼容性](#版本兼容性)。注册与切换流程见[任务生命周期与切换](/fourier-grx-M4/docs/reference/task_lifecycle)。 |
| 模块未执行 | 外部模块指令不驱动 M4L 任务流程，但会把所选组件的 `task_model.stage` 重置为 `STAGE_INIT`（例如运行 4210 / 4120 / 4121–4123 时发送组件指令会重置 4204 / 4105 等内部步骤）；请直接下发任务 TID，组合校准运行期间不要发送模块指令，详见对应任务页。 |
| 任务提前退出 | 查看对应任务页的力矩、速度、位置保护说明，以及 `robot_task_state_data` 中的状态字段。 |

## 相关文档

- [User 接口](/fourier-grx-M4/docs/reference/user)：`task/client 接口协议 (指令信息)` 与 `task/server 接口协议 (状态信息)` 中的任务/模块指令与状态字段。
- [任务生命周期与切换](/fourier-grx-M4/docs/reference/task_lifecycle)：任务注册、切换顺序、回调生命周期和安全覆盖。
- [训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)：执行器协议、控制周期与任务/前馈支持情况。
- [更新日志](/fourier-grx-M4/docs/changelog)：TID 变更记录。
- [步态生成算法对比](/fourier-grx-M4/docs/tasks/gait_generation_algorithms)：VHIP、FHIP、DSP、高抬腿 DSP 与谐波系数方案。
