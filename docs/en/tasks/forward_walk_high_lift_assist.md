---
layout: default
title: Assisted Forward Walking – High-Lift (PD Mode)
parent: Task Description
nav_order: 4.19
has_toc: true
nav_exclude: true
---

# Assisted Forward Walking – High-Lift (PD Mode)

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Assisted forward walking – high-lift (PD Mode) | **4136** | PD-mode assist |

Applicable models: M4L (P1 / T1 / T2). Planner counterpart: **4411**. The knee-restricted variant is **4308**, with Planner **4508**; see [Assisted Forward Walking – High-Lift (Knee Restriction, PD Mode)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_high_lift_assist_adjust_pd).

Task description:

- Uses exactly the same trajectory as [Passive Forward Walking – High-Lift (4134 / 4135)](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift): swing-foot lift compensation on top of normal DSP forward walking. This page covers only the PD assist layer; trajectory generation, parameter meanings and algorithm details are on that page.
- The assist ratio linearly interpolates joint PD gains between the buttery (most compliant) and soft (stiffer preset) levels and is latched once at startup, matching [Assisted Forward Walking (PD Mode, 4116)](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_pd).
- Start, stop, joystick and Dynalink reporting follow 4116. This task does not read `switch_1` / `param_9` (torque protection) and does not provide a pause interface.
- For the dt variant, see [Assisted Forward Walking – High-Lift (dt Mode)](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift_assist_adjust_dt).

Task Parameters:

Panel parameters reuse the passive version's step length / velocity / lift target / base height / raw lift / double-support ratio, with the assist ratio moved to `param_4`:

| Panel parameter | Meaning | Default | Notes |
|---|---|---|---|
| `param_1` | Step length | 0.5 m | Same as normal forward walk |
| `param_2` | Walking velocity | 0.5 m/s | Same as normal forward walk |
| `param_3` | Final actual ground-clearance target | 10 cm | Unit: cm, accepted range 5–25 cm; ≤0 or unsent keeps the current value, and out-of-range values are clipped to the boundary. The generator solves the raw target so the smoothed actual peak lands within ±5 mm of the goal |
| `param_4` | Assist ratio | 0 | Range [0.0, 1.0]; unsent is treated as 0. 0 = buttery (most compliant), 1 = soft (stiffer preset) |
| `param_6` | Base height | Automatic | Same as normal forward walk |
| `param_7` | Original DSP foot-lift height | 0.10 m | Applies before compensation and differs from the final ground-clearance target on `param_3` |
| `param_8` | Double-support ratio | 0.2 | Valid range [0.0, 0.3]: an explicit 0.0 produces a trajectory with zero double support (single support only); values above 0.3 are clipped to 0.3; negative values (including -1) restore the default 0.2; if the field has never been sent since controller startup, the default 0.2 also applies; omitting it afterwards does not reset an already-latched value; DSP generation parameter |

`lift_peak_phase` (default 0.42) and `lift_smooth_time` (0.10 × T_step automatically when `None`) are algorithm-development parameters on the task model controlling the peak phase within swing and the binomial base smoothing time; they are not exposed through the panel. The Gaussian sigma for the final hip / knee trajectories comes from the generator parameter `lift_smooth_ratio` (default 0.08 × T_step), which the task model does not expose.

> For 4136 the assist ratio is written into joint PD gains only at task start; changing it while walking does not alter the current stiffness and requires a stop and restart (same as 4116).

> Trajectory-generation parameters (`param_1` / `param_2` / `param_3` / `param_6` / `param_7` / `param_8`) apply after task entry and before start. Changes during walking do not affect the current trajectory and are used at the next start. Near full leg extension or at joint travel limits, actual lift can remain below the target.

## Interface Info

The state and command interfaces match 4116, with the assist ratio moved to `param_4` because `param_3` carries the lift target:

| Parameter | Interface Mapping |
|---|---|
| Target lift peak | `grx.virtual_panel_command_param_3` |
| Assist ratio | `grx.virtual_panel_command_param_4` |
| Start / stop | `grx.virtual_panel_command_start` / `stop` |
| Current assist ratio | `rehab.assist_ratio` |
| Reference trajectories, progress and cadence | `rehab.reference_joint_*`, `rehab.motion_ratio`, `rehab.step_frequency` |

> ⚠️ Unlike 4116, the **assist ratio is on `param_4`** here because `param_3` carries the target lift peak; `param_1` / `param_2` remain step length / walking velocity. Map host commands to this table rather than reusing the 4116 positions.

## Principle Explanation

### Algorithm Operation

The high-lift trajectory shares the same generator as the passive version: it re-solves hip / knee angles for a target ground clearance during swing, applies zero-phase smoothing (smoothing times are normalized by step time; the angular-acceleration limit is a diagnostic only by default), then enters the normal DSP start/loop/end and PD pipeline. See [Passive Forward Walking – High-Lift · Principle Explanation](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift#principle-explanation). The assist variant changes only the execution layer:

**4136 (PD Mode)**: at startup the assist ratio `r∈[0,1]` interpolates between the buttery and soft PD gain sets (same tier table as 4116), and that stiffness is held for the whole walk; changing `param_4` while running does not update the gains already written to the joints. Load detection and automatic PD ramping are explicitly disabled for this task.

### Rehabilitation and Clinical Use

- When more swing-foot clearance is needed while keeping active participation, set the target lift peak using the passive page first, then adjust the assist ratio; avoid large changes to both at once.
- Lower stiffness only leaves room for self-generated motion; it does not mean the algorithm recognizes patient intent. This task does not replace balance and fall protection.
- After tuning, restart the task to confirm the effect: stiffness is latched only at startup. For pain, stance-side instability, or marked asymmetry, reduce the target or return to normal DSP walking and reassess.

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

> Compatibility: 4136 has been available since `fourier-grx` v4.4.87, and this page describes the default behavior of v4.4.88 and later; see the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
