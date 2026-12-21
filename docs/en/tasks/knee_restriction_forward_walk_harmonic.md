---
layout: default
title: Passive Forward Walking – Harmonic Fitting (Knee Restriction)
parent: Task Description
nav_order: 4.234
has_toc: true
nav_exclude: true
---

# Passive Forward Walking – Harmonic Fitting (Knee Restriction)

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Passive forward walking – harmonic fitting | **4131** | PD |
| Passive forward walking – harmonic fitting + velocity feedforward | **4113** | PD + velocity feedforward |
| Passive forward walking – harmonic fitting · POSITION + velocity feedforward | **4127** | POSITION + velocity feedforward |

Applicable models: M4L (P1 / T1 / T2). Planner: **4407**. Assist variants are **4310 (PD) / 4311 (dt)** with Planners **4510 / 4511**.

> This page is an entry point for **4131 within the knee-restriction task group; it does not introduce a new TID**. Here the restriction comes from the coefficient table selected by `param_2`, not from the additional virtual-user knee floor used by 4310 / 4311. Tasks 4310 / 4311 inherit the harmonic assist tasks: their assist ratio is on `param_4` (4311 also has `switch_1` automatic assist); they provide no pause interface and do not perform `param_9` torque protection.

Task description:

- The trajectory is identical to [Passive Forward Walking – Harmonic Fitting (4131)](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic). It selects from 16 curves spanning four hip-amplitude levels and four coefficient-table knee-restriction levels, with cadence controlled independently.
- Levels 1 / 2 / 3 / 4 of `param_2` correspond to knee extension floors of **0 / 5 / 10 / 15°**. The hip curve changes as well; this is not merely a knee-angle clip.
- Virtual-user `knee_restriction_left/right` is not read, and base height is not recomputed from leg lengths. To add a virtual-user knee floor beyond the coefficient-table restriction, use **4310 / 4311**.
- Step length, walking speed, leg lengths, base height, foot lift and double-support ratio do not generate the curve; `param_6` has no effect.
- The POSITION variant uses the actuator position loop with the model's position/velocity loop PID, with task-side load detection and PD ramping disabled; its parameters are the same. FSA v2 fast PD frames on P1/T1 have no velocity field, so PD velocity feedforward is dropped at the protocol layer; T2's FSA v3 PD frame can carry `v_radps`, but the firmware semantics and actual effect remain to be confirmed.

Task Parameters (the table below applies to 4131 / 4113 / 4127 on this page; see the corresponding pages for the 4310 / 4311 assist interfaces):

| Panel parameter | Meaning | Default | Notes |
|---|---|---|---|
| `param_1` | Hip swing amplitude level | 2 | Levels 1–4, selecting the coefficient-table curve |
| `param_2` | Coefficient-table knee-restriction level | 1 | Levels 1–4, corresponding to 0 / 5 / 10 / 15° |
| `param_3` | Cadence level | 3 | Levels 1–6; target stride time 5.25–3.0 s, ≤0 keeps the current level |
| `param_6` | Base height | — | No effect on this task |
| Start / stop / pause | Motion control | false | Same as 4131; the pause flag latches, so leave to another task and re-enter this task (deactivation resets it) or restart the controller to resume |
| `switch_1` / `param_9` | Torque protection | Disabled | After 0.1 s of continuous excess torque on any joint, the task exits and the protection flag latches |

> Levels apply after task entry and before start. Changes while walking do not alter the current trajectory and take effect at the next start. Actual period is quantized to the model's control period; use `rehab.gait_stride_time_s` for the resulting value.

## Interface Info

| Parameter | Interface Mapping |
|---|---|
| Amplitude / table knee restriction / cadence | `grx.virtual_panel_command_param_1` / `param_2` / `param_3` |
| Start / stop / pause | `grx.virtual_panel_command_start` / `stop` / `pause` |
| Torque protection | `grx.virtual_panel_command_switch_1` / `grx.virtual_panel_command_param_9` |
| Reference trajectory, progress and cadence | `rehab.reference_joint_*`, `rehab.motion_ratio`, `rehab.step_frequency` |
| Table knee-restriction echo | `rehab.gait_knee_restriction_deg` (0 / 5 / 10 / 15°) |
| Actual stride time | `rehab.gait_stride_time_s` |

## Principle Explanation

Task 4131 reconstructs joint curves directly from stored Fourier coefficients; it performs no online COM, foot or two-link IK calculation. `param_2` selects a table that already contains a particular knee extension floor rather than applying an additional post-generation clip. Virtual-user leg lengths and left/right restrictions do not participate.

Tasks 4310 / 4311 select the table in the same way, then apply an additional `θ=max(θ_left,θ_right)` floor to both knees and recompute knee velocities by differentiation: when a virtual user is connected but no restriction has been sent the value is 0.0 rad, and without a virtual-user input source it falls back to 0.2 rad; the algorithm then clips θ to 0..1 rad. These are distinct mechanisms.

### Rehabilitation and Clinical Use

Select the coefficient-table level from the patient's measured knee-extension range and preview the joint envelope with Planner 4407. The level constrains the reference only; it is not an independent mechanical stop on the patient's actual joint and does not replace external support, torque protection or therapist assessment.

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

> Compatibility: this page describes the six target stride times of `fourier-grx` v4.4.82 and later; the page joined the knee-restriction task group in v4.4.90, with no change to 4131's TID or runtime behavior; see the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
