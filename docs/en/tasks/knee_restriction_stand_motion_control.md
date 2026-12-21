---
layout: default
title: Standing Posture Control (Knee Restriction)
parent: Task Description
nav_order: 4.23
has_toc: true
nav_exclude: true
---

# Standing Posture Control (Knee Restriction)

* TOC
{:toc}

## Task Info

The task slowly restores the robot from its current posture to a standing target with a minimum knee flexion angle, for users who cannot safely reach full knee extension and for developers configuring the task.

| Task | Task ID (TID) | Control |
|---|---|---|
| Standing Posture Control (Knee Restriction) | **4300** | PD |

Applicable model: M4L. The task has no independent module commands and does not support per-joint control through the module interface.

## Task Parameters

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| Upper leg length | `float` | 0.5 | [0.3, 0.6] | Thigh length in m; left and right values are averaged, and the algorithm uses a single value. |
| Lower leg length | `float` | 0.5 | [0.3, 0.6] | Shank length in m; left and right values are averaged, and the algorithm uses a single value. |
| Left knee restriction angle | `float` | 0.0 | [0.0, 1.0] | Left restriction input in rad; 0.0 means no restriction (full extension allowed). |
| Right knee restriction angle | `float` | 0.0 | [0.0, 1.0] | Right restriction input in rad; 0.0 means no restriction (full extension allowed). |
| Enable torque protection | `bool` | false | (true, false) | Enables torque protection; when on, measured torques of the four rotary joints are monitored against the torque protection limit. Read from virtual-panel `switch_1`; requires virtual-panel support to be enabled. |
| Torque protection limit | `float` | 0.0 | [0.0, 200.0] | Maximum torque allowed on any of the four rotary joints during standing, in Nm; effective only when torque protection is enabled. The code clamps the value to 0.0–200.0; the virtual-panel default is 0.0, so send a limit greater than 0 before enabling protection. |

> The leg-length and restriction ranges in the table are Web debug host input limits; the task code does not validate them further: leg lengths are averaged left/right and `θ` takes the larger left/right input.
>
> **How the restriction is combined**: The left and right inputs are candidates; the task uses `θ=max(θ_left,θ_right)` as the common minimum flexion reference for both legs, so the larger side sets the stance for both. When virtual-user parameters are not provided, both inputs default to 0.0; when no virtual-user input source is connected, the task falls back to 0.2 rad (about 10°) for missing values. This angle shapes the algorithmic reference, not independent mechanical stops on the joints.
>
> | Restriction angle | Effect |
> |-------------------|--------|
> | 0.0 | No restriction; the knee can fully extend (default) |
> | 0.3 | Knee maintains at least ~17° of bend throughout motion |
> | 0.5 | Knee maintains at least ~28.6° of bend throughout motion |
> | 1.0 | Knee maintains at least ~57.3° of bend throughout motion (strong restriction) |

## Interface Info

### State Interface

| Parameter | Interface Mapping |
|-----------|-------------------|
| Task start flag | `task.flag_task_start` |
| Task finish flag | `task.flag_task_finish` |
| Motion ratio | `rehab.motion_ratio` |

### Command Interface

| Parameter | Interface Mapping |
|-----------|-------------------|
| Upper leg length | `grx.virtual_user_upper_leg_length_left`, `grx.virtual_user_upper_leg_length_right`, averaged |
| Lower leg length | `grx.virtual_user_lower_leg_length_left`, `grx.virtual_user_lower_leg_length_right`, averaged |
| Left knee restriction angle | `grx.virtual_user_knee_restriction_left` |
| Right knee restriction angle | `grx.virtual_user_knee_restriction_right` |
| Enable torque protection | `grx.virtual_panel_command_switch_1` |
| Torque protection limit | `grx.virtual_panel_command_param_9` |

The algorithm accepts a single leg length, so the two fields per side are averaged. State fields and protection commands have the same semantics as in [Standing Posture Control](/fourier-grx-M4/docs/en/tasks/stand_motion_control#interface-info).

## Current Behavior and Limits

The task reuses the TID 4020 state machine and replaces the standing target with a flexed stance computed from the leg lengths and knee restriction. The stages and shared mechanisms are listed below; details not covered here are the same as in [Standing Posture Control](/fourier-grx-M4/docs/en/tasks/stand_motion_control#current-behavior-and-limits).

| Stage | Duration | Behavior |
|-------|----------|----------|
| 1. Damping warm-up | 0.2 s | `Kp=0`; the position target follows the measured position, leaving only `Kd` damping; the medium tier is restored afterwards. |
| 2. Posture interpolation | about 5 s | Latches the measured position `q0` at the end of warm-up and interpolates with `q_ref=q0+(q_stand−q0)·min(t/5,1)`; `q_stand=[−α,θ,−α,θ]`, not `[0,0,0,0]` as in TID 4020. |
| 3. Settle check | 0.2 s, up to 2.5 s | Enters hold after 0.2 s in a row with position change within the window `max(abs(q_meas−q_window)) ≤ 0.01 rad` and `max(abs(ω_meas)) ≤ 0.05 rad/s`; on timeout, logs a warning and proceeds. |
| 4. Stiffness ramp and hold | 1.0 s, then continuous hold | `Kp`/`Kd` ramp linearly from medium to rock; rock is kp `[5000,2500,5000,2500]` / kd `[120,60,120,60]` on all models; the knee-restricted target is unchanged. |

- Medium-tier gains: M4LP1 kp `[350×4]` / kd `[25×4]`; M4LT1 / M4LT2 kp `[500×4]` / kd `[30×4]`.
- `motion_ratio` stays capped at 99.9% until rock is reached, and `flag_task_finish` is delayed to match; 100% and the finish flag are reported only at rock.
- Setting the algorithm model's `flag_settle_check` to False in code (there is no external interface), or having no position feedback, restores time-only arrival.
- Torque protection is an independent branch: with the switch on and a valid limit, measured torque on any of the four rotary joints must remain above the limit for 0.1 s continuously (5 cycles at 50 Hz, 10 at 100 Hz, 20 at 200 Hz); any cycle at or below the limit resets the count. Panel switch `switch_1` and limit `param_9` are read every control cycle, so changes take effect immediately.
- On trip the task exits immediately to `TASK_IDLE`; `flag_robot_torque_protection` is set and latched and is not cleared when the task exits. Recovery steps are in [Failure and Exception Handling](#failure-and-exception-handling).
- Torque protection reads the measured torques of the four rotary joints, not reference angles; `θ` cannot restrict additional motion caused by external forces and does not replace mechanical stops or clinical supervision.
- The knee restriction is the only input that changes the knee angle; the task has no other adjustable target angle or motion duration.

### Rehabilitation Guidance

- Assess passive knee extension, pain, and spasticity for each leg before setting the inputs, and leave an individualized safety margin; the larger input applies to both legs, so check the overall stance for the side needing more restriction. Do not use this parameter to force progressive extension.
- A larger restriction produces a more flexed support posture and changes loading and torque demand. Introduce it briefly under suspension or fall protection, and observe actual knee angles, trunk compensation, and torque rather than relying on target angles alone.
- This is not active sit-to-stand or balance training; `motion_ratio=100%` only indicates that the device sequence completed. Stop and reassess on pain, resistance, or abnormal torque.
- See the [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide) for the training workflow, supervision, and stop criteria.

> Clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, product instructions, or local safety procedures.

## Failure and Exception Handling

| Condition | System behavior | Recovery |
|-----------|-----------------|----------|
| Torque protection trips (`switch_1` on, any rotary-joint measured torque above `param_9`) | Exits the task immediately and switches to `TASK_IDLE`; `flag_robot_torque_protection` is set and latched | Write `clear_flag_robot_torque_protection` from the host (see [robot/server State Information](/fourier-grx-M4/docs/en/reference/user#robotserver-interface-protocol-state-information)), check the load and limit, then re-issue the task |
| Settle check timeout (2.5 s) | Logs a warning and enters the hold stage; the task does not abort | Check for joint sticking, excessive load, or mismatched PD parameters |

## Related Tasks

- [Standing Posture Control](/fourier-grx-M4/docs/en/tasks/stand_motion_control): base task (TID 4020); shares the state machine, PD tiers, settle check, and torque protection.
- [Passive Forward Walking (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_passive): same knee-restriction input rule, used for walking (TID 4301).
- [Passive Marching in Place (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_mark_time_passive): same rule, used for marching in place (TID 4302).
- [Task List](/fourier-grx-M4/docs/en/tasks): all task IDs and categories.
- [robot/server State Information](/fourier-grx-M4/docs/en/reference/user#robotserver-interface-protocol-state-information): torque-protection flag and clear field.

## Principle Explanation

### Standing Geometry

Knee-restricted standing constructs a flexed standing target directly from two-link geometry, then hands it to the TID 4020 interpolation and hold flow:

- With thigh and shank lengths `L_t` and `L_s` and a common restriction `θ`, the hip and knee angles are decomposed as `α=atan2(L_s·sinθ,L_t+L_s·cosθ)` and `β=θ−α`.
- The standing target is `q_stand=[−α,θ,−α,θ]`; the corresponding geometric base height is `h=L_t·cosα+L_s·cosβ`.
- A larger `θ` tilts the stance forward and lowers it.

> Compatibility: TID 4300 has been available since `fourier-grx` v4.2.6. This page describes the default behavior of v4.4.85 and later; earlier versions differ in PD tier, torque-protection debounce, settle check, stiffness ramp, and protection-flag latching. Forwarding the explicit `Kp=0` to the actuator during the damping warm-up takes effect from v4.4.103 (fourier-core 3.3.2); earlier builds skipped the zero and kept the previous `Kp`. See the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
