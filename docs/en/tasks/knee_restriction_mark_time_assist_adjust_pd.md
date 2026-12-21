---
layout: default
title: Assisted Marching in Place (Knee Restriction, PD Mode)
parent: Task Description
nav_order: 4.252
has_toc: true
nav_exclude: true
---

# Assisted Marching in Place (Knee Restriction, PD Mode)

* TOC
{:toc}

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Assisted Marching in Place (Knee Restriction, PD Mode) | **4304** | Assist (PD Mode) |

Task Description:

- The robot uses the given parameters to generate a joint trajectory sequence for marching in place, and the actuators track that trajectory to achieve assisted mark time.

Task Parameters:

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| Upper leg length | `float` | 0.5 | [0.3, 0.6] | The robot's upper leg (thigh) length, in m. |
| Lower leg length | `float` | 0.5 | [0.3, 0.6] | The robot's lower leg (shank) length, in m. |
| Left knee restriction angle | `float` | 0.0 | [0.0, 1.0] | Left restriction input in rad. The larger of the left/right inputs becomes the common minimum flexion reference for both knees. 0.0 means no restriction (full extension allowed). |
| Right knee restriction angle | `float` | 0.0 | [0.0, 1.0] | Right restriction input in rad. The larger of the left/right inputs becomes the common minimum flexion reference for both knees. 0.0 means no restriction (full extension allowed). |
| Step height | `float` | 0.1 | [0.1, 0.4] | The leg-lift height for each step, in m. |
| Step period | `float` | 1.0 | [0.5, 4.0] | The single-step period for mark time — the time for one step with one leg supporting while the other swings, in s. A smaller value means a higher step frequency; a larger value means a slower step. |
| Assist ratio | `float` | 0.0 | [0.0, 1.0] | Scaling factor for joint PD control stiffness, in the range [0.0, 1.0]. A lower value makes joints more compliant, leaving more room for the patient's own effort; a higher value increases joint stiffness and trajectory-tracking capability. |
| Start motion flag | `bool` | false | (true, false) | Whether to start motion. true = start; false = do not start (has no effect if motion is already running). |
| Stop motion flag | `bool` | false | (true, false) | Whether to stop motion. true = stop; false = continue stepping. |

> Note: in this task the base height is computed automatically from the knee restriction angle and leg lengths; the `grx.virtual_panel_command_param_6` (base height) interface has no effect.

> **Knee Restriction Angle Explained**:
>
> Unsent virtual-user inputs default to 0.0 on both sides; when no virtual-user source is connected, missing values fall back to 0.2 rad (about 10°). The left/right inputs are candidate restrictions. Current code first computes `θ=max(θ_left,θ_right)`, then clamps both knee references to at least `θ`. This affects the algorithmic reference, not independent mechanical stops on the actual joints. When clinical restrictions differ by side, interpret device behavior using the larger restriction requirement.
>
> | Restriction Angle | Effect |
> |-------------------|--------|
> | 0.0 | No restriction; knee can fully extend (default) |
> | 0.3 | Knee maintains at least ~17° of bend throughout motion |
> | 0.5 | Knee maintains at least ~28.6° of bend throughout motion |
> | 1.0 | Knee maintains at least ~57.3° of bend throughout motion (strong restriction) |

> **Assist Ratio Explained**:
>
> The assist ratio adjusts joint stiffness by linearly interpolating the PD control gains of the actuators. The formula is:
>
> - An unsent virtual-panel value defaults to 0.0. Only an actual `None` input, when neither panel nor joystick supplies a value, falls back to 1.0.
> - **Kp** = (200 − 100) × assist ratio + 100, so Kp ∈ [100, 200]
> - **Kd** = (20 − 10) × assist ratio + 10, so Kd ∈ [10, 20]
>
> Joint output torque: τ = Kp × (θ\_target − θ\_measured) + Kd × (ω\_target − ω\_measured)
>
> | Assist Ratio | Kp  | Kd | Effect |
> |--------------|-----|----|--------|
> | 0.0 | 100 | 10 | Most compliant joints; weakest correction force for trajectory deviation — the patient can actively resist motion for active rehabilitation |
> | 0.5 | 150 | 15 | Moderate stiffness — suitable for patients with some voluntary movement ability |
> | 1.0 | 200 | 20 | Normal stiffness with full trajectory-tracking capability — suitable for patients requiring completely passive guidance |

> Note: from `fourier-grx` v4.4.54 the knee-restriction variant passes the assist ratio to the algorithm again, so `grx.virtual_panel_command_param_3` is adjustable once more, matching the parent task TID 4117 and TID 4306 (in v4.4.53 and earlier the parameter was not passed, the algorithm always received an assist ratio of 0, and joint stiffness was fixed at the most compliant level, Kp = 100, Kd = 10).
>
> Behavior change: when the virtual panel is enabled but this parameter was never sent, the panel default 0.0 still applies, as before; when a joystick is connected the assist ratio now follows the stick value, which the old firmware ignored — that omission is exactly what this fix addresses; when neither a joystick nor the virtual panel is connected the value is None and the algorithm treats it as "no adjustment" (equivalent to 1.0, Kp = 200, Kd = 20) instead of a fixed 0.

## Module Info

This task has no independent module commands and does not support per-joint control via the module interface.

## Interface Info

Status interface:

| Parameter | Interface Mapping |
|-----------|------------------|
| Task start flag | `task.flag_task_start` |
| Task finish flag | `task.flag_task_finish` |
| Motion ratio | `rehab.motion_ratio` |
| Current assist ratio | `rehab.assist_ratio` |
| Step frequency (steps/min) | `rehab.step_frequency` |
| Reference trajectory position | `rehab.reference_joint_position` |
| Reference trajectory velocity | `rehab.reference_joint_velocity` |
| Reference trajectory position max | `rehab.reference_joint_position_max` |
| Reference trajectory position min | `rehab.reference_joint_position_min` |

> Note: Starting from v4.4.32, `reference_joint_position_max`/`reference_joint_position_min` only cover the joint angle range of the steady-state "cyclic walking/stepping" phase, and do not include transient extremes from the start and end transition phases.

Command interface:

- The upper leg length accepts a single value in the algorithm, so the average of the left and right values is used. Two values are passed, but only their mean is applied.
- The lower leg length accepts a single value in the algorithm, so the average of the left and right values is used. Two values are passed, but only their mean is applied.

| Parameter | Interface Mapping |
|-----------|------------------|
| Upper leg length | `grx.virtual_user_upper_leg_length_left`, `grx.virtual_user_upper_leg_length_right`, averaged |
| Lower leg length | `grx.virtual_user_lower_leg_length_left`, `grx.virtual_user_lower_leg_length_right`, averaged |
| Left knee restriction angle | `grx.virtual_user_knee_restriction_left` |
| Right knee restriction angle | `grx.virtual_user_knee_restriction_right` |
| Step height | `grx.virtual_panel_command_param_1` |
| Step period | `grx.virtual_panel_command_param_2` |
| Assist ratio | `grx.virtual_panel_command_param_3` |
| Start motion flag | `grx.virtual_panel_command_start` |
| Stop motion flag | `grx.virtual_panel_command_stop` |

## Principle Explanation

### Algorithm Operation

This task combines common knee restriction, in-place generation, and adjustable PD in sequence:

1. **Restricted geometry**: `θ=max(θ_left,θ_right)` applies to both knees, with `α=atan2(L_s·sinθ,L_t+L_s·cosθ)`, `β=θ−α`, and `h=L_t·cosα+L_s·cosβ`. Current restriction is not independent by side.
2. **Reference generation**: the swing foot follows half-cosine lift and sinusoidal fore/aft motion back to its origin. IK produces joint angles before `q_knee=max(q_knee,θ)`. Foot lift and period define the trajectory; `r` does not enter geometry.
3. **Startup PD interpolation**: `Kp=100+100r` and `Kd=10+10r` are written only in `STAGE_INIT/STAGE_START`. Feedback `τ=Kp(q_ref−q_meas)+Kd(ω_ref−ω_meas)` means `r` changes corrective strength when the patient deviates from the restricted trajectory.
4. **Fixed cyclic settings**: load detection and automatic ramping are disabled, and assist changes require a restart. The reference knee is clipped to `θ`, but measured knee position can deviate under low stiffness, so the reference is not a strict measured-safety boundary.

In short, `θ` controls how much flexion the reference retains, while `r` controls how strongly the device requires the actual motion to follow it.

### Rehabilitation and Clinical Use

- Confirm that restrictions lie within the comfortable clinical range before adjusting assist. To encourage participation, reduce stiffness gradually while checking actual knee angles and compensation rather than pursuing deviation for its own sake.
- Higher stiffness follows the restricted trajectory more strongly and can increase interaction near its boundary. For pain, resistance, or abnormal torque, stop and inspect restriction, foot lift, and assist together.
- Restart after changing assist. Begin with low foot lift and a slow rhythm under external support. Deviation and torque are not direct measures of strength or rehabilitation effect.

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

> Compatibility: this task has been available since `fourier-grx` v4.2.6; `rehab.step_frequency` (steps/min) has been reported since v4.4.46, and from v4.4.54 the assist ratio is passed to the algorithm again (`grx.virtual_panel_command_param_3` is adjustable); see the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
