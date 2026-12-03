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

| Task | Task ID (TID) | Control |
|---|---|---|
| Passive forward walking – harmonic fitting | **4131** | PD |
| Passive forward walking – harmonic fitting + velocity feedforward | **4113** | PD + velocity feedforward |
| Passive forward walking – harmonic fitting · POSITION + velocity feedforward | **4127** | POSITION + velocity feedforward |

> The POSITION + velocity feedforward variant runs the actuator position loop; its parameters match the PD variants.

Applicable Models: M4L (P1 / T1 / T2)

Task Description:

- Compared with [Passive Forward Walking (4129)](/fourier-grx-M4/docs/en/tasks/forward_walk_passive), only the **gait source** differs: passive forward walking derives a joint trajectory online from the LIPM inverted-pendulum model using step length / walking speed, while this task replays a periodic joint curve sampled from pre-stored Fourier (harmonic) coefficients of the main walking tables.
- Consequently the **curve shape is fixed**, selected from 16 curves by the "hip swing amplitude level" and the "knee restriction level"; the **timing** is set independently by the "cadence level". The three levels are orthogonal.
- This task **commands joint angles only, not translation**: the forward travel of the base (pelvis) is not produced by the algorithm, so the actual distance covered depends on the user plus the exoskeleton as a whole. No step length is promised.
- When the "stop motion flag" is set to true, the robot stops gradually (it finishes the current loop window, then runs a 1 s ending transition) rather than halting immediately.
- If torque protection is triggered, the robot immediately leaves this task and switches to the idle task (`TASK_IDLE`) and sets the torque-protection flag; the task must be re-issued to continue walking.
- 4113 shares the trajectory and panel parameters of 4131 and only adds reference velocity feedforward during execution; FSA v2 fast PD frames on P1/T1 have no velocity field, so the feedforward is dropped at the protocol layer. T2's FSA v3 PD frame can carry `v_radps`, but the firmware semantics and actual effect remain to be confirmed.

Task Parameters:

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| Hip swing amplitude level | `int` | 2 | [1, 4] | First axis of curve selection. The difference between the four levels is almost entirely the hip swing amplitude (see table below). Invalid or unsent values fall back to level 2. |
| Knee restriction level | `int` | 1 | [1, 4] | Second axis of curve selection: levels 1/2/3/4 set the knee extension floor to 0 / 5 / 10 / 15° (the whole knee curve is lifted, and the hip shifts forward by the same amount). Values are clipped to 1..4. |
| Cadence level | `int` | 3 | [1, 6] | Changes timing only, not the curve shape. Level 1 is the slowest (5.25 s per stride) up to level 6 (3.0 s per stride). Invalid or ≤ 0 values keep the current level. |
| Start motion flag | `bool` | false | (true, false) | Whether to start motion. true = start; false = do not start (has no effect if motion is already running). |
| Stop motion flag | `bool` | false | (true, false) | Whether to stop motion. true = stop after the current loop window. |
| Pause motion flag | `bool` | false | (true, false) | Whether to pause motion. The task must be restarted to resume walking. |
| Enable torque protection | `bool` | false | (true, false) | Whether to enable the torque protection feature. |
| Torque protection limit | `float` | None | [0.0, 200.0] | The maximum allowable output torque for any joint during walking, in Nm. Since `fourier-grx` v4.4.75 the limit must be exceeded continuously for at least 0.1 s before protection trips. Takes effect only when torque protection is enabled; disabled by default. |

> **Parameters with no effect here**: upper/lower leg length, step length, walking speed, base height, step lift height and double-support ratio. This task replays a pre-computed coefficient table and performs no kinematic/dynamic inversion, so none of those values (including `param_4`~`param_8` and `grx.virtual_user_*_leg_length_*`) participate in generation; pushing the joystick axes does not change the trajectory either, it only triggers start/stop.

**Hip swing amplitude level → joint angle range** (x4 series with 0° knee restriction, URDF frame, measured from the coefficient table; negative hip = forward swing, positive = backward extension; positive knee = flexion):

| Level | Hip forward peak | Hip backward peak | Hip span | Knee swing peak | Knee extension floor |
|---|---|---|---|---|---|
| 1 | 23.0° | 13.1° | 36.1° | 55.0° | 0° |
| 2 | 25.0° | 15.1° | 40.1° | 55.0° | 0° |
| 3 | 27.5° | 15.1° | 42.6° | 55.0° | 0° |
| 4 | 30.0° | 15.1° | 45.1° | 55.0° | 0° |

> Current level mapping: levels 1 / 2 / 4 use the original levels 2 / 3 / 4 respectively, while level 3 is an equal-weight blend of the original level 3 and 4 trajectories. Default level 2 therefore uses original level 3.

**Knee restriction level** (the knee swing peak stays at 55°; the hip shifts forward as the restriction grows; mean hip angles are shown for default hip amplitude level 2):

| Level | Knee extension floor | Knee swing peak | Mean hip angle |
|---|---|---|---|
| 1 (0°) | 0° | 55° | −6.6° |
| 2 (5°) | 5.0° | 55° | −10.3° |
| 3 (10°) | 10.0° | 55° | −14.1° |
| 4 (15°) | 15.0° | 55° | −16.6° |

**Cadence level** ("stride" = one left step + one right step = one full left-right cycle; the requirement range is 3.0 ~ 5.25 s per stride):

| Level | 1 | 2 | 3 (default) | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Target stride time | 5.25 s | 5.00 s | 4.50 s | 4.00 s | 3.50 s | 3.00 s |
| P1 actual stride time (50 Hz, whole 20 ms frames) | 5.24 s | 5.00 s | 4.50 s | 4.00 s | 3.50 s | 3.00 s |
| P1 step time / frequency | 2.62 s / 22.9 | 2.50 s / 24.0 | 2.25 s / 26.7 | 2.00 s / 30.0 | 1.75 s / 34.3 | 1.50 s / 40.0 steps/min |

> T1 (100 Hz) and T2 (200 Hz) quantize to whole 10 ms and 5 ms frames respectively. Every target above is an integer multiple of those periods, so their actual stride time equals the target. For custom control periods, use the reported `rehab.gait_stride_time_s` value.

> Joint ranges versus hardware travel: hip approximately −30°…+15° (travel −90°…+40°) and knee 0°…55° (travel 0°…110°); every level stays within the limits.

**When parameters take effect**: panel parameters are read every control cycle, but **the whole trajectory is generated once after the task is entered and before "start" is pressed**. Therefore:

- Changing levels before start → applied immediately for this walk session;
- Changing levels while walking → does not affect the trajectory being executed; it takes effect on the **next start** (stop and re-start the task);
- The cadence level likewise only sets the sampling rate of the trajectory generated at the next start.

## Module Info

This task has no dedicated module commands; per-joint control through the module interface is not supported.

## Interface Info

Status interface:

| Parameter | Interface Mapping |
|-----------|-------------------|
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

> Note: `gait_name` identifies the coefficient entry for the current panel levels (format `m4_<suffix>_land_<N>`, where the suffix x4/5x4/10x4/15x4 encodes the knee restriction 0/5/10/15° and `land_N` encodes the current hip amplitude level). `land_N` alone no longer identifies the original m4 source table; provenance is recorded in the entry's `source.table`, with `mean(ys_gait_land_3, ys_gait_land_4)` for the blended level. **It is not intended for end-user display**; hosts should show `gait_amplitude_level` / `gait_knee_restriction_deg` / `gait_speed_level` instead. These five fields are cleared when a task deactivates (`gait_name` becomes an empty string) so that "no gait task running" is unambiguous.

Command interface:

| Parameter | Interface Mapping |
|-----------|-------------------|
| Hip swing amplitude level | `grx.virtual_panel_command_param_1` |
| Knee restriction level | `grx.virtual_panel_command_param_2` |
| Cadence level | `grx.virtual_panel_command_param_3` |
| Start motion flag | `grx.virtual_panel_command_start` |
| Stop motion flag | `grx.virtual_panel_command_stop` |
| Pause motion flag | `grx.virtual_panel_command_pause` |
| Enable torque protection | `grx.virtual_panel_command_switch_1` |
| Torque protection limit | `grx.virtual_panel_command_param_9` |

> `grx.virtual_panel_command_param_4` ~ `param_8` (including base height, step lift height and double-support ratio) and `grx.virtual_user_*_leg_length_*` have no effect in this task; see "Parameters with no effect here" above.

## Principle Explanation

### Algorithm Operation

The core principle is **offline curve fitting with online phase-based playback**, unlike real-time DSP/VHIP geometry:

1. **Coefficient selection**: hip amplitude and knee-extension restriction form `4×4` gait keys. Each stores left/right hip and knee Fourier coefficients already converted to URDF radians. No COM, foot, or inverse-kinematics calculation occurs at runtime.
2. **Harmonic reconstruction**: each joint uses `q(φ)=a0+Σ[k=1..K](a_k·cos(2πkφ)+b_k·sin(2πkφ))`, with `φ∈[0,1)` and `K=10` in the current tables. `a0` sets mean posture, lower harmonics define the main gait shape, and higher terms add local detail. Left/right phase offsets are embedded in their separate coefficients.
3. **Adding a time axis**: cadence selects target stride time `T_stride`, quantized as `N=round(T_stride/Δt)` frames and an actual period `N·Δt`. Frame `n` has `φ=(n mod N)/N`. Cadence therefore changes playback rate without changing curve shape; reported cadence is `60/(N·Δt/2)` steps/min.
4. **Transitions and looping**: cubic Hermite segments join the standing reference to cycle frame zero, with endpoint slopes bounded for monotonicity. Loop windows contain complete left/right cycles for phase-continuous wraparound. Output is clipped to hip `−90°…40°` and knee `0°…110°`, and final positions are differentiated for velocity.
5. **Common execution pipeline**: measured positions are held before a 2.5-second entry to the first gait frame, followed by start, loop, and ending playback. Outer position smoothing, output limits, load-energy detection, and PD ramping remain active. Interaction torque can affect load detection and tracking error but never rewrites the Fourier coefficients online.

### Rehabilitation and Clinical Use

- Fixed curves provide repeatable guidance but do not replace individualized gait assessment. Begin with a lower hip amplitude and slower cadence, confirm tolerance, and change only one of amplitude or speed at a time.
- Select the knee-extension restriction from the physician/therapist's measured range to keep the reference away from restricted positions. Do not use it to force extension or treat contracture.
- This task commands hip and knee angles only. Actual translation, step length, and stability still depend on the patient and external support. Enable torque protection and monitor actual gait; levels and reference curves do not indicate independent walking ability.
- If a fixed curve does not match the patient's range, symmetry, or gait goal, stop and select a more suitable task rather than physically forcing the patient to follow it.

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

## Update Log

- v4.4.55: this task was added (TID 4113).
- v4.4.56: fixed the M4LP1 control thread exiting right after start — **on P1, use v4.4.56 or later**.
- v4.4.57: internal blaze build shipped (2026-10-19); this task became available through that internal build — see [Fourier-GRX firmware · 4.4.57](/fourier-grx-M4/docs/en/release/fourier-grx#4457) for downloads and details. This version also flattens the rotary-joint PD hard-tier kp to `[500,500,500,500]`; the T1 / T2 baseline start-up gain drops from hip 600 / knee 500 to a flat 500. **On M4LP1, upgrade to v4.4.57** (or install `4.4.56-prerelease` or later).
- `fourier-grx` v4.4.69: to group the feedforward variants by control mode, this task's TID changed from **4113** to **4131**, and **4113 now refers to this task's PD + velocity-feedforward variant** (a new task). Two feedforward variants of this task are added: POSITION + velocity feedforward (**4127**) and PD + velocity feedforward (**4113**), both inheriting this task's gait source and three panel levels; the POSITION variant disables load detection and auto-adjust, the PD variant keeps this task's gains and load-driven PD ramp. ⚠️ Hosts must update their task IDs.
- `fourier-grx` v4.4.70: the hard tier rises to kp `[1500×4]` / kd `[90×4]` (hip ζ=0.77 unloaded / 0.64 loaded, knee ζ=1.37 / 1.28). This task keeps forward walking's load detection and PD ramp (it does not disable them), so the wider ramp now tops out in about 8.7 s (T2) / 10.1 s (T1); the inherited smoothing filter cutoff (2.5 → 8.0 Hz) and total delay compensation (0.06 → 0.03 s) apply. The tracking error needed to reach the 140 N·m over-torque protection falls from about 8° to about 5.3°. This task's cadence comes from the fitted `stride_time` and is independent of `step_length / walk_velocity`, so the doubled keyboard walking-speed default does not affect it.
- `fourier-grx` v4.4.71: **the v4.4.70 tuning is reverted** — the hard tier returns to kp `[1000×4]` / kd `[60×4]`, the inherited gait smoothing filter cutoff to 2.5 Hz, the total delay compensation to 0.06 s and the load-detection PD ramp floor to 0.01; the tracking error needed to reach the 140 N·m protection goes back to about 8°. This task's cadence comes from the fitted `stride_time`, so whether the keyboard walking default stays at 0.5 m/s does not affect it.
- `fourier-grx` v4.4.74: the `flag_robot_torque_protection` flag set by this task's torque protection is now **latched** — it is no longer cleared when the task exits and must be cleared by the host writing `clear_flag_robot_torque_protection`. The protection behaviour itself is unchanged: the task still exits immediately to the idle task (`TASK_IDLE`).
- `fourier-grx` v4.4.75: this task's software torque protection gains a **0.1 s debounce** — the limit must now be exceeded for 0.1 s in a row (5 cycles at 50 Hz, 10 at 100 Hz, 20 at 200 Hz) before protection trips, and a single cycle back at or below the limit resets the count. The action on tripping and the flag latching are unchanged. Protection used to act with zero delay, so a momentary torque spike could end the task by mistake.
- `fourier-grx` v4.4.76: the transition from the current posture into the gait start position is shortened from 5.0 s to **2.5 s**, so entering the gait is snappier (the parameter is defined in seconds, so the real duration is the same on 50 / 100 / 200 Hz models). The knee-restriction, assist and feedforward variants that share this control model are affected too.
- `fourier-grx` v4.4.79: two assist variants of this task are added — PD-adjust assist (**4132**) and cadence (dt)-adjust assist (**4133**). The gait source and the three panel levels (amplitude / knee restriction / cadence) are identical to this task, with the assist ratio moved to `param_4`; the assist semantics match 4116 / 4118 respectively. See [Assisted Forward Walking – Harmonic Fitting (PD Mode)](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_pd) and [Assisted Forward Walking – Harmonic Fitting (dt Mode)](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_dt).
- `fourier-grx` v4.4.82: target stride times for the six cadence levels change to **5.25 / 5.00 / 4.50 / 4.00 / 3.50 / 3.00 s**, with the fastest level slowed from 2.45 s to 3.0 s. Only playback timing changes; curve shapes are unchanged. Assist, feedforward and planner variants inherit the new timing.
