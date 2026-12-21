---
layout: default
title: Passive Marching in Place (Knee Restriction)
parent: Task Description
nav_order: 4.238
has_toc: true
nav_exclude: true
---

# Passive Marching in Place (Knee Restriction)

* TOC
{:toc}

This page describes the knee-restricted variant of passive marching in place (TID 4302) and its differences from the base task 4130, for developers who issue task commands through the panel and virtual-user interfaces.

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Passive marching in place (knee restriction) | **4302** | PD |

Applicable models: M4L. Planner counterpart: **4502**, which generates and reports references without driving the joints.

This task reuses the trajectory generation and execution flow of [Passive Marching in Place (4130)](/fourier-grx-M4/docs/en/tasks/mark_time_passive); its panel parameters match 4130 except for base height. The only difference is the knee geometry: a shared knee angle `θ` sets the lower bound for both legs' reference knee angles, and base height is derived from `θ` and the leg lengths.

## Task Parameters

### Knee Restriction Inputs

| Parameter | Type | Default | Range | Description |
|---|---|---|---|---|
| Left knee restriction angle | `float` | 0.0 | [0.0, 1.0] | Left restriction input in rad; 0.0 means no restriction. |
| Right knee restriction angle | `float` | 0.0 | [0.0, 1.0] | Right restriction input in rad; 0.0 means no restriction. |

The two inputs do not form independent per-leg knee floors: the task takes `θ=max(θ_left,θ_right)` and clamps both legs' reference knee angles to at least `θ`. When clinical restrictions differ by side, the device applies the larger value to both legs.

| Restriction Angle | Effect |
|---|---|
| 0.0 | No restriction; knee can fully extend (default) |
| 0.3 | Knee maintains at least ~17° of bend throughout motion |
| 0.5 | Knee maintains at least ~28.6° of bend throughout motion |
| 1.0 | Knee maintains at least ~57.3° of bend throughout motion (strong restriction) |

> Input fallback: unsent virtual-user inputs default to 0.0 on both sides; when no virtual-user source is connected, missing values fall back to 0.2 rad (about 10°).

### Differences from 4130

| Parameter | 4302 | Difference from 4130 |
|---|---|---|
| Base height `param_6` | No effect; computed from `θ` and leg lengths | [0.6, 1.2] m on 4130; ≤ 0 or unsent uses the sum of the thigh and shank lengths |
| Thigh / shank length | 0.5 m, [0.3, 0.6] m, left/right averaged | Same; also determines the base height for `θ` |
| Step height `param_1` | 0.1 m, [0.1, 0.4] m | Same |
| Step period `param_2` | 1.0 s, [0.5, 4.0] s | Same |
| Start / stop / pause flags | false, (true, false) | Same |
| Enable torque protection `switch_1` | false, (true, false) | Same |
| Torque-protection limit `param_9` | 0.0 (panel default; None without a panel), [0.0, 200.0] Nm | Same |

Parameter semantics and timing are described under [Passive Marching in Place · Task Parameters](/fourier-grx-M4/docs/en/tasks/mark_time_passive#task-parameters).

> Torque protection: send `param_9` explicitly before enabling `switch_1`. If the panel has never sent it, `param_9` is 0.0 and any joint torque above 0 triggers protection after 0.1 s; without a virtual panel, `param_9` is None and protection is inactive.

## Interface Info

### State Interface

| Parameter | Interface Mapping |
|---|---|
| Task start / finish / pause flag | `task.flag_task_start` / `task.flag_task_finish` / `task.flag_task_pause` |
| Motion ratio | `rehab.motion_ratio` |
| Step frequency (steps/min) | `rehab.step_frequency` |
| Reference trajectory position / velocity | `rehab.reference_joint_position` / `rehab.reference_joint_velocity` |
| Reference trajectory position max / min | `rehab.reference_joint_position_max` / `rehab.reference_joint_position_min` |

`reference_joint_position_max` / `_min` cover only the steady-state cyclic segment and exclude transient extremes from the entry and ending transitions; field definitions are in [Passive Marching in Place · State Interface](/fourier-grx-M4/docs/en/tasks/mark_time_passive#state-interface).

### Command Interface

The thigh and shank lengths each accept a single value in the algorithm: the left and right interfaces are passed separately and averaged before use. Knee restriction also comes from virtual-user inputs and is not sent through the panel.

| Parameter | Interface Mapping |
|---|---|
| Left / right knee restriction angle | `grx.virtual_user_knee_restriction_left` / `grx.virtual_user_knee_restriction_right` |
| Thigh length | `grx.virtual_user_upper_leg_length_left`, `grx.virtual_user_upper_leg_length_right`, averaged |
| Shank length | `grx.virtual_user_lower_leg_length_left`, `grx.virtual_user_lower_leg_length_right`, averaged |
| Step height | `grx.virtual_panel_command_param_1` |
| Step period | `grx.virtual_panel_command_param_2` |
| Start / stop / pause flag | `grx.virtual_panel_command_start` / `grx.virtual_panel_command_stop` / `grx.virtual_panel_command_pause` |
| Enable torque protection / limit | `grx.virtual_panel_command_switch_1` / `grx.virtual_panel_command_param_9` |

`grx.virtual_panel_command_param_6` (base height) has no effect on this task.

This task has no independent module commands and does not support per-joint control through the module interface.

## Current Behavior and Limits

Execution follows 4130: after the start flag the task moves from the current posture to the first trajectory frame in 2.5 s, alternates left/right steps at the step period, and stops cycling after the current loop window when the stop flag arrives. In-place stepping has no separate ending transition; the task moves to the last trajectory frame over one control cycle, enters `STAGE_FINISH`, and then holds the last-frame target. Phase timing is described under [Passive Marching in Place · Current Behavior and Limits](/fourier-grx-M4/docs/en/tasks/mark_time_passive#current-behavior-and-limits); pause and recovery under [Failure and Exception Handling](#failure-and-exception-handling).

| Item | Behavior |
|---|---|
| Where the knee limit applies | `q_knee=max(q_knee,θ)` constrains the generated reference only; it is not feedback clamping of measured positions and not a mechanical stop |
| Base height | Computed from `θ` and leg lengths; a larger `θ` usually lowers the geometric standing height. For the base-height definition on the base task see [Passive Marching in Place · Task Parameters](/fourier-grx-M4/docs/en/tasks/mark_time_passive#task-parameters) |
| Torque protection | Enabled by `switch_1` with the limit on `param_9`; trigger and exit behavior in [Failure and Exception Handling](#failure-and-exception-handling) |
| Load detection | In-step positive mechanical energy above 70 J ramps PD toward the hard tier without rewriting `θ` or the generated trajectory |

### Rehabilitation Guidance

- Use for passive stepping while knee extension is restricted. Base the setting on the clinically measured range with a safety margin; a diagnosis or a default value is not a substitute for assessment.
- The larger input applies to both legs: when one side is markedly restricted, confirm that the other side tolerates it too, and do not use this task to force improvement of extension restriction.
- Start with low step height and a long step period, observing actual knee angle, left/right loading and pelvic compensation. Suspension or fall protection remains necessary. Enable torque protection and stop for pain, spasm, abnormal resistance or marked loading asymmetry. Training flow and stop criteria are in the [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide).

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

## Failure and Exception Handling

| Situation | System Behavior | Recovery |
|---|---|---|
| Torque protection triggered | When any joint's measured torque exceeds `param_9` continuously for 0.1 s (5 / 10 / 20 cycles at 50 / 100 / 200 Hz; one cycle at or below the limit resets the count), the task exits immediately and switches to `TASK_IDLE`; `flag_robot_torque_protection` is set and latched | Clear the flag by writing `clear_flag_robot_torque_protection` from the host, then check load and limit before dispatching the task again |
| Pause motion | The task pauses and does not resume on its own | Switch out to another task and re-enter this task (deactivation resets the pause flag) or restart the controller, then set the start flag |

Tripping and exit behavior match the base task; field definitions and clearing are in [Passive Marching in Place · Failure and Exception Handling](/fourier-grx-M4/docs/en/tasks/mark_time_passive#failure-and-exception-handling).

## Related Tasks

- [Passive Marching in Place (4130)](/fourier-grx-M4/docs/en/tasks/mark_time_passive): base task with the full description of parameters, state interface and torque protection.
- [Planner](/fourier-grx-M4/docs/en/tasks/planner): Planner 4502 generates and reports references without driving the joints.
- [Assisted Marching in Place (Knee Restriction, PD Mode)](/fourier-grx-M4/docs/en/tasks/knee_restriction_mark_time_assist_adjust_pd) / [dt Mode](/fourier-grx-M4/docs/en/tasks/knee_restriction_mark_time_assist_adjust_dt): assist layered on the same knee-restricted trajectory, TID 4304 / 4306.
- [Passive Forward Walking (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_passive): forward-travelling version of the same knee model, TID 4301.
- [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide): training flow, supervision and stop criteria.
- [Task Description](/fourier-grx-M4/docs/en/tasks): all task IDs and categories.

## Implementation Principle

### Algorithm Operation

The knee limit is applied before the in-place trajectory is generated, in the order **shared restriction → base height → periodic foot trajectory → IK and clipping → PD playback**:

1. **Shared `θ` and base height `h`**: using the shared restriction `θ` from [Task Parameters](#task-parameters), the task derives `α=atan2(L_s·sinθ,L_t+L_s·cosθ)` and `β=θ−α`, and computes `h=L_t·cosα+L_s·cosβ`; the left/right interfaces do not form two independent floors.
2. **In-place foot trajectory**: the COM does not advance relative to the support point and base height stays `h`; the swing foot follows `z=h_lift·(1−cos(2πτ))/2` vertically and `x=L_max·sin(πτ)` horizontally, returning to its original position each step. The step period sets the alternation rhythm.
3. **IK and knee clamp**: `d=sqrt(dx²+dz²)` and the law of cosines give the two-link angles, which are converted to URDF before `q_knee=max(q_knee,θ)`. Reference velocity is differenced from the pre-clamp IK positions; clamping the knee does not recompute knee reference velocity.
4. **Loop and stop**: after entering the first frame the task loops over the left and right steps with first-order smoothing and output clipping still applied; stop switches to the last trajectory frame and enters `STAGE_FINISH` at a loop boundary (no separate ending transition). Neither torque protection nor stop reduces `θ` automatically or moves the joint to a patient-comfortable posture.

> Compatibility: 4302 is available from `fourier-grx` v4.2.6, and this page describes v4.4.76 onwards; earlier versions differ in step-frequency reporting, pause-command support, reference-extrema scope, entry duration, and torque-protection tripping, debounce and flag latching. See the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
