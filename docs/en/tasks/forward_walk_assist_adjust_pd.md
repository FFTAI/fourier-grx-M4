---
layout: default
title: Assisted Forward Walking (PD Mode)
parent: Task Description
nav_order: 4.15
has_toc: true
nav_exclude: true
---

# Assisted Forward Walking (PD Mode)

* TOC
{:toc}

This page documents the parameters, interfaces, and runtime behavior of assisted forward walking (TID 4116) for developers issuing task commands from the host or the virtual panel.

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Assisted Forward Walking (PD Mode) | **4116** | Assist (PD Mode) |

The robot generates a forward-walking joint trajectory online from the given parameters and tracks it with PD control. The assist ratio interpolates the joint PD gains between the buttery and soft tiers, which sets joint stiffness and how much room the patient has for active contribution.

Applicable models: M4L. Task IDs and categories: [Task Description](/fourier-grx-M4/docs/en/tasks).

## Task Parameters

| Parameter | Type | Default | Range | Notes |
|---|---|---|---|---|
| Upper leg length | `float` | 0.5 | [0.3, 0.6] | Thigh length in m. The left and right inputs are averaged. |
| Lower leg length | `float` | 0.5 | [0.3, 0.6] | Shank length in m. The left and right inputs are averaged. |
| Step length | `float` | 0.5 | [0.2, 0.8] | Length of each step in m. |
| Walking speed | `float` | 0.5 | [0.1, 1.2] | Target forward speed in m/s. Single-step duration = step length ÷ walking speed; at 0.5 m and 0.5 m/s this is about 1.0 s. |
| Assist ratio | `float` | 0.0 | [0.0, 1.0] | Joint PD stiffness ratio: 0.0 is the most compliant, 1.0 the stiffest. See [Assist Ratio and PD Gains](#assist-ratio-and-pd-gains) for the gain mapping. |
| Base height | `float` | `None` | [0.6, 1.2] | Height of the base (pelvis) above the ground while walking, in m. When ≤ 0 or not sent, the sum of thigh and shank lengths is used; values outside the range are clipped. Takes effect at the next start (trajectory regeneration); changes made while walking do not affect the current trajectory. |
| Step lift height | `float` | 0.1 | [0.05, 0.2] | Maximum lift height of the swing foot in m. When ≤ 0 or not sent, the default value is used; values outside the range are clipped. Takes effect at the next start; changes made while walking do not affect the current trajectory. |
| Double-support ratio | `float` | 0.2 | [0.0, 0.3] | Proportion of the double-support phase within one step cycle. An explicit 0.0 produces a trajectory with zero double support (single support only); values above 0.3 are clipped to 0.3; negative values (including -1) restore the default 0.2; if the field has never been received since controller startup, 0.2 also applies, and omitting it afterwards does not reset a latched value. This task uses the DSP gait generator, and this parameter participates in trajectory generation. Takes effect at the next start; changes made while walking do not affect the current trajectory. |
| Start motion flag | `bool` | false | (true, false) | true starts motion; false does not start and has no effect while already walking. |
| Stop motion flag | `bool` | false | (true, false) | true stops walking; false continues walking. |

> Recommendation: a step length between 0.5× and 1.0× the walking speed tends to produce good walking results. For example, at 0.5 m/s use a step length of 0.25–0.5 m.

### Assist Ratio and PD Gains

The assist ratio `r` linearly interpolates the PD gains between the buttery and soft tiers:

- `Kp = 100 + 100 × r`, Kp ∈ [100, 200]
- `Kd = 10 + 10 × r`, Kd ∈ [10, 20]
- Joint output torque `τ = Kp × (θ_target − θ_measured) + Kd × (ω_target − ω_measured)`

| Assist ratio | Kp | Kd | Effect |
|---|---|---|---|
| 0.0 | 100 | 10 | Most compliant joints; weakest correction of trajectory deviation, so the patient can actively resist the motion for active rehabilitation |
| 0.5 | 150 | 15 | Moderate stiffness, suitable for patients with some voluntary movement ability |
| 1.0 | 200 | 20 | Normal stiffness and trajectory tracking, suitable for patients requiring fully passive guidance |

- An unsent virtual-panel value defaults to 0.0. Only a `None` value — no panel or joystick input — falls back to 1.0.
- The assist ratio is not a torque percentage: `r=0` still applies buttery-tier PD torque, and `r=1` is only soft-tier feedback, not a claim that the robot supplies all of the patient's movement.
- The gain is written to the joints only when the task enters its start stage (`STAGE_INIT` / `STAGE_START`). Changing the ratio while walking or stepping does not change the current stiffness; stop and restart the task.

## Interface Info

### State Interface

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

`reference_joint_position_max` / `reference_joint_position_min` report only the steady-state range of the cyclic walking phase and exclude transients from the start and end transitions (since v4.4.32).

### Command Interface

Each leg length accepts a single value in the algorithm: pass the left and right values through the two interfaces, and only their mean is used.

| Parameter | Interface Mapping |
|---|---|
| Upper leg length | `grx.virtual_user_upper_leg_length_left`, `grx.virtual_user_upper_leg_length_right`, averaged |
| Lower leg length | `grx.virtual_user_lower_leg_length_left`, `grx.virtual_user_lower_leg_length_right`, averaged |
| Step length | `grx.virtual_panel_command_param_1` |
| Walking speed | `grx.virtual_panel_command_param_2` |
| Assist ratio | `grx.virtual_panel_command_param_3` |
| Base height | `grx.virtual_panel_command_param_6` |
| Step lift height | `grx.virtual_panel_command_param_7` |
| Double-support ratio | `grx.virtual_panel_command_param_8` |
| Start motion flag | `grx.virtual_panel_command_start` |
| Stop motion flag | `grx.virtual_panel_command_stop` |

This task has no independent module commands and does not support per-joint control through the module interface.

## Current Behavior and Limits

- The trajectory is generated from the current parameters at each start: changes made after task entry and before start apply to that start; changes made while walking do not affect the current trajectory and take effect at the next start.
- Start, loop, and end reuse the common state machine of [Passive Forward Walking](/fourier-grx-M4/docs/en/tasks/forward_walk_passive); the stop-flag timing and the ending ramp are described under [Current Behavior and Limits](/fourier-grx-M4/docs/en/tasks/forward_walk_passive#current-behavior-and-limits).
- The loop phase does not run load detection and does not ramp PD gains automatically toward the hard tier, so it cannot overwrite the selected assist level. Thresholds and scope: [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters#load-detection-thresholds).
- Keyboard-triggered walking defaults to 0.5 m/s (since v4.4.70); speed set from the panel or host takes precedence.
- Pause and torque protection: the task does not read the pause flag (`grx.virtual_panel_command_pause`), the torque-protection enable switch (`grx.virtual_panel_command_switch_1`), or the torque-protection limit (`grx.virtual_panel_command_param_9`), and it does not run a task-level torque-protection check. In-task pause and torque protection are not supported; use the stop flag to end the task, and rely on the robot safety chain for protection — see [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety).

### Rehabilitation Guidance

- Use for patients with some voluntary movement when joint stiffness must be adjusted to their level of active contribution. Start at a guidance level that keeps the movement safe, then lower the ratio to leave more room for active effort; raise it when stronger passive guidance is needed. A lower ratio is not universally better.
- Set step length, walking speed, and lift height before the ratio; change one parameter at a time, restart, and reassess tracking error, trunk compensation, and stance-side stability. Tracking error is shaped by device mechanics and PD control, not a measure of strength or recovery.
- Stop for pain, marked resistance, abnormal compensation, or fatigue, and reassess the fit. This task does not guarantee dynamic balance; external support and guarding remain necessary.
- See the [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide) for the training workflow, supervision, and stop criteria.

> Clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, product instructions, or local safety procedures.

## Failure and Exception Handling

| Condition | System behavior | Recovery |
|---|---|---|
| Base height or step lift height ≤ 0 or unsent | Base height uses the thigh + shank length; step lift height uses the default 0.1 | Send a valid value explicitly and restart |
| Parameter out of range | Clipped to the boundary; a negative double-support ratio restores the default 0.2 | Correct the value and restart; applied at the next trajectory generation |
| Assist ratio changed while walking | Current PD gains stay unchanged; the task keeps the stiffness latched at start | Stop and restart the task |
| Trajectory parameters changed while walking | Current trajectory stays unchanged | Stop and restart |

## Related Tasks

- [Passive Forward Walking](/fourier-grx-M4/docs/en/tasks/forward_walk_passive): base DSP gait and start/stop state machine for this task.
- [Assisted Forward Walking (dt Mode)](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_dt): same trajectory, with the assist ratio mapped to playback speed.
- [Assisted Forward Walking (Knee Restriction, PD Mode)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_assist_adjust_pd): adds a shared knee limit to the reference trajectory and derives base height from the limit and leg lengths.
- [Assisted Marching in Place (PD Mode)](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_pd): marching variant; the assist ratio also interpolates between the buttery and soft tiers, with different panel parameter positions.
- [Assisted Forward Walking – High-Lift (PD Mode)](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift_assist): assist variant of the high-lift trajectory, with the assist ratio on `param_4`.
- [Gait Generation Algorithms](/fourier-grx-M4/docs/en/tasks/gait_generation_algorithms): DSP gait generation flow and parameters.
- [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide): training workflow, supervision, and stop criteria.

## Principle Explanation

### Algorithm Operation

The task separates trajectory shape from tracking stiffness:

1. **DSP geometry**: each step uses `T_step = S_g / v` as its timeline, where `S_g` is the internal compensated step length and `v` is the walking speed. Single support follows the inverted-pendulum approximation `ẍ = (g/h)x`, double support transfers the COM, and the swing foot advances and lifts according to the parameters. Foot positions are converted to hip and knee angles by two-link inverse kinematics, then to URDF coordinates and differentiated for velocity. The double-support ratio `param_8` participates in trajectory generation.
2. **Assist interpolation**: `r ∈ [0, 1]` maps to PD gains only at startup (mapping and gain table: [Assist Ratio and PD Gains](#assist-ratio-and-pd-gains)) and is written to the four rotary joints. The trajectory array is not regenerated when `r` changes; only the feedback response changes.
3. **Stiffness effect**: a lower `r` produces a smaller corrective torque for the same active deviation and lets the patient depart from the reference; a higher `r` corrects position and velocity errors faster, approaching passive trajectory guidance.
4. **Execution**: start, loop, and end reuse the common state machine and first-order position smoothing. Load detection and automatic PD ramping are disabled, so they cannot overwrite the selected assist level. Changing `r` while running does not update Kp / Kd; restart the task.

> Compatibility: 4116 is available from `fourier-grx` v4.0.0; `rehab.step_frequency` has been reported since v4.4.46, the base height / step lift height / double-support ratio interfaces have been available since v4.4.48, and the default gait generator is DSP since v4.4.86; see the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
