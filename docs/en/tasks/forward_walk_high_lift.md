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

Adds swing-foot lift compensation during the swing phase of DSP passive forward walking, for developers and therapists who need greater foot clearance.

| Task | Task ID (TID) | Control |
|---|---|---|
| Passive forward walking – high-lift | **4134** | PD |
| Passive forward walking – high-lift + velocity feedforward | **4135** | PD + velocity feedforward |

Applicable models: M4L (P1 / T1 / T2). Planner counterpart **4410** generates and reports references without driving the joints.

- 4134 generates the high-lift reference trajectory and tracks it with PD.
- 4135 reuses the trajectory and panel parameters of 4134 and only adds velocity feedforward at the execution stage; whether the feedforward reaches the actuator depends on the model's FSA version. See [Current Behavior and Limits](#current-behavior-and-limits).
- The knee-restricted variant 4307 reuses this DSP trajectory with a shared knee limit; the assist variants 4136 / 4137 reuse this DSP trajectory and its parameters and change only the execution stage (PD gains or playback speed). See [Related Tasks](#related-tasks).

## Task Parameters

| Interface parameter | Type | Default | Range | Notes |
|---|---|---|---|---|
| Thigh length | `float` | 0.5 m | [0.3, 0.6] m | Left and right inputs are averaged; the algorithm uses one value. |
| Shank length | `float` | 0.5 m | [0.3, 0.6] m | Left and right inputs are averaged; the algorithm uses one value. |
| `param_1` | `float` | 0.5 m | [0.2, 0.8] m | Step length; same as normal DSP forward walking. |
| `param_2` | `float` | 0.5 m/s | [0.1, 1.2] m/s | Walking velocity; the step period follows internal compensated step length ÷ velocity (as in normal DSP, internal step length is about 1.235× the input step length). |
| `param_3` | `float` | 10 cm | [5, 25] cm | Final actual ground-clearance target. ≤0 or unsent keeps the current value; out-of-range values are clipped. The generator back-solves the raw target so the smoothed actual peak lands within ±5 mm. |
| `param_6` | `float` | `None` (automatic) | [0.6, 1.2] m | Base height; ≤0 or unsent uses thigh + shank length; out-of-range values are clipped. |
| `param_7` | `float` | 0.10 m | [0.05, 0.2] m | Original DSP foot-lift height (`step_height`) before compensation; distinct from the final target on `param_3`. |
| `param_8` | `float` | 0.2 | [0.0, 0.3] | Double-support ratio. An explicit 0.0 produces zero double support (single support only); values above 0.3 are clipped to 0.3; negative values (including -1) restore the default 0.2; if the field has never been received since controller startup, 0.2 also applies; omitting it afterwards does not reset a latched value; DSP generation only. |
| `param_9` | `float` | Disabled | [0.0, 200.0] Nm | Torque-protection limit; requires `switch_1`. Trips when any joint's measured torque exceeds the limit continuously for 0.1 s. |

`lift_peak_phase` (default 0.42) and `lift_smooth_time` (0.10 × T_step automatically when `None`) are algorithm-development parameters on the task model controlling the peak phase within swing and the binomial base smoothing time; they are not exposed through the panel. The Gaussian sigma for the final hip / knee trajectories comes from the generator parameter `lift_smooth_ratio` (default 0.08 × T_step), which the task model does not expose.

## Interface Info

### State Interface

| Parameter | Interface Mapping |
|---|---|
| Task start / finish / pause flags | `task.flag_task_start` / `task.flag_task_finish` / `task.flag_task_pause` |
| Motion ratio | `rehab.motion_ratio` |
| Step frequency | `rehab.step_frequency` (steps/min) |
| Reference trajectory position / velocity | `rehab.reference_joint_position` / `rehab.reference_joint_velocity` |
| Reference trajectory position range | `rehab.reference_joint_position_max` / `rehab.reference_joint_position_min` |

### Command Interface

| Parameter | Interface Mapping |
|---|---|
| Thigh / shank length | `grx.virtual_user_upper_leg_length_left` / `grx.virtual_user_upper_leg_length_right`, `grx.virtual_user_lower_leg_length_left` / `grx.virtual_user_lower_leg_length_right`, averaged |
| Step length | `grx.virtual_panel_command_param_1` |
| Walking velocity | `grx.virtual_panel_command_param_2` |
| Target lift peak | `grx.virtual_panel_command_param_3` |
| Base height | `grx.virtual_panel_command_param_6` |
| Original DSP foot-lift height | `grx.virtual_panel_command_param_7` |
| Double-support ratio | `grx.virtual_panel_command_param_8` |
| Torque-protection limit | `grx.virtual_panel_command_param_9` |
| Start / stop / pause | `grx.virtual_panel_command_start` / `grx.virtual_panel_command_stop` / `grx.virtual_panel_command_pause` |
| Enable torque protection | `grx.virtual_panel_command_switch_1` |

Leg lengths, start/stop, and protection fields have the same semantics as [Passive Forward Walking](/fourier-grx-M4/docs/en/tasks/forward_walk_passive#interface-info). This task has no independent module commands and does not support per-joint control through the module interface.

## Current Behavior and Limits

- The trajectory is regenerated at each start: changes made after task entry and before start apply; changes during walking do not affect the current trajectory and take effect at the next start.
- The second IK pass modifies only the swing leg's hip / knee references over its swing interval; the final trajectories of both legs then pass through the same zero-phase smoothing and clipping, so the support leg is also slightly affected by smoothing around the swing neighbourhood. Compensation does not guarantee forward base travel.
- `param_3` is a target, not a measurement of actual lift; the actual peak is limited by the reachable IK space and can remain below the target.
- Loop load detection follows normal forward walking: when the in-step positive mechanical power integral exceeds 50 J on P1 and 30 J on T1 / T2, PD ramps toward hard. See [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters).
- 4135 adds velocity feedforward only at execution, derived from a first-order difference of the dispatched target: FSA v2 fast PD frames on P1 / T1 carry no velocity field, so the feedforward is dropped at the protocol layer and behavior matches 4134; T2's FSA v3 PD frame can carry `v_radps`, but the firmware semantics and actual effect remain to be confirmed. Related reference-curve compensation affects visualization only and does not modify joint targets.
- Start, stop, and Dynalink reporting follow [Passive Forward Walking](/fourier-grx-M4/docs/en/tasks/forward_walk_passive); the stop flag is handled at the loop-window boundary and the robot stops gradually.

### Rehabilitation Guidance

- Use after the patient tolerates normal forward walking when more swing-foot clearance is needed; higher lift does not by itself improve independent walking or prevent falls.
- Start at the default or a lower target and increase in small steps; change only one of lift, step length, and speed at a time. Observe actual foot clearance, trunk compensation, pelvic posture, and stance-side stability.
- `param_3` is not a measurement of actual lift. For pain, limited hip/knee motion, stance-side instability, or marked asymmetry, lower the target or return to normal DSP walking, and reassess fitting.
- Feedforward behavior depends on the model protocol; cross-model comparisons must not assume identical control action.
- See the [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide) for the training workflow, supervision, and stop criteria.

> Clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, product instructions, or local safety procedures.

## Failure and Exception Handling

| Condition | System behavior | Recovery |
|---|---|---|
| Torque protection trips (`switch_1` enabled, measured torque exceeds `param_9`) | Exits the task immediately and switches to `TASK_IDLE`; `flag_robot_torque_protection` is set and latched | Write `clear_flag_robot_torque_protection` from the host (see [robot/server state information](/fourier-grx-M4/docs/en/reference/user#robotserver-interface-protocol-state-information)), check the load and limit, then re-issue the task |
| Pause flag set | The task pauses, `flag_task_pause` is set, and it does not resume automatically | Leave to another task and re-enter this task (deactivation resets the pause flag) or restart the controller, then set the start flag |
| `param_3` target unreachable | The task keeps running; the actual peak remains below the target | Lower `param_3` or `param_7`; on the knee-restricted variant, also check the shared knee limit |

## Related Tasks

- [Passive Forward Walking](/fourier-grx-M4/docs/en/tasks/forward_walk_passive): base gait, start/stop state machine, and torque protection for this task.
- [Passive Forward Walking – High-Lift (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_high_lift): adds the larger left/right knee-extension restriction as a shared minimum knee angle and derives base height from it; `param_6` has no effect. The limit is re-applied after high-lift IK and smoothing; unsent restrictions default to 0.0 and fall back to 0.2 rad when no virtual-user source is connected. TID 4307, Planner 4507.
- [Assisted Forward Walking – High-Lift (PD Mode)](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift_assist): `param_4` assist ratio interpolates PD gains at startup. TID 4136.
- [Assisted Forward Walking – High-Lift (dt Mode)](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift_assist_adjust_dt): `param_4` maps to trajectory playback speed. TID 4137.
- [Planner](/fourier-grx-M4/docs/en/tasks/planner): high-lift Planner 4410 generates and reports references only.
- [Gait Generation Algorithms](/fourier-grx-M4/docs/en/tasks/gait_generation_algorithms): DSP and high-lift DSP generation flow and parameters.
- [Task List](/fourier-grx-M4/docs/en/tasks): all task IDs and categories.

## Principle Explanation

### Algorithm Operation

High-lift adds a foot-height recompensation pass based on the actual joint trajectory after the full DSP generation pass, recovering lift lost to hip-angle scaling and low-pass smoothing; it does not simply amplify `param_7`.

```text
Original DSP output (COM / foot planning → two-link IK → hip-angle scaling → low-pass)
  → forward-kinematics evaluation of actual foot height (q_h / q_k: hip / knee angles; L_t / L_s: thigh / shank lengths)
      x_ankle = −L_t·sin(q_h) − L_s·sin(q_h+q_k)
      z_ankle = −L_t·cos(q_h) − L_s·cos(q_h+q_k)
  → lift-only Beta window (H_raw is the raw target solved back from param_3)
      clearance = smooth_max(base_clearance, H_raw·w(s))
  → fix swing-foot x, raise z, re-solve hip / knee angles and clip
  → zero-phase smoothing (binomial kernel → Gaussian)
  → differentiate for velocity, update actual foot-height diagnostics
  → enter DSP start / loop / end and PD control
```

| Internal parameter | Default | Role |
|---|---|---|
| `lift_shape` | 4.0 | Beta lift-window shape; 0 restores smootherstep |
| `lift_peak_phase` | 0.42 | Peak phase within swing, separating the foot-lift peak from joint-velocity zero crossings |
| `smooth_max` transition | 2 mm | Reduces slope discontinuity where the lift window meets the original trajectory |
| Base smoothing (`lift_smooth_time`) | 0.10 × T_step automatically | Binomial kernel removing per-frame IK corners; `lift_smooth_time=None` uses 0.10 × T_step, capped at 40% of the shortest swing interval |
| Gaussian smoothing (`lift_smooth_ratio`) | 0.08 × T_step | Gaussian sigma for the final hip / knee trajectories (capped at 0.25 × T_step); generator parameter, not exposed on the task model |
| `lift_acc_limit` | Unset | Hard angular-acceleration limit; output diagnostic only by default |
| `lift_height_mode` | `actual` | `actual` back-solves the raw target to land within ±5 mm; `peak` interprets `param_3` as the raw IK target (available on the generator API; high-lift tasks always use `actual`) |

- The lower of the two feet defines the ground reference for actual swing clearance; phases where the original trajectory is already higher than the target are never lowered.
- The swing foot keeps its horizontal position `x` while `z` rises to the target; two-link IK re-solves the hip / knee angles and clips them to hip `−90°…40°` and knee `0°…110°`.
- Near full extension, `d→L_t+L_s`; the knee angle is highly sensitive to foot height and the reachable space is limited, so the actual peak can fall below `H_lift`.
- In `actual` mode, bisection back-solves the raw target so the smoothed actual peak lands within ±5 mm of the target; this tolerance is a generator criterion, not joint tracking accuracy.

> Compatibility: 4134 / 4135 are available from `fourier-grx` v4.4.85, and this page describes the current default behavior; see the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
