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

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Assisted Forward Walking (PD Mode) | **4116** | Assist (PD Mode) |

Task Description:

- The robot uses the given parameters to generate a joint trajectory sequence for forward walking, and the actuators track that trajectory to achieve assisted forward walking.

Task Parameters:

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| Upper leg length | `float` | 0.5 | [0.3, 0.6] | The robot's upper leg (thigh) length, in m. |
| Lower leg length | `float` | 0.5 | [0.3, 0.6] | The robot's lower leg (shank) length, in m. |
| Step length | `float` | 0.5 | [0.2, 0.8] | The length of each step, in m. |
| Walking speed | `float` | 0.5 | [0.1, 1.2] | The target forward speed, in m/s. Single-step duration = step length ÷ walking speed (e.g., with step length 0.5 m and speed 0.5 m/s, each step takes approximately 1.0 s). |
| Assist ratio | `float` | 0.0 | [0.0, 1.0] | Scaling factor for joint PD control stiffness, in the range [0.0, 1.0]. A lower value makes joints more compliant, leaving more room for the patient's own effort; a higher value increases joint stiffness and trajectory-tracking capability. |
| Base height (pelvis height) | `float` | None | [0.6, 1.2] | The height of the base (pelvis) above the ground while walking, in m. When ≤ 0 or not sent, it is automatically set to the sum of the thigh and shank lengths. Values outside the range are clipped. Takes effect at the next start of walking (trajectory regeneration); changes made while walking do not affect the trajectory currently being executed. |
| Step lift height | `float` | 0.1 | [0.05, 0.2] | The maximum lift height of the swing foot, in m. When ≤ 0 or not sent, the default value is used. Values outside the range are clipped. Takes effect at the next start of walking (trajectory regeneration); changes made while walking do not affect the trajectory currently being executed. |
| Double-support ratio | `float` | 0.2 | [0.0, 0.3] | The proportion of the double-support phase within a single step cycle. Valid range [0.0, 0.3]: an explicit 0.0 produces a trajectory with zero double support (single support only); values above 0.3 are clipped to 0.3; negative values (including -1) restore the default 0.2; if the field has never been sent since controller startup, the default 0.2 also applies; omitting it afterwards does not reset an already-latched value. **This task uses the DSP gait generator, and this parameter participates in trajectory generation**. Takes effect at the next start of walking (trajectory regeneration); changes made while walking do not affect the trajectory currently being executed. |
| Start motion flag | `bool` | false | (true, false) | Whether to start motion. true = start; false = do not start (has no effect if motion is already running). |
| Stop motion flag | `bool` | false | (true, false) | Whether to stop motion. true = stop; false = continue walking. |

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

> Recommendation:
> - A step length between 0.5× and 1.0× the walking speed tends to produce good walking results. For example, at a walking speed of 0.5 m/s, a step length of 0.25 m to 0.5 m is recommended.

> When it takes effect: the assist ratio is written into the joint PD gains only while the task is in its start stage (`STAGE_INIT` / `STAGE_START`). Changing it during walking or stepping does not change the current stiffness — the task must be restarted.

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

> Note: Since v4.4.32, `reference_joint_position_max`/`reference_joint_position_min` only report the joint angle range during the steady-state phase of "cyclic walking/marking time", excluding transient extrema during the start-up and finishing transition phases.

Command interface:

- The upper leg length accepts a single value in the algorithm, so the average of the left and right values is used. Two values are passed, but only their mean is applied.
- The lower leg length accepts a single value in the algorithm, so the average of the left and right values is used. Two values are passed, but only their mean is applied.

| Parameter | Interface Mapping |
|-----------|------------------|
| Upper leg length | `grx.virtual_user_upper_leg_length_left`, `grx.virtual_user_upper_leg_length_right`, averaged |
| Lower leg length | `grx.virtual_user_lower_leg_length_left`, `grx.virtual_user_lower_leg_length_right`, averaged |
| Step length | `grx.virtual_panel_command_param_1` |
| Walking speed | `grx.virtual_panel_command_param_2` |
| Assist ratio | `grx.virtual_panel_command_param_3` |
| Base height (pelvis height) | `grx.virtual_panel_command_param_6` |
| Step lift height | `grx.virtual_panel_command_param_7` |
| Double-support ratio | `grx.virtual_panel_command_param_8` |
| Start motion flag | `grx.virtual_panel_command_start` |
| Stop motion flag | `grx.virtual_panel_command_stop` |

## Principle Explanation

### Algorithm Operation

This task combines a DSP gait generator with adjustable PD feedback, separating **trajectory shape** from **tracking stiffness**:

1. **DSP geometry**: `T_step=S_g/v` establishes each step. Single-support COM motion follows `ẍ=(g/h)x`, double support transfers the COM between feet, and the swing foot follows parameterized advance and lift profiles. Two-link inverse kinematics converts every frame to hip/knee angles, followed by URDF conversion and velocity differentiation. The double-support parameter `param_8` participates in trajectory generation.
2. **Assist interpolation**: only during startup, `r∈[0,1]` maps to `Kp=100+100r` and `Kd=10+10r` for all four rotary joints. The trajectory array is not regenerated when `r` changes; only feedback response changes.
3. **Torque formation**: `τ≈Kp(q_ref−q_meas)+Kd(ω_ref−ω_meas)` shows the effect. Low `r` produces less opposition to the same active deviation, while high `r` corrects errors more strongly toward passive guidance.
4. **Execution**: start, loop, and ending stages retain common state-machine and position-smoothing logic, but load detection and automatic gain ramping are disabled so they cannot overwrite manual assist. Changes to `r` require a restart.

Assist ratio is not a torque percentage. `r=0` retains buttery PD torque, and `r=1` is only soft-tier feedback—not a claim that the robot supplies 100% of the patient's movement.

### Rehabilitation and Clinical Use

- For patients with some active movement, start with enough guidance to maintain a safe action and gradually reduce the ratio under therapist protection. Increase it when stronger passive guidance is needed; a lower value is not universally better.
- Stop and restart after each ratio change, then reassess. Tracking error reflects divergence from the reference but is also shaped by device mechanics and PD control, so it is not a direct measure of strength or recovery.
- Set step length, speed, and foot lift before adjusting stiffness. Stop for pain, marked resistance, abnormal compensation, or fatigue. This task does not guarantee dynamic balance, so external support and guarding remain necessary.

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

## Update Log

- Added in `fourier-grx` v4.0.0.
- `fourier-grx` v4.4.46 added the `rehab.step_frequency` reporting interface (unit: steps/min).
- `fourier-grx` v4.4.48 added the base height / step lift height / double-support ratio parameter interfaces.
- `fourier-grx` v4.4.70: ⚠️ the keyboard default walking speed doubles from 0.25 to 0.5 m/s (`T_step = step_length / walk_velocity`, so step duration halves at the same step length; the old 0.25 was below the gait generators' own 0.5 default and is now aligned). Panel and host settings still take precedence. This task still interpolates PD gains between buttery and soft according to the assist ratio, using neither medium nor hard, so the hard tier's rise to kp 1500 / kd 90 does not affect it; the inherited gait smoothing filter cutoff (2.5 → 8.0 Hz) and total delay compensation (0.06 → 0.03 s) do apply.
- `fourier-grx` v4.4.71: **the v4.4.70 tuning is reverted** — the inherited gait smoothing filter cutoff returns to 2.5 Hz and the total delay compensation to 0.06 s. This task still interpolates between buttery (kp 100 / kd 10) and soft (kp 200 / kd 20) according to the assist ratio rather than using medium, so the hard tier's rise and reversion never reached it. ⚠️ The keyboard walking default stays at 0.5 m/s (not reverted); panel and host settings take precedence.
