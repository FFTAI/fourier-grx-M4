---
layout: default
title: Passive Forward Walking – Harmonic Fitting
parent: Task Description
nav_order: 4.12
has_toc: true
nav_exclude: true
---

# Passive Forward Walking – Harmonic Fitting

* TOC
{:toc}

## Task Info

This page describes the gait source, panel levels, interfaces, and exception handling of the passive forward walking – harmonic fitting task (TID 4131) for engineers calling task interfaces in developer mode.

| Task | Task ID (TID) | Control |
|---|---|---|
| Passive forward walking – harmonic fitting | **4131** | PD |
| Passive forward walking – harmonic fitting + velocity feedforward | **4113** | PD + velocity feedforward |
| Passive forward walking – harmonic fitting · POSITION + velocity feedforward | **4127** | POSITION + velocity feedforward |

> The POSITION + velocity feedforward variant runs the actuator position loop using the model's position/velocity loop PID; its parameters match the PD variants, and task-side load detection and PD ramping are disabled.

> Before v4.4.69 this task used TID 4113; since v4.4.69 the task is 4131 and 4113 is the PD + velocity-feedforward variant. A host that keeps the old ID calls the feedforward variant, so update the task table after a firmware upgrade. Full mapping: [Task List – Version Compatibility](/fourier-grx-M4/docs/en/tasks#version-compatibility).

Applicable models: M4L (P1 / T1 / T2).

Task description:

- Only the gait source differs from [Passive Forward Walking (4129)](/fourier-grx-M4/docs/en/tasks/forward_walk_passive): 4129 generates joint trajectories online with DSP (LIPM plus double-support Hermite) from step length and walking speed, while this task replays a periodic joint curve sampled from the Fourier (harmonic) coefficients stored in the Fourier-GRX main table.
- The curve shape is fixed, selected from 16 curves by the hip swing amplitude level and the knee restriction level; the cadence level changes timing only, and the three levels are independent.
- 4113 shares the trajectory and panel parameters of 4131 and only adds reference velocity feedforward during execution; FSA v2 fast PD frames on P1/T1 have no velocity field, so the feedforward is dropped at the protocol layer. T2's FSA v3 PD frame can carry `v_radps`, but the firmware semantics and actual effect remain to be confirmed.

## Task Parameters

| Parameter | Type | Default | Range | Description |
|---|---|---|---|---|
| Hip swing amplitude level | `int` | 2 | [1, 4] | First axis of curve selection. The four levels differ almost entirely in hip swing amplitude (see table below). Invalid or unsent values fall back to level 2. |
| Knee restriction level | `int` | 1 | [1, 4] | Second axis of curve selection: levels 1 / 2 / 3 / 4 set the knee extension floor to 0 / 5 / 10 / 15° (the whole knee curve is lifted and the hip shifts forward). Values are clipped to 1..4. |
| Cadence level | `int` | 3 | [1, 6] | Changes timing only, not the curve shape. Level 1 is the slowest (5.25 s per stride) and level 6 the fastest (3.0 s per stride). Invalid or ≤ 0 values keep the current level. |
| Start motion flag | `bool` | false | (true, false) | Whether to start motion. true = start; has no effect if motion is already running. |
| Stop motion flag | `bool` | false | (true, false) | Whether to stop motion. true requests a stop that takes effect at the end of the current loop window. |
| Pause motion flag | `bool` | false | (true, false) | Whether to pause motion. true = pause; the pause flag latches, so leave to another task and re-enter this task (deactivation resets it) or restart the controller to resume. |
| Enable torque protection | `bool` | false | (true, false) | Whether to enable the torque protection feature. |
| Torque protection limit | `float` | None | [0.0, 200.0] | Maximum allowable output torque for any joint during walking, in Nm. Effective only when torque protection is enabled; disabled by default. |

**Hip swing amplitude level → joint angle range** (x4 series with 0° knee restriction, URDF frame, measured from the coefficient table; negative hip = forward swing, positive = backward extension; positive knee = flexion):

| Level | Hip forward peak | Hip backward peak | Hip span | Knee swing peak | Knee extension floor |
|---|---|---|---|---|---|
| 1 | 20.1° | 10.0° | 30.1° | 53.0° | 0° |
| 2 | 23.0° | 13.1° | 36.1° | 55.0° | 0° |
| 3 | 25.0° | 15.1° | 40.1° | 55.0° | 0° |
| 4 | 30.0° | 15.1° | 45.1° | 55.0° | 0° |

> Version difference: `fourier-grx` 4.4.97–4.4.98 used the remapped levels; from 4.4.99 the original levels 1–4 listed here are restored.

**Knee restriction level** (the knee swing peak stays at 55° and the hip shifts forward as the restriction grows; mean hip angles are shown for default hip amplitude level 2):

| Level | Knee extension floor | Knee swing peak | Mean hip angle |
|---|---|---|---|
| 1 (0°) | 0° | 55° | −6.6° |
| 2 (5°) | 5.0° | 55° | −10.7° |
| 3 (10°) | 10.0° | 55° | −14.8° |
| 4 (15°) | 15.0° | 55° | −17.3° |

**Cadence level** ("stride" = one left step + one right step = one full left-right cycle; the requirement range is 3.0 ~ 5.25 s per stride):

| Level | 1 | 2 | 3 (default) | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Target stride time | 5.25 s | 5.00 s | 4.50 s | 4.00 s | 3.50 s | 3.00 s |
| P1 actual stride time (50 Hz, whole 20 ms frames) | 5.24 s | 5.00 s | 4.50 s | 4.00 s | 3.50 s | 3.00 s |
| P1 step time / frequency | 2.62 s / 22.9 | 2.50 s / 24.0 | 2.25 s / 26.7 | 2.00 s / 30.0 | 1.75 s / 34.3 | 1.50 s / 40.0 steps/min |

> T1 (100 Hz) and T2 (200 Hz) quantize to whole 10 ms and 5 ms frames; every target above is an integer multiple of those periods, so their actual stride time equals the target. For custom control periods, use the reported `rehab.gait_stride_time_s`.

> Joint ranges versus hardware travel: hip approximately −30°…+15° (travel −90°…+40°) and knee 0°…55° (travel 0°…110°); every level stays within the limits.

> **Parameters with no effect here**: upper/lower leg length, step length, walking speed, base height, step lift height and double-support ratio. The curve comes from a pre-computed coefficient table with no kinematic/dynamic inversion, so none of these values (including `param_4`~`param_8` and `grx.virtual_user_*_leg_length_*`) participate in generation; the joystick axes do not change the trajectory either and only trigger start/stop.

## Interface Info

### State Interface

| Parameter | Interface Mapping |
|---|---|
| Task start flag | `task.flag_task_start` |
| Task finish flag | `task.flag_task_finish` |
| Task pause flag | `task.flag_task_pause` |
| Motion ratio | `rehab.motion_ratio` |
| Step frequency | `rehab.step_frequency` |
| Current gait key name | `rehab.gait_name` |
| Hip swing amplitude level | `rehab.gait_amplitude_level` |
| Knee restriction level | `rehab.gait_knee_restriction_deg` |
| Cadence level | `rehab.gait_speed_level` |
| Actual stride time | `rehab.gait_stride_time_s` |
| Reference trajectory position | `rehab.reference_joint_position` |
| Reference trajectory velocity | `rehab.reference_joint_velocity` |
| Reference trajectory maximum position | `rehab.reference_joint_position_max` |
| Reference trajectory minimum position | `rehab.reference_joint_position_min` |

> `gait_name` is the key used to trace the source table, in the form `m4_<suffix>_land_<N>`: the suffix x4 / 5x4 / 10x4 / 15x4 encodes the knee restriction 0 / 5 / 10 / 15°, and `land_N` is hip amplitude level 1..4, directly matching the original `ys_gait_land_<N>` table. **It is not intended for end-user display**; hosts should show `gait_amplitude_level`, `gait_knee_restriction_deg`, and `gait_speed_level` instead. These five gait report fields are cleared when the task exits, with `gait_name` as an empty string.

### Command Interface

| Parameter | Interface Mapping |
|---|---|
| Hip swing amplitude level | `grx.virtual_panel_command_param_1` |
| Knee restriction level | `grx.virtual_panel_command_param_2` |
| Cadence level | `grx.virtual_panel_command_param_3` |
| Start motion flag | `grx.virtual_panel_command_start` |
| Stop motion flag | `grx.virtual_panel_command_stop` |
| Pause motion flag | `grx.virtual_panel_command_pause` |
| Enable torque protection | `grx.virtual_panel_command_switch_1` |
| Torque protection limit | `grx.virtual_panel_command_param_9` |

> `grx.virtual_panel_command_param_4` ~ `param_8` (including base height, step lift height and double-support ratio) and `grx.virtual_user_*_leg_length_*` have no effect in this task; see Parameters with no effect here under [Task Parameters](#task-parameters).

This task has no independent module commands and does not support per-joint control through the module interface.

## Current Behavior and Limits

### Trajectory Generation and Level Timing

Panel parameters are read every control cycle. During `STAGE_START` after task entry and before start, the trajectory is generated from the current levels or reused from cache when the levels are unchanged; it is not rebuilt after start:

- Changing levels before start applies immediately to the coming walk.
- Changing levels while walking (including cadence) does not rebuild the running trajectory; stop and re-issue the task (returning to `STAGE_START`) to regenerate it with the new levels. The reported fields immediately read the new levels (`gait_name`, `gait_amplitude_level`, `gait_knee_restriction_deg`, `gait_speed_level`), while `gait_stride_time_s` and the actually played trajectory keep the old values until regeneration.

### Execution Stages

- On entry the task holds the measured position and waits for the start flag; on start it takes 2.5 s to move from the current posture into the first gait frame.
- It then runs the start transition, loop playback, and ending. The loop window contains complete left-right cycles, and the wrap is phase-continuous.
- The stop flag is handled only at the loop-window boundary: the current window finishes, a 1 s ending transition runs, and the task exits; the joints are not frozen immediately.
- The task commands hip and knee angles only, not base translation; actual forward travel depends on the user and the exoskeleton as a whole, and no step length is promised.

### Rehabilitation Guidance

- Fixed curves suit training that needs repeatable, consistent guidance but do not replace individualized gait assessment. Begin with a lower hip amplitude and slower cadence, confirm tolerance, then change only one of amplitude or speed at a time.
- Select the knee restriction level from the physician's or therapist's measured knee extension range to keep the reference away from restricted positions. Do not use it to force extension or treat contracture.
- The task provides hip and knee reference angles only; actual translation, step length and stability still depend on the patient and external support. Enable torque protection and monitor actual gait; levels and reference curves do not indicate independent walking ability.
- If a fixed curve does not match the patient's range, symmetry, or gait goal, stop and select a more suitable task; see the [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide) for training workflow, supervision, and stop criteria.

> Clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

## Failure and Exception Handling

With torque protection enabled, any joint torque must exceed the protection limit continuously for 0.1 s (5 / 10 / 20 cycles at 50 / 100 / 200 Hz) before protection trips; one cycle at or below the limit resets the count. On trip the task exits immediately and must be re-issued to continue walking.

| Condition | System behavior | Recovery |
|---|---|---|
| Torque protection trips | Exits the task immediately and switches to `TASK_IDLE`; `flag_robot_torque_protection` is set and latched, and is not cleared when the task exits | Write `clear_flag_robot_torque_protection` from the host, check the load and limit, then re-issue the task |
| Torque protection disabled (default) | Over-torque protection is not evaluated; in the loop segment, load detection and PD ramping still run with the 4131 thresholds, and the reference trajectory runs as usual | Enable `switch_1` and set `param_9` when software torque protection is required |

## Related Tasks

- [Passive Forward Walking (4129)](/fourier-grx-M4/docs/en/tasks/forward_walk_passive): the counterpart task whose trajectory is generated online by DSP (LIPM + double support) from step length and walking speed.
- [Assisted Forward Walking – Harmonic Fitting (PD Mode, 4132)](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_pd) and [Assisted Forward Walking – Harmonic Fitting (dt Mode, 4133)](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_dt): same gait source with an assist ratio.
- [Passive Forward Walking – Harmonic Fitting (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_harmonic): the 4131 entry point in the knee-restriction task group.
- [Planner (4407)](/fourier-grx-M4/docs/en/tasks/planner): generates a trajectory preview without sending joint commands.
- [Task List](/fourier-grx-M4/docs/en/tasks): all task IDs, categories, and the TID change table.
- [Fourier-GRX Firmware](/fourier-grx-M4/docs/en/release/fourier-grx): release notes and installation packages.

## Principle

### Algorithm Operation

The core principle is **offline curve fitting with online phase-based playback**, unlike real-time DSP/VHIP geometry:

1. **Coefficient selection**: the hip amplitude level and knee restriction level form `4×4` gait keys. Each stores left/right hip and knee Fourier coefficients already converted to URDF radians. No COM, foot, or inverse-kinematics calculation occurs at runtime.
2. **Harmonic reconstruction**: each joint uses `q(φ)=a0+Σ[k=1..K](a_k·cos(2πkφ)+b_k·sin(2πkφ))`, with `φ∈[0,1)` and `K=10` in the current tables. `a0` sets the mean posture, lower harmonics define the main gait shape, and higher terms add local detail. Left/right phase offsets are embedded in their separate coefficients.
3. **Adding a time axis**: the cadence level gives a target stride time `T_stride`, quantized as `N=round(T_stride/Δt)` frames with an actual period `N·Δt`. Frame `n` has `φ=(n mod N)/N`. Cadence therefore changes the playback rate of the same curve shape, and the reported cadence is `60/(N·Δt/2)`.
4. **Transitions and looping**: cubic Hermite segments join the standing reference to cycle frame zero, with endpoint slopes bounded for monotonicity. Loop windows contain complete left/right cycles for phase-continuous wraparound. Output is clipped to hip `−90°…40°` and knee `0°…110°`, and final positions are differentiated for velocity.
5. **Common execution pipeline**: measured positions are held before start; after start the robot takes 2.5 seconds to enter the first gait frame, then runs start, loop, and ending playback. Outer position smoothing and output limits remain active; 4131 / 4113 keep load-energy detection and PD ramping (the 4127 POSITION variant disables task-side load detection and PD ramping). Interaction torque can affect load detection and tracking error but never rewrites the Fourier coefficients online.

> Compatibility: this page describes the default behavior of `fourier-grx` v4.4.82 and later; earlier versions differ in the six stride times, the gait-entry duration, torque-protection debounce, and protection-flag latching. See the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
