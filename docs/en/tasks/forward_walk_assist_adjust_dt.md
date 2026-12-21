---
layout: default
title: Assisted Forward Walking (dt Mode)
parent: Task Description
nav_order: 4.16
has_toc: true
nav_exclude: true
---

# Assisted Forward Walking (dt Mode)

* TOC
{:toc}

This page documents the parameters, interfaces, and runtime behavior of assisted forward walking (TID 4118) for developers sending task commands from a host or panel.

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Assisted Forward Walking (dt Mode) | **4118** | Assist (dt Mode) |

Applicable models: M4L (P1 / T1 / T2).

The task generates joint reference trajectories for forward walking on a DSP gait from step length, walking speed, leg lengths, and related parameters; the actuators track them. The assist ratio scales trajectory playback speed and does not change PD stiffness or the trajectory's angular envelope.

## Task Parameters

| Parameter | Type | Default | Range | Description |
|---|---|---|---|---|
| Upper leg length | `float` | 0.5 | [0.3, 0.6] | Thigh length, in m. Left and right inputs are averaged before use. |
| Lower leg length | `float` | 0.5 | [0.3, 0.6] | Shank length, in m. Left and right inputs are averaged before use. |
| Step length | `float` | 0.5 | [0.2, 0.8] | Length of each step, in m. |
| Walking speed | `float` | 0.5 | [0.1, 1.2] | Target forward speed, in m/s. Single-step duration = step length ÷ walking speed; for example, 0.5 m and 0.5 m/s give about 1.0 s. |
| Assist ratio | `float` | 0.0 | [0.0, 1.0] | Scales trajectory playback speed. See [Assist Ratio and Playback Speed](#assist-ratio-and-playback-speed) for the mapping and values. |
| Auto assist mode flag | `bool` | false | (true, false) | Enables automatic assist. The algorithm adjusts the assist ratio from measured hip torque; see [Automatic Assist Decision](#automatic-assist-decision). While enabled, `param_3` has no effect. |
| Base height (pelvis height) | `float` | None | [0.6, 1.2] | Height of the base (pelvis) above the ground while walking, in m. When ≤ 0 or not sent, the sum of thigh and shank lengths (left/right averages) is used; out-of-range values are clipped. Takes effect at the next start; changes while walking do not affect the current trajectory. |
| Step lift height | `float` | 0.1 | [0.05, 0.2] | Maximum lift height of the swing foot, in m. When ≤ 0 or not sent, the default 0.1 is used; out-of-range values are clipped. Takes effect at the next start; changes while walking do not affect the current trajectory. |
| Double-support ratio | `float` | 0.2 | [0.0, 0.3] | Proportion of the double-support phase in one step cycle. 0.0 generates a zero-double-support (single-support-only) trajectory; values above 0.3 are clipped to 0.3; negative values (including -1) restore 0.2; if never received since controller startup, 0.2 applies, and later omission does not reset the latched value; NaN and ±Inf also restore 0.2. This task uses the DSP gait generator, so the parameter affects trajectory generation. Takes effect at the next start; changes while walking do not affect the current trajectory. |
| Start motion flag | `bool` | false | (true, false) | true starts motion; false does not start and has no effect while walking. |
| Stop motion flag | `bool` | false | (true, false) | true stops motion; false continues walking. |

> Recommendation: use a step length between 0.5× and 1.0× the walking speed. For example, at 0.5 m/s, a step length of 0.25–0.5 m is recommended.

## Interface Info

### Status Interface

| Parameter | Interface Mapping |
|---|---|
| Task start flag | `task.flag_task_start` |
| Task finish flag | `task.flag_task_finish` |
| Motion ratio | `rehab.motion_ratio` |
| Current assist ratio | `rehab.assist_ratio` |
| Step frequency (steps/min) | `rehab.step_frequency` |
| Reference trajectory position | `rehab.reference_joint_position` |
| Reference trajectory velocity | `rehab.reference_joint_velocity` |
| Reference trajectory position max | `rehab.reference_joint_position_max` |
| Reference trajectory position min | `rehab.reference_joint_position_min` |

`rehab.assist_ratio` is the currently effective value: in manual mode it is the clamped command, and in automatic mode it is the value adjusted by the algorithm. It is not a measure of patient active effort.

`reference_joint_position_max` / `reference_joint_position_min` cover only the steady-state joint range in the loop segment; transient extrema during the start and finishing transitions are excluded.

### Command Interface

| Parameter | Interface Mapping |
|---|---|
| Upper leg length | `grx.virtual_user_upper_leg_length_left`, `grx.virtual_user_upper_leg_length_right`, averaged |
| Lower leg length | `grx.virtual_user_lower_leg_length_left`, `grx.virtual_user_lower_leg_length_right`, averaged |
| Step length | `grx.virtual_panel_command_param_1` |
| Walking speed | `grx.virtual_panel_command_param_2` |
| Assist ratio | `grx.virtual_panel_command_param_3` |
| Base height (pelvis height) | `grx.virtual_panel_command_param_6` |
| Step lift height | `grx.virtual_panel_command_param_7` |
| Double-support ratio | `grx.virtual_panel_command_param_8` |
| Auto assist mode flag | `grx.virtual_panel_command_switch_1` |
| Start motion flag | `grx.virtual_panel_command_start` |
| Stop motion flag | `grx.virtual_panel_command_stop` |

This task has no independent module commands and does not support per-joint control through the module interface.

## Current Behavior and Limits

- The trajectory is regenerated at each start from the current parameters; changes to base height, step lift height, or double-support ratio while walking do not take effect until the next start.
- PD uses the medium tier throughout, with load detection and automatic stiffness ramping disabled. Current values are P1 kp `[350×4]` / kd `[25×4]` and T1/T2 kp `[500×4]` / kd `[30×4]`; see [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters).
- Setting the stop flag to true stops the robot gradually; it is not an immediate stop. For an immediate exit from walking, use the emergency stop or [servo off](/fourier-grx-M4/docs/en/tasks/servo_off) (TID 36).
- The keyboard default walking speed is 0.5 m/s; panel and host settings take precedence.
- This task does not read the pause flag (`grx.virtual_panel_command_pause`) or the torque-protection limit (`grx.virtual_panel_command_param_9`), and it does not run task-level torque protection; `grx.virtual_panel_command_switch_1` only enables automatic assist and is not a torque-protection switch.

### Assist Ratio and Playback Speed

The assist ratio `r` changes only the time advance of the reference trajectory.

- When the panel has not sent the value, the default is 0.0; only when neither panel nor joystick supplies an input and the algorithm receives `None` does it fall back to 1.0.
- `play_speed = 0.5 + 0.5r`, in the range [0.5, 1.0].
- Trajectory time advance per control cycle is `Δt_motion = control_period × play_speed`; the actual gait period is approximately `T_actual = T_base / play_speed`.
- During the start transition, `play_speed` is fixed at 0.5; `0.5 + 0.5r` applies once the loop segment begins.

| Assist Ratio | play_speed | Effect |
|---|---|---|
| 0.0 | 0.5 | Trajectory plays at 50% speed; each step takes twice the normal time, suitable for patients with weaker motor ability |
| 0.5 | 0.75 | Trajectory plays at 75% speed; moderate step frequency |
| 1.0 | 1.0 | Trajectory plays at normal speed; suitable for patients with near-normal motor ability |

### Automatic Assist Decision

When automatic assist is enabled, the algorithm updates `r` every control cycle only for the qualifying swing side in the loop segment:

| Decision | Assist ratio change |
|---|---|
| Gate satisfied (that side is swinging, `G > 0`, and hip reference velocity is negative) and `τ_hip > G + 2.0 Nm` | `r += 1.0/s` |
| Gate satisfied and `τ_hip < G` | `r -= 0.5/s` |
| Otherwise (gate not satisfied, or `G ≤ τ_hip ≤ G + 2.0 Nm`) | No change |

`τ_hip` is the measured hip torque for that side; `G` is the gravity-compensation torque for that side, computed by Pinocchio from the current joint posture, so the trigger threshold varies with posture.

- At 50 Hz this is equivalent to +0.02 / -0.01 per control cycle; rates are normalized by time and are consistent across control frequencies.
- If both hips satisfy the conditions in the same cycle, each contributes one step.
- `r` is always clamped to [0.0, 1.0].

### Rehabilitation Guidance

- This mode supports rhythm-matching practice; more assist here means faster playback, not greater assistive torque. Reduce the ratio when the patient needs more response time and increase it gradually as tolerated.
- Measured torque includes both patient and device contributions and cannot distinguish voluntary effort, spasticity, contact, or device load. Start automatic mode at low speed and for short periods with continuous observation; stop the task on unexpected acceleration or rhythm fluctuations (once enabled, setting `switch_1` to false or leaving the task does not reset automatic assist in the current implementation).
- Set step length, walking speed, and step lift height for the patient's range and tolerance. Automatic adjustment is neither balance control nor a safety function; assess actual gait, compensation, and fatigue as well. See the [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide) for the training workflow and stop criteria.

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

## Failure and Exception Handling

| Situation | System behavior | Recovery |
|---|---|---|
| Abnormal automatic-assist rhythm (persistent acceleration, asymmetry, or oscillation) | The algorithm only applies torque gating and clamping; it provides no automatic exit for abnormal rhythm. Once automatic assist is set by `switch_1`, it is not reset while running or on task exit (setting `switch_1` to false has no effect) | Stop the task immediately and use emergency stop or servo off; in the current implementation, restart the controller and enter the task again with `switch_1` false to use `param_3` manually |
| Base height, step lift height, or double-support ratio out of range or not sent | Base height ≤ 0 or unset uses the thigh + shank sum; step lift ≤ 0 or unset uses 0.1; other out-of-range values are clipped; a negative double-support ratio (including -1) restores 0.2 | Correct the value; it takes effect at the next start |
| Host heartbeat or actuator communication loss, or emergency stop | The machine protection path takes over, independent of this task's stop flag | See [High-Damping Protection](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping) and [Heartbeat and Disconnect Protection](/fourier-grx-M4/docs/en/reference/communication#heartbeat-and-disconnect-protection) |

## Related Tasks

- [Task Description](/fourier-grx-M4/docs/en/tasks): all task IDs, applicable models, and categories.
- [Assisted Forward Walking (PD Mode)](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_pd): TID 4116; the assist ratio interpolates PD gains between buttery and soft.
- [Assisted Forward Walking (Knee Restriction, dt Mode)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_assist_adjust_dt): TID 4305; adds the shared knee limit, and `param_6` has no effect.
- [Assisted Forward Walking – High-Lift (dt Mode)](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift_assist_adjust_dt): TID 4137; adds swing-foot lift compensation.
- [Assisted Forward Walking – Harmonic Fitting (dt Mode)](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_dt): TID 4133; replays a stored gait curve.
- [Assisted Marching in Place (dt Mode)](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_dt): TID 4119; in-place version.
- [Gait Generation Algorithms](/fourier-grx-M4/docs/en/tasks/gait_generation_algorithms): DSP trajectory generation flow and parameters.
- [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters): medium-tier values and model differences.
- [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide): training workflow, supervision, and stop criteria.

## Principle Explanation

### Algorithm Operation

This task adds trajectory-time scaling on top of a DSP forward gait; it does not provide assistance by reducing PD stiffness:

1. **Fixed geometry**: step length, speed, leg lengths, and step lift height first generate the complete COM, foot, and hip/knee reference arrays through the same single-support/double-support segmentation, inverted-pendulum, and inverse-kinematics steps as the standard DSP gait. Assist only reads these arrays and does not regenerate the trajectory.
2. **Time-scaled playback**: trajectory time advances by `play_speed`, and the index is `floor(t_motion / control_period)`. Slower playback holds each reference frame longer, rather than reducing joint velocities in the array and replanning.
3. **Automatic mode**: the decision rule and rates are in [Automatic Assist Decision](#automatic-assist-decision); torque changes only the subsequent playback index and is never added directly to actuator effort.
4. **Control output**: position targets retain first-order smoothing and travel limits and are tracked by fixed PD gains; assistance does not modify those gains.

"More assist" therefore means faster reference playback and a shorter actual gait cycle, not higher Kp/Kd or a fixed percentage of assistive force.

> Compatibility: the task has been available since `fourier-grx` v4.0.0, and this page describes the default behavior of v4.4.97 and later; earlier versions differ in the automatic-assist rate (fixed per-cycle increments before v4.4.96), PD tier (medium from v4.4.66, with values settled over v4.4.68–v4.4.72), and default gait generator (VHIP before v4.4.86). See the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
