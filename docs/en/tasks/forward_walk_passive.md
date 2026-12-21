---
layout: default
title: Passive Forward Walking
parent: Task Description
nav_order: 4.11
has_toc: true
nav_exclude: true
steps:
  - Power-on self-check
  - Joint zero calibration
  - Standing posture
  - Passive forward walk
current_step: 4
---

# Passive Forward Walking

* TOC
{:toc}

This page describes the parameters, interfaces, and runtime behavior of passive forward walking (TID 4129) and its two velocity-feedforward variants, for developers who issue task commands through a host or the panel.

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Passive forward walking | **4129** | PD |
| Passive forward walking + velocity feedforward | **4111** | PD + velocity feedforward |
| Passive forward walking · POSITION + velocity feedforward | **4125** | POSITION + velocity feedforward |

The task generates a forward-walking joint trajectory online from step length, walking speed, and related parameters, and the actuators track it. All three variants share the trajectory and panel parameters and differ only in the velocity feedforward applied during execution: 4111 injects reference velocity in the application layer, while 4125 runs the actuator position loop.

> ⚠️ **TID migration**: From `fourier-grx` v4.4.69, passive forward walking moved from **4111** to **4129**, and **4111** now refers to this task's PD + velocity-feedforward variant. Update the host task table after a firmware upgrade; continuing to call 4111 selects the feedforward variant, not this task. See [Task Description · Version Compatibility](/fourier-grx-M4/docs/en/tasks#version-compatibility) for the full mapping.

> **Danger: prepare before entering walking mode**
>
> Before pressing Y to enter walking mode, confirm the emergency stop is available, the area around the robot is clear, and support is in place. Pressing the logo button disables the robot and it will go limp; prevent it from falling or hitting anything.

{% include components/grx_steps.html steps=page.steps current=page.current_step %}

## Task Parameters

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| Upper leg length | `float` | 0.5 | [0.3, 0.6] | Thigh length, in m. |
| Lower leg length | `float` | 0.5 | [0.3, 0.6] | Shank length, in m. |
| Step length | `float` | 0.5 | [0.2, 0.8] | Length of each step, in m. |
| Walking speed | `float` | 0.5 | [0.1, 1.2] | Target forward speed, in m/s. Single-step duration = internal compensated step length ÷ walking speed (with DSP, the internal step length is 2/(1+0.62) ≈ 1.235× the input step length); for example, 0.5 m at 0.5 m/s takes about 1.23 s. |
| Base height (pelvis height) | `float` | None | [0.6, 1.2] | Height of the base (pelvis) above the ground while walking, in m. When ≤ 0 or not sent, the sum of thigh and shank lengths is used; values outside the range are clipped. Takes effect at the next start (trajectory regeneration); changes during walking do not affect the current trajectory. |
| Step lift height | `float` | 0.1 | [0.05, 0.2] | Maximum lift height of the swing foot, in m. When ≤ 0 or not sent, the default 0.1 is used; values outside the range are clipped. Takes effect at the next start; changes during walking do not affect the current trajectory. |
| Double-support ratio | `float` | 0.2 | [0.0, 0.3] | `param_8`: proportion of the double-support phase within one step period. `0.0` produces a zero-double-support (single-support-only) trajectory; values above 0.3 are clipped to 0.3, and negative values, NaN, and ±Inf (including the panel default `-1` when unset) restore the default 0.2. The controller retains the last value written to the panel field: omitting the field or switching tasks does not reset the stored value, and only a new value or a controller restart changes it; sending `-1` restores the default 0.2 rather than preserving a different previous value, and sending `0` sets the ratio to zero. This task uses the DSP gait generator, so the parameter participates in generation; normal / assisted forward walking and its knee-restricted variants also default to DSP since v4.4.86, while developer configurations that explicitly select VHIP and in-place stepping tasks that still use VHIP are not covered. Takes effect at the next start; changes during walking do not affect the current trajectory. |
| Start motion flag | `bool` | false | (true, false) | true starts motion; false does not start and has no effect while walking. |
| Stop motion flag | `bool` | false | (true, false) | true stops motion; false continues walking. |
| Pause motion flag | `bool` | false | (true, false) | true pauses motion; after pausing, leave to another task and re-enter this task (deactivation resets the flag) or restart the controller to resume walking. |
| Enable torque protection | `bool` | false | (true, false) | Enables torque protection; disabled by default. |
| Torque protection limit | `float` | None | [0.0, 200.0] | Maximum allowable output torque for any joint during walking, in Nm; effective only when torque protection is enabled. |

> Recommendation: a step length of 0.5–1.0× the walking speed tends to produce good walking. For example, at 0.5 m/s, a step length of 0.25–0.5 m is recommended.

## Interface Info

### State Interface

| Parameter | Interface Mapping |
|-----------|-------------------|
| Task start flag | `task.flag_task_start` |
| Task finish flag | `task.flag_task_finish` |
| Task pause flag | `task.flag_task_pause` |
| Motion ratio | `rehab.motion_ratio` |
| Step frequency (steps/min) | `rehab.step_frequency` |
| Reference trajectory position | `rehab.reference_joint_position` |
| Reference trajectory velocity | `rehab.reference_joint_velocity` |
| Reference trajectory position max | `rehab.reference_joint_position_max` |
| Reference trajectory position min | `rehab.reference_joint_position_min` |

`reference_joint_position_max` / `reference_joint_position_min` report only the steady-state range in the loop segment, excluding transient extrema during the start and ending transitions.

### Command Interface

The algorithm accepts one value for each leg segment: the left and right interface values are passed separately and averaged before use.

| Parameter | Interface Mapping |
|-----------|-------------------|
| Upper leg length | `grx.virtual_user_upper_leg_length_left`, `grx.virtual_user_upper_leg_length_right`, averaged |
| Lower leg length | `grx.virtual_user_lower_leg_length_left`, `grx.virtual_user_lower_leg_length_right`, averaged |
| Step length | `grx.virtual_panel_command_param_1` |
| Walking speed | `grx.virtual_panel_command_param_2` |
| Base height (pelvis height) | `grx.virtual_panel_command_param_6` |
| Step lift height | `grx.virtual_panel_command_param_7` |
| Double-support ratio | `grx.virtual_panel_command_param_8` |
| Start motion flag | `grx.virtual_panel_command_start` |
| Stop motion flag | `grx.virtual_panel_command_stop` |
| Pause motion flag | `grx.virtual_panel_command_pause` |
| Enable torque protection | `grx.virtual_panel_command_switch_1` |
| Torque protection limit | `grx.virtual_panel_command_param_9` |

This task has no independent module commands and does not support per-joint control through the module interface.

## Current Behavior and Limits

The task holds the measured joint positions after activation. Once the start flag is received, it runs the following stages:

| Stage | Behavior |
|-------|----------|
| Gait entry | Moves linearly from the current posture to the first gait frame over 2.5 s |
| Start transition | Enters the cyclic gait; duration = compensated step length ÷ walking speed |
| Loop | Walks at the step length and speed; 4129 / 4111 run load detection in this stage |
| Ending | After the stop flag, enters the ending transition at the loop-window boundary and stops gradually; same duration as the start transition |

- 4111's reference velocity feedforward has no effect on P1 / T1: the FSA v2 fast PD frame has no velocity field, so the feedforward is dropped at the protocol layer; T2's v3 PD frame can carry `v_radps`, but the firmware semantics and actual effect remain to be confirmed. Use 4125 when feedforward must be sent on all models: POSITION frames carry `velocity_ff` on both v2 and v3, and the actual tracking benefit depends on actuator firmware and robot tuning. See [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters) for the per-model matrix.
- Keyboard-triggered walking defaults to 0.5 m/s; use the panel or host walking-speed parameter for a slower pace.

### Rehabilitation Guidance

- Supports a therapist's assessment of tolerance to low-load, repeatable passive joint motion; it is not active walking practice. Start with shorter steps, lower speed and lift, and full external support, then adjust one parameter at a time according to pain, fatigue, and movement quality.
- A larger double-support ratio reallocates time within the step: it lengthens double support and shortens single support. It does not replace suspension, fall protection, or manual guarding. Enable and individualize torque protection. `reference_joint_*` describes commanded motion, not the patient's measured gait or treatment outcome.
- Stop and reassess for resistance, pain, increased spasticity, foot contact, or abnormal vital signs. See the [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide) for the training workflow, supervision, and stop criteria.

## Failure and Exception Handling

| Condition | System behavior | Recovery |
|-----------|-----------------|----------|
| Torque protection trips | After the measured torque of any joint exceeds the torque protection limit continuously for 0.1 s (5 cycles at 50 Hz, 10 at 100 Hz, 20 at 200 Hz; any cycle at or below the limit resets the count), the task exits immediately and switches to `TASK_IDLE`; `flag_robot_torque_protection` is set and latched | Write `clear_flag_robot_torque_protection` from the host, check the load and limit, then re-issue the task |
| Pause | The task pauses and `flag_task_pause` is set; it does not resume by itself | Leave to another task and re-enter this task (deactivation resets the pause flag) or restart the controller, then set the start flag |
| Out-of-range parameters | Base height, step lift height, and double-support ratio are clipped to their ranges; a negative double-support ratio restores the default | Correct the parameters and start again |

## Principle Explanation

### Algorithm Operation

1. **Single/double support timing**: hip extension is scaled to 0.62 (forward swing stays 1.0) and the internal step length is compensated by `2/(1+0.62)` to preserve the intended foot displacement. For compensated internal step length `S_g`, `T_step=S_g/v`, `T_dsp=r_dsp·T_step`, and `T_ssp=T_step−T_dsp`. The double-support parameter reallocates the step timeline rather than appending a pause.
2. **COM and foot trajectories**: during single support (SSP), horizontal COM motion uses the linear inverted-pendulum approximation `ẍ=ω²x` with `ω=sqrt(g/h)`; during double support (DSP), both feet remain fixed while a cubic Hermite spline transfers the COM with position and velocity continuity. Swing-foot horizontal motion uses a smooth velocity profile; vertical motion is `z=h_lift·(1−cos(2πτ))/2`, returning to zero at both ends and peaking mid-swing.
3. **Foot position to joint angles**: for each frame, `dx, dz` locate the foot relative to the COM and `d=sqrt(dx²+dz²)` is limited to leg length. The law of cosines gives `q_knee=π−acos((L_thigh²+L_shank²−d²)/(2L_thighL_shank))`; the hip angle follows from `atan2(dz,dx)` and the second cosine relation. Angles are converted to the URDF frame and zero position, scaled, knee-limited, and smoothed, then differentiated to produce consistent reference velocities.
4. **State-machine playback and filtering**: measured positions are held before start, then the task runs the start transition, loop segment, and ending transition. Each position passes through `q_cmd[k]=(1−α)q_cmd[k−1]+αq_ref[k]` first-order smoothing and joint-limit clipping before PD control. The reported reference-trajectory index is shifted by a fixed delay compensation; values are in [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters).
5. **Load-based stiffness**: in the loop segment, PD variants compute `P_i=τ_i·ω_i`, low-pass filter it, sum only positive power, and integrate to the in-step energy `E=Σ max(P_i,0)·Δt`. If `E` exceeds the [model-specific threshold](/fourier-grx-M4/docs/en/hardware/task_parameters#load-detection-thresholds) at the step boundary, load is declared and Kp/Kd ramp toward the hard tier. This changes tracking stiffness; it neither estimates body weight nor changes the generated gait geometry. POSITION variants do not run load detection.

## Related Tasks

- [Task Description](/fourier-grx-M4/docs/en/tasks): all task IDs and categories, including the v4.4.69 TID mapping.
- [Passive Forward Walking (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_passive): uses the larger of the left and right extension limits as a shared minimum knee angle.
- [Passive Forward Walking – High-Lift](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift): compensates swing-foot lift on top of the DSP trajectory.
- [Passive Forward Walking – Harmonic Fitting](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic): replays a pre-stored gait curve.
- [Assisted Forward Walking (PD Mode)](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_pd): interpolates PD gains between the buttery and soft tiers by assist ratio.
- [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide): training workflow, supervision, and stop criteria.
- [User API](/fourier-grx-M4/docs/en/reference/user#robotserver-interface-protocol-state-information): `flag_robot_torque_protection` and the clear field.

> Compatibility: this page describes the default behavior from `fourier-grx` v4.4.76 onwards; earlier versions differ in TID numbering, entry transition time, torque-protection debounce, and protection-flag latching. See the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
