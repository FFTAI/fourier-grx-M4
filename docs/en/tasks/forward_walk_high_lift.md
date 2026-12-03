---
layout: default
title: Passive Forward Walking – High-Lift
parent: Task Description
nav_order: 4.13
has_toc: true
nav_exclude: true
---

# Passive Forward Walking – High-Lift

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Passive forward walking – high-lift | **4134** | PD |
| Passive forward walking – high-lift + velocity feedforward | **4135** | PD + velocity feedforward |

Applicable models: M4L (P1 / T1 / T2). Planner counterpart: **4410** for normal high lift, which generates and reports references without driving the joints. The knee-restricted variant is documented in [Passive Forward Walking – High-Lift (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_high_lift).

Task description:

- Adds swing-foot lift compensation to normal DSP forward walking. The generator evaluates the actual foot position produced by the original DSP trajectory, re-solves hip / knee angles for a target ground clearance during swing, and applies zero-phase smoothing.
- The compensation addresses lift lost through hip-angle scaling and smoothing. It does not alter the support-leg trajectory or promise forward base travel.
- 4135 reuses the trajectory and panel parameters of 4134 and adds velocity feedforward. FSA v2 fast PD frames on P1/T1 have no velocity field, so the feedforward is dropped at the protocol layer; the related reference compensation affects visualization only and does not modify actual joint targets. T2's FSA v3 PD frame can carry `v_radps`, but the firmware semantics and actual effect remain to be confirmed.
- The assist variants 4136 / 4137 reuse this trajectory and the DSP parameters, adding the assist ratio on `param_4`; they change only the execution layer (PD gains or playback speed). See [Assisted Forward Walking – High-Lift (PD Mode)](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift_assist) and [Assisted Forward Walking – High-Lift (dt Mode)](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift_assist_adjust_dt).
- 4307 combines 4134 with the user inputs and base-height calculation of [Forward Walking with Knee Restriction](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_passive). The larger left/right restriction becomes a shared minimum knee angle for both legs and remains enforced after high-lift IK and smoothing. `param_6` has no effect on 4307. Unsent virtual-user restrictions default to 0.0, while missing values fall back to 0.2 rad when no virtual-user source is connected. See [Passive Forward Walking – High-Lift (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_high_lift).
- Start, stop, pause, torque protection and Dynalink reporting are inherited from [Passive Forward Walking](/fourier-grx-M4/docs/en/tasks/forward_walk_passive).

Task Parameters:

| Panel parameter | Meaning | Default | Notes |
|---|---|---|---|
| `param_1` | Step length | 0.5 m | Same as normal forward walk |
| `param_2` | Walking velocity | 0.5 m/s | Same as normal forward walk |
| `param_3` | Final actual ground-clearance target | 10 cm | Unit: cm, accepted range 5–25 cm; ≤0 or unsent keeps the current value. The generator solves the raw target so the smoothed actual peak lands within ±5 mm of the goal |
| `param_6` | Base height | Automatic | Same as normal forward walk |
| `param_7` | Original DSP foot-lift height | 0.10 m | Applies before compensation and differs from the final ground-clearance target on `param_3` |
| `param_8` | Double-support ratio | 0.2 | Valid range [0.0, 0.3]: an explicit 0.0 produces a trajectory with zero double support (single support only); values above 0.3 are clipped to 0.3; negative values (including -1) restore the default 0.2; if the field has never been sent since controller startup, the default 0.2 also applies; omitting it afterwards does not reset an already-latched value; DSP generation parameter |
| `param_9` | Torque-protection limit | Disabled | Requires `switch_1` to enable protection |

`lift_peak_phase` and `lift_smooth_time` are algorithm-development parameters controlling the peak phase within swing and final hip / knee smoothing time; they are not exposed through the panel.

> Parameters apply after task entry and before start. Changes during walking do not affect the current trajectory and are used at the next start. Near full leg extension or at joint travel limits, actual lift can remain below the target.

## Interface Info

4134 / 4135 use the same state and command interfaces as passive forward walking:

| Parameter | Interface Mapping |
|---|---|
| Target lift peak | `grx.virtual_panel_command_param_3` |
| Start / stop / pause | `grx.virtual_panel_command_start` / `stop` / `pause` |
| Enable torque protection | `grx.virtual_panel_command_switch_1` |
| Reference trajectories, progress and cadence | `rehab.reference_joint_*`, `rehab.motion_ratio`, `rehab.step_frequency` |

## Principle Explanation

### Algorithm Operation

High-lift walking adds **foot-height recompensation based on the actual joint trajectory** after a complete DSP generation pass; it does not simply amplify `param_7`:

1. **Original DSP result**: normal DSP has already performed COM/foot planning, two-link inverse kinematics, hip-extension scaling, and low-pass filtering. Those later operations change actual foot position, so the original `step_height` need not equal the final trajectory's real clearance peak.
2. **Forward-kinematics evaluation**: current joint angles give ankle position relative to the hip, for example `x_ankle=−L_t·sin(q_h)−L_s·sin(q_h+q_k)` and `z_ankle=−L_t·cos(q_h)−L_s·cos(q_h+q_k)`. The lower of the two feet defines the ground reference for actual swing clearance.
3. **Lift-only target window**: a Beta lift window is constructed within each swing interval with default `lift_shape=4.0` and peak phase `p=0.42`, separating the foot-lift peak from joint-velocity zero crossings. `clearance=smooth_max(base_clearance,H_lift·w(s))` never lowers an already-higher original trajectory; a 2 mm `smooth_max` transition reduces slope switching. `lift_shape=0` restores the original smootherstep.
4. **IK with horizontal position preserved**: swing-foot `x` remains fixed while `z` rises to the target, and two-link IK re-solves hip/knee angles before clipping to hip `−90°…40°` and knee `0°…110°`. Near full extension, `d→L_t+L_s`, knee angle is highly sensitive to foot height, and the achievable peak can fall below `H_lift`.
5. **Zero-phase smoothing and output**: a binomial kernel with default `0.10 × T_step` first removes per-frame IK corners, followed by Gaussian smoothing with default `sigma = 0.08 × T_step`. In actual mode, bisection finds the raw target needed to bring the final actual peak within ±5 mm of the goal. Acceleration is diagnostic by default, with an optional hard `lift_acc_limit`. Positions are differentiated again for velocity and actual foot-height diagnostics before entering the normal DSP start/loop/end and PD pipeline.

TID 4135 leaves this compensation unchanged and only adds velocity feedforward during execution; whether the field can be delivered depends on the FSA v2/v3 protocol, and the firmware semantics and actual effect remain to be confirmed.

### Rehabilitation and Clinical Use

- After the patient tolerates normal forward walking, this task can provide guidance when more swing-foot clearance is needed. Higher lift should not be equated directly with improved independent walking or fall prevention.
- Start at the default or a lower target and increase in small steps, evaluating each change separately rather than raising foot lift, step length, and speed together. Observe actual clearance, trunk compensation, pelvic posture, and stance-side stability instead of relying on `param_3` alone.
- The target is not a measurement of actual foot lift. For pain, restricted hip/knee motion, stance-side instability, or marked asymmetry, reduce the target or return to normal DSP walking and reassess fitting.
- Feedforward behavior depends on the model protocol, so clinical comparisons across models must not assume identical control action.

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

## Update Log

- `fourier-grx` v4.4.85: added 4134 / 4135. The default lift target is 10 cm and can be raised to 15 cm; Harmonic / DSP / DSP+lift comparison tooling is included for offline trajectory inspection.
- `fourier-grx` v4.4.87: added Beta lift windows and angular-acceleration limits. The default peak phase is 0.42 and the target height is 15 cm; actual lift is about 10 cm in the current default scenario. The same version added assist variants 4136 / 4137, documented in [Assisted Forward Walking – High-Lift (PD Mode)](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift_assist) and [Assisted Forward Walking – High-Lift (dt Mode)](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift_assist_adjust_dt).
- `fourier-grx` v4.4.88: switches to actual-height solving with a 10 cm target. Smoothing is normalized by step time (sigma 0.08×T_step, base smoothing 0.10×T_step); acceleration becomes a diagnostic, while peak mode preserves the original semantics.
- `fourier-grx` v4.4.89: adds knee-restricted executing task 4307 (see [Passive Forward Walking – High-Lift (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_high_lift)) and Planners 4410 / 4507. The knee-angle floor is restored after high-lift IK, base smoothing and Gaussian smoothing.
