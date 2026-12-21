---
layout: default
title: Passive Forward Walking (Knee Restriction)
parent: Task Description
nav_order: 4.232
has_toc: true
nav_exclude: true
---

# Passive Forward Walking (Knee Restriction)

* TOC
{:toc}

Passive forward walking with knee restriction (TID 4301) is the knee-restricted variant of [Passive Forward Walking (4129)](/fourier-grx-M4/docs/en/tasks/forward_walk_passive), for developers and therapists who need passive walking within a restricted extension range. It adds left/right knee-extension limits to the DSP gait, uses the larger input as the shared minimum knee angle for both legs, and derives base height from that angle and the leg lengths; all other parameters, the start/stop state machine, torque protection, and reporting interfaces follow 4129.

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Passive Forward Walking (Knee Restriction) | **4301** | PD |

Applicable models: M4L. Planner counterpart **4501** generates and reports references without driving the joints.

## Task Parameters

| Parameter | Type | Default | Range | Description |
|---|---|---|---|---|
| Upper leg length | `float` | 0.5 | [0.3, 0.6] m | Left and right inputs are averaged; the algorithm uses one value. |
| Lower leg length | `float` | 0.5 | [0.3, 0.6] m | Left and right inputs are averaged; the algorithm uses one value. |
| Left knee restriction angle | `float` | 0.0 | [0.0, 1.0] rad | Candidate restriction; the larger of the left/right inputs becomes the shared minimum knee angle. 0.0 means no restriction. |
| Right knee restriction angle | `float` | 0.0 | [0.0, 1.0] rad | Candidate restriction; the larger of the left/right inputs becomes the shared minimum knee angle. 0.0 means no restriction. |
| Step length | `float` | 0.5 | [0.2, 0.8] m | Length of each step. |
| Walking speed | `float` | 0.5 | [0.1, 1.2] m/s | Target forward speed; single-step duration = step length ÷ walking speed. At a step length of 0.5 m and a speed of 0.5 m/s, one step takes about 1.0 s. |
| Step lift height | `float` | 0.1 | [0.05, 0.2] m | Maximum lift height of the swing foot. |
| Double-support ratio | `float` | 0.2 | [0.0, 0.3] | Proportion of the double-support phase within one step period; this task uses the DSP gait generator, so the parameter is effective. |
| Start motion flag | `bool` | false | (true, false) | true starts motion; false does not start and has no effect while walking. |
| Stop motion flag | `bool` | false | (true, false) | true stops motion; false continues walking. The robot stops gradually. |
| Pause motion flag | `bool` | false | (true, false) | true pauses motion; after pausing, switch out to another task and re-enter this task (deactivation resets the flag) or restart the controller before continuing. |
| Enable torque protection | `bool` | false | (true, false) | Enables torque protection; disabled by default. |
| Torque protection limit | `float` | 0.0 (panel default; None without a panel) | [0.0, 200.0] Nm | Maximum allowable output torque for any joint during walking; effective only when torque protection is enabled. |

> Recommendation: a step length of 0.5–1.0× the walking speed tends to produce good walking. For example, at 0.5 m/s, use a step length of 0.25–0.5 m.

**Boundary behavior and effective timing**

| Parameter | Boundary behavior | Effective timing |
|---|---|---|
| Step lift height | When ≤ 0 or not sent, the default 0.1 is used; values outside [0.05, 0.2] are clipped to the range. | Next start (trajectory regeneration); changes during walking do not affect the current trajectory. |
| Double-support ratio | An explicit 0.0 produces zero double support (single support only); values above 0.3 are clipped to 0.3; negative values (including -1) restore the default 0.2. | Next start (trajectory regeneration); changes during walking do not affect the current trajectory. |
| Knee restriction angle | Unsent inputs default to 0.0; when no virtual-user source is connected, missing values fall back to 0.2 rad (about 10°). | Determined at trajectory generation; `θ` is not recomputed during walking. |

The double-support ratio is latched after controller startup: if the field has never been received, 0.2 applies, and omitting it afterwards does not reset a latched value.

> Torque protection: send `param_9` explicitly before enabling `switch_1`. If the panel has never sent it, `param_9` is 0.0 and any joint torque above 0 triggers protection after 0.1 s; without a virtual panel, `param_9` is None and protection is inactive.

## Interface Info

### State Interface

| Parameter | Interface Mapping |
|---|---|
| Task start / finish / pause flags | `task.flag_task_start` / `task.flag_task_finish` / `task.flag_task_pause` |
| Motion ratio | `rehab.motion_ratio` |
| Step frequency | `rehab.step_frequency` (steps/min) |
| Reference trajectory position / velocity | `rehab.reference_joint_position` / `rehab.reference_joint_velocity` |
| Reference trajectory position range | `rehab.reference_joint_position_max` / `rehab.reference_joint_position_min` |

`reference_joint_position_max` / `reference_joint_position_min` report only the steady-state joint range in the loop segment, excluding transient extrema during the start and ending transitions.

### Command Interface

| Parameter | Interface Mapping |
|---|---|
| Upper leg length | `grx.virtual_user_upper_leg_length_left` / `grx.virtual_user_upper_leg_length_right`, averaged |
| Lower leg length | `grx.virtual_user_lower_leg_length_left` / `grx.virtual_user_lower_leg_length_right`, averaged |
| Left / right knee restriction angle | `grx.virtual_user_knee_restriction_left` / `grx.virtual_user_knee_restriction_right` |
| Step length | `grx.virtual_panel_command_param_1` |
| Walking speed | `grx.virtual_panel_command_param_2` |
| Step lift height | `grx.virtual_panel_command_param_7` |
| Double-support ratio | `grx.virtual_panel_command_param_8` |
| Start / stop / pause | `grx.virtual_panel_command_start` / `grx.virtual_panel_command_stop` / `grx.virtual_panel_command_pause` |
| Enable torque protection | `grx.virtual_panel_command_switch_1` |
| Torque protection limit | `grx.virtual_panel_command_param_9` |

Leg lengths, start/stop, and protection fields have the same semantics as [Passive Forward Walking – Interface Info](/fourier-grx-M4/docs/en/tasks/forward_walk_passive#interface-info). This task has no independent module commands and does not support per-joint control through the module interface.

## Current Behavior and Limits

The task holds the measured joint positions after activation. Once the start flag is received, it runs the same four stages as 4129: gait entry (2.5 s) → start transition → loop → ending. The stop flag is handled at the loop-window boundary and the robot stops gradually. Knee restriction changes only trajectory generation:

- **Shared knee angle**: the left/right inputs are combined as `θ=max(θ_left,θ_right)` and applied to both knee references; the sides do not form independent lower bounds. When clinical limits differ by side, the device behaves according to the larger restriction.
- **Base height**: derived from `θ` and the leg lengths; `grx.virtual_panel_command_param_6` has no effect. A larger `θ` generally lowers the geometric standing height.
- **Reference trajectory boundary**: clipping applies to the algorithmic reference, not independent mechanical stops on the actual joints. Actual knee angles depend on tracking, load, and patient forces; the reference trajectory does not replace measured joint angles or clinical assessment.
- **Load detection**: the loop segment follows 4129; when the in-step positive mechanical power integral exceeds 50 J on P1 and 30 J on T1 / T2, PD ramps toward hard.

**Restriction angle and minimum knee flexion**

| Restriction angle | Effect |
|---|---|
| 0.0 | No restriction; the knee can fully extend (default) |
| 0.3 | The knee keeps at least ~17° of flexion throughout motion |
| 0.5 | The knee keeps at least ~28.6° of flexion throughout motion |
| 1.0 | The knee keeps at least ~57.3° of flexion throughout motion (strong restriction) |

### Rehabilitation Guidance

- Use for passive walking training where knee hyperextension must be avoided; base the setting on the clinically measured range with a safety margin, not on a diagnosis name or a shared default.
- Restriction changes base height and support posture. Start with shorter steps, lower speed and lift, and a larger double-support ratio under external support; observe actual knee angles, pelvic compensation, and stance stability.
- The task remains passive trajectory tracking; it does not treat contracture or guarantee balance. Enable torque protection; stop and reassess for pain, resistance, abnormal torque, or unexpected posture rather than forcing operation with a larger restriction.
- See the [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide) for the training workflow, supervision, and stop criteria.

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

## Failure and Exception Handling

| Condition | System behavior | Recovery |
|---|---|---|
| Torque protection trips (`switch_1` enabled, any joint's measured torque exceeds `param_9`) | After the limit is exceeded continuously for 0.1 s, the task exits immediately and switches to `TASK_IDLE`; `flag_robot_torque_protection` is set and latched, and is not cleared when the task exits. | Write `clear_flag_robot_torque_protection` from the host (see [robot/server state information](/fourier-grx-M4/docs/en/reference/user#robotserver-interface-protocol-state-information)), check the load and limit, then re-issue the task. |
| Pause flag set | The task pauses and `flag_task_pause` is set; it does not resume by itself. | Switch out to another task and re-enter this task (deactivation resets the pause flag) or restart the controller, then set the start flag. |
| Step lift height / double-support ratio out of range | Clipped to the boundary or restored to the default as described in the boundary table. | Correct the parameters and start again. |

The 0.1 s window is 5 cycles at 50 Hz, 10 at 100 Hz, and 20 at 200 Hz; one cycle at or below the limit resets the count.

## Related Tasks

- [Passive Forward Walking](/fourier-grx-M4/docs/en/tasks/forward_walk_passive): base task (TID 4129); shares gait generation, the start/stop state machine, load detection, and torque protection.
- [Passive Forward Walking – High-Lift (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_high_lift): adds swing-foot lift compensation on top of this knee geometry (TID 4307).
- [Assisted Forward Walking (Knee Restriction, PD Mode)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_assist_adjust_pd): same knee inputs with PD assist (TID 4303).
- [Assisted Forward Walking (Knee Restriction, dt Mode)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_assist_adjust_dt): same knee inputs with playback-speed assist (TID 4305).
- [Passive Marching in Place (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_mark_time_passive): same knee inputs without forward travel (TID 4302).
- [Planner](/fourier-grx-M4/docs/en/tasks/planner): 4501 generates and reports references only.
- [Task Description](/fourier-grx-M4/docs/en/tasks): all task IDs and categories.

## Principle Explanation

### Knee Geometry

Knee geometry is computed before DSP trajectory generation and carried through inverse kinematics and output:

1. **Shared restriction**: `θ=max(θ_left,θ_right)` is applied to both knees; the left/right interfaces do not create two independent knee-angle lower bounds.
2. **Base height**: `α=atan2(L_s·sinθ,L_t+L_s·cosθ)` and `β=θ−α` yield `h=L_t·cosα+L_s·cosβ` as the DSP base-height input.
3. **Clipping after IK**: foot and COM geometry are converted to URDF hip/knee angles with the law of cosines, then `q_knee←max(q_knee,θ)`. Low-pass smoothing and position differentiation follow, so the reported reference envelope includes the restriction and post-processing rather than the unrestricted DSP curve.
4. **Execution**: start, loop, ending, outer EMA smoothing, and load-based tuning follow 4129.

See [Passive Forward Walking – Principle Explanation](/fourier-grx-M4/docs/en/tasks/forward_walk_passive#principle-explanation) for DSP timing, COM dynamics, and inverse-kinematics details.

> Compatibility: this page describes the default behavior from `fourier-grx` v4.4.76 onwards; the task is available from v4.2.6, `command_switch_1` / `command_param_9` are restored in v4.4.54 (v4.4.53 and earlier did not run the torque-protection check), the protection flag is latched from v4.4.74, torque protection gains a 0.1 s debounce from v4.4.75, and the gait-entry transition is shortened from 5.0 s to 2.5 s in v4.4.76; see the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
