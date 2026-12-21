---
layout: default
title: High-Damping Protection (Emergency Stop Response, M4LT2)
parent: Task Description
nav_order: 4.34
has_toc: true
nav_exclude: true
---

# High-Damping Protection (Emergency Stop Response, M4LT2)

* TOC
{:toc}

This page is intended for host-application developers integrating `fourier-grx` and on-site engineers. It describes the high-damping protection task (TID 4600) that M4LT2 enters automatically on emergency-stop and communication-protection paths: triggers, safety boundaries, and recovery.

## Task Info

The control program switches to this task automatically when an emergency stop or communication-protection condition occurs. The task does not run standing or gait control.

| Task | Task ID (TID) | Control |
|---|---|---|
| High-Damping Protection (Emergency Stop Response, M4LT2) | **4600** | High damping |

Applicable Models: **M4LT2**.

## Task Parameters

This task has no configurable parameters.

Gains are set in the high-damping algorithm implementation: `kp = 0.001` (it cannot be exactly 0 in fourier-grx) and `kd = 20` (default). A hardware engineer tunes `kd` in that implementation against the actual joint inertia; it is a control gain, not a maximum damping torque or load capacity.

## Interface Info

### State Interface

| Parameter | Interface Mapping | Description |
|-----------|------------------|-------------|
| Emergency stop flag | `robot.flag_robot_emergent_stop` | Mirrors `flag_emergent_stop`: SET on the emergency-stop button, all-actuator timeout, or latched per-actuator timeout; it is not necessarily set for heartbeat-timeout or manually triggered 4600, and it can clear after the emergency stop is released while the task stays in high damping |

Field definitions are in the [User API](/fourier-grx-M4/docs/en/reference/user#robotserver-interface-protocol-state-information).

### Command Interface

The task requires no command parameters and is triggered automatically by the control program. TID 4600 is registered in the M4LT2 task table, but manual activation via the gamepad or User API is not recommended.

This task has no independent module commands and does not support per-joint control through the module interface.

## Current Behavior and Limitations

This task does not issue `SERVO_OFF`: the control program keeps sending a high-damping, zero-spring PD target for the rotary joints (`q_ref = q_meas`) so reachable actuators dissipate joint kinetic energy, reducing the risk of uncontrolled limb motion after an emergency stop.

> ⚠️ **High damping is soft braking, not mechanical holding or fall protection, and it does not recognize patient posture**: staff must still support the patient and device immediately and keep a physical power-disconnect method independent of `fourier-grx`, the IOBoard, and the network.

### Trigger Conditions

| Trigger Source | Trigger Condition | Description |
|----------------|-------------------|-------------|
| ioboard emergency switch | `ioboard.emergency_state == True` (sets `flag_emergent_stop`) | User presses the hardware emergency stop button on the robot backpack |
| All-actuator communication timeout | All actuators time out for ≥ 1.0 s (cycle count derived from the control period; sets `flag_emergent_stop`) | All actuators lost simultaneously; does not latch `flag_robot_actuator_timeout`. The per-actuator 0.2 s timeout criterion also applies to all actuators, so a simultaneous loss normally sets `flag_emergent_stop` earlier, at 0.2 s |
| Any-actuator communication timeout | Any actuator times out for ≥ 0.2 s (cycle count derived from the control period; sets `flag_emergent_stop`) | If not all actuators are timing out at that point, `flag_robot_actuator_timeout` is latched and `flag_emergent_stop` stays SET until cleared; a simultaneous loss of all actuators does not latch the independent timeout flag (see the row above) |
| Host heartbeat timeout | `flag_host_heartbeat_timeout` is set | Software-level liveness check, not a physical safety input; switches M4LT2 to 4600 without setting `flag_emergent_stop` |

### Behavior and Safety Boundaries

- **Joint scope and target**: only the four rotary joints enter high-damping PD; the target position follows the measured position every cycle (`q_ref = q_meas`) with no snap-back, and no restoring spring force is applied, so the joints can be moved passively by external force. The non-rotary (prismatic) joints receive no high-damping command and are `NONE` on the standalone path; their actual state depends on the previous mode and targets, so do not conclude that they have no active support.
- **Power and command reachability**: effective only while the 38 V bus remains powered and commands are reachable; the task does not control the 38 V bus, and pressing the emergency stop must not be assumed to remove 38 V (see [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety)). Task selection does not prove that an actuator received the command: a timed-out or unreachable actuator may retain its last mode and targets, and its watchdog behavior must be confirmed separately. If all actuators are unreachable, do not assume that any of them received a high-damping command.
- **Heartbeat**: the host heartbeat timeout is 6.0 s by default, timed from the first heartbeat received; if the host never sends a heartbeat, the timeout protection never starts.
- **State after release**: clearing the emergency stop does not leave this mode; the robot stays in high damping until another task (for example `TASK_STAND_CONTROL`, TID 4020) is selected manually.

### Comparison with Servo Off

| Feature | High-Damping Protection (4600) | Servo Off (36) |
|---------|-------------------------------|----------------|
| Trigger method | Automatically selected by M4LT2 protection paths | Manual via gamepad logo button / User API; P1 / T1 emergency-stop and host-heartbeat-timeout paths also switch to 36 |
| Scope and output | Rotary joints only; while commands are reachable, applies damping torque | All actuators stop producing torque while commands are reachable |
| Safety characteristic | Soft braking; damping decreases with speed and is near zero at rest | No active torque; limbs can fall rapidly |
| Recovery | Manually switch to another task | Resolve the trigger, then re-enable and switch tasks |

### Rehabilitation Guidance

- After a trigger, assess pain, skin issues, joint position, and mechanical injury; high damping is not a safe-standing or treatment-continuation state.
- Before resuming training, identify the trigger and confirm communication and hardware status, then disable, transfer the patient, or re-enter a preparation task according to local procedure.
- Do not use it as a routine pause or active-relaxation feature; recurrent emergency stops or heartbeat timeouts during training require stopping clinical use and investigating configuration, network, and device issues.

See the [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide) for the training workflow, supervision, and stop criteria.

> Clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, product instructions, or local safety procedures.

## Failure and Exception Handling

| Condition | System behavior | Handling |
|-----------|-----------------|----------|
| The limb still drops or cannot be supported after the trigger | Damping torque is proportional to speed and near zero at rest; no position support | Support the limb immediately and prepare an independent physical power disconnect; do not continue training in this state |
| Partial actuator loss | Sets `flag_emergent_stop` and latches `flag_robot_actuator_timeout`; the protective state persists until cleared | After the actuators recover, write `clear_flag_robot_actuator_timeout` on `robot/client` or run the clear-fault task (TID 34); while any actuator is still timing out the latch is not cleared (`clear ignored` in the log), so restore communication first |
| All actuators unreachable | Switches to this task, but no actuator can be assumed to have received the command | Treat it as a total communication loss and use an independent physical power disconnect; do not rely on the UI or task state |
| The robot does not respond to motion commands after the emergency stop is released | Remains in high damping; does not recover automatically | Manually switch to the target motion task (for example TID 4020) |
| The trigger cause must be identified | The activation log distinguishes emergency-stop or all-actuator timeout, per-actuator timeout, heartbeat timeout, and manual activation | Check the log together with the `flag_*` fields; `flag_emergent_stop` is shared by the button, all-actuator timeout, and latched per-actuator timeout: if `flag_actuator_timeout` is SET the log prints `Actuator communication timeout`; otherwise all-actuator timeout prints `Emergency stop or all-actuator communication timeout`, and a backpack-button-only event prints `Emergency stop (ioboard button)`. Heartbeat timeout is appended as `Host heartbeat timeout` and joined with `and` when it coincides with another reason; do not assert a single cause from this log alone |

## Related Tasks

- [Servo Off TID=36](/fourier-grx-M4/docs/en/tasks/servo_off): stops torque output while commands are reachable.
- [Clear Fault TID=34](/fourier-grx-M4/docs/en/tasks/clear_fault): clears alarms on all joints and attempts to release the `flag_robot_actuator_timeout` latch (ignored while any actuator is still timing out).
- [Standing Posture Control TID=4020](/fourier-grx-M4/docs/en/tasks/stand_motion_control): a common target task for restoring motion control after an emergency stop is released.
- [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection): per-actuator timeout criteria and the clearing flow.
- [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety): emergency-stop chain, 38 V switching, and independent power-disconnect requirements.
- [Task List](/fourier-grx-M4/docs/en/tasks): all task IDs and applicable models.

## Principle

### Algorithm Operation

High damping turns the normal PD controller into a velocity-energy dissipator centered on the current position:

1. When a protection flag is set, the task manager switches to TID 4600 without waiting for the current gait to reach a cycle boundary.
2. Each cycle sets `q_ref = q_meas`. The position reference equals the measurement, so the position term is nearly zero; with the velocity reference and feedforward cleared, the main output is `τ ≈ −kd·ω_meas`, opposing the current motion.
3. Instantaneous mechanical power `P = τ·ω ≈ −kd·ω² ≤ 0`: joint kinetic energy is dissipated rather than a restoring force being injected. At rest the damping torque is also near zero, so the joint does not actively return to a standing posture.
4. Both the component and standalone paths zero the velocity and effort feedforward targets, so a previous task's feedforward cannot add to the damping torque.

> Compatibility: TID 4600 has been available since `fourier-grx` v4.4.3 (M4LT2 only); host heartbeat timeout triggering was added in v4.4.43 and per-actuator 0.2 s communication timeout protection in v4.4.95; see the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
