---
layout: default
title: Assisted Forward Walking – Harmonic Fitting (PD Mode)
parent: Task Description
nav_order: 4.17
has_toc: true
nav_exclude: true
---

# Assisted Forward Walking – Harmonic Fitting (PD Mode)

* TOC
{:toc}

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Assisted Forward Walking – Harmonic Fitting (PD Mode) | **4132** | Assist (PD Mode) |

Applicable Models: M4L (P1 / T1 / T2). Planner counterpart: **4408**. The virtual-user knee-restricted variant is **4310**, with Planner **4510**; see [Assisted Forward Walking – Harmonic Fitting (Knee Restriction, PD Mode)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_harmonic_assist_adjust_pd).

Task Description:

- The gait source is identical to [Passive Forward Walking – Harmonic Fitting (4131)](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic): a periodic joint curve sampled from pre-stored Fourier (harmonic) coefficients of the main walking tables. The **curve shape is fixed** (selected from 16 curves by the amplitude level and the knee restriction level); the **timing** is set by the cadence level.
- The assist semantics are identical to [Assisted Forward Walking (PD Mode, 4116)](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_pd): the assist ratio linearly interpolates the PD control gains between buttery (most compliant) and soft (stiffer than buttery). A smaller ratio makes the joints more compliant and leaves more room for the patient to actively contribute torque.
- Difference from 4116: **4116 generates its trajectory online with DSP (LIPM + double support) from step length / walking speed, while this task replays a fixed curve from the coefficient table**. Consequently there are no step-length / walking-speed / base-height / step-height / double-support-ratio parameters; the first three panel levels are exactly the same as 4131 (amplitude / knee restriction / cadence), and the assist ratio moves to `param_4`.
- Load detection and automatic PD ramping are disabled in this task (the assist level is set directly by the host).
- This task **commands joint angles only, not translation**: the forward travel of the base (pelvis) is not produced by the algorithm, so the actual distance covered depends on the user plus the exoskeleton as a whole.
- This task provides no pause interface and does not perform `switch_1` / `param_9` torque protection.

Task Parameters:

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| Hip swing amplitude level | `int` | 2 | [1, 4] | Same as 4131: first axis of curve selection. The difference between the four levels is almost entirely the hip swing amplitude. Invalid or unsent values fall back to level 2. |
| Knee restriction level | `int` | 1 | [1, 4] | Same as 4131: levels 1/2/3/4 set the knee extension floor to 0 / 5 / 10 / 15°. Values are clipped to 1..4. |
| Cadence level | `int` | 3 | [1, 6] | Same as 4131: changes timing only, not the curve shape. Level 1 is the slowest (5.25 s per stride) up to level 6 (3.0 s per stride). Invalid or ≤ 0 values keep the current level. |
| Assist ratio | `float` | 0.0 | [0.0, 1.0] | PD stiffness adjustment ratio. 0 = buttery (most compliant), 1 = soft (stiffer than buttery). The interpolation formula and gain table are exactly the same as 4116 — see [its documentation](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_pd). Treated as 0 when unsent. |
| Start motion flag | `bool` | false | (true, false) | Whether to start motion. true = start; false = do not start (has no effect if motion is already running). |
| Stop motion flag | `bool` | false | (true, false) | Whether to stop motion. true = stop after the current loop window. |

> **Parameters with no effect here**: upper/lower leg length, step length, walking speed, base height, step lift height and double-support ratio. This task replays a pre-computed coefficient table and performs no kinematic/dynamic inversion; the joystick axes do not change the curve shape either, joystick buttons trigger start/stop, and in a joystick-only configuration without the virtual panel the axes still map the assist ratio by the 4116 rules.

> When it takes effect:
>
> - The **assist ratio** is written into the joint PD gains only while the task is in its start stage (`STAGE_INIT` / `STAGE_START`). Changing it during walking does not change the current stiffness — the task must be restarted (same as 4116).
> - The **amplitude / knee-restriction / cadence levels** apply to the current start when changed before pressing "start"; changing them during walking does not affect the running trajectory and takes effect on the next start (same as 4131).

## Module Info

This task has no dedicated module commands and does not support per-joint control through the module interface.

## Interface Info

Status interface:

| Parameter | Interface Mapping |
|-----------|-------------------|
| Task start flag | `task.flag_task_start` |
| Task finish flag | `task.flag_task_finish` |
| Motion ratio | `rehab.motion_ratio` |
| Current assist ratio | `rehab.assist_ratio` |
| Step frequency | `rehab.step_frequency` |
| Current gait key | `rehab.gait_name` |
| Hip swing amplitude level | `rehab.gait_amplitude_level` |
| Knee restriction level | `rehab.gait_knee_restriction_deg` |
| Cadence level | `rehab.gait_speed_level` |
| Actual stride time | `rehab.gait_stride_time_s` |
| Reference trajectory position | `rehab.reference_joint_position` |
| Reference trajectory velocity | `rehab.reference_joint_velocity` |
| Reference trajectory position max | `rehab.reference_joint_position_max` |
| Reference trajectory position min | `rehab.reference_joint_position_min` |

> The five gait report fields have the same semantics as 4131; see the interface section of [Passive Forward Walking – Harmonic Fitting](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic).

Command interface:

| Parameter | Interface Mapping |
|-----------|-------------------|
| Hip swing amplitude level | `grx.virtual_panel_command_param_1` |
| Knee restriction level | `grx.virtual_panel_command_param_2` |
| Cadence level | `grx.virtual_panel_command_param_3` |
| Assist ratio | `grx.virtual_panel_command_param_4` |
| Start motion flag | `grx.virtual_panel_command_start` |
| Stop motion flag | `grx.virtual_panel_command_stop` |

> ⚠️ Unlike 4116: the **assist ratio is on `param_4`** (`param_3` is taken by the cadence level); `param_1` / `param_2` are the amplitude / knee-restriction levels, not step length / walking speed. Host software must use the mapping in this table instead of reusing 4116's parameter positions.

## Principle Explanation

### Algorithm Operation

Two independent branches operate here: **harmonic generation** determines where the joints should go, while **adjustable PD** determines how strongly they are pulled back to that reference.

1. **Reference branch**: as in TID 4131, `q(φ)=a0+Σ(a_k·cos(2πkφ)+b_k·sin(2πkφ))` reconstructs the selected curve. Amplitude and restriction select coefficients; cadence changes phase progression through a quantized period. Assist ratio is not read by this branch, so it cannot stretch or shift the reference.
2. **Gain interpolation**: for `r∈[0,1]`, startup computes `Kp=100+(200−100)r` and `Kd=10+(20−10)r`. These gains enter `τ≈Kp(q_ref−q_meas)+Kd(ω_ref−ω_meas)`, so the same error produces stronger corrective torque at higher `r`.
3. **Difference from passive harmonic walking**: load-energy detection and automatic PD ramping are explicitly disabled so they cannot overwrite the selected assist level. Startup-latched `r` is therefore the only source of gain adjustment.
4. **Timing boundary**: interpolation runs only in `STAGE_INIT/STAGE_START`. Trajectory indices continue advancing when `r` changes during walking, but Kp/Kd are not updated until the task is stopped and restarted.

`r=0` is not zero torque; it selects the buttery preset. `r=1` is not added feedforward assistance; it selects stronger soft-tier error feedback.

### Rehabilitation and Clinical Use

- To encourage active participation, gradually reduce the ratio only while safety and movement quality are maintained. Increase guidance when the patient cannot tolerate trajectory deviations. Restart before judging a new setting; a newly displayed value is not necessarily the active one.
- Lower stiffness leaves room for self-generated motion but does not identify patient intention or quantify voluntary effort. Assess measured deviations, compensation, fatigue, and reported symptoms rather than the ratio alone.
- Establish tolerance at low amplitude and slow rhythm before adjusting stiffness. Set knee restriction from the clinical range. External fall protection remains necessary because neither a fixed trajectory nor PD control guarantees balance.

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

> Compatibility: 4132 has been available since `fourier-grx` v4.4.79, and this page describes the current default behavior; see the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
