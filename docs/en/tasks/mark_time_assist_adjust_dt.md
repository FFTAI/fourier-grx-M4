---
layout: default
title: Assisted Marching in Place (dt Mode)
parent: Task Description
nav_order: 4.22
has_toc: true
nav_exclude: true
---

# Assisted Marching in Place (dt Mode)

* TOC
{:toc}

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Assisted Marching in Place (dt Mode) | **4119** | Assist (dt Mode) |

Task Description:

- The robot generates a joint motion trajectory sequence for mark time based on the given parameters, and drives the actuators to track that trajectory, achieving Assisted Marching in Place.
- When the "stop motion flag" is set to true, the robot will gradually slow down and stop rather than halting immediately.
- The assist intensity is controlled by the assist ratio: a higher value causes the trajectory to play faster (closer to normal step frequency); a lower value plays more slowly, giving the patient more time to follow the motion.
- An automatic assist mode is available. When the "auto assist mode flag" is enabled, the robot automatically adjusts the assist ratio every control cycle based on measured joint torques, without requiring manual setting.

Task Parameters:

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| Thigh length | `float` | 0.5 | [0.3, 0.6] | The robot's thigh length, in m. |
| Shank length | `float` | 0.5 | [0.3, 0.6] | The robot's shank length, in m. |
| Step lift height | `float` | 0.1 | [0.1, 0.4] | The leg lift height for each step, in m. |
| Step cycle | `float` | 1.0 | [0.5, 4.0] | The single-step cycle for mark time — the time required to complete one full stepping cycle, in s. A smaller value means a higher step frequency; a larger value means slower stepping. |
| Assist ratio | `float` | 0.0 | [0.0, 1.0] | The adjustment coefficient for trajectory playback speed, in the range [0.0, 1.0]. A higher value plays the trajectory faster (closer to normal step frequency); a lower value plays more slowly, giving the patient more time to follow the motion. |
| Assist trigger force upper | `float` | 2.0 | [-∞, +∞] | Torque threshold that triggers an **increase** in assist ratio in auto assist mode, in Nm. When measured joint torque exceeds this value, the assist ratio automatically increases at +2.0/s (equivalent to 0.04 per cycle at 50 Hz). |
| Assist trigger force lower | `float` | 1.0 | [-∞, +∞] | Torque threshold that triggers a **decrease** in assist ratio in auto assist mode, in Nm. When measured joint torque falls below this value, the assist ratio automatically decreases at -0.05/s (equivalent to 0.001 per cycle at 50 Hz). |
| Auto assist mode flag | `bool` | false | (true, false) | Whether to enable automatic assist mode. When enabled, the system automatically adjusts the assist ratio every control cycle using absolute torque thresholds gated by swing state, gravity-term sign, and hip reference velocity; the cycle duration is set by the model's `control_period`. The ratio increases at +2.0/s when the patient exerts effort and decreases at -0.05/s when effort is insufficient; at 50 Hz this is equivalent to +0.04/-0.001 per cycle and is consistent across control frequencies. No manual setting is required. The assist ratio is always clamped to [0.0, 1.0]. |
| Base height (pelvis height) | `float` | None | [0.6, 1.2] | The height of the base (pelvis) above the ground while stepping, in m. When ≤ 0 or not sent, it is automatically set to the sum of the thigh and shank lengths. Values outside the range are clipped. Takes effect at the next start of stepping (trajectory regeneration); changes made while stepping do not affect the trajectory currently being executed. |
| Start motion flag | `bool` | false | (true, false) | Whether to start the motion. true = start; false = do not start (has no effect if already started). |
| Stop motion flag | `bool` | false | (true, false) | Whether to stop the motion. true = stop; false = continue stepping. |

> Note: In this task, the step lift height is still set via the existing `grx.virtual_panel_command_param_1` interface (see the "Step lift height" row above); the new panel interfaces `param_7`/`param_8` have no effect on this task.

> **Assist Ratio Explanation**:
>
> The assist ratio controls the pace by adjusting the trajectory playback speed (play\_speed). The formula is:
>
> - An unsent virtual-panel value defaults to 0.0. Only an actual `None` input, when neither panel nor joystick supplies a value, falls back to 1.0.
> - **play\_speed** = 0.5 + assist\_ratio × 0.5, so play\_speed ∈ [0.5, 1.0]
> - Trajectory time advance per control cycle: Δt_motion = `control_period` × play\_speed
>
> | Assist Ratio | play\_speed | Effect |
> |-------------|-------------|--------|
> | 0.0 | 0.5 | Trajectory plays at 50% speed; each step takes twice the normal duration — suitable for patients with weak motor ability. |
> | 0.5 | 0.75 | Trajectory plays at 75% speed; moderate step frequency. |
> | 1.0 | 1.0 | Trajectory plays at normal speed — suitable for patients with near-normal motor ability. |

> **Assist Trigger Force Thresholds Explained**:
>
> These parameters are used directly as absolute torque thresholds to control automatic increases and decreases of the assist ratio.
>
> > **Note**: The design originally considered adding the gravity compensation torque G[i] to the thresholds (i.e., threshold = G[i] + offset) to make the trigger condition posture-adaptive.
> > However, experimental testing showed that including G[i] tended to cause system instability, so the G[i] coefficient has been set to zero for now.
> > The configured values are used directly as absolute thresholds.
>
> | Condition | Effect |
> |-----------|--------|
> | Measured torque > `assist_trigger_force_upper` | assist\_ratio += 0.04 (patient is actively pushing → increase assist) |
> | Measured torque < `assist_trigger_force_lower` | assist\_ratio -= 0.001 (patient is not contributing → decrease assist) |
> | Otherwise | assist\_ratio unchanged |

## Module Info

This task has no independent module commands and does not support per-joint control via the module interface.

## Interface Info

State Interface:

| Parameter | Interface Mapping |
|-----------|------------------|
| Task start flag | `task.flag_task_start` |
| Task finish flag | `task.flag_task_finish` |
| Motion ratio | `rehab.motion_ratio` |
| Current assist ratio | `rehab.assist_ratio` |
| Step frequency (steps/min) | `rehab.step_frequency` |
| Reference trajectory position | `rehab.reference_joint_position` |
| Reference trajectory velocity | `rehab.reference_joint_velocity` |
| Reference trajectory position max | `rehab.reference_joint_position_max` |
| Reference trajectory position min | `rehab.reference_joint_position_min` |

> Note: Since v4.4.32, `reference_joint_position_max`/`reference_joint_position_min` only report the joint angle range during the steady-state phase of "cyclic walking/marking time", excluding transient extrema during the start-up and finishing transition phases.

Command Interface:

- Thigh length: only one value can be input in the algorithm; therefore the average of the left and right thigh lengths is used. Two values are passed, but only their average is used.
- Shank length: only one value can be input in the algorithm; therefore the average of the left and right shank lengths is used. Two values are passed, but only their average is used.

| Parameter | Interface Mapping |
|-----------|------------------|
| Thigh length | `grx.virtual_user_upper_leg_length_left`, `grx.virtual_user_upper_leg_length_right`, averaged |
| Shank length | `grx.virtual_user_lower_leg_length_left`, `grx.virtual_user_lower_leg_length_right`, averaged |
| Step lift height | `grx.virtual_panel_command_param_1` |
| Step cycle | `grx.virtual_panel_command_param_2` |
| Assist ratio | `grx.virtual_panel_command_param_3` |
| Assist trigger force upper | `grx.virtual_panel_command_param_4` |
| Assist trigger force lower | `grx.virtual_panel_command_param_5` |
| Base height (pelvis height) | `grx.virtual_panel_command_param_6` |
| Auto assist mode flag | `grx.virtual_panel_command_switch_1` |
| Start motion flag | `grx.virtual_panel_command_start` |
| Stop motion flag | `grx.virtual_panel_command_stop` |

## Principle Explanation

### Algorithm Operation

This task adds time scaling and torque-threshold feedback to an in-place reference array:

1. **Unchanged reference**: foot lift and step period first determine the foot path, joint angles, and left/right sequence. Assist does not rerun IK, so angular range and fore/aft amplitude remain independent of the ratio.
2. **Trajectory clock**: manual mode uses `v_play=0.5+0.5r`, advancing `Δt_motion=Δt_control·v_play` and producing approximately `T_actual=T_base/v_play`. Kp/Kd remain medium, so slow playback is not lower stiffness and fast playback is not added assistive torque.
3. **Automatic conditions**: only during the loop, target-leg swing, `G<0`, and negative hip reference velocity does the algorithm compare hip torque. Gravity compensation is currently zeroed, so absolute thresholds apply directly: `τ>τ_upper` gives `r+=2.0·dt`, `τ<τ_lower` gives `r−=0.05·dt` (at 50 Hz this is equivalent to +0.04/-0.001 and is consistent across control frequencies), otherwise no change, followed by clipping. Thresholds come from `param_4/param_5`.
4. **Asymmetric response**: the much larger upward increment raises rhythm quickly after upper-threshold crossings, while the small downward decrement produces a slow fallback. Torque changes only subsequent playback time; it is not added to PD output and does not replan the current lift.

Torque direction, swing state, and reference velocity jointly gate this heuristic; a single torque peak alone is not treated as voluntary patient effort.

### Rehabilitation and Clinical Use

- A low ratio lengthens playback time only; it does not reduce joint stiffness or foot-lift height. For slower responses or limited tolerance, begin with a longer period and lower playback speed, then adjust one setting at a time.
- Absolute torque thresholds require careful professional validation for the device and patient and should not be copied across patients. Torque changes can also reflect spasticity, resistance, or device dynamics rather than voluntary effort.
- Increasing automatic assist means faster rhythm. Stop for a sudden cadence increase, left/right instability, pain, or fatigue and inspect the thresholds and fitting. External support and continuous observation remain necessary.

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

## Update Log

- Added in `fourier-grx` v4.0.0.
- `fourier-grx` v4.4.4 added the `Assist trigger force upper` / `Assist trigger force lower` parameters as configurable absolute torque thresholds for auto assist mode. Experimental testing showed that including the gravity compensation term G[i] in the threshold formula caused system instability; the G[i] coefficient has been set to zero and the configured values are used directly as absolute thresholds.
- `fourier-grx` v4.4.25: Adjusted the auto-decrement of the assist trigger lower threshold from -0.01 to -0.001, avoiding assist instability caused by the assist ratio falling back too quickly in mark time scenarios; the +0.02 increment of the upper threshold (since v4.4.24) remains unchanged.
- `fourier-grx` v4.4.30: Adjusted the auto-increment of the assist trigger upper threshold from +0.02 to +0.04, further speeding up the assist response when the user exerts effort.
- `fourier-grx` v4.4.66 switches this task's PD gains from the hard tier to the medium tier for the whole task (T1/T2: kp `[400,500,400,500]` / kd `[30×4]`; M4LP1: kp `[350×4]` / kd `[30,25,30,25]`): in the human-led, robot-follows assist scenario the hard tier was too stiff and fought the user; the medium tier does not ramp with load detection.
- `fourier-grx` v4.4.46 added the `rehab.step_frequency` reporting interface (unit: steps/min).
- `fourier-grx` v4.4.48 added the base height parameter interface.
- `fourier-grx` v4.4.68 unifies the medium tier kp from `[400,500,400,500]` to `[500,500,500,500]` (kd unchanged at `[30,30,30,30]`), so the assist feel is slightly firmer than in v4.4.66. The M4LT2 control rate was also raised to 200 Hz (`control_period` 0.01 → 0.005); this task's timing parameters (debouncing, load-detection filter and PD ramp, gait smoothing filter) are defined in seconds, so their durations are unchanged once converted to cycle counts.
- `fourier-grx` v4.4.72 unifies M4LP1 medium-tier kd from `[30,25,30,25]` to `[25×4]` (hip damping 30 → 25, knees unchanged; kp remains `[350×4]`). This task uses that tier throughout and inherits the change; T1/T2 are unchanged.
- `fourier-grx` `m4-lfs` branch: the auto-assist step is now normalised by the control period (+2.0/s / -0.05/s), equivalent to +0.04/-0.001 per cycle at 50 Hz, for consistent behaviour across control frequencies.
