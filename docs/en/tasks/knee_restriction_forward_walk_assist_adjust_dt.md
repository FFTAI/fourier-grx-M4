---
layout: default
title: Assisted Forward Walking (Knee Restriction, dt Mode)
parent: Task Description
nav_order: 4.242
has_toc: true
nav_exclude: true
---

# Assisted Forward Walking (Knee Restriction, dt Mode)

* TOC
{:toc}

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Assisted Forward Walking (Knee Restriction, dt Mode) | **4305** | Assist (dt Mode) |

Task Description:

- The robot uses the given parameters to generate a joint trajectory sequence for forward walking, and the actuators track that trajectory to achieve assisted forward walking.
- When the "stop motion flag" is set to true, the robot will gradually stop rather than halt immediately.
- Assist intensity is controlled by the assist ratio: a higher value speeds up trajectory playback (closer to a normal walking pace); a lower value slows playback down, giving the patient more time to follow the motion.
- An automatic assist mode is available. When the "auto assist mode flag" is enabled, the robot automatically adjusts the assist ratio based on measured joint torques, with no manual setting required.

Task Parameters:

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| Upper leg length | `float` | 0.5 | [0.3, 0.6] | The robot's upper leg (thigh) length, in m. |
| Lower leg length | `float` | 0.5 | [0.3, 0.6] | The robot's lower leg (shank) length, in m. |
| Left knee restriction angle | `float` | 0.0 | [0.0, 1.0] | Left restriction input in rad. The larger of the left/right inputs becomes the common minimum flexion reference for both knees. 0.0 means no restriction (full extension allowed). |
| Right knee restriction angle | `float` | 0.0 | [0.0, 1.0] | Right restriction input in rad. The larger of the left/right inputs becomes the common minimum flexion reference for both knees. 0.0 means no restriction (full extension allowed). |
| Step length | `float` | 0.5 | [0.2, 0.8] | The length of each step, in m. |
| Walking speed | `float` | 0.5 | [0.1, 1.2] | The target forward speed, in m/s. Single-step duration = step length ÷ walking speed (e.g., with step length 0.5 m and speed 0.5 m/s, each step takes approximately 1.0 s). |
| Assist ratio | `float` | 0.0 | [0.0, 1.0] | Scaling factor for trajectory playback speed, in the range [0.0, 1.0]. A higher value plays the trajectory faster (closer to normal walking pace); a lower value plays it slower, giving the patient more time to follow the motion. |
| Auto assist mode flag | `bool` | false | (true, false) | Whether to enable automatic assist mode. When enabled, the algorithm decides every control cycle, whose duration is set by the model's `control_period`: during the swing phase, if the measured hip joint torque exceeds “gravity-compensated torque + 2.0 Nm” the assist ratio increases at +1.0/s, and if it falls below the gravity-compensated torque it decreases at -0.5/s; at 50 Hz this is equivalent to +0.02/-0.01 per control cycle, and both hips can each contribute a step in the same cycle. No manual setting is required. The assist ratio is always clamped to [0.0, 1.0]. While auto mode is on, `param_3` no longer applies. |
| Step lift height | `float` | 0.1 | [0.05, 0.2] | The maximum lift height of the swing foot, in m. When ≤ 0 or not sent, the default value is used. Values outside the range are clipped. Takes effect at the next start of walking (trajectory regeneration); changes made while walking do not affect the trajectory currently being executed. |
| Double-support ratio | `float` | 0.2 | [0.0, 0.3] | The proportion of the double-support phase within a single step cycle. Valid range [0.0, 0.3]: an explicit 0.0 produces a trajectory with zero double support (single support only); values above 0.3 are clipped to 0.3; negative values (including -1) restore the default 0.2; if the field has never been sent since controller startup, the default 0.2 also applies; omitting it afterwards does not reset an already-latched value. **This task uses the DSP gait generator, and this parameter participates in trajectory generation**. Takes effect at the next start of walking (trajectory regeneration); changes made while walking do not affect the trajectory currently being executed. |
| Start motion flag | `bool` | false | (true, false) | Whether to start motion. true = start; false = do not start (has no effect if motion is already running). |
| Stop motion flag | `bool` | false | (true, false) | Whether to stop motion. true = stop; false = continue walking. |

> Note: In this task, the base height is computed automatically from the knee restriction angle and leg lengths; the `grx.virtual_panel_command_param_6` (base height) interface has no effect on this task.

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
> The assist ratio controls pacing by adjusting the trajectory playback speed (play\_speed). The formula is:
>
> - An unsent virtual-panel value defaults to 0.0. Only an actual `None` input, when neither panel nor joystick supplies a value, falls back to 1.0.
> - **play\_speed** = 0.5 + assist ratio × 0.5, so play\_speed ∈ [0.5, 1.0]
> - Trajectory time advance per control cycle: Δt_motion = `control_period` × play\_speed
>
> | Assist Ratio | play\_speed | Effect |
> |--------------|-------------|--------|
> | 0.0 | 0.5 | Trajectory plays at 50% speed; each step takes twice the normal time — suitable for patients with weaker motor ability |
> | 0.5 | 0.75 | Trajectory plays at 75% speed; moderate step frequency |
> | 1.0 | 1.0 | Trajectory plays at normal speed — suitable for patients with near-normal motor ability |

> Recommendation:
> - A step length between 0.5× and 1.0× the walking speed tends to produce good walking results. For example, at a walking speed of 0.5 m/s, a step length of 0.25 m to 0.5 m is recommended.

> Note: from `fourier-grx` v4.4.54 the knee-restriction variant passes the assist ratio to the algorithm again, so `grx.virtual_panel_command_param_3` is adjustable once more, matching the parent task TID 4118 and TID 4306 (in v4.4.53 and earlier the parameter was not passed, so in non-auto-assist mode the trajectory playback speed stayed at 0.5, the slowest level).
>
> Behavior change: when the virtual panel is enabled but this parameter was never sent, the panel default 0.0 still applies (playback speed 0.5), as before; when a joystick is connected the assist ratio now follows the stick value, which the old firmware ignored — that omission is exactly what this fix addresses; when neither a joystick nor the virtual panel is connected the value is None and the algorithm treats it as "no adjustment" (equivalent to 1.0, i.e. playback speed 1.0, the fastest level) instead of a fixed 0. Once auto assist mode is enabled the assist ratio is always adjusted by the algorithm itself and this parameter has no influence.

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
| Step length | `grx.virtual_panel_command_param_1` |
| Walking speed | `grx.virtual_panel_command_param_2` |
| Assist ratio | `grx.virtual_panel_command_param_3` |
| Step lift height | `grx.virtual_panel_command_param_7` |
| Double-support ratio | `grx.virtual_panel_command_param_8` |
| Auto assist mode flag | `grx.virtual_panel_command_switch_1` |
| Start motion flag | `grx.virtual_panel_command_start` |
| Stop motion flag | `grx.virtual_panel_command_stop` |

## Principle Explanation

### Algorithm Operation

This task runs in the order **modify trajectory first, then scale its clock**:

1. **Common restriction and base height**: `θ=max(θ_left,θ_right)` applies to both knees. `α=atan2(L_s·sinθ,L_t+L_s·cosθ)`, `β=θ−α`, and `h=L_t·cosα+L_s·cosβ` determine base height, so the two inputs are not independent limits and `param_6` no longer controls this height.
2. **Restricted DSP trajectory**: single-support COM motion follows `ẍ=(g/h)x`, with COM transfer during double support; foot paths become hip/knee angles through two-link IK, followed by `q_knee=max(q_knee,θ)` and smoothing. The angular envelope is fixed before assist processing.
3. **Manual time scaling**: `v_play=0.5+0.5r` advances trajectory time by `Δt_control·v_play` each cycle, producing approximately `T_base/v_play`. Medium-tier Kp/Kd remain fixed, so `r` changes only reference-frame dwell time.
4. **Automatic time feedback**: during target-leg swing with `G>0` and negative hip reference velocity, `τ_hip>G+2.0 Nm` gives `r+=1.0·dt` and `τ_hip<G` gives `r−=0.5·dt` (at 50 Hz this is equivalent to +0.02/-0.01 per cycle), then clipping. Torque changes subsequent indices only, not restriction, PD gains, or direct effort output.

Even while automatic playback speed varies, the reference retains the same `θ`; actual knee motion still depends on medium PD, patient interaction, and external constraints.

### Rehabilitation and Clinical Use

- Set restrictions from the clinical range, then begin with shorter steps, low foot lift, and slow rhythm. A lower ratio provides more following time but does not relax the knee boundary or reduce joint stiffness.
- Automatic assist reacts to combined patient/device torque and cannot distinguish voluntary effort, spasticity, or mechanical resistance. With restricted patients, watch knee angles and rhythm particularly closely and stop for unexpected acceleration or torque.
- If pain, compensation, or stance instability persists at a slow rhythm, reassess restriction and gait geometry instead of simply changing playback speed. Fall protection and clinical supervision remain necessary.

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

## Update Log

- Added in `fourier-grx` v4.2.6.
- `fourier-grx` v4.4.24 adjusted the auto assist mode increments: from the symmetric ±0.01 to +0.02 (increased when the user pushes) / −0.01 (decreased when the user is not contributing), speeding up the assist response.
- `fourier-grx` v4.4.46 added the `rehab.step_frequency` reporting interface (unit: steps/min).
- `fourier-grx` v4.4.48 added the step lift height / double-support ratio parameter interfaces (the base height is computed automatically from the knee restriction angle and leg lengths).
- `fourier-grx` v4.4.54 passes the assist ratio again, so `grx.virtual_panel_command_param_3` is adjustable once more, consistent with TID 4118 and TID 4306.
- `fourier-grx` v4.4.72 unifies M4LP1 medium-tier kd from `[30,25,30,25]` to `[25×4]` (hip damping 30 → 25, knees unchanged; kp remains `[350×4]`). This task uses that tier throughout and inherits the change; T1/T2 are unchanged.
- `fourier-grx` `m4-lfs` branch: the auto-assist step is now normalised by the control period (+1.0/s / -0.5/s), equivalent to +0.02/-0.01 per cycle at 50 Hz, for consistent behaviour across control frequencies.
