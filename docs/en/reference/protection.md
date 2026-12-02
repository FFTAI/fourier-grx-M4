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

While the M4L device is running, it continuously monitors joint velocity and joint position. If abnormal over-speed occurs, or a joint position goes far beyond its reasonable motion range, the controller automatically enters the protection state (all actuators disabled) to avoid harming the user. The two protections are independent of each other, and both can be cleared by the host to resume operation. The controller also monitors each actuator for communication timeout; any actuator timing out for 0.2 s switches to the corresponding protection task (see below).

---

## Trigger Conditions

| Protection | Monitored Object | Trigger Condition |
|-----------|------------------|-------------------|
| Velocity protection | Measured joint velocity of the 4 rotary joints (hip/knee) | Any rotary joint velocity exceeds the threshold (default 4.5 rad/s, tunable on hardware) for 0.1 s (cycle count derived from the control period) |
| Position protection | Measured joint position | Any joint position stays outside the "reasonable motion range" (published by the active task, see below) for 0.1 s (cycle count derived from the control period) |
| Actuator communication timeout protection | Communication state of each actuator | Any actuator times out continuously for 0.2 s (cycle count derived from the control period), switching to the protection task (see below) |

Notes:

- **Debounce**: both protections require 0.1 s (cycle count derived from the control period) beyond the limit before triggering, to avoid false triggers from measurement noise;
- **Velocity protection** only monitors the 4 rotary joints by default; the prismatic joints (leg-length adjustment) are not covered;
- **Normal gait never triggers the protections**: validated by full-parameter-range closed-loop simulation (33 gait-parameter groups × walk/stop, including start-up and command-step transients) — within the allowed command parameter ranges, the measured peak joint velocity of mark-time/forward-walk is at worst ~3.5 rad/s (threshold 4.5 rad/s), and the joint position always stays inside the task-published reasonable range.

### The "Reasonable Motion Range" of Position Protection

The reasonable range **varies automatically with the task and gait parameters**, and is published by the active task:

1. When the task is activated, the range is initialized to **current joint position ± margin** (default 0.25 rad);
2. While running, the task clamps the **reference trajectory extremes** and the **current commanded target position** to the hardware joint limits (`joint_max/min_position`) first, then merges them into the range every cycle (union, grow-only) — therefore mark-time and forward-walk have different ranges, and the range follows automatically when gait parameters change mid-run;
3. When the task exits, the range is reset to disabled (±inf).

Position protection triggers only when the joint position goes **far beyond every position the task has ever commanded, plus the margin** — i.e. a genuine runaway. Normal tracking errors and start-transition segments do not trigger it.

### Threshold Calibration Basis (v4.4.45)

- **Velocity threshold 4.5 rad/s (~258°/s)**: measured on hardware — normal gait joint velocity peaks at ~3.5 rad/s, and the maximum speed a therapist can pull the leg by hand is ~240–260°/s. The previous default of 15 rad/s exceeds the actuator's physical output-speed limit and could never trigger; corrected in v4.4.45;
- **Position margin 0.25 rad (~14.3°)**: measured on hardware — a joint position deviation beyond 15° from the reasonable range is already the extreme, and the margin must cover the worst simulated tracking error of ~0.21 rad.

Tasks currently integrated with position protection: **stand, mark time, forward walk** and their derived tasks (knee-restriction series, application series, assist_adjust series). The Planner tasks (4401–4511, 4704) and trajectory playback (4700–4703) also merge their reference-trajectory range into the envelope grow-only; the Planner only publishes references and does not drive joints. Calibration and test tasks are not integrated; sweep calibrations use their own dedicated protection bounds.

---

## Actuator Communication Timeout Protection

Since `fourier-grx` v4.4.95, in addition to velocity / position protection the controller monitors each actuator for communication timeout:

| Condition | Behavior |
|---|---|
| Any actuator times out continuously for **0.2 s** (cycle count derived from the control period) | Sets `flag_emergent_stop` and switches to the protection task: `TASK_ROTARY_JOINT_HIGH_DAMPING` on M4LT2, `TASK_SERVO_OFF` on M4LT1 / P1 |
| A partial actuator loss (not all actuators) | Latches `flag_robot_actuator_timeout`; the protection state persists until cleared |
| All actuators time out simultaneously for ≥ 1.0 s | Uses the e-stop button / total power loss path and does not latch the independent flag |
| Actuator offline or `comm_enable=false` | Excluded from timeout counting |

Clearing: after the actuators recover, write `clear_flag_robot_actuator_timeout` on `robot/client` or run the clear-fault task (TID 34). The request is rejected while any actuator is still timing out, so the protection window cannot be opened briefly.

Telemetry fields: `flag_actuator_timeout` (per-actuator current timeout), `actuator_timeout_count` (per-actuator consecutive timeout cycles), `flag_actuator_accessible` (accessibility), `flag_robot_actuator_timeout` (latch flag). See the [User API](/fourier-grx-M4/docs/en/reference/user) for field definitions.

---

## Protection Behavior

Once triggered, the controller performs the following steps:

1. Prints an error log (joint index, measured value, threshold/range);
2. Sets the corresponding protection flag:
   - Velocity protection: `flag_robot_velocity_protection`
   - Position protection: `flag_robot_position_protection`
3. Switches to `TASK_SERVO_OFF`, disabling all actuators (the robot goes limp — make sure mechanical support is in place);
4. **Latching**: until the flag is cleared, any other task command sent by the host is overridden back to `TASK_SERVO_OFF`, keeping the robot in the protection state.

---

## Clearing Errors and Recovery

1. The host reads the protection flag from the `robot/server` topic and confirms it is `SET`;
2. After eliminating the abnormal condition, the host writes the corresponding clear field (write 1; the controller clears it automatically after processing):
   - `clear_flag_robot_velocity_protection`
   - `clear_flag_robot_position_protection`
3. The controller clears the robot-side flag and releases the latch;
4. The host sends task commands again (e.g. `TASK_SERVO_ON` or a control task), and the robot resumes normal operation.

> ℹ️ The two protections are independent: triggering and clearing one protection does not affect the other protection's flag.

---

## Related Fields

| Field | Direction | Description |
|-------|-----------|-------------|
| `flag_robot_velocity_protection` | Server → Client | Velocity protection flag, `SET` means triggered |
| `flag_robot_position_protection` | Server → Client | Position protection flag, `SET` means triggered |
| `flag_actuator_timeout` | Server → Client | Per-actuator communication timeout array; `SET` means that actuator is currently timing out |
| `actuator_timeout_count` | Server → Client | Per-actuator consecutive timeout cycle count array |
| `flag_robot_actuator_timeout` | Server → Client | Partial actuator timeout latch, `SET` means latched |
| `clear_flag_robot_velocity_protection` | Client → Server | Write 1 to clear the velocity protection flag |
| `clear_flag_robot_position_protection` | Client → Server | Write 1 to clear the position protection flag |
| `clear_flag_robot_actuator_timeout` | Client → Server | Write 1 to release the actuator timeout latch |

For the complete protocol definitions, see [User API](/fourier-grx-M4/docs/en/reference/user).
