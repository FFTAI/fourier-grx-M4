---
layout: default
title: Velocity & Position Protection
parent: Reference Guide
nav_order: 3.9
has_toc: true
nav_exclude: true
---

# Velocity & Position Protection

* TOC
{:toc}

This page is for host developers integrating `fourier-grx`. It covers the M4L velocity, position, and actuator communication timeout protections: trigger conditions, how the position protection range is maintained, protection behavior, the clearing flow, and telemetry fields.

The three protections are independent and stop motion on over-speed, position out of range, or communication loss to avoid harming the user. Each one aborts the active task and switches to a protection task. Velocity and position protection latch their flags until cleared; actuator timeout uses a separate latch flag and clear field.

> Compatibility: the 4.5 rad/s velocity threshold, 0.25 rad position margin, and clamping of task targets to hardware limits apply from `fourier-grx` v4.4.45; per-actuator communication timeout protection is available from v4.4.95.

---

## Protection Types and Trigger Conditions

| Protection | Monitored signal | Trigger | Task after trigger |
|---|---|---|---|
| Velocity protection | Measured angular velocity of the 4 rotary joints (hip / knee) | Any rotary joint above **4.5 rad/s** (default; tunable on hardware) for **0.1 s** continuously | `TASK_SERVO_OFF` |
| Position protection | Measured joint position | Any joint outside the task-published range for **0.1 s** continuously | `TASK_SERVO_OFF` |
| Actuator communication timeout | Communication state of each actuator | Any actuator timing out for **0.2 s** continuously | M4LT2: `TASK_ROTARY_JOINT_HIGH_DAMPING` (TID 4600); M4LT1 / P1: `TASK_SERVO_OFF` |

- 0.1 s / 0.2 s are continuous-condition durations; the cycle count is derived from the control period. The continuous criterion on velocity and position suppresses measurement noise.
- Velocity protection monitors only the 4 rotary joints by default; prismatic joints (leg-length adjustment) are not covered.
- A partial actuator loss (not all actuators) latches `flag_robot_actuator_timeout`, and the protection state persists until cleared.
- If all actuators time out for ≥ **1.0 s**, the controller uses the e-stop button / total power-loss path, sets `flag_emergent_stop`, and does not latch `flag_robot_actuator_timeout`.
- Actuators with `comm_enable=false` are excluded from timeout counting.

**Threshold basis**

| Parameter | Value | Basis |
|---|---|---|
| Velocity threshold | 4.5 rad/s (~258°/s) | Measured normal gait peaks at ~3.5 rad/s; the maximum manual pull by a therapist is ~240–260°/s |
| Position margin | 0.25 rad (~14.3°) | Must cover the worst simulated tracking error of ~0.21 rad; measured on hardware, a deviation of 15° outside the reasonable range is the limit |

In closed-loop simulation with 33 gait-parameter groups × walk / stop (including start-up and command-step transients), normal mark-time / forward-walk with command parameters inside their allowed ranges peaked at ~3.5 rad/s, stayed inside the task-published position range, and did not trigger protection.

---

## Position Protection Range

Position protection does not use a fixed angle window. Each participating task publishes and maintains the range:

1. On task activation, the range is initialized to **current joint position ± margin** (default 0.25 rad); calibration sweep tasks (`allow_position_target_beyond_limits`, such as 4104 / 4204 / 4205) instead start with the **union of the hardware limits and the current measured position, ± margin**.
2. Every control cycle, the **reference trajectory extremes** and the **current commanded target position** are clamped to the hardware limits (`joint_max/min_position`) and then merged into the range; calibration sweep task targets are not clamped to the nominal limits.
3. Merging is grow-only; when gait parameters change mid-run, the range expands automatically with the new command, so mark-time and forward-walk have different ranges.
4. On task exit, the range is reset to ±inf (disabled).

Position protection triggers only when the measured position leaves this range. The range covers the activation position and every position the task has commanded, plus the margin, so normal tracking error and start-up transients do not trigger it; a trigger means the joint has departed far from the task command — a genuine runaway.

- **Participating tasks**: stand, mark time, forward walk, and their derived tasks (knee-restriction, high-lift, application, and assist_adjust series), plus sine wave (4128) and rotary test joint (4100).
- **Planner and playback**: Planner previews (4401–4412, 4501–4511, 4704) and trajectory playback (4700–4703) merge their reference-trajectory range into the protection envelope in a grow-only manner; the Planner only publishes references and does not drive joints.
- **Calibration and sweeps**: auto/manual calibration and set-home tasks do not update the range from the regular reference trajectory; sweep tasks (4104, 4204, 4205, `allow_position_target_beyond_limits=True`) use the dedicated window initialized at activation as the **union of hardware limits and measured position, ± margin**, with 4104 continuing to grow it from the actual command target each cycle.

---

## Protection Behavior

When any protection triggers, the controller:

1. Prints an error log with the joint index, measured value, and threshold / range.
2. Sets the corresponding flag:
   - Velocity protection: `flag_robot_velocity_protection`
   - Position protection: `flag_robot_position_protection`
   - Actuator communication timeout: `flag_emergent_stop`
3. Switches to the protection task listed in the trigger table.
4. **Latches**: the flag stays set until cleared. During velocity / position protection, any other task command from the host is overridden back to `TASK_SERVO_OFF`.

> ⚠️ `TASK_SERVO_OFF` disables all actuators and the robot goes limp. Make sure mechanical support is in place.

On M4LT2, actuator timeout protection switches to the high-damping task instead of `TASK_SERVO_OFF`; see [High-Damping Protection](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping) for its behavior and limits.

---

## Clearing and Recovery

1. Read the protection flag from `robot/server` and confirm it is `SET`.
2. Remove the cause: over-speed, mechanical obstruction, or actuator communication fault.
3. Write the matching clear field on `robot/client` (write 1; the controller resets it automatically after processing):
   - Velocity protection: `clear_flag_robot_velocity_protection`
   - Position protection: `clear_flag_robot_position_protection`
   - Actuator communication timeout: `clear_flag_robot_actuator_timeout`, or run the clear-fault task (TID 34; see [Clear Fault](/fourier-grx-M4/docs/en/tasks/clear_fault))
4. The controller clears the flag and releases the latch.
5. Send the task command again (for example `TASK_SERVO_ON`, TID 35), and the robot resumes normal operation.

While any actuator is still timing out, the actuator-timeout clear request is rejected so the protection window cannot be opened briefly.

Velocity and position protection are independent: clearing one does not affect the other.

---

## Related Fields

| Field | Direction | Description |
|---|---|---|
| `flag_robot_velocity_protection` | Server → Client | Velocity protection latch flag, `SET` means triggered |
| `flag_robot_position_protection` | Server → Client | Position protection latch flag, `SET` means triggered |
| `flag_robot_actuator_timeout` | Server → Client | Partial actuator communication timeout latch, `SET` means latched |
| `clear_flag_robot_velocity_protection` | Client → Server | Write 1 to clear the velocity protection flag |
| `clear_flag_robot_position_protection` | Client → Server | Write 1 to clear the position protection flag |
| `clear_flag_robot_actuator_timeout` | Client → Server | Write 1 to release the actuator timeout latch |

Per-actuator telemetry (`flag_actuator_timeout`, `actuator_timeout_count`, `flag_actuator_accessible`) and the types and values of all protection fields are defined in the [User API](/fourier-grx-M4/docs/en/reference/user).

---

## Related Links

- [User API](/fourier-grx-M4/docs/en/reference/user): protection flags, clear fields, and per-actuator telemetry.
- [High-Damping Protection (Emergency Stop Response, M4LT2)](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping): the high-damping task used after actuator timeout and emergency stop on M4LT2.
- [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation): thresholds and trigger policy for overload / over-torque protection.
- [Planner](/fourier-grx-M4/docs/en/tasks/planner): reference range and TIDs of the Planner preview tasks.
- [Joint Trajectory Playback](/fourier-grx-M4/docs/en/tasks/trajectory_playback): parameters and protection behavior for 4700–4704.
- [Task Lifecycle and Switching](/fourier-grx-M4/docs/en/reference/task_lifecycle): task switching and safety-logic overrides.
