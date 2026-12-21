---
layout: default
title: Passive Marching in Place
parent: Task Description
nav_order: 4.14
has_toc: true
nav_exclude: true
---

# Passive Marching in Place

* TOC
{:toc}

This page describes the parameters, interfaces, and runtime behavior of passive marching in place (TID 4130) and its two velocity-feedforward variants, for developers who issue task commands through a host or the panel.

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Passive marching in place | **4130** | PD |
| Passive marching in place + velocity feedforward | **4112** | PD + velocity feedforward |
| Passive marching in place · POSITION + velocity feedforward | **4126** | POSITION + velocity feedforward |

The task generates a marching-in-place joint trajectory online from step lift height, step cycle, base height, and related parameters, and the actuators track it. All three variants share the trajectory and panel parameters and differ only in the velocity feedforward applied during execution: 4112 injects reference velocity in the application layer, while 4126 runs the actuator position loop.

> ⚠️ **TID migration**: From `fourier-grx` v4.4.69, passive marching in place moved from **4112** to **4130**, and **4112** now refers to this task's PD + velocity-feedforward variant (previously 4127); the POSITION variant shifts from 4125 to **4126**. Update the host task table after a firmware upgrade; continuing to call 4112 selects the feedforward variant, not this task. See [Task Description · Version Compatibility](/fourier-grx-M4/docs/en/tasks#version-compatibility) for the full mapping.

## Task Parameters

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| Thigh length | `float` | 0.5 | [0.3, 0.6] | Thigh length, in m. |
| Shank length | `float` | 0.5 | [0.3, 0.6] | Shank length, in m. |
| Step lift height | `float` | 0.1 | [0.1, 0.4] | Lift height of each step, in m. |
| Step cycle | `float` | 1.0 | [0.5, 4.0] | Single-step cycle: one full cycle with one leg supporting and the other swinging, in s. A smaller value means a higher cadence. |
| Base height (pelvis height) | `float` | None | [0.6, 1.2] | Height of the base (pelvis) above the ground while stepping, in m. When ≤ 0 or not sent, the sum of the thigh and shank lengths is used; values outside the range are clipped. Takes effect at the next start (trajectory regeneration); changes during stepping do not affect the current trajectory. |
| Start motion flag | `bool` | false | (true, false) | true starts motion; false does not start and has no effect once started. |
| Stop motion flag | `bool` | false | (true, false) | true stops motion; false continues stepping. |
| Pause motion flag | `bool` | false | (true, false) | true pauses motion; after pausing, leave to another task and re-enter this task (deactivation resets the flag) or restart the controller to continue stepping. |
| Enable torque protection | `bool` | false | (true, false) | Enables torque protection; disabled by default. |
| Torque protection limit | `float` | None | [0.0, 200.0] | Maximum allowable output torque for any joint during stepping, in Nm; effective only when torque protection is enabled. See [Failure and Exception Handling](#failure-and-exception-handling) for the trigger condition and recovery. |

### Parameter Mapping vs. Passive Forward Walking

The two tasks share the `param_*` numbering, but `param_1` / `param_2` mean different things; do not reuse the same panel values when switching tasks.

| Panel parameter | Passive marching in place (this page) | Passive forward walking (TID 4129) |
|---|---|---|
| `param_1` | Step lift height, m, [0.1, 0.4] | Step length, m, [0.2, 0.8] |
| `param_2` | Step cycle, s, [0.5, 4.0] | Walking speed, m/s, [0.1, 1.2] |
| `param_6` | Base height, m, [0.6, 1.2] | Base height, m, [0.6, 1.2] |
| `param_7` | No effect | Step lift height, m, [0.05, 0.2] |
| `param_8` | No effect | Double-support ratio, [0.0, 0.3] |
| `param_9` | Torque protection limit, Nm, [0.0, 200.0] | Torque protection limit, Nm, [0.0, 200.0] |

This task does not use `param_7` / `param_8`; step lift height comes from `param_1`. Forward-walking step length or speed sent to this task maps to lift height or step cycle respectively; for example, the forward-walking default step length of 0.5 m already exceeds this task's 0.4 m lift-height ceiling.

## Interface Info

### State Interface

| Parameter | Interface Mapping |
|-----------|-------------------|
| Task start flag | `task.flag_task_start` |
| Task finish flag | `task.flag_task_finish` |
| Task pause flag | `task.flag_task_pause` |
| Motion ratio | `rehab.motion_ratio` |
| Step frequency (steps/min) | `rehab.step_frequency` |
| Reference trajectory position | `rehab.reference_joint_position` |
| Reference trajectory velocity | `rehab.reference_joint_velocity` |
| Reference trajectory position max | `rehab.reference_joint_position_max` |
| Reference trajectory position min | `rehab.reference_joint_position_min` |

`reference_joint_position_max` / `reference_joint_position_min` report only the steady-state range in the loop segment, excluding transient extrema during the entry and ending transitions.

### Command Interface

The algorithm accepts one value for each leg segment: the left and right interface values are passed separately and averaged before use.

| Parameter | Interface Mapping |
|-----------|-------------------|
| Thigh length | `grx.virtual_user_upper_leg_length_left`, `grx.virtual_user_upper_leg_length_right`, averaged |
| Shank length | `grx.virtual_user_lower_leg_length_left`, `grx.virtual_user_lower_leg_length_right`, averaged |
| Step lift height | `grx.virtual_panel_command_param_1` |
| Step cycle | `grx.virtual_panel_command_param_2` |
| Base height (pelvis height) | `grx.virtual_panel_command_param_6` |
| Start motion flag | `grx.virtual_panel_command_start` |
| Stop motion flag | `grx.virtual_panel_command_stop` |
| Pause motion flag | `grx.virtual_panel_command_pause` |
| Enable torque protection | `grx.virtual_panel_command_switch_1` |
| Torque protection limit | `grx.virtual_panel_command_param_9` |

This task has no independent module commands and does not support per-joint control through the module interface.

## Current Behavior and Limits

The task holds the measured joint positions after activation. Once the start flag is received, it runs the following stages:

| Stage | Behavior |
|-------|----------|
| Entry | Moves from the current posture to the first trajectory frame over 2.5 s; the duration is defined in seconds and is the same at 50 / 100 / 200 Hz |
| Loop | Steps alternately at the step cycle, with cadence reported as `60/cycle` steps/min; 4130 / 4112 run load detection in this stage, 4126 does not |
| Ending | After the stop flag, the task stops cycling after the current loop window (2 step cycles). In-place stepping has no separate ending transition; the task moves to the last trajectory frame over one control cycle, enters `STAGE_FINISH`, and then holds the last-frame target |

- 4112's reference velocity feedforward has no effect on P1 / T1: the FSA v2 fast PD frame has no velocity field, so the feedforward is dropped at the protocol layer; T2's v3 PD frame can carry `v_radps`, but the firmware semantics and actual effect remain to be confirmed. Use 4126 when feedforward must be sent on all models: POSITION frames carry `velocity_ff` on both v2 and v3, and the actual tracking benefit depends on actuator firmware and robot tuning. See [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters) for the per-model matrix.

### Rehabilitation Guidance

- Provides passive joint motion and gait-rhythm familiarization without forward travel, but suspension or reliable support is still required. "In place" does not remove fall risk.
- Start with a low lift height and a long step cycle; check hip/knee range, weight-bearing tolerance, and foot clearance before progressing. Keep the lift target within the patient's pain-free range rather than using it for forced stretching.
- Enable torque protection and observe symmetry, pain, spasticity, and fatigue. `motion_ratio` and cadence describe task execution, not active participation or functional walking ability; `reference_joint_*` is the commanded trajectory, not the patient's measured gait or an outcome measure. See the [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide) for the training workflow, supervision, and stop criteria.

## Failure and Exception Handling

| Condition | System behavior | Recovery |
|-----------|-----------------|----------|
| Torque protection trips | After the measured torque of any joint exceeds the torque protection limit continuously for 0.1 s (5 cycles at 50 Hz, 10 at 100 Hz, 20 at 200 Hz; any cycle at or below the limit resets the count), the task exits immediately and switches to `TASK_IDLE`; `flag_robot_torque_protection` is set and latched | Write `clear_flag_robot_torque_protection` from the host, check the load and limit, then re-issue the task |
| Pause | The task pauses and `flag_task_pause` is set; it does not resume by itself | Leave to another task and re-enter this task (deactivation resets the pause flag) or restart the controller, then set the start flag |
| Base-height change has no effect | Base height is read when the trajectory is regenerated, so changes during stepping do not affect the current trajectory | Stop and start again |

## Related Tasks

- [Task Description](/fourier-grx-M4/docs/en/tasks): all task IDs and categories, including the v4.4.69 TID mapping.
- [Passive Forward Walking](/fourier-grx-M4/docs/en/tasks/forward_walk_passive): passive gait with forward travel; `param_1` / `param_2` semantics differ from this task.
- [Passive Marching in Place (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_mark_time_passive): uses the larger of the left and right restriction inputs as the shared minimum knee-bend reference.
- [Assisted Marching in Place (PD mode)](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_pd) / [dt mode](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_dt): adds assistance on the same trajectory.
- [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide): training workflow, supervision, and stop criteria.
- [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters): load-detection thresholds, reference-trajectory delay compensation, and the per-model feedforward matrix.
- [User API](/fourier-grx-M4/docs/en/reference/user#robotserver-interface-protocol-state-information): `flag_robot_torque_protection` and the clear field.

## Implementation Principle

### Algorithm Operation

1. **Timing**: the input step cycle directly becomes `T_step`. One leg swings while the other supports, then roles swap on the next step. Unlike forward walking, the cycle is not derived from step length divided by speed.
2. **Foot trajectories**: the support-foot position, horizontal COM position, and base height remain fixed. Swing-foot height is `z=h·(1−cos(2πτ))/2`, and fore/aft motion is `x=L_max·sin(πτ)`, where `L_max=min(2h,L_thigh)`. The foot returns to its original horizontal position at the end of each cycle, producing lift and fore/aft swing but no continuing translation.
3. **Joint references**: each frame computes foot-to-COM distance `d`; the law of cosines gives the knee angle, while `atan2` and a second cosine relation give the hip angle before URDF conversion. Knee restriction is applied during generation, and the generator adds no extra low-pass filter to avoid additional in-place delay; reference velocity comes from position differences.
4. **State machine and smoothing**: each position passes through `q_cmd[k]=(1−α)q_cmd[k−1]+αq_ref[k]` first-order smoothing and clipping before being sent to the actuators. The reported reference-trajectory index is shifted by a fixed delay compensation; values are in [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters).
5. **Load detection**: in-step energy is accumulated from positive `P=τω`, with a `70 J` threshold for marching in place, after which PD ramps toward the hard tier to raise loaded tracking stiffness. This energy includes both device and patient mechanical work and is not a direct measure of voluntary patient effort.

> Compatibility: this page describes the behavior from `fourier-grx` v4.4.76 onwards; earlier versions differ in TID numbering, step-frequency reporting, base-height and pause-command support, reference-trajectory extrema reporting, entry duration, torque-protection debounce, and protection-flag latching. See the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
