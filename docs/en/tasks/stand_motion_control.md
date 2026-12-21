---
layout: default
title: Standing Posture Control
parent: Task Description
nav_order: 4.10
has_toc: true
nav_exclude: true
---

# Standing Posture Control

* TOC
{:toc}

## Task Info

Slowly restores the robot from its current posture to the standing posture, for preparation before a motion task or reset afterwards; all four rotary joints target 0 rad.

| Task | Task ID (TID) | Control |
|---|---|---|
| Standing Posture Control | **4020** | PD |

## Task Parameters

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| Enable torque protection | `bool` | false | (true, false) | Enables torque protection; when on, measured torques of the four rotary joints are monitored against the torque protection limit. Read from virtual-panel `switch_1`; requires virtual-panel support to be enabled. |
| Torque protection limit | `float` | 0.0 | [0.0, 200.0] | Maximum torque allowed for any of the four rotary joints during standing, in Nm; effective only when torque protection is enabled. The code clamps the value to 0.0–200.0; the virtual-panel default is 0.0, so send a limit greater than 0 before enabling protection. |

## Interface Info

### State Interface

| Parameter | Interface Mapping |
|-----------|-------------------|
| Task start flag | `task.flag_task_start` |
| Task finish flag | `task.flag_task_finish` |
| Motion ratio | `rehab.motion_ratio` |

### Command Interface

| Parameter | Interface Mapping |
|-----------|-------------------|
| Enable torque protection | `grx.virtual_panel_command_switch_1` |
| Torque protection limit | `grx.virtual_panel_command_param_9` |

This task has no independent module commands and does not support per-joint control through the module interface.

## Current Behavior and Limits

The task executes in the following stages:

| Stage | Duration | Behavior |
|-------|----------|----------|
| 1. Damping warm-up | 0.2 s | `Kp=0`; the position target follows the measured position (`q_ref=q_meas`), leaving only `Kd` damping to avoid a position jump on entry. |
| 2. Posture interpolation | about 5 s | At the end of warm-up, measured `q0` is latched; `q_ref=q0+(q_stand−q0)·min(t/5,1)` interpolates to `q_stand=[0,0,0,0]`, tracked by the medium PD tier using position and velocity error. |
| 3. Settle check | 0.2 s, up to 2.5 s | After interpolation, enters hold after 0.2 s in a row satisfying window position change `max(abs(q_meas−q_window)) ≤ 0.01 rad` and `max(abs(ω_meas)) ≤ 0.05 rad/s`; on timeout, logs a warning and proceeds. The criterion checks stillness within the window, not zero error (loaded PD may retain steady-state error). |
| 4. Stiffness ramp and hold | 1.0 s, then continuous hold | `Kp`/`Kd` ramp linearly from medium to rock, with rock at kp `[5000,2500,5000,2500]` / kd `[120,60,120,60]` on all models; then holds the stance until another task command. |

- Medium-tier gains during interpolation: M4LP1 kp `[350×4]` / kd `[25×4]`; M4LT1 / M4LT2 kp `[500×4]` / kd `[30×4]`.
- `motion_ratio` stays capped at 99.9% until rock is reached, and `flag_task_finish` is delayed to match; 100% and the finish flag are reported only at rock.
- The task has no adjustable target angle or motion duration.
- Setting the algorithm model's `flag_settle_check` to False in code disables settle checking (there is no external interface) and restores time-only arrival; missing position feedback also restores time-only arrival.
- Torque protection is an independent branch: once enabled, measured torque on any of the four rotary joints must exceed the limit for 0.1 s continuously (5 cycles at 50 Hz, 10 at 100 Hz, 20 at 200 Hz) to trip; any cycle at or below the limit resets the count. It does not resume this task automatically. Panel switch `switch_1` and limit `param_9` are read every control cycle, so changes take effect immediately.
- Version compatibility: the task has been available since `fourier-grx` v3.1.1. This page describes the default behavior of v4.4.85 and later; earlier versions differ in PD tier, torque-protection debounce, settle check, and protection-flag latching. See the [firmware release notes](/fourier-grx-M4/docs/en/release/fourier-grx). Forwarding the explicit `Kp=0` to the actuator during the damping warm-up takes effect from v4.4.103 (fourier-core 3.3.2); earlier builds skipped the zero and kept the previous `Kp`.

### Rehabilitation Guidance

- Use before or after training to return to a neutral stance under support. On first use or when patient tolerance is unknown, use suspension/fall protection and close therapist supervision, enable torque protection, and set an individualized limit.
- The task follows a preset stance; it detects neither active standing intent nor dynamic balance. `motion_ratio=100%` does not establish safe standing or weight-bearing capacity.
- 0 rad is a device reference and may not suit every patient. For limited knee extension, pain, spasticity, or marked alignment deviation, assess first and switch to [Standing Posture Control (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_stand_motion_control) or determine that the patient is not suitable; do not force full extension.
- The hold phase is relatively stiff; stop and reassess on pain, resistance, abnormal torque, or posture deviation.
- See the [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide) for the training workflow, supervision, and stop criteria.

> Clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, product instructions, or local safety procedures.

## Failure and Exception Handling

| Condition | System behavior | Recovery |
|-----------|-----------------|----------|
| Torque protection trips | Exits the task immediately and switches to `TASK_IDLE`; `flag_robot_torque_protection` is set and latched | Write `clear_flag_robot_torque_protection` from the host, check the load and limit, then re-issue the task |
| Settle check times out at 2.5 s | Logs a warning and enters the hold stage; the task does not abort | Check for joint sticking, excessive load, or mismatched PD parameters |

## Related Tasks

- [Standing Posture Control (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_stand_motion_control): keeps a minimum knee flexion angle in the standing target.
- [Task List](/fourier-grx-M4/docs/en/tasks): all task IDs and categories.
- [robot/server State Information](/fourier-grx-M4/docs/en/reference/user#robotserver-interface-protocol-state-information): torque-protection flag and clear field.
