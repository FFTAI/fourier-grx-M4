---
layout: default
title: Electrical and Safety Chain
parent: Hardware System
nav_order: 4
has_toc: true
nav_exclude: true
---

# Electrical and Safety Chain

* TOC
{:toc}

This page describes the M4L electrical and signal chain from the battery and IOBoard through the relays to the main controller, actuators, and host heartbeat, plus the software response after an emergency stop. It is written for integrators, commissioning engineers, and on-site operators. Software behavior is based on the `fourier-grx` **4.4.97** code and release configuration; IO Board behavior follows the IO Board version notes (v1.0.0.4).

> ⚠️ This page describes implementation behavior. It is not a safety-level, certification, or compliance statement; overall machine safety requirements are governed by the product instructions, risk assessment, and on-site operating procedures.

## Chain Overview

The diagram shows logical relationships, not wiring. Arrows represent control or signal relationships; harnesses, terminal definitions, and power paths are defined by the hardware schematic.

```text
Host application (training / control)
  │ comm topic host_heartbeat_counter; no update for 6 s by default → heartbeat timeout
  ▼
Main controller 192.168.137.220: fourier-grx control / communication loop
  ├─ UDP 2335 → IOBoard 192.168.137.131
  │             battery ADC (SOC/display 27–37.7 V), emergency button GPIO 34, power button GPIO 35, 5V/38V relay states
  └─ UDP ─────→ FSA actuators ×8
                P1: .161–.164, .171–.174; T1/T2: .50–.53, .70–.73

Battery pack
  ├─ IOBoard battery ADC
  ├─ 5V relay ──→ 5V downstream loads
  └─ 38V relay ─→ actuator 38V bus
```

| Node | Description |
|---|---|
| Main controller | Wired Ethernet address `192.168.137.220`; runs the `fourier-grx` main program |
| IOBoard | Static IP `192.168.137.131`, UDP port `2335`; battery sensing, button inputs, and the two relay states |
| FSA actuators | 8 total: 4 rotary-joint and 4 prismatic-joint actuators; IPs are listed in `src/fourier_grx/robot/m4l/fi_robot_m4l.py` and `src/fourier_grx/robot/m4l/fi_robot_m4l_p1.py` |
| Battery sensing | IOBoard battery ADC SOC/display range is 27–37.7 V, with 27.5 V / 36.5 V as the empty/full references; this range is not a machine voltage rating |
| Relays | Firmware names and reports them as `5V` / `38V`; the names are not a basis for voltage, current, or safety-level ratings |
| Host | Writes `host_heartbeat_counter` through the `comm` topic; default timeout is 6 s |

## Power and Shutdown Timing

Per the IO Board version notes, on v1.0.0.3 / v1.0.0.4 both relays are open at power-up; press the power button or send the UDP command `TURN_ON_SYSTEM` to power on. On shutdown the 38 V relay opens first and the 5 V relay opens after a delay:

| Time | Action | Result |
|---|---|---|
| t = 0 | 38 V relay opens | Actuator bus loses power |
| t = 0 – 5 s | 5 V relay stays closed | 5 V downstream systems shut down; the LED strip is purple |
| t ≈ 5 s | 5 V relay opens | 5 V downstream loads lose power |

The effect of the emergency button on 38 V depends on the firmware version:

| Firmware | Relays at power-up | Effect of the emergency button on 38 V |
|---|---|---|
| v1.0.0.2 | Closed by default | Opens the 38 V relay directly |
| v1.0.0.3 | Open by default; press the button or send a command to power on | Only reports `emergency_state`; does not cut 38 V directly |
| v1.0.0.4 | Same as v1.0.0.3 | Same as v1.0.0.3 |

- In the v1.0.0.4 firmware state machine the 5 V delay is fixed at 5000 ms; `READ_RELAY_5V_DURATION` / `WRITE_RELAY_5V_DURATION` are not implemented, so `setRelay5VDuration()` in `host/ioboard.py` is unavailable.
- The power button and `TURN_OFF_SYSTEM` are power controls, not a certified emergency-stop function.
- The braking resistor is driven by IOBoard GPIO 5 with 5 kHz / 8-bit PWM. The default threshold is 50 V and the SDK limits the setting to 26–56 V; the threshold controls bus-energy dissipation, not a machine voltage or power rating.

## Emergency Stop and Software Response

The emergency button is connected to IOBoard GPIO 34, active HIGH; v1.0.0.3 / v1.0.0.4 firmware applies 50 ms software debounce, while v1.0.0.2 reads GPIO 34 directly. The power button is connected to GPIO 35, active LOW, and provides local power on/off. The emergency button is on the robot backpack.

The software path after an emergency stop:

1. IOBoard reports `emergency_state`.
2. `fourier-grx` maps it to `flag_emergent_stop`.
3. The P1 / T1 task switches to `TASK_SERVO_OFF` (TID 36); the M4LT2 task switches to `TASK_ROTARY_JOINT_HIGH_DAMPING` (TID 4600).

| Model | Trigger | Task selected | Task-side output (not a delivery guarantee) | Immediate result (only if commands are deliverable) |
|---|---|---|---|---|
| P1 / T1 | IOBoard emergency stop, all/partial actuator communication timeout, host heartbeat timeout | `TASK_SERVO_OFF` (36) | Sends `SERVO_OFF` and clears position/velocity/effort targets; a timed-out actuator is not guaranteed to receive it | No motor torque; limbs may sag |
| M4LT2 | Same | `TASK_ROTARY_JOINT_HIGH_DAMPING` (4600) | Only while 38 V remains present and commands are deliverable, sends PD to the rotary joints (`kp≈0.001`, `kd=20`, target follows the measured position); non-rotary joints receive no high-damping command | Damping is possible; no guarantee when unreachable, and the limb may still move or sink |

> ⚠️ Task selection is an FSM-level action, not proof that an actuator received the command. `SERVO_OFF` and high-damping commands both go over the actuator UDP link; an actuator that is timing out may retain its last mode and target. If all actuators are unreachable at once, do not assume any of them received `SERVO_OFF` or high-damping commands.
>
> ⚠️ Whether 38 V is removed depends on the firmware version and the relay drive. Since v1.0.0.3 the emergency button only reports state, so 38 V may remain present when the control program, network, or IOBoard is unavailable; the site must provide a physical power disconnect that is independent of the software chain. If a unit still runs v1.0.0.2, the emergency button cuts 38 V directly, and M4LT2 has no damping torque even after switching to the high-damping task. The shipped configurations expect P1/T1 `1.0.0.2` and T2 `1.0.0.3`; a version mismatch only produces a warning and does not block startup.

The gamepad `logo` key still triggers a manual `TASK_SERVO_OFF`, including on M4LT2; that is a different path from the hardware emergency stop that selects the high-damping task automatically.

## High Damping vs Servo Off

| Item | `TASK_SERVO_OFF` (36) | `TASK_ROTARY_JOINT_HIGH_DAMPING` (4600) |
|---|---|---|
| Available models | P1 / T1 | M4LT2 only |
| Control action | Sends `SERVO_OFF` and clears position/velocity/effort targets | Rotary-joint PD becomes velocity dissipation around the measured position |
| Position hold | None | None; `kp≈0.001`, the target follows the measured position every frame, so there is no restoring spring force |
| Damping | None | `kd=20`, velocity target cleared, output opposes motion |
| Scope | All joints | Rotary joints only; non-rotary joints depend on the previous mode and target |
| At zero speed | No active torque | Damping torque is near zero and cannot hold a posture |
| Exit | Manual task switch | Persists after the emergency stop is released until another task is selected |

`kd=20` is a control gain, not the joint's maximum damping torque or load capacity; for the six PD gain sets and the emergency-stop parameters, see [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters#six-rotary-joint-pd-gain-sets).

High damping is not a mechanical hold and not a brake. It cannot replace suspension, a support frame, staff support, or fall protection; the patient may still sink or move slowly.

## IOBoard Offline

An offline IOBoard does not fail the startup self-check: `ActuatorFIIOBoard.check()` and the underlying `watchdog()` always return success, so `_check_device()` does not exit; a startup node-version query that gets no response or finds a mismatch only logs a warning and sets `flag_version_check_error`. During operation, data is uploaded asynchronously at 1 Hz by default; a read timeout sets `flag_timeout` and keeps forwarding the last successful values, and the M4L state-update logic does not check their freshness.

| Data | Behavior after link loss | On-site impact |
|---|---|---|
| Emergency-stop state | Holds the last successful value | Pressing or releasing the emergency button during the outage may not be seen by the SDK |
| Battery voltage / level | Holds the last successful value | The battery display may be stale; do not use it as the sole basis for runtime or safety decisions |
| System / relay state (in the object) | Holds the last successful value | Cannot be used to determine the actual 38 V / 5 V state |

Before the first successful communication, the emergency state is `False` and battery voltage/level are `0`. `flag_timeout` does not participate in M4L emergency-stop or protection task switching; it is only printed in debug output. While the IOBoard is offline, the v1.0.0.3-and-later emergency-stop reporting chain is also down: support the device immediately and use the independent physical power disconnect.

## Host Heartbeat

The host writes `host_heartbeat_counter` through the Dynalink `comm` topic. Each write refreshes the timestamp; the default timeout is **6.0 s**, and timing starts only after the first heartbeat, so disconnect protection never arms if the host has never sent one. The heartbeat is a software liveness check, not a physical safety input: it cannot distinguish a host crash, a network interruption, and operator intent, and network jitter can cause a false trigger, so integrations must send heartbeats continuously and still provide independent emergency-stop and power-disconnect means. On timeout:

- `flag_host_heartbeat_timeout` is set;
- The P1 / T1 task switches to `TASK_SERVO_OFF`;
- The M4LT2 task switches to the high-damping task (if not already active).

## On-Site Checklist

| Item | Requirement |
|---|---|
| Independent power disconnect | The site must know and be able to reach a physical disconnect independent of `fourier-grx`, the IOBoard, and the network (main power switch, battery disconnect device, etc., as configured on the machine) |
| Mechanical support | Enabling, standing, gait, and post-emergency handling should all have suspension, a support frame, or staff support; neither high damping nor Servo Off is a mechanical hold |
| Emergency-stop access | Confirm the emergency button's location, state, and reset method before operation. On v1.0.0.3 and later, do not assume pressing it removes 38 V |
| Firmware version | Confirm the installed IOBoard firmware through `READ_ROOT` / `software_serial_number`; do not treat the expected version in the configuration as the installed version |
| Heartbeat | Send heartbeats continuously; if the application never sends one, the 6 s timeout protection never arms |
| Link-loss handling | When the IOBoard is offline, emergency-stop and battery values may be stale; support the device immediately and consider a physical power disconnect instead of relying on the UI |
| Maintenance | After power-off, confirm both 38 V and 5 V are disconnected and wait for bus discharge per site procedure; the 5 V rail may remain present for about 5 s after shutdown |

After an emergency stop, support the patient and device first, check for pain, skin issues, joint position, and mechanical damage, then investigate the trigger. Do not resume gait training while the patient is still wearing the device, the cause is unknown, or communication faults remain unresolved.

## Implementation Basis

The facts come from the following source, configuration, and documentation (`fourier-grx` paths are relative to the `fourier-grx` repository; IO Board firmware paths are relative to the `fsn-sensor-ioboard` repository):

- `config/m4l/config_M4L_P1_release.yaml`, `config_M4L_T1_release.yaml`, `config_M4L_T2_release.yaml`: expected `fi_ioboard` firmware versions and upload frequency.
- `fourier-core/src/fourier_core/actuator/fi_actuator_fi_ioboard.py`: `check()` always succeeds and timeout retains stale values.
- `fourier-core/src/fourier_core/hardware/fi/ioboard/fi_ioboard_v1_async_server.py`: timeout flag and forwarding of stale values.
- `src/fourier_grx/robot/robot_base/fi_robot_base.py`: `flag_emergent_stop` / heartbeat timeout switch to `TASK_SERVO_OFF`.
- `src/fourier_grx/robot/m4l/fi_robot_m4l.py`: IOBoard initialization, emergency-stop and battery state reads.
- `src/fourier_grx/robot/m4l/fi_robot_m4l_t2.py`: M4LT2 override to the high-damping task.
- `src/fourier_grx/task/m4l/fi_task_m4l_rotary_joint_high_damping.py`, `src/fourier_grx/algorithm/m4l/fi_algorithm_m4l_rotary_joint_high_damping.py`: high-damping joint scope, `kp` / `kd`, and target tracking.
- `src/fourier_grx/comm/fi_dynalink_comm.py`: default 6.0 s heartbeat timeout and timing from the first heartbeat.
- IO Board firmware v1.0.0.4 `fsn-sensor-ioboard/firmware/ioboard_v1004/ioboard_v1004.ino`: button, relay-state, and system-on state machine.

Pending confirmation: the actuator's own communication-loss watchdog behavior; actual harnesses, relay drive circuits and loads, board differences, independent disconnect devices, per-unit IOBoard assembly and firmware versions; and which rail powers the main controller. Basis: device specification, hardware schematic, and on-robot checks.

## Related Pages

- [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models)
- [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation)
- [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters)
- [IO Board](/fourier-grx-M4/docs/en/ioboard)
- [High-Damping Protection (Emergency Stop Response, M4LT2)](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping)
- [Servo Off](/fourier-grx-M4/docs/en/tasks/servo_off)
- [Configuration File Reference](/fourier-grx-M4/docs/en/reference/config_file)
- [Runtime Architecture](/fourier-grx-M4/docs/en/reference/runtime_architecture)
