---
layout: default
title: Task Description
nav_order: 4
has_children: true
has_toc: true
nav_exclude: true
---

# Task Description

* TOC
{:toc}

This page lists the M4L task commands (TIDs), internal component structure, and task-switching methods for host-application developers, integrators, and test engineers.

> ⚠️ **Note**: Gamepad task selection iterates the task table registered for the current model, so tasks not expanded in this chapter can still be selected; they may be under development, partially deprecated, or internal/debug-only. When operating the robot with a gamepad, select only the tasks documented in [Task Description](/fourier-grx-M4/docs/en/tasks).

## Task Commands

Task commands are defined by enum classes: M4L model tasks use `fourier_grx.task.menu.TaskMenuM4L`, and generic actuator commands use `fourier_grx.task.menu.TaskMenuRobotReal` (registered under `RobotName.Base` and available on M4L models through base-class initialization). The User SDK also provides `fourier_grx.sdk.user.TaskCommand` (an alias of `GRXTaskCommand`), which only maps a few common constants (such as `TASK_SERVO_ON`, `TASK_SERVO_OFF`, `TASK_SERVO_REBOOT`, `TASK_CLEAR_FAULT`, `TASK_READY_STATE`, `TASK_WALK`) and does not contain every M4L TID; use `TaskMenuM4L` or the numeric values in the tables below for M4L tasks. Example:

```python
import fourier_grx.sdk.user as fourier_grx

fourier_grx.TaskCommand.TASK_SERVO_ON
```

The concrete `TASK_*` values may change between versions; **use the task state reported by the robot and the corresponding version documentation as authoritative**.

### Basic and Standing Control

| Task Command | Task Value (TID) | Applicable Models | Task Description |
|---|---|---|---|
| [TASK_CLEAR_FAULT](/fourier-grx-M4/docs/en/tasks/clear_fault) | 34 | All | Clear actuator error states on all actuators |
| [TASK_SERVO_ON](/fourier-grx-M4/docs/en/tasks/servo_on) | 35 | All | Enable all actuators |
| [TASK_SERVO_OFF](/fourier-grx-M4/docs/en/tasks/servo_off) | 36 | All | Disable all actuators |
| [TASK_SERVO_REBOOT](/fourier-grx-M4/docs/en/tasks/servo_reboot) | 41 | All | Reboot all actuators and reload configuration |
| [TASK_STAND_CONTROL](/fourier-grx-M4/docs/en/tasks/stand_motion_control) | 4020 | M4L | Move the four rotary joints slowly to the standing posture |

`All` indicates generic `TaskMenuRobotReal` commands registered under `RobotName.Base` and available on all M4L models; `M4L` means registered on M4LP1 / M4LT1 / M4LT2 (some tasks are also registered on the `M4LZenoh` simulation backend); `M4LT2` is registered only on that model. The generic tasks 34 / 35 / 36 / 41 only clear `flag_task_finish` on activation and do not write `task.flag_task_start` / `flag_task_finish`; they return to `TASK_IDLE` within a few control cycles.

The generic set-home task (TID 999) is not implemented in `TaskMenuM4L`; the generic `TaskMenuRobotReal` `TASK_SET_HOME` (32) also has no corresponding control-mode mapping for the FSA actuators used by M4L. M4L uses the dedicated calibration tasks 4103, 4120, and 4210. See [Set Home (All Joints)](/fourier-grx-M4/docs/en/tasks/set_home).

### Rotary-Joint Calibration

| Task Command | Task Value (TID) | Applicable Models | Task Description |
|---|---|---|---|
| [TASK_ROTARY_JOINT_SET_HOME](/fourier-grx-M4/docs/en/tasks/set_home_rotary_joint) | 4103 | M4L | Set the current rotary-joint position as the actuator-level zero (includes an actuator reboot) |
| TASK_ROTARY_JOINT_BORDER_AND_RETURN | 4104 | M4L | Rotary-joint boundary detection: drive to the mechanical limit and return to a safe position (runnable standalone and also step 1 of 4120) |
| TASK_ROTARY_JOINT_SET_HOME_POSITION | 4105 | M4L (internal component only) | Sample for about 1 s, average, and write the current position as the application-layer zero; not registered as a standalone task and only used as the internal SetHome step of 4120 / 4121–4123, so sending 4105 directly is rejected |
| TASK_ROTARY_JOINT_MOVE_BACK | 4106 | M4L | Return rotary joints to a safe position (enum definition only; no task implementation in the current firmware) |
| [TASK_ROTARY_JOINT_AUTO_CALIBRATE](/fourier-grx-M4/docs/en/tasks/rotary_joint_auto_calibrate) | 4120 | M4L | Automatic rotary-joint calibration (boundary detection → power off → set zero) |
| [TASK_ROTARY_JOINT_MANUAL_CALIBRATE](/fourier-grx-M4/docs/en/tasks/rotary_joint_manual_calibrate) | 4121 | M4L | Manual calibration of the four rotary joints (all 8 actuators powered off → manual positioning → set rotary zero) |
| [TASK_ROTARY_JOINT_MANUAL_CALIBRATE_LEFT_LEG](/fourier-grx-M4/docs/en/tasks/rotary_joint_manual_calibrate) | 4122 | M4L | Sends `SERVO_OFF` only to the left-leg rotary actuators and calibrates the left-leg rotary joints; activation still sends `SERVO_ON` to all actuators, so the right leg may exert torque |
| [TASK_ROTARY_JOINT_MANUAL_CALIBRATE_RIGHT_LEG](/fourier-grx-M4/docs/en/tasks/rotary_joint_manual_calibrate) | 4123 | M4L | Sends `SERVO_OFF` only to the right-leg rotary actuators and calibrates the right-leg rotary joints; activation still sends `SERVO_ON` to all actuators, so the left leg may exert torque |

### Prismatic Joint (Leg Length)

| Task Command | Task Value (TID) | Applicable Models | Task Description |
|---|---|---|---|
| [TASK_PRISMATIC_JOINT_MOVE_LENGTH](/fourier-grx-M4/docs/en/tasks/move_length_prismatic_joint) | 4206 | M4L | Leg-length adjustment (absolute position command) |
| [TASK_PRISMATIC_JOINT_MOVE_OFFSET](/fourier-grx-M4/docs/en/tasks/move_offset_prismatic_joint) | 4207 | M4L | Relative leg-length adjustment (offset from the current position; no re-calibration required) |
| [TASK_PRISMATIC_JOINT_AUTO_CALIBRATE](/fourier-grx-M4/docs/en/tasks/calibrate_home_prismatic_joint) | 4210 | M4L | Automatic prismatic-joint calibration (run first after power-on) |

### Passive Gait

| Task Command | Task Value (TID) | Applicable Models | Task Description |
|---|---|---|---|
| [TASK_ROTARY_JOINT_FORWARD_WALK](/fourier-grx-M4/docs/en/tasks/forward_walk_passive) | 4129 | M4L | Passive forward walking |
| [TASK_ROTARY_JOINT_MARK_TIME](/fourier-grx-M4/docs/en/tasks/mark_time_passive) | 4130 | M4L | Passive marching in place |
| [TASK_ROTARY_JOINT_FORWARD_WALK_HARMONIC](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic) | 4131 | M4L | Passive forward walking with harmonic fitting (replays stored gait curves; amplitude / knee-restriction / cadence levels) |
| [TASK_ROTARY_JOINT_FORWARD_WALK_HIGH_LIFT](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift) | 4134 | M4L | Passive forward walking with high lift (`param_3` sets the target lift peak in cm) |
| [TASK_ROTARY_JOINT_FORWARD_WALK_HIGH_LIFT_PD_FF](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift) | 4135 | M4L | Passive forward walking with high lift + velocity feedforward |

### Sinusoidal Trajectory and Feedforward Variants

Feedforward variants reuse the trajectory and panel parameters of their parent task. POSITION variants run the actuator position loop and carry `velocity_ff`; PD variants add velocity feedforward in the application layer (the P1 / T1 v2 PD frame has no velocity field, so the feedforward is dropped at the protocol layer; T2's v3 PD frame can carry it). See [Version Compatibility](#version-compatibility) and [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters).

| Task Command | Task Value (TID) | Applicable Models | Task Description |
|---|---|---|---|
| TASK_ROTARY_JOINT_SIN_WAVE | 4128 | M4L | Rotary-joint sine-wave test (sinusoidal trajectory; PD) |
| TASK_ROTARY_JOINT_SIN_WAVE_PD_FF | 4110 | M4L | Sinusoidal trajectory · PD + velocity feedforward |
| TASK_ROTARY_JOINT_SIN_WAVE_POSITION_FF | 4124 | M4L | Sinusoidal trajectory · POSITION + velocity feedforward |
| TASK_ROTARY_JOINT_FORWARD_WALK_PD_FF | 4111 | M4L | Passive forward walking · PD + velocity feedforward (trajectory/parameters same as 4129) |
| TASK_ROTARY_JOINT_FORWARD_WALK_POSITION_FF | 4125 | M4L | Passive forward walking · POSITION + velocity feedforward (trajectory/parameters same as 4129) |
| TASK_ROTARY_JOINT_MARK_TIME_PD_FF | 4112 | M4L | Passive marching in place · PD + velocity feedforward (trajectory/parameters same as 4130) |
| TASK_ROTARY_JOINT_MARK_TIME_POSITION_FF | 4126 | M4L | Passive marching in place · POSITION + velocity feedforward (trajectory/parameters same as 4130) |
| TASK_ROTARY_JOINT_FORWARD_WALK_HARMONIC_PD_FF | 4113 | M4L | Passive forward walking with harmonic fitting · PD + velocity feedforward (trajectory/parameters same as 4131) |
| TASK_ROTARY_JOINT_FORWARD_WALK_HARMONIC_POSITION_FF | 4127 | M4L | Passive forward walking with harmonic fitting · POSITION + velocity feedforward (trajectory/parameters same as 4131) |

### Assisted Gait

| Task Command | Task Value (TID) | Applicable Models | Task Description |
|---|---|---|---|
| [TASK_ROTARY_JOINT_FORWARD_WALK_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_pd) | 4116 | M4L | Assisted forward walking (PD mode) |
| [TASK_ROTARY_JOINT_MARK_TIME_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_pd) | 4117 | M4L | Assisted marching in place (PD mode) |
| [TASK_ROTARY_JOINT_FORWARD_WALK_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_dt) | 4118 | M4L | Assisted forward walking (dt mode) |
| [TASK_ROTARY_JOINT_MARK_TIME_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_dt) | 4119 | M4L | Assisted marching in place (dt mode) |
| [TASK_ROTARY_JOINT_FORWARD_WALK_HARMONIC_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_pd) | 4132 | M4L | Assisted forward walking with harmonic fitting (PD mode; same three panel levels as 4131, assist ratio in `param_4`) |
| [TASK_ROTARY_JOINT_FORWARD_WALK_HARMONIC_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_dt) | 4133 | M4L | Assisted forward walking with harmonic fitting (dt mode; same three panel levels as 4131, assist ratio in `param_4`) |
| [TASK_ROTARY_JOINT_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift_assist) | 4136 | M4L | Assisted forward walking with high lift (PD mode) |
| [TASK_ROTARY_JOINT_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift_assist_adjust_dt) | 4137 | M4L | Assisted forward walking with high lift (dt mode) |

### Knee-Restricted Gait

| Task Command | Task Value (TID) | Applicable Models | Task Description |
|---|---|---|---|
| [TASK_ROTARY_JOINT_KNEE_RESTRICTION_FORWARD_WALK_HIGH_LIFT](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_high_lift) | 4307 | M4L | Passive forward walking with high lift (knee restriction) |
| [TASK_ROTARY_JOINT_KNEE_RESTRICTION_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_high_lift_assist_adjust_pd) | 4308 | M4L | Assisted forward walking with high lift (knee restriction, PD mode) |
| [TASK_ROTARY_JOINT_KNEE_RESTRICTION_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_high_lift_assist_adjust_dt) | 4309 | M4L | Assisted forward walking with high lift (knee restriction, dt mode) |
| [TASK_ROTARY_JOINT_KNEE_RESTRICTION_FORWARD_WALK_HARMONIC_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_harmonic_assist_adjust_pd) | 4310 | M4L | Assisted forward walking with harmonic fitting (knee restriction, PD mode) |
| [TASK_ROTARY_JOINT_KNEE_RESTRICTION_FORWARD_WALK_HARMONIC_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_harmonic_assist_adjust_dt) | 4311 | M4L | Assisted forward walking with harmonic fitting (knee restriction, dt mode) |

The knee-restriction base tasks have the following page entries:

| Task Page | TID | Applicable Models |
|---|---|---|
| [Standing Posture Control (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_stand_motion_control) | 4300 | M4L |
| [Passive Forward Walking (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_passive) | 4301 | M4L |
| [Passive Marching in Place (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_mark_time_passive) | 4302 | M4L |
| [Assisted Forward Walking (Knee Restriction, PD Mode)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_assist_adjust_pd) | 4303 | M4L |
| [Assisted Marching in Place (Knee Restriction, PD Mode)](/fourier-grx-M4/docs/en/tasks/knee_restriction_mark_time_assist_adjust_pd) | 4304 | M4L |
| [Assisted Forward Walking (Knee Restriction, dt Mode)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_assist_adjust_dt) | 4305 | M4L |
| [Assisted Marching in Place (Knee Restriction, dt Mode)](/fourier-grx-M4/docs/en/tasks/knee_restriction_mark_time_assist_adjust_dt) | 4306 | M4L |

[Passive Forward Walking – Harmonic Fitting (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_harmonic) uses 4131 and adds no TID.

### Planner

Planner tasks generate and publish reference trajectories only; they do not drive the joints.

| Task Command | Task Value (TID) | Applicable Models | Task Description |
|---|---|---|---|
| [TASK_ROTARY_JOINT_PLANNER_FORWARD_WALK_HIGH_LIFT](/fourier-grx-M4/docs/en/tasks/planner) | 4410 | M4L | Passive forward walking – high-lift Planner |
| [TASK_ROTARY_JOINT_PLANNER_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/en/tasks/planner) | 4411 | M4L | High-lift PD assist Planner |
| [TASK_ROTARY_JOINT_PLANNER_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/en/tasks/planner) | 4412 | M4L | High-lift dt assist Planner |
| [TASK_ROTARY_JOINT_PLANNER_KNEE_RESTRICTION_FORWARD_WALK_HIGH_LIFT](/fourier-grx-M4/docs/en/tasks/planner) | 4507 | M4L | Knee-restricted high-lift Planner |
| [TASK_ROTARY_JOINT_PLANNER_KNEE_RESTRICTION_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/en/tasks/planner) | 4508 | M4L | Knee-restricted high-lift PD assist Planner |
| [TASK_ROTARY_JOINT_PLANNER_KNEE_RESTRICTION_FORWARD_WALK_HIGH_LIFT_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/en/tasks/planner) | 4509 | M4L | Knee-restricted high-lift dt assist Planner |
| [TASK_ROTARY_JOINT_PLANNER_KNEE_RESTRICTION_FORWARD_WALK_HARMONIC_ASSIST_ADJUST_PD](/fourier-grx-M4/docs/en/tasks/planner) | 4510 | M4L | Knee-restricted harmonic PD assist Planner |
| [TASK_ROTARY_JOINT_PLANNER_KNEE_RESTRICTION_FORWARD_WALK_HARMONIC_ASSIST_ADJUST_DT](/fourier-grx-M4/docs/en/tasks/planner) | 4511 | M4L | Knee-restricted harmonic dt assist Planner |

The complete TID and executing-task mapping for the base Planner families 4401–4409 and 4501–4506, plus trajectory-playback Planner 4704, is on the [Planner](/fourier-grx-M4/docs/en/tasks/planner) page.

### Trajectory Playback

| Task Command | Task Value (TID) | Applicable Models | Task Description |
|---|---|---|---|
| [TASK_ROTARY_JOINT_TRAJECTORY_PLAYBACK_PD](/fourier-grx-M4/docs/en/tasks/trajectory_playback) | 4700 | M4L | Joint trajectory playback (PD; playlist) |
| [TASK_ROTARY_JOINT_TRAJECTORY_PLAYBACK_PD_FF](/fourier-grx-M4/docs/en/tasks/trajectory_playback) | 4701 | M4L | Joint trajectory playback + velocity feedforward (v3 PD frame can carry it; firmware semantics/effect pending confirmation) |
| [TASK_ROTARY_JOINT_TRAJECTORY_PLAYBACK_ASSIST_PD](/fourier-grx-M4/docs/en/tasks/trajectory_playback) | 4702 | M4L | Joint trajectory playback, assist (PD mode; `param_3` interpolates PD gains) |
| [TASK_ROTARY_JOINT_TRAJECTORY_PLAYBACK_ASSIST_DT](/fourier-grx-M4/docs/en/tasks/trajectory_playback) | 4703 | M4L | Joint trajectory playback, assist (dt mode; `param_3` scales playback speed) |
| [TASK_ROTARY_JOINT_PLANNER_TRAJECTORY_PLAYBACK](/fourier-grx-M4/docs/en/tasks/trajectory_playback) | 4704 | M4L | Trajectory playback Planner (reference only, no joint output) |

### Emergency Protection

| Task Command | Task Value (TID) | Applicable Models | Task Description |
|---|---|---|---|
| [TASK_ROTARY_JOINT_HIGH_DAMPING](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping) | 4600 | M4LT2 | High-damping protection task selected automatically on emergency stop (kp≈0, kd=20, soft braking) |

### Version Compatibility

From `fourier-grx` v4.4.69, rotary-joint tasks are grouped by control mode; 4110–4113 changed from the basic motion tasks to PD + velocity-feedforward variants. Implemented assist tasks 4116–4119 (4114 / 4115 are placeholder enums) and calibration tasks (4120–4123) keep their TIDs. Before upgrading an existing host, check the [changelog](/fourier-grx-M4/docs/en/changelog) for the TID mapping.

| Task | v4.4.68 and earlier | v4.4.69 onwards |
|---|---|---|
| Sinusoidal trajectory | 4110 | **4128** |
| Passive forward walking | 4111 | **4129** |
| Passive marching in place | 4112 | **4130** |
| Passive forward walking – harmonic fitting | 4113 | **4131** |
| Passive forward walking · POSITION + velocity feedforward | 4124 | **4125** |
| Passive marching in place · POSITION + velocity feedforward | 4125 | **4126** |
| Passive forward walking · PD + velocity feedforward | 4126 | **4111** |
| Passive marching in place · PD + velocity feedforward | 4127 | **4112** |
| Sinusoidal trajectory · POSITION + velocity feedforward | none (new) | **4124** |
| Sinusoidal trajectory · PD + velocity feedforward | none (new) | **4110** |
| Passive forward walking – harmonic fitting · POSITION + velocity feedforward | none (new) | **4127** |
| Passive forward walking – harmonic fitting · PD + velocity feedforward | none (new) | **4113** |

> ⚠️ **4110–4113 are redefinitions, not additions**: a host that still calls 4111 for passive forward walking receives the PD + velocity-feedforward variant; use **4129** for passive forward walking.

Before v4.4.69, 4110 was the rotary-joint sine-wave test; it is now the PD + velocity-feedforward variant of the sinusoidal trajectory.

The feedforward family grows from four tasks to eight. POSITION variants run the actuator position loop and carry `velocity_ff` in both v2 and v3 position frames. For PD variants, the velocity component is dropped at the protocol layer on P1 / T1 because the v2 fast PD frame has no velocity field; T2's v3 PD frame can carry `v_radps`, but the firmware semantics and actual effect remain to be confirmed. See [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters) for the full per-model matrix.

### Implemented but Not Expanded, and Placeholder Enums

In addition to the tasks listed in this chapter, the registry contains the following implemented but unexpanded tasks and placeholder-only enum entries:

| Category | TIDs | Notes |
|---|---|---|
| Implemented, not expanded | 4100 / 4200 | Rotary / prismatic joint PD test |
| Implemented, not expanded | 4203 / 4204 / 4205 | Prismatic-joint set-home and end-limit moves; 4204 and 4203 also serve as the internal MoveMax and SetHome steps of the 4210 auto calibration |
| Implemented, internal component only | 4105 | `TaskM4LRotaryJointSetHomePosition` is not registered as a standalone task and only runs as the internal SetHome component of 4120 / 4121–4123; sending 4105 directly is rejected by `set_task_command` |
| Implemented, not expanded (aliases) | 960 / 965 | `TaskMenuGRX` application aliases: 960 reuses the 4020 stand task and 965 reuses the 4129 passive forward-walk task (registered on all M4L models) |
| Placeholder only | 4000, 4010, 4011, 4101, 4102, 4106, 4114, 4115, 4201, 4202 | Enum entries in `TaskMenuM4L` with no task implementation; sending them does not switch tasks — do not use in production workflows |

`RobotName.Base` also registers the unexpanded `TaskMenuRobotReal` tasks 31 (`TASK_FIND_HOME`), 32 (`TASK_SET_HOME`), 33 (`TASK_CLEAR_ALARM`), 37 (`TASK_PAUSE_MOTION`), 42 (`TASK_SERVO_ZERO`), 44 (`TASK_FIX_POSITION`), and 45 (`TASK_WAIT`); `TASK_SET_HOME` / `TASK_FIND_HOME` have no corresponding entries in the FSA actuator control-mode mapping and cannot be used as M4L calibration entry points. `TaskMenuGRX.TASK_SET_HOME` (999) and other `TaskMenuGRX` tasks not registered on M4L are likewise unavailable.

## Robot Modules

Sub-task units within a task are called `task_component` (components/modules) in code. In the current M4L implementation only the composite calibration tasks declare components:

- 4210: internally runs 4204 (MoveMax), 36 (ServoOff), and 4203 (SetHome) in order;
- 4120: internally runs 4104 (BorderAndReturn), 36 (ServoOff), and 4105 (SetHomePosition) in order;
- 4121–4123: internally run 36 (ServoOff) and 4105 (SetHomePosition); 4121's ServoOff covers all 8 actuators, while 4122 / 4123 cover only the target leg's rotary actuators.

Components advance in order through the parent task's own state machine and need no host selection or confirmation; switching tasks clears the current component table. The control program also registers these components into the FSM component table (sharing the same component objects as the parent's `task_component` list), so gamepad `R1` / `R2` and `task.robot_component_command` update the FSM's `component_execute` and call `_handle_task_model_stage_update` to reset the selected component's `task_model.stage` to `STAGE_INIT`. Current M4L task logic does not consume `component_execute`, and `flag_component_start` / `flag_component_in_process` / `flag_component_finish` and `robot_component_state` are not written. Do not send component commands while a composite calibration task (4210 / 4120 / 4121–4123) is running: it can reset the current internal step (such as 4204 / 4105) to `INIT`, restarting that step or clearing its samples. Send task TIDs directly and check task states and flags as described on each task page.

## Task Switching

The switching method depends on how the robot is controlled:

|                    | Physical Gamepad | Physical Keyboard  | User API (Communication)                                          | Developer API (Communication)                                                         |
|--------------------|------------------|--------------------|-------------------------------------------------------------------|---------------------------------------------------------------------------------------|
| Task Selection     | `L1` button      | `Up`/`Down` keys   | Send `Task Value (TID)` via `task.robot_task_command`            |                                                                                       |
| Task Confirmation  | `L2` double-click | `Enter` key       | Send `1` via `task.flag_task_command_update` to confirm update   | Send `Task Value (TID)` via `control_system.robot_control_set_task_command(TID)`     |
| Module Selection   | `R1` button      |                    | Send `Module Value (MID)` via `task.robot_component_command`     |                                                                                       |
| Module Confirmation| `R2` double-click |                   | Send `1` via `task.flag_component_command_update` to confirm update | Send `Module Value (MID)` via `control_system.robot_control_set_task_component(MID)` |

> Module selection/confirmation (gamepad `R1` / `R2` or the interfaces above) updates `component_execute` inside the FSM and resets the selected component's `task_model.stage` to `STAGE_INIT`; current M4L composite tasks advance automatically through their parent state machine and do not read that external component selection. Do not send module commands while a composite calibration task (4210 / 4120 / 4121–4123) is running. See [Robot Modules](#robot-modules). Keyboard task confirmation (`enter`) is a single press; gamepad `L2` / `R2` require a double-click within 0.3 s.

### Verification

After switching, read `robot_task_state` (current TID, updated from `task_execute` every communication cycle) from the User API; `flag_task_running` is SET while a normal task runs and CLEAR after returning to `TASK_IDLE`. `flag_task_start` / `flag_task_finish` are written by individual tasks (for example 4020, 4120, 4129, 4210; the generic actuator tasks 34 / 35 / 36 / 41 do not write them), with task-specific semantics described on each task page. `robot_task_state_data` is currently written only by the trajectory-playback tasks (4700–4704, playlist and error fields) and is empty for other tasks; `robot_component_state` / `robot_component_state_data` are not written by the control loop and cannot confirm module state. See [User API](/fourier-grx-M4/docs/en/reference/user#task-state-information) for field definitions.

### Troubleshooting

| Symptom | Action |
|---|---|
| Task does not switch | Confirm the TID is registered for the current model, and check the firmware version against the TID semantics; see [Version Compatibility](#version-compatibility) for the v4.4.69 changes. See [Task Lifecycle and Switching](/fourier-grx-M4/docs/en/reference/task_lifecycle) for registration and switch flow. |
| Module does not run | External module commands do not drive the M4L task flow, but they reset the selected component's `task_model.stage` to `STAGE_INIT` (for example, sending a component command during 4210 / 4120 / 4121–4123 resets internal steps such as 4204 / 4105); send the task TID directly and do not send module commands while a composite calibration is running; see the corresponding task page. |
| Task exits early | Check the torque, velocity, and position protection notes on the task page, and the state fields in `robot_task_state_data`. |

## Related Documentation

- [User API](/fourier-grx-M4/docs/en/reference/user): task/module commands and state fields in the `task/client Interface Protocol (Command Information)` and `task/server Interface Protocol (State Information)` sections.
- [Task Lifecycle and Switching](/fourier-grx-M4/docs/en/reference/task_lifecycle): task registration, switch order, callback lifecycle, and safety overrides.
- [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters): actuator protocol, control period, and task/feedforward support.
- [Changelog](/fourier-grx-M4/docs/en/changelog): TID changes.
- [Gait Generation Algorithms](/fourier-grx-M4/docs/en/tasks/gait_generation_algorithms): VHIP, FHIP, DSP, high-lift DSP, and harmonic-coefficient approaches.
