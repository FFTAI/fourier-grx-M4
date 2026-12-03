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

This page describes the M4L electrical and signal chain from the battery and IOBoard, through the relays, to the main controller, actuators, and host heartbeat. It also explains the software response after an emergency stop. Software behavior is based on the `fourier-grx` **4.4.97** code and configuration; IO Board behavior follows the IO Board version notes (with v1.0.0.4 as the documentation baseline), not an independent verification of the relay's physical drive. Harness routing, connectors, relay drive and loads, board differences, and the independent power-disconnect method are determined by the device specification and hardware schematic.

> ⚠️ This page describes implementation behavior. It is not a safety-level, certification, or compliance statement. Overall machine safety requirements are governed by the product instructions, risk assessment, and on-site operating procedures.

## Chain Overview

The following diagrams show logical relationships, not wiring. Arrows represent control or signal relationships; actual harnesses, terminal definitions, and power paths are defined by the hardware schematic.

```text
Host application (training / control)
  │  comm topic: host_heartbeat_counter
  │  no update for 6 s by default → heartbeat timeout
  ▼
Robot main controller 192.168.137.220
  │  fourier-grx control loop / communication loop
  ├── Ethernet UDP 2335 ──► IOBoard 192.168.137.131
  │                          ├── battery ADC; SOC/display range 27–37.7 V
  │                          ├── emergency button GPIO 34
  │                          ├── power button GPIO 35
  │                          └── 5 V / 38 V relay states
  └── Ethernet UDP ───────► FSA actuators ×8
                             (P1: .161–.164, .171–.174;
                              T1/T2: .50–.53, .70–.73)
```

```text
Battery pack
  │
  ├── IOBoard battery ADC; SOC/display range 27–37.7 V
  │
  ├── 5 V relay ───► 5 V downstream loads
  └── 38 V relay ──► actuator 38 V bus
```

| Node | Fact and scope |
|---|---|
| Robot main controller | Wired Ethernet address `192.168.137.220`; the `fourier-grx` main program runs here |
| IOBoard | Static IP `192.168.137.131`, UDP port `2335`; handles battery sensing, button inputs, and the two relay states |
| FSA actuators | 8 total: 4 rotary-joint actuators and 4 prismatic-joint actuators; IPs are listed in `src/fourier_grx/robot/m4l/fi_robot_m4l.py` and `src/fourier_grx/robot/m4l/fi_robot_m4l_p1.py` |
| Battery sensing | The IOBoard battery ADC SOC/display range is 27–37.7 V; the battery display uses 27.5 V / 36.5 V as empty/full references |
| Relays | Firmware names and reports them as `5V` / `38V`; the version notes describe the switching sequence, and the actual drive is covered below |
| Host | Writes `host_heartbeat_counter` through the `comm` topic; default timeout is 6 s |

> ℹ️ `5V` and `38V` are relay names used by the firmware and documentation. Neither the battery SOC/display range nor the relay names should be treated as a whole-machine voltage rating, current rating, or safety-level basis.

## Power, Relays, and Shutdown Timing (Version-Notes View)

According to the IO Board version notes, on v1.0.0.3 / v1.0.0.4 both relays are open at power-up. Press the power button or send the UDP command `TURN_ON_SYSTEM` to turn the system on. On shutdown, the 38 V relay opens immediately and the 5 V relay stays closed for about 5 seconds before opening, giving 5 V downstream systems time to shut down; the LED strip is purple during this delay. This is the logical sequence described by the version notes, not a verification of relay drive or whole-machine power removal. The actual drive path (GPIO, board circuit, or external power board) and whether it matches the state variables must be confirmed from the hardware schematic/device specification.

```text
Shutdown command (power button pressed again / TURN_OFF_SYSTEM; per version notes)
  t = 0         version notes: 38 V relay opens → actuator bus loses power
  t = 0 … 5 s   5 V relay remains closed → downstream systems shut down
  t ≈ 5 s       5 V relay opens
```

| Firmware (version notes) | Relays at power-up (version notes) | Effect of the emergency button on 38 V (version notes) |
|---|---|---|
| v1.0.0.2 | Recorded as closed by default | Recorded as opening the 38 V relay directly |
| v1.0.0.3 | Recorded as open by default; press the button or send a command to power on | Recorded as only reporting `emergency_state`; does not cut 38 V directly |
| v1.0.0.4 | Same as v1.0.0.3 | Same as v1.0.0.3 |

These open/close statements come from the IO Board version notes and firmware state variables; they do not replace checking the relay drive circuit, board revision, and actual wiring. If the notes differ from measurement, the schematic, specification, and on-robot test govern.

Additional notes:

- In the v1.0.0.4 firmware state machine the 5 V delay is fixed at 5000 ms. `READ_RELAY_5V_DURATION` / `WRITE_RELAY_5V_DURATION` are not implemented, so `setRelay5VDuration()` in `host/ioboard.py` is unavailable.
- Both the power button and `TURN_OFF_SYSTEM` change the IOBoard system-on state and, per the version notes, trigger the relay sequence above. Whether 38 V is actually removed depends on the relay drive and board; do not treat `TURN_OFF_SYSTEM` or the power button as an independently verified physical power-disconnect guarantee. They are power controls, not a certified emergency-stop function.
- The braking resistor is driven by IOBoard GPIO 5 with 5 kHz / 8-bit PWM. The default threshold is 50 V and the SDK limits the setting to 26–56 V. This threshold controls bus-energy dissipation; it is not a whole-machine voltage or power rating.

## Emergency Stop, Power Button, and Software Response

The emergency button is connected to IOBoard GPIO 34, active HIGH; v1.0.0.3 / v1.0.0.4 firmware applies 50 ms software debounce, while v1.0.0.2 reads GPIO 34 directly with no such debounce. The power button is connected to GPIO 35, active LOW, and provides local power on/off. The emergency button is on the robot backpack; confirm its location and current state before operation.

The software path after an emergency stop is:

1. IOBoard reports `emergency_state`.
2. `fourier-grx` maps it to `flag_emergent_stop`.
3. The P1 / T1 task switches to `TASK_SERVO_OFF` (TID 36); the M4LT2 task switches to `TASK_ROTARY_JOINT_HIGH_DAMPING` (TID 4600).

| Model | Trigger | Task selected | Task-side output (not a delivery guarantee) | Immediate result (only if commands are deliverable) |
|---|---|---|---|---|
| P1 / T1 | IOBoard emergency stop, all/partial actuator communication timeout, host heartbeat timeout | `TASK_SERVO_OFF` (36) | Task sends `SERVO_OFF` and clears position/velocity/effort targets; a timed-out actuator is not guaranteed to receive it | When reachable, no motor torque; limbs may sag |
| M4LT2 | Same | `TASK_ROTARY_JOINT_HIGH_DAMPING` (4600) | Only while 38 V remains present and commands are deliverable, the task sends PD to the rotary joints (`kp≈0.001`, `kd=20`, target follows the measured position); non-rotary joints receive no high-damping command and their actual state depends on the previous mode/target | Damping is possible when reachable; no guarantee when unreachable, and the limb may still move or sink |

> ⚠️ “Task selected” is an FSM-level action, not proof that an actuator received the command. `SERVO_OFF` and high-damping commands still go over the actuator UDP link; an actuator that is timing out may not receive them and may retain its last mode/target. The actuator's own communication-loss watchdog behavior is not confirmed in this page. If all actuators are unreachable, do not assume any of them received `SERVO_OFF` or high-damping commands.
>
> ⚠️ According to the IO Board version notes, since v1.0.0.3 pressing the emergency button no longer directly removes 38 V. If the control program, network, or IOBoard is unavailable, 38 V may remain present. The site must provide a physical power-disconnect method that is independent of the software chain.
>
> ⚠️ According to the version notes, if the robot still runs v1.0.0.2, the emergency button is recorded as cutting 38 V directly. Even if M4LT2 switches to the high-damping task, the actuators have already lost 38 V and cannot output damping torque. The actual relay drive and per-unit firmware version require the schematic, device specification, and on-robot checks; the shipped configurations expect P1/T1 `1.0.0.2` and T2 `1.0.0.3`, and a version mismatch only produces a warning and does not block startup.

The gamepad `logo` key still triggers a manual `TASK_SERVO_OFF`, including on M4LT2. That is a different path from the hardware emergency stop that automatically selects the high-damping task.

## Safety Difference Between High Damping and Servo Off

`TASK_SERVO_OFF` is a disable flow: the task attempts to send `SERVO_OFF` to the actuators and clear motion targets. There is no position hold, gravity compensation, or velocity damping afterwards. When commands are reachable, the joints are then constrained mainly by gravity, friction, and external support; they may sag quickly or stay in place temporarily due to friction.

The high-damping task turns the rotary-joint PD controller into a velocity-energy dissipator centered on the current position:

- The position target follows the measured position every frame, with `kp≈0.001` (the implementation comment says it cannot be exactly zero in fourier-grx), so there is no restoring spring force.
- `kd=20` is a control gain, not the joint's maximum damping torque or load capacity.
- The velocity target is cleared; the main output is a damping torque opposite to motion, dissipating kinetic energy.
- It applies only to the rotary joints. Non-rotary joints receive no high-damping command and are `NONE` on the standalone path; their actual state depends on the previous mode/target, so do not assert that they have no active support.
- At zero speed, damping torque is also near zero, so it cannot hold a limb in a posture.

High damping is therefore not a mechanical hold and not a brake. It cannot replace suspension, a support frame, staff support, or fall protection; the patient may still sink or move slowly. After the emergency stop is released, M4LT2 remains in the high-damping task until another task is explicitly selected, while P1/T1 remain in the disable flow until another task is selected. For the actual joint state when commands are unreachable, see the table note above. In both cases, support the patient and device first, then investigate the trigger.

## Behavior When the IOBoard Is Offline

An offline IOBoard does not make the `fourier-grx` startup self-check fail:

- `ActuatorFIIOBoard.check()` always returns success, and the underlying `watchdog()` also always returns `True`. `_check_device()` therefore does not exit because the IOBoard is unresponsive.
- If the startup node-version query gets no response or finds a version mismatch, it only logs a warning and sets `flag_version_check_error`; startup continues.

During operation, IOBoard data is uploaded asynchronously at 1 Hz by default. When a read times out:

- `flag_timeout` is set;
- the firmware/driver does not overwrite the object state with new values, but keeps sending the last successfully received emergency-stop, battery, and relay states;
- the M4L state-update logic reads these fields as usual and does not check their freshness.

Therefore, when the IOBoard is offline:

| Data | Behavior after link loss | On-site impact |
|---|---|---|
| Emergency-stop state | Holds the last successful value | Pressing or releasing the emergency button during the outage may not be seen by the SDK |
| Battery voltage / level | Holds the last successful value | The battery display may be stale; do not use it as the sole basis for runtime or safety decisions |
| System / relay state (in the object) | Holds the last successful value | Cannot be used to determine the actual 38 V / 5 V state |

Before the first successful communication, the emergency state is `False` and battery voltage/level are `0`. The timeout flag currently does not participate in M4L emergency-stop or protection task switching; it is only printed in debug output. With the IOBoard offline, the v1.0.0.3-and-later emergency-stop reporting chain is also unavailable, so the site cannot rely on the software emergency stop. Support the device immediately and use the independent physical power disconnect.

## Host Heartbeat Chain

The host writes `host_heartbeat_counter` through the Dynalink `comm` topic. Each write refreshes the heartbeat timestamp; the default timeout is **6.0 s**. Timing starts only after the first heartbeat is received, so disconnect protection never starts if the host has never sent a heartbeat.

On heartbeat timeout:

- `flag_host_heartbeat_timeout` is set;
- The P1 / T1 task switches to `TASK_SERVO_OFF`;
- The M4LT2 task switches to the high-damping task (if not already active).

The heartbeat is a software liveness check, not a physical safety input. It cannot distinguish a host crash, a network interruption, and operator intent, and network jitter can cause a false trigger. Conversely, if the application never sends a heartbeat, timeout protection never arms. Integrators should send heartbeats continuously and still provide independent emergency-stop and power-disconnect means.

## Site Requirements and Checklist

| Item | Requirement |
|---|---|
| Independent power disconnect | The site must know and be able to reach a physical disconnect independent of `fourier-grx`, the IOBoard, and the network (main power switch, battery disconnect device, etc., as configured on the actual machine) |
| Mechanical support | Enabling, standing, gait, and post-emergency handling should all have suspension, a support frame, or staff support. Neither high damping nor Servo Off is a mechanical hold |
| Emergency-stop access | Confirm the emergency button's location, state, and reset method before operation. On v1.0.0.3 and later, do not assume pressing it removes 38 V |
| Firmware version | Confirm the installed IOBoard firmware through `READ_ROOT` / `software_serial_number`; do not treat the expected version in the configuration as the installed version |
| Heartbeat | The host should send heartbeats continuously. If the application never sends one, the 6 s timeout protection never arms |
| Link-loss handling | When the IOBoard is offline, emergency-stop and battery values may be stale. Support the device immediately and consider a physical power disconnect; do not rely only on the UI |
| Maintenance | After power-off, confirm both 38 V and 5 V are disconnected and wait for bus discharge according to site procedure. The 5 V rail may remain present for about 5 s after shutdown |

After an emergency stop, support the patient and device first, check for pain, skin issues, joint position, and mechanical damage, then investigate the trigger. Do not resume gait training while the patient is still wearing the device, the cause is unknown, or communication faults remain unresolved.

## Fact Boundaries

| Category | Examples in this page | Basis |
|---|---|---|
| Hardware specification | Battery SOC/display range 27–37.7 V, emergency button GPIO 34, power button GPIO 35, relay names 5 V / 38 V | IO Board version notes, documentation, and firmware-reported fields |
| Code / configuration fact | Default 6.0 s heartbeat timeout, P1/T1 expected `1.0.0.2`, T2 expected `1.0.0.3`, P1/T1 select Servo Off, T2 selects high damping | `fourier-grx` 4.4.97 source and release configurations |
| Verifiable mechanism | IOBoard self-check always succeeds, timeout retains stale values, from v1.0.0.3 the firmware state machine no longer changes relay state variables on an emergency stop | Source and firmware state machine |
| Pending hardware confirmation | Actual harness, relay drive circuit and loads, board differences, independent disconnect device, per-unit IOBoard fitting and firmware version, which rail powers the main controller | Device specification, hardware schematic, and on-robot inspection |

## Implementation Basis

The facts on this page come from the following verified source, configuration, and documentation (`fourier-grx` paths are relative to the `fourier-grx` repository; IO Board firmware paths are relative to the `fsn-sensor-ioboard` repository):

- `config/m4l/config_M4L_P1_release.yaml`, `config_M4L_T1_release.yaml`, `config_M4L_T2_release.yaml`: expected `fi_ioboard` firmware versions and upload frequency.
- `fourier-core/src/fourier_core/actuator/fi_actuator_fi_ioboard.py`: `check()` always succeeds and timeout retains stale values.
- `fourier-core/src/fourier_core/hardware/fi/ioboard/fi_ioboard_v1_async_server.py`: timeout flag and forwarding of stale values.
- `src/fourier_grx/robot/robot_base/fi_robot_base.py`: `flag_emergent_stop` / heartbeat timeout switch to `TASK_SERVO_OFF`.
- `src/fourier_grx/robot/m4l/fi_robot_m4l.py`: IOBoard initialization, emergency-stop and battery state reads.
- `src/fourier_grx/robot/m4l/fi_robot_m4l_t2.py`: M4LT2 override to the high-damping task.
- `src/fourier_grx/task/m4l/fi_task_m4l_rotary_joint_high_damping.py`, `src/fourier_grx/algorithm/m4l/fi_algorithm_m4l_rotary_joint_high_damping.py`: high-damping joint scope, `kp` / `kd`, and target tracking.
- `src/fourier_grx/comm/fi_dynalink_comm.py`: default 6.0 s heartbeat timeout and timing from the first heartbeat.
- IO Board firmware v1.0.0.4: `fsn-sensor-ioboard/firmware/ioboard_v1004/ioboard_v1004.ino`: button, relay-state, and system-on state machine.

## Related Pages

- [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models)
- [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation)
- [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters)
- [IO Board](/fourier-grx-M4/docs/en/ioboard)
- [High-Damping Protection (Emergency Stop Response, M4LT2)](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping)
- [Servo Off](/fourier-grx-M4/docs/en/tasks/servo_off)
- [Configuration File Reference](/fourier-grx-M4/docs/en/reference/config_file)
- [Runtime Architecture](/fourier-grx-M4/docs/en/reference/runtime_architecture)
