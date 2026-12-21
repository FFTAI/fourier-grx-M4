---
layout: default
title: Therapist Guide
parent: Clinical Use
nav_order: 5.61
has_toc: true
nav_exclude: true
---

# Therapist Guide

* TOC
{:toc}

This page is for rehabilitation therapists and on-site therapy teams. It covers preparation, mode selection, parameter interpretation, monitoring, and documentation for one M4L standing or walking session. Task parameters, interface fields, and low-level behavior are defined in the engineering documentation.

The parameters and status fields in this page follow the `fourier-grx` User API and task pages. Patient management, training reports, and upper-computer UI are provided separately by the on-site M4 upper computer and are not part of the `fourier-grx` repository; this page does not rely on those UI or export features.

> ⚠️ **Scope**
>
> The robot is a training device, not a diagnostic device. This page describes what the equipment can do and is not a prescription; eligibility, training intensity, contraindications, and stop criteria are determined by qualified clinicians using the patient's condition, the product manual, and local institutional policy. A trained person and the hardware emergency stop take priority over any software operation.

See [Clinical Use](/fourier-grx-M4/docs/en/rehab) for the section overview and role split.

## 1. Session flow

1. Assessment and screening: confirm indications, contraindications, and risk; obtain informed consent.
2. Fitting and support: set leg length, secure straps, braces, and foot supports, and attach suspension or a support frame as needed.
3. Power-on and calibration: power on, complete the self-check, and run the required calibration in the order 4210 → 4120 (see [Device preparation](#3-device-preparation)).
4. Mode and parameters: select the task for the treatment goal and set the assist ratio, step length, walking speed, step lift height, and knee restriction.
5. No-load or short trial: confirm movement direction, range, and the stop method.
6. Training and monitoring: keep the therapist with the patient throughout and monitor as described in [Monitoring and stopping](#6-monitoring-and-stopping).
7. Stop and handover: stop the task, maintain support, switch to standing or servo-off, remove support, and document the session.

## 2. Before treatment

| Item | Check |
|------|-------|
| Patient assessment | Indications, contraindications, and risk assessment completed; the patient is fit for standing and walking training; informed consent obtained. |
| Symptoms and skin | Ask about pain, spasticity, fatigue, dizziness, cold intolerance, or other symptoms; confirm skin integrity and add padding if needed. |
| Patient cooperation | The patient understands how to signal stop and knows the therapist will stop at any time. |
| Environment | Non-slip floor and clear space; enough room around the robot for the therapist to operate and support the patient. |
| Staff and emergency stop | At least one trained person with the patient throughout; unsupervised use or use by the patient alone is not recommended; the emergency stop is reachable and the therapist knows the difference between the hardware emergency stop and a software stop (see [Stop methods](#61-stop-methods)). |
| Equipment | Powered on with normal actuator indicators; gamepad or upper computer connected; battery sufficient for the session; harness, braces, foot supports, and frame intact. |

## 3. Device preparation

### 3.1 Calibration

After every power-on, run 4210 first. Run 4120 when rotary-joint calibration is required. Reversing the order invalidates joint position data.

1. **4210 Prismatic-joint auto calibration**: the leg-length mechanism retracts to its shortest position and zeros.
2. **4120 Rotary-joint auto calibration**: hip and knee boundary detection and zeroing.

> ⚠️ Before calibration, confirm that the patient is off the device and outside the robot's range of motion, the robot is suspended or stably supported, and the emergency stop is reachable. Do not touch the mechanical legs during automatic calibration. For pin requirements, safety distances, and fault handling, see [Joint Zero Calibration](/fourier-grx-M4/docs/en/usage/calibrate).

### 3.2 Leg length and fitting

- Set leg length from the patient's height and lower-limb length.
- Keep left and right leg lengths, strap tension, and foot-support position symmetric.
- Check that the knee, hip, and trunk straps do not compress the skin or slip.
- Enter standing or walking tasks only after both feet bear weight stably.
- For leg-length ranges and input methods, see the task pages listed in [Task Description](/fourier-grx-M4/docs/en/tasks); follow the upper-computer instructions for on-site adjustment.

### 3.3 Knee restriction

Knee restriction limits knee extension in the reference trajectory. It is not an independent mechanical limit.

- Determine the patient's actual knee range before setting it.
- Do not use higher stiffness to push the patient toward the restricted angle.
- If the left and right limits differ, the current implementation uses the larger value as the common minimum knee angle for both legs; interpret the behavior as the larger restriction.
- During training, observe the actual knee angle, compensation, and patient response rather than the UI number alone.

Parameter definitions are in [Passive Forward Walking (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_passive).

## 4. Choosing a mode

Select a task family from the treatment goal, then the specific task and parameters. TIDs are for verifying the active task; defaults, ranges, and parameter mappings are on each task page.

| Treatment goal | Task family | Typical TIDs | Device behavior |
|----------------|-------------|--------------|-----------------|
| Early passive guidance | [Passive Forward Walking](/fourier-grx-M4/docs/en/tasks/forward_walk_passive) / [Passive Marching in Place](/fourier-grx-M4/docs/en/tasks/mark_time_passive) | 4129 / 4130 | Drives the lower limbs along a precomputed trajectory |
| Precomputed gait with level adjustment | [Passive Forward Walking – Harmonic Fitting](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic) | 4131 | Replays a fixed gait curve with amplitude, knee-restriction, and cadence levels |
| Active participation with adjustable stiffness | [Assisted Forward Walking (PD)](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_pd) / [Assisted Marching in Place (PD)](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_pd); [harmonic](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_pd) | 4116 / 4117; 4132 | Adjusts joint following stiffness |
| Active participation with adjustable cadence | [Assisted Forward Walking (dt)](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_dt) / [Assisted Marching in Place (dt)](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_dt); [harmonic](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_dt) | 4118 / 4119; 4133 | Adjusts trajectory playback speed |
| Knee extension restriction | [Knee-restricted tasks](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_passive) | 4300–4311 | Limits knee extension in the reference trajectory; includes stand, forward walk, marching, high-lift, and harmonic variants |
| Trajectory preview | [Planner](/fourier-grx-M4/docs/en/tasks/planner) | 4401–4412, 4501–4511 | Computes and reports references only; does not drive joints |

> ⚠️ Task selection must follow the patient's condition and institutional protocol. The planner is for preview only and is not a training output.

## 5. Parameters in therapist language

The table translates task parameters and status fields into clinical language. `assist_ratio` reports the currently effective assist ratio; the rows below explain its meaning by task type. Defaults, ranges, and parameter mappings are on each task page; field definitions are in [User API · rehab fields](/fourier-grx-M4/docs/en/reference/user#rehabserver-interface-protocol-state-information).

| Parameter / field | Clinical interpretation | Do not interpret as |
|-------------------|-------------------------|---------------------|
| Assist ratio (PD task, `assist_ratio`) | Joint following stiffness; lower values are more compliant and let the patient deviate from the reference | Percentage of torque provided by the robot, or patient effort |
| Assist ratio (DT task, `assist_ratio`) | Trajectory playback speed; 0 is 50% speed, 1 is normal speed | Torque or stiffness adjustment |
| Step length / walking speed / cadence / step lift height | Step amplitude, forward rhythm, and swing-foot lift | Patient strength or walking ability |
| Knee restriction | Lower bound of knee extension in the reference trajectory | Mechanical hard limit |
| Task-level torque protection threshold (`param_9` / `switch_1`, supported by some tasks) | Maximum joint output torque when protection is enabled; any controlled joint exceeding it continuously for 0.1 s exits the task and latches `flag_robot_torque_protection` | Overload protection (`flag_robot_over_load`) or a training-intensity target |
| `active_ratio` | Reserved field, currently fixed at 0 | Patient active-effort share |
| `motion_ratio` | Motion completion ratio | Treatment effect or functional walking ability |
| `step_frequency` | Current cadence | Treatment effect or functional walking ability |
| `reference_joint_position*` | Planned target trajectory and envelope | Measured joint position |

These fields describe device state; they do not replace clinical observation. `active_ratio` currently cannot be used to assess active participation; judge participation from therapist observation, patient report, movement quality, and fatigue.

## 6. Monitoring and stopping

### 6.1 Stop methods

A session has two stop paths with different scope:

| Method | Action | Effect and boundary |
|--------|--------|---------------------|
| Software stop | Stop training from the upper computer, or switch tasks | Ends the current motion; the control program and network keep running and the power circuit is not opened. |
| Hardware emergency stop | Press the emergency button on the robot backpack | The safety chain takes over and selects the servo-off or high-damping task depending on the model; whether 38 V is removed depends on the IOBoard firmware. |

> ⚠️ A software stop does not replace the hardware emergency stop. With IOBoard firmware v1.0.0.3 and later, the button only reports state, so 38 V may remain present if the controller, network, or IOBoard is unavailable. Provide a physical power disconnect that is independent of the software chain. See [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety) for model differences and reset.

### 6.2 Continuous observation

- Facial expression, breathing, pain, spasticity, and fatigue.
- Trunk control, heel contact, knee alignment, and compensatory movement.
- Strap tension and foot-support position.
- Abnormal sound, vibration, acceleration, or stalling.
- Errors, protection, or disconnection prompts on the upper computer or terminal.

### 6.3 Stop criteria

Stop training and protect the patient immediately if any of the following occurs:

- Pain, marked spasticity, abnormal resistance, or a request to stop.
- Dizziness, change in facial color, abnormal breathing, or marked fatigue.
- Abnormal acceleration, vibration, noise, or stalling.
- A joint approaches a mechanical limit or abnormal compensation appears.
- Strap slippage, foot-support displacement, or loss of support.
- An upper-computer error, disconnection, protection trip, or emergency stop.
- Any uncertainty about safety.

If `grx.robot_error_codes`, a protection flag (`flag_robot_*_protection`, `flag_robot_over_load`, `flag_robot_actuator_timeout`), or the host heartbeat disconnect flag (`comm.host_heartbeat_connection_lost`) appears, stop training first. Protection flags latch and are cleared by the corresponding protection procedure; see [Velocity and Position Protection](/fourier-grx-M4/docs/en/reference/protection) for velocity and position protection.

After stopping, maintain support first, then switch to standing or servo-off as appropriate, and confirm the patient is stable before handling alarms.

## 7. Documentation

| Category | Record |
|----------|--------|
| Patient and session | Patient ID, date, session duration |
| Device | Model, firmware version, upper-computer version |
| Task | Task name / TID, training mode (passive / PD assist / DT assist) |
| Parameters | Assist ratio, step length, walking speed / cadence, step lift height, knee restriction, torque protection limit |
| Process | Actual training time, steps / cadence, adverse events |
| Patient feedback | Subjective response, pain / fatigue scores |
| Closure | Stop reason and follow-up |

The table above is a generic manual record checklist. `fourier-grx` itself does not provide patient management, training reports, or PDF/Excel export; for electronic records, store the same fields through the on-site upper computer or the institution's existing system, and verify the patient, date, task, and parameters against the actual session before closing.

## 8. Common questions

### "I don't feel assistance"

Confirm whether the task is PD or DT (see [Parameters in therapist language](#5-parameters-in-therapist-language)), then check that the assist ratio was sent and the task started after the parameter took effect. A low assist ratio does not mean zero torque.

### "It is too fast"

In a DT task, lower the assist ratio first to slow playback, and check whether the walking speed or cadence level is too high. Do not raise stiffness only to stabilize the patient; higher stiffness can increase interaction forces.

### Knee discomfort

Stop training and check knee restriction, leg length, straps, and foot supports. Compare the actual knee angle with the reference trajectory. Do not mask pain or compensation by increasing the assist ratio.

### No angle data or an error prompt

Confirm the task is active and check whether `rehab` fields are reported (for example `rehab.reference_joint_position` from gait tasks; not every task publishes gait fields, and the planner reports references only). Also check `task.robot_task_state`, `grx.robot_error_codes`, protection flags (such as `flag_robot_torque_protection`, `flag_robot_position_protection`, `flag_robot_velocity_protection`), and the firmware version-check flag (`grx.flag_version_check_error`). If the terminal or on-site upper computer shows an error, record it and contact the field engineer; do not substitute local estimates for device data.

## Related pages

- [Clinical Use](/fourier-grx-M4/docs/en/rehab)
- [Joint Zero Calibration](/fourier-grx-M4/docs/en/usage/calibrate)
- [Task Description](/fourier-grx-M4/docs/en/tasks)
- [User API · rehab fields](/fourier-grx-M4/docs/en/reference/user#rehabserver-interface-protocol-state-information)
- [Velocity and Position Protection](/fourier-grx-M4/docs/en/reference/protection)
