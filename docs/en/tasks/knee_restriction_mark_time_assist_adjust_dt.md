---
layout: default
title: Assisted Marching in Place (Knee Restriction, dt Mode)
parent: Task Description
nav_order: 4.254
has_toc: true
nav_exclude: true
---

# Assisted Marching in Place (Knee Restriction, dt Mode)

* TOC
{:toc}

This page describes the knee-restricted variant of assisted marching in place (TID 4306) and its differences from [Assisted Marching in Place (dt Mode)](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_dt) (TID 4119). It is intended for developers who send task commands from the host computer or a panel.

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Assisted Marching in Place (Knee Restriction, dt Mode) | **4306** | Assist (dt Mode) |

Applicable models: M4L.

The task applies the larger of the two knee restriction inputs as a common minimum flexion reference for both knees, and derives base height from that angle and the leg lengths. Assist ratio, time scaling, and automatic assist behave as in 4119.

## Task Parameters

| Parameter | Type | Default | Range | Description |
|---|---|---|---|---|
| Left knee restriction angle | `float` | 0.0 | [0.0, 1.0] | Left-leg restriction input, in rad. For value semantics, see [Knee Restriction Angle](#knee-restriction-angle). |
| Right knee restriction angle | `float` | 0.0 | [0.0, 1.0] | Right-leg restriction input, in rad. For value semantics, see [Knee Restriction Angle](#knee-restriction-angle). |

All other parameters (thigh length, shank length, step lift height, step cycle, assist ratio, assist trigger force upper/lower, auto assist mode flag, start/stop motion flags) keep the same names, types, defaults, and ranges as TID 4119; see the [TID 4119 page](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_dt).

This task has no base-height parameter, and `grx.virtual_panel_command_param_6` has no effect on this task. Base height is derived from the common knee angle and leg lengths; see [Algorithm Operation](#algorithm-operation).

### Knee Restriction Angle

- Both inputs are candidate restrictions. The algorithm uses `θ=max(θ_left,θ_right)` as the common minimum flexion reference for both knees; the smaller side does not receive a smaller restriction.
- Unsent virtual-user values default to 0.0 on both sides (no restriction). When no virtual-user input source is connected, missing values fall back to 0.2 rad (about 10°).
- The angle acts on the reference trajectory and clamps both knee references to at least `θ`. It is not an independent mechanical stop on the actual joints; when clinical restrictions differ by side, device behavior follows the larger requirement.

| Restriction Angle | Effect |
|---|---|
| 0.0 | No restriction; knee can fully extend |
| 0.3 | Knee maintains at least ~17° of bend throughout motion |
| 0.5 | Knee maintains at least ~28.6° of bend throughout motion |
| 1.0 | Knee maintains at least ~57.3° of bend throughout motion (strong restriction) |

## Interface Info

The state interface is the same as TID 4119; fields and reporting semantics are described in [Interface Info](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_dt#interface-info).

Command mappings added by this task:

| Parameter | Interface Mapping |
|---|---|
| Left knee restriction angle | `grx.virtual_user_knee_restriction_left` |
| Right knee restriction angle | `grx.virtual_user_knee_restriction_right` |

All other command mappings are the same as TID 4119, and `grx.virtual_panel_command_param_6` has no effect on this task. This task has no independent module commands and does not support per-joint control through the module interface.

## Current Behavior and Limits

- The restriction only constrains the reference trajectory. Actual knee motion is set by medium-tier PD tracking and patient interaction; a lower assist ratio (slower playback) only lengthens following time and does not reduce the restricted posture or joint stiffness.
- PD stays on the medium tier throughout, with load detection and automatic stiffness ramping disabled. Model-specific values are listed in [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters).
- The assist ratio only scales reference-trajectory time (`play_speed = 0.5 + 0.5r`); it does not change the knee restriction, lift height, or PD gains. Value semantics and the automatic assist decision are described in the [parent task](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_dt).
- Automatic assist compares absolute torque thresholds only during the swing phase of the target leg on the loop segment, with `G < 0` and a negative hip reference velocity (`G` is the gravity compensation torque for that side). It raises the ratio at +2.0/s when measured torque exceeds the assist trigger force upper limit (`param_4`) and lowers it at -0.05/s when torque falls below the lower limit (`param_5`), clamped to [0.0, 1.0].
- Setting the stop flag to true stops the robot gradually, not immediately. For an immediate stop, use the emergency stop or [Servo Off](/fourier-grx-M4/docs/en/tasks/servo_off) (TID 36).

### Rehabilitation Guidance

- Set each knee restriction to the patient's actual knee range, then start with low lift, a long cycle, and a low assist ratio.
- Automatic-assist torque includes both patient and device contributions and may come from spasticity, resistance, or device load; it is not a direct measure of voluntary effort. Validate thresholds for each patient, and stop the task to reassess on sudden acceleration, left/right asymmetry, or instability (in the current implementation, once automatic assist is enabled it is not turned off by setting `switch_1` to false, while running or on task exit).
- Continuously observe actual knee angle, left/right loading, pain, and fatigue, and keep external support in place. Task completion or a steady cadence does not show that training is safe or effective. See the [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide) for the workflow and stop criteria.

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

## Failure and Exception Handling

| Situation | System behavior | Recovery |
|---|---|---|
| Left and right restrictions differ | The larger value applies to both knees | Evaluate the device against the larger requirement; the task cannot provide asymmetric left/right restriction |
| Automatic assist causes persistent acceleration, asymmetry, or rhythm oscillation | The algorithm only applies torque gating and clamping; there is no automatic exit. Once the auto assist flag is set by `switch_1`, it is not reset while running or on task exit (setting `switch_1` to false has no effect) | Stop the task immediately; in the current implementation, restart the controller to clear the automatic-assist flag, then enter the task with `switch_1` false and set the assist ratio (`param_3`) manually |
| Stop flag set to true | Stops gradually, not immediately | Use the emergency stop or Servo Off for an immediate stop |
| Host heartbeat or actuator communication loss, or emergency stop | The machine protection path takes over, independent of this task's stop flag | See [High-Damping Protection](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping) and [Heartbeat and Disconnect Protection](/fourier-grx-M4/docs/en/reference/communication#heartbeat-and-disconnect-protection) |

## Related Tasks

- [Assisted Marching in Place (dt Mode)](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_dt): TID 4119; parent task for parameters, interfaces, and assist behavior.
- [Assisted Marching in Place (Knee Restriction, PD Mode)](/fourier-grx-M4/docs/en/tasks/knee_restriction_mark_time_assist_adjust_pd): TID 4304; assist through PD stiffness.
- [Assisted Forward Walking (Knee Restriction, dt Mode)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_assist_adjust_dt): TID 4305; walking version with the same restriction rule.
- [Passive Marching in Place (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_mark_time_passive): TID 4302; no assist.
- [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters): medium-tier values and model differences.
- [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide): knee restriction setup, workflow, and stop criteria.
- [Task Description](/fourier-grx-M4/docs/en/tasks): all task IDs and applicable models.

## Principle Explanation

### Algorithm Operation

The task fixes the knee-restriction geometry first, then reuses the trajectory time scaling of 4119:

1. **Common restriction and base height**: `θ=max(θ_left,θ_right)` applies to both knees. Two-link relations `α=atan2(L_s·sinθ, L_t+L_s·cosθ)` and `β=θ−α` give base height `h=L_t·cosα+L_s·cosβ`. `L_t` and `L_s` are the mean left/right leg lengths, and the inputs do not act independently.
2. **Restricted envelope**: half-cosine foot lift and sinusoidal fore/aft motion form the in-place cycle. After inverse kinematics, `q_knee=max(q_knee,θ)` is applied. The envelope is fixed before assist starts, and assist does not rerun inverse kinematics.
3. **Time scaling and automatic assist**: assist only changes the playback clock of the reference trajectory (`v_play=0.5+0.5r`); it does not recompute knee angles or add torque. Gating and rates for automatic assist are described in the [parent task principle section](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_dt#principle-explanation).
4. **Output boundary**: the reference always satisfies the lower knee bound `θ`; actual knee motion still depends on PD tracking and patient interaction.

> Compatibility: This task has been available since `fourier-grx` v4.2.6; this page describes the default behavior from v4.4.97 onward. Version history: [Changelog](/fourier-grx-M4/docs/en/changelog).
