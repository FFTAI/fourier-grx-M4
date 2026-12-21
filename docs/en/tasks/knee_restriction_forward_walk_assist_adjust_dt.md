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

This page documents how TID 4305 differs from the parent task, for developers sending task commands from a host or panel. Except for the knee restriction parameters, the two knee restriction inputs, and the base-height difference below, all other parameters, interfaces, and assist logic are identical to [Assisted Forward Walking (dt Mode)](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_dt) (TID 4118).

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Assisted Forward Walking (Knee Restriction, dt Mode) | **4305** | Assist (dt Mode) |

Applicable models: M4L (P1 / T1 / T2).

The task adds a minimum knee flexion constraint for both legs to the parent DSP forward gait, and base height is derived from the restriction angle and leg lengths.

## Task Parameters

| Parameter | Type | Default | Range | Description |
|---|---|---|---|---|
| Left knee restriction angle | `float` | 0.0 | [0.0, 1.0] | Left-leg restriction input, in rad. Both legs use the larger of the left and right inputs as the common minimum flexion reference; 0.0 means no restriction (full extension allowed). |
| Right knee restriction angle | `float` | 0.0 | [0.0, 1.0] | Right-leg restriction input, in rad. Both legs use the larger of the left and right inputs as the common minimum flexion reference; 0.0 means no restriction (full extension allowed). |

All other parameters match the parent task, including upper leg length, lower leg length, step length, walking speed, assist ratio, auto assist mode flag, step lift height, double-support ratio, and the start/stop flags; see [Parent Task Parameters](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_dt#task-parameters) for their types, defaults, ranges, units, and meanings. The base-height row (`grx.virtual_panel_command_param_6`) in the parent table does not apply to this task.

> **Knee Restriction Values and Missing Inputs**
>
> Unsent virtual-user inputs default to 0.0 on both sides; when no virtual-user source is connected, missing values fall back to 0.2 rad (about 10°). The left/right inputs are candidate restrictions. Current code first computes `θ=max(θ_left,θ_right)`, then clamps both knee references to at least `θ`.
>
> This affects the algorithmic reference, not independent mechanical stops on the actual joints. When clinical restrictions differ by side, interpret device behavior using the larger restriction requirement.
>
> | Restriction Angle | Effect |
> |---|---|
> | 0.0 | No restriction; knee can fully extend (default) |
> | 0.3 | Knee maintains at least ~17° of bend throughout motion |
> | 0.5 | Knee maintains at least ~28.6° of bend throughout motion |
> | 1.0 | Knee maintains at least ~57.3° of bend throughout motion (strong restriction) |

## Interface Info

This task adds only the two knee restriction inputs; the status interface and all other command interfaces match the parent task.

| Parameter | Interface Mapping |
|---|---|
| Left knee restriction angle | `grx.virtual_user_knee_restriction_left` |
| Right knee restriction angle | `grx.virtual_user_knee_restriction_right` |

Upper and lower leg lengths are still averaged across left and right, and feed both trajectory generation and base-height calculation. Status fields (`task.flag_task_start`, `rehab.assist_ratio`, `rehab.step_frequency`, etc.) and mappings for step length, walking speed, assist ratio, step lift height, double-support ratio, auto assist switch, and start/stop are in the [Parent Interface Info](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_dt#interface-info).

This task has no independent module commands and does not support per-joint control through the module interface.

## Current Behavior and Limits

### Knee Restriction

- The restriction is applied when the trajectory is generated at start; the current trajectory's angular envelope then stays fixed. Changing the restriction while walking does not regenerate the trajectory and takes effect at the next start.
- The restriction sets only a lower bound on the reference knee angle. Whether the actual knee stays at or above it depends on the parent task's medium-tier PD, patient interaction, and external constraints.

### Assist and Automatic Assist

- The assist ratio scales reference playback speed only; it does not change the knee restriction `θ`, PD gains, or the trajectory's angular envelope. For the mapping and value table, see [Assist Ratio and Playback Speed](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_dt#assist-ratio-and-playback-speed).
- Automatic assist adjusts the ratio from measured hip torque; the gating rule, update rates, and clamping are in [Automatic Assist Decision](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_dt#automatic-assist-decision).
- This task does not read the pause flag (`grx.virtual_panel_command_pause`) or the torque-protection limit (`grx.virtual_panel_command_param_9`), and it does not run task-level torque protection; once the automatic-assist flag is set by `switch_1`, it is not reset automatically.

### Rehabilitation Guidance

- Set the restriction from the clinical range first, then start with shorter steps, lower foot lift, and a slower rhythm. Lowering the assist ratio only adds following time; it does not relax the restriction or reduce joint stiffness.
- Automatic assist cannot distinguish voluntary effort, spasticity, or mechanical resistance. With restricted patients, monitor knee angle and rhythm continuously. On unexpected acceleration, asymmetry, or torque, stop the task immediately. In the current implementation, once the automatic-assist flag is set by `switch_1`, it is not reset while running or on task exit (setting `switch_1` to false has no effect); to continue, restart the controller and enter the task again with `switch_1` false to use `param_3` manually.
- Fall protection and clinical supervision remain necessary; see the [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide) for the training workflow and stop criteria.

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

## Failure and Exception Handling

| Situation | System behavior | Recovery |
|---|---|---|
| Left and right restrictions differ | Both knees use `θ=max(θ_left,θ_right)`; there are no independent per-side limits | Set both sides to the larger requirement; do not expect per-side independence |
| Restriction changed while walking | The current trajectory is not regenerated; the change takes effect at the next start | Stop and restart the task |
| Base height adjusted via `param_6` | The parameter is ignored; base height is computed from the restriction and leg lengths | Adjust the restriction or leg lengths |
| Effective restriction larger than commanded (for example, 0.0) | With no virtual-user source connected, missing values fall back to 0.2 rad (about 10°) | Check the input source and sent values; assess the effective angle |

Host communication loss, emergency stop, and other machine protection paths are independent of this task's stop flag; see the [Parent Failure and Exception Handling](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_dt#failure-and-exception-handling).

## Related Tasks

- [Task Description](/fourier-grx-M4/docs/en/tasks): all task IDs, applicable models, and categories.
- [Assisted Forward Walking (dt Mode)](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_dt): TID 4118, parent task; parameters, interfaces, and assist logic.
- [Assisted Forward Walking (Knee Restriction, PD Mode)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_assist_adjust_pd): TID 4303, PD-assist version of the same knee restriction.
- [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide): training workflow, supervision, and stop criteria.

## Principle Explanation

### Knee Restriction in Trajectory Generation

1. **Common restriction and base height**: `θ=max(θ_left,θ_right)` applies to both knees. `α=atan2(L_s·sinθ,L_t+L_s·cosθ)`, `β=θ−α`, and `h=L_t·cosα+L_s·cosβ` determine base height, so the two inputs are not independent limits.
2. **Restricted DSP trajectory**: single-support COM motion follows `ẍ=(g/h)x`, with COM transfer during double support; foot paths become hip/knee angles through two-link IK, followed by `q_knee=max(q_knee,θ)` and smoothing. The angular envelope is fixed at this stage.
3. **Time scaling is independent of the restriction**: trajectory time advances by `play_speed`; manual or automatic assistance changes only reference-frame dwell time. Actual joint tracking of the reference knee angle depends on PD, patient interaction, and external constraints.

> Compatibility: this task has been available since `fourier-grx` v4.2.6, and from v4.4.54 the assist ratio is passed to the algorithm again (`grx.virtual_panel_command_param_3` is adjustable); all other behavior and version differences match the [parent task](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_dt). See the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
