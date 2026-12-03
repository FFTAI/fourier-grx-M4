---
layout: default
title: Models and Device Parameters
parent: Hardware System
nav_order: 1
has_toc: true
nav_exclude: true
---

# Models and Device Parameters

* TOC
{:toc}

This page puts the device identity, 8-joint layout, actuator types, FSA protocol, control period, expected firmware, emergency/timeout response, velocity-feedforward path, and IOBoard configuration of P1 / T1 / T2 into a set of side-by-side matrices. Values marked “current implementation” come from the `Real` backend code in `fourier-grx` 4.4.97 and `config/m4l/config_M4L_*_release.yaml`. Mechanical specifications and ratings are not part of these matrices; see [Pending Hardware Specification Confirmation](#pending-hardware-specification-confirmation) at the end of this page.

> ⚠️ This page is an SDK-side model/configuration comparison, not a selection guide and not a hardware specification sheet. Actuator constants, control periods, and expected firmware describe how the software is configured and checked; they do not equal robot capability, rated torque, or mechanical limits.

## Key Facts

- Control period: P1 = **50 Hz** (0.02 s), T1 = **100 Hz** (0.01 s), T2 = **200 Hz** (0.005 s).
- FSA protocol/library version: P1 / T1 = **`v2_async`**, T2 = **`v3_async`**.
- Rotary actuator: P1 = `FSA_TYPE_60_20_120B`, T1 / T2 = `FSA_TYPE_8029E`.
- Prismatic actuator: P1 = `FSA_TYPE_36_11_50`, T1 / T2 = `FSA_TYPE_36_14_80Z`.
- Emergency/timeout response: P1 / T1 select `TASK_SERVO_OFF` (disable flow); T2 selects `TASK_ROTARY_JOINT_HIGH_DAMPING` (the task keeps the rotary joints enabled and applies pure damping only while 38 V remains present and commands are deliverable). Task selection does not mean a timed-out actuator received the command; see the protection-matrix note below.
- PD-mode velocity feedforward: the v2 fast PD frame on P1 / T1 has no velocity field, so feedforward is dropped at the protocol layer; the v3 PD frame on T2 can carry a velocity field, but its firmware semantics and actual effect are pending confirmation. The fast POSITION frame carries `velocity_ff` on both v2 and v3.

## Model Identity

| Name | `RobotName` | Backend | Nature |
|---|---|---|---|
| P1 | `M4LP1` | `Real` | Physical model |
| T1 | `M4LT1` | `Real` | Physical model |
| T2 | `M4LT2` | `Real` | Physical model |
| — | `M4LZenoh` | `Zenoh` | Backend/remote-client model, not a physical model |

`M4LZenoh` uses `RobotZenoh` and `JointUnreal` and appears in client configurations such as `config_M4L_*_client.yaml`. It is not a third or fourth robot, and it does not correspond to a separate actuator type or FSA protocol; the client YAMLs set the same `robot.control_period` as the paired physical model (0.02/0.01/0.005 s), but that is client configuration, not a separate hardware control period. Do not use it to infer physical hardware.

## 8-Joint Layout

P1 / T1 / T2 all use four joints per leg and eight joints total: two rotary joints per leg (hip pitch and knee pitch) plus two prismatic joints per leg (thigh length and shank length). The joint order is the same as [Joint Sequence](/fourier-grx-M4/docs/en/reference/joint_sequence).

| Index | Joint | Type | P1 actuator IP | T1 / T2 actuator IP |
|---|---|---|---|---|
| 0 | `left_hip_pitch_joint` | Rotary | `192.168.137.161` | `192.168.137.70` |
| 1 | `left_knee_pitch_joint` | Rotary | `192.168.137.162` | `192.168.137.71` |
| 2 | `right_hip_pitch_joint` | Rotary | `192.168.137.163` | `192.168.137.50` |
| 3 | `right_knee_pitch_joint` | Rotary | `192.168.137.164` | `192.168.137.51` |
| 4 | `left_thigh_length_joint` | Prismatic | `192.168.137.171` | `192.168.137.72` |
| 5 | `left_shank_length_joint` | Prismatic | `192.168.137.172` | `192.168.137.73` |
| 6 | `right_thigh_length_joint` | Prismatic | `192.168.137.173` | `192.168.137.52` |
| 7 | `right_shank_length_joint` | Prismatic | `192.168.137.174` | `192.168.137.53` |

> ℹ️ The M4L table in [Joint Sequence](/fourier-grx-M4/docs/en/reference/joint_sequence) lists the `192.168.137.70–73` / `50–53` layout, which corresponds to T1 / T2. P1 has the same joint order but uses the `161–164` / `171–174` actuator IPs shown in the left column above.

## P1 / T1 / T2 Matrices

### Identity, Layout, and Actuators

| Item | P1 (`M4LP1`) | T1 (`M4LT1`) | T2 (`M4LT2`) |
|---|---|---|---|
| Backend | `Real` | `Real` | `Real` |
| Controlled joints | 8 | 8 | 8 |
| Rotary joints | 2 per leg: hip pitch, knee pitch | Same as P1 | Same as P1 |
| Prismatic joints | 2 per leg: thigh length, shank length | Same as P1 | Same as P1 |
| Rotary actuator constant | `FSA_TYPE_60_20_120B` (121) | `FSA_TYPE_8029E` (212) | `FSA_TYPE_8029E` (212) |
| Prismatic actuator constant | `FSA_TYPE_36_11_50` (122) | `FSA_TYPE_36_14_80Z` (203) | `FSA_TYPE_36_14_80Z` (203) |
| Actuator IP layout | `161–164`, `171–174` | `70`, `71`, `50`, `51`, `72`, `73`, `52`, `53` | Same as T1 |

> ℹ️ T1 and T2 do not override `_init_actuator()`, so their actuator types and IPs are inherited from `RobotM4L`; P1 overrides that method and therefore uses a different set of type constants and the `161–164` / `171–174` addresses.

### Protocol, Timing, and Firmware

| Item | P1 | T1 | T2 |
|---|---|---|---|
| FSA protocol/library version (`fi_fsa.version`) | `v2_async` | `v2_async` | `v3_async` |
| FSA data upload frequency | 200 Hz | 500 Hz | 500 Hz |
| Control period (`robot.control_period`) | 0.02 s (50 Hz) | 0.01 s (100 Hz) | 0.005 s (200 Hz) |
| Expected FSA firmware | Not declared in release config | Not declared in release config | `3.104.225.222` |
| IOBoard count / address | 1 / `192.168.137.131` | 1 / `192.168.137.131` | 1 / `192.168.137.131` |
| IOBoard library version | `v1_async` | `v1_async` | `v1_async` |
| Expected IOBoard firmware | `1.0.0.2` | `1.0.0.2` | `1.0.0.3` |
| IOBoard data upload frequency | 1 Hz | 1 Hz | 1 Hz |

> ℹ️ The control period is the upper control-loop period; the FSA upload frequency is the actuator data-return frequency. They are different metrics. In `*_server.yaml`, all three models set the control period to 0.0025 s (400 Hz), which is a server/special-run configuration; this page uses `*_release.yaml` as its baseline. In the release configurations, `communication.period` and `record.period` are 0.02 s (50 Hz) for all three models.
>
> ℹ️ The P1 / T1 release configurations have no `fi_fsa.expected_firmware_version`, so startup does not compare the FSA firmware version. This does not mean there is no firmware requirement; the installed version is determined by the factory configuration and the hardware specification.

### Protection and Velocity Feedforward

| Item | P1 | T1 | T2 |
|---|---|---|---|
| Emergency input (IOBoard `emergency_state`) | Selects `TASK_SERVO_OFF` | Selects `TASK_SERVO_OFF` | Selects `TASK_ROTARY_JOINT_HIGH_DAMPING` |
| Any actuator timing out for 0.2 s | Task switches to `TASK_SERVO_OFF`; reachable actuators disable, timed-out actuators are not guaranteed to receive it; partial timeout latched | Same as P1 | Task switches to high damping; only reachable rotary joints receive the damping command; partial timeout latched |
| All actuators timing out for 1.0 s | Task switches to `TASK_SERVO_OFF` (delivery is not guaranteed when all are unreachable) | Same as P1 | Task switches to high damping (no damping guarantee when all are unreachable) |
| Host heartbeat timeout (default 6 s) | Task switches to `TASK_SERVO_OFF` | Same as P1 | Task switches to `TASK_ROTARY_JOINT_HIGH_DAMPING` |
| PD-mode velocity feedforward (`v_ff`) | Dropped at protocol layer | Dropped at protocol layer | Velocity field can be sent; firmware semantics and actual effect pending |
| POSITION-mode velocity feedforward (`v_ff`) | Carried and sent in the protocol frame | Carried and sent in the protocol frame | Carried and sent in the protocol frame |

> ⚠️ “Task switched” is an FSM-level action, not proof that an actuator received the command. `SERVO_OFF` and high-damping commands still go over the actuator UDP link; an actuator that is timing out may not receive them and may retain its last mode and target. The actuator's own communication-loss watchdog behavior is not confirmed in this page. If all actuators are unreachable, do not assume any of them received a protection command.

> ⚠️ The T2 high-damping task does not control the 38 V bus: only while 38 V remains present and commands are deliverable does it apply PD damping to the rotary joints with `kp ≈ 0` and a higher `kd`, with the target position following the current measured position. The prismatic joints receive no high-damping command and are `NONE` on the standalone path; their actual state depends on the previous mode and target, so do not assert that they have no active support. Do not read this as active damping on all eight joints. P1 / T1 `TASK_SERVO_OFF` is a disable flow (also subject to command reachability); when commands are reachable, the robot loses active support. The on-site response differs; see [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety) and [High-Damping Protection](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping).

## Control Period, Upload Frequency, and Debounce Cycles

The control period determines not only the control-loop frequency but also the cycle count used for timeout/protection debounce. The code converts a confirmation time in seconds into cycles at the current `control_period`, with a minimum of one cycle. Therefore the same 0.2 s timeout is 10 cycles at P1 50 Hz, 20 cycles at T1 100 Hz, and 40 cycles at T2 200 Hz; the 1.0 s all-actuator timeout scales the same way.

| Item | P1 | T1 | T2 |
|---|---|---|---|
| Control frequency | 50 Hz | 100 Hz | 200 Hz |
| Cycles for 0.2 s | 10 | 20 | 40 |
| Cycles for 1.0 s | 50 | 100 | 200 |
| FSA upload frequency | 200 Hz | 500 Hz | 500 Hz |

> ℹ️ The cycle counts above are implementation values derived from `control_period`, not hardware sample rates. A higher FSA upload frequency means actuator state is returned faster; it does not mean the control loop runs at that frequency.

## Actuator Types and the Boundary of Transmission Classification

The actuator type constants are code facts, but the constants themselves are not a complete mechanical specification.

| Item | P1 | T1 / T2 |
|---|---|---|
| Rotary actuator | `ActuatorFIFSAType.FSA_TYPE_60_20_120B` (enum value 121) | `ActuatorFIFSAType.FSA_TYPE_8029E` (enum value 212) |
| Prismatic actuator | `ActuatorFIFSAType.FSA_TYPE_36_11_50` (enum value 122) | `ActuatorFIFSAType.FSA_TYPE_36_14_80Z` (enum value 203) |
| Enum-comment grouping | Both types are under the “harmonic actuator” group in the enum comments | `8029E` is under “planetary actuator”; `36_14_80Z` is under “harmonic actuator” |

> ⚠️ The “enum-comment grouping” row is only the comments in `fourier-core/src/fourier_core/predefine/actuator/fi_actuator_fi_fsa_type.py`, not confirmation of the reducer type, number of stages, reduction ratio, or selection rationale for the complete robot. The function sections in `fourier-core/src/fourier_core/tool/pd_conversion.py` instead place P1's `60_20_120B` / `36_11_50` under a “planetary actuator (v3)” heading with a “TODO: update with actual motor parameters” note, which conflicts with the enum comments. The code sources disagree, which further shows that this cannot be used to determine the transmission type; see [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation).

Keep two uses of “harmonic” separate:

- **Harmonic gait** is the name of a task/gait family and describes how the gait is generated; it does not mean the model uses a harmonic reducer.
- **Harmonic reducer** is a mechanical transmission component. Its type, ratio, precision, and life must come from the hardware specification.

`RobotM4LParam` also declares `joint_reduction_ratio = 28.8 / 80.0`, but the current code in this repository does not reference that array. This page does not interpret it as a mechanical reduction ratio. The actual ratio, transmission type, and efficiency are pending hardware specification confirmation.

## Velocity Feedforward: Protocol Path

Velocity feedforward is not a single switch; it is a path from the task to the protocol frame:

1. `TaskM4LRotaryJointVelocityFeedforwardMixin` numerically differentiates the actual position target to obtain `v_ff` and writes it to the joint target velocity.
2. The joint converts the target velocity to the actuator side using the kinematic reduction ratio and direction; the actuator then places it in `output_velocity`.
3. The FSA group selects a protocol frame according to the control mode:
   - **POSITION mode**: the v2 fast position frame packs `position`, `velocity_ff`, and `current_ff`; the v3 position frame calls `SetPositionNoAck(p_rad, v_ff_radps, t_ff_Nm)`. Thus POSITION feedforward carries `v_ff` at the protocol layer on P1, T1, and T2.
   - **PD mode**: the v2 fast PD frame packs only `position` and ignores the `velocity` argument; the v3 PD frame calls `SetPDPositionVelocityNoAck(p_rad, v_radps)`. Thus PD feedforward is silently dropped at the protocol layer on P1 / T1 and can be sent on T2.

| Mode | P1 / T1 (v2) | T2 (v3) |
|---|---|---|
| POSITION + `v_ff` | Protocol frame carries `velocity_ff` | Protocol frame carries `v_ff_radps` |
| PD + `v_ff` | Protocol frame has position only; velocity is dropped | Protocol frame carries position and velocity |

> ℹ️ PD + feedforward tasks still exist and can run on P1 / T1, but the velocity component never reaches the actuator, so the effect is the same as no feedforward. “Task is selectable” does not mean “feedforward is effective.” Although the POSITION protocol frame carries `v_ff`, the actual tracking benefit still depends on the actuator firmware and robot-level tuning and must be verified on each model.

`robot_param.algo_gait_ff_replica_time` is a different quantity: 0.10 s on P1 / T1 and 0 on T2. It only advances the gait reference trajectory shown by the host for better visual timing alignment; it does not modify the actual joint target and is not feedforward itself.

## IOBoard Configuration and the Legacy Documentation Conflict

In the current implementation, P1 / T1 / T2 each initialize one IOBoard at `192.168.137.131`, use the `v1_async` library, and upload data at 1 Hz. The release configurations declare these expected firmware versions:

| Model | Expected IOBoard firmware |
|---|---|
| P1 | `1.0.0.2` |
| T1 | `1.0.0.2` |
| T2 | `1.0.0.3` |

There are two separate documentation issues:

1. **Model coverage**: Earlier versions of the IO Board page said only “M4LP1 / M4LT1 robots are equipped with an IO board” and did not mention T2. The current `docs/en/ioboard.md` has been updated from the 4.4.97 implementation to state that the M4L robot base always initializes one IOBoard, and lists expected `1.0.0.2` for P1 / T1 and `1.0.0.3` for T2. “T2 has no IOBoard” should therefore no longer be treated as a conclusion, but the actual installation still needs to be checked on each robot.
2. **Firmware baseline**: The IO Board section still uses firmware **v1.0.0.4** as its documentation baseline, while the release configurations expect `1.0.0.2` for P1 / T1 and `1.0.0.3` for T2. The expected version is used only for the startup version check, and a mismatch is only a warning; the actual firmware may be newer or older. Do not assume every model runs `1.0.0.4`.

Until each robot is checked, use the node versions printed at startup, the board label, and an on-robot emergency-stop test as the authority.

This difference has a direct safety implication: according to the IO Board version notes, the emergency button on `1.0.0.2` is recorded as cutting the 38 V relay directly; from `1.0.0.3` onward it is recorded as only reporting `emergency_state`, with the host software responding. If a T2 robot actually has that version behavior, pressing the emergency button cuts 38 V, and even if the software switches to the high-damping task, the actuators have already lost their bus supply and cannot output damping torque. The actual relay drive path, board differences, per-unit firmware version, and final behavior still require the hardware schematic, device specification, and on-robot checks; version notes do not replace them. For per-model behavior, see [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety); for the board itself and version differences, see [IO Board](/fourier-grx-M4/docs/en/ioboard) and [Firmware Changelog](/fourier-grx-M4/docs/en/ioboard/changelog).

## Pending Hardware Specification Confirmation

The following fields have no citable authoritative hardware document or have not been checked item by item on the robot. This page does not infer them from URDF, `joint_protect_effort`, or other software protection thresholds.

| Field | Status | Note |
|---|---|---|
| Robot mass, dimensions, link lengths | Pending hardware specification confirmation | Code and URDF are not hardware specification sources |
| Center of mass, inertia, dynamic parameters | Pending hardware specification confirmation | Simulation/control model parameters are not measured specifications |
| Reducer type, number of stages, mechanical reduction ratio | Pending hardware specification confirmation | Enum comments and the `joint_reduction_ratio` declaration are not mechanical conclusions |
| Rated torque, peak torque, rated speed | Pending hardware specification confirmation | Must not be inferred from protection thresholds or URDF |
| Continuous current, peak current, duty cycle | Pending hardware specification confirmation | Current/torque fields in configuration are control parameters |
| Mechanical joint travel, limits, brake configuration | Pending hardware specification confirmation | Software joint ranges are not mechanical limits |
| Transmission efficiency, backlash, precision, life | Pending hardware specification confirmation | Efficiency notes in code comments are not measured specifications |
| Ingress protection, operating temperature, noise, battery life | Pending hardware specification confirmation | Use the robot specification sheet and nameplate |

## Source and Configuration References

| Fact | Source |
|---|---|
| 8-joint count and order, T1/T2 actuator IPs, actuator constants, IOBoard initialization, emergency/timeout state aggregation | `src/fourier_grx/robot/m4l/fi_robot_m4l.py` |
| P1 actuator constants and IP layout | `src/fourier_grx/robot/m4l/fi_robot_m4l_p1.py` |
| T2 override for emergency stop and host heartbeat (switch to high-damping task) | `src/fourier_grx/robot/m4l/fi_robot_m4l_t2.py` |
| Model parameters, `algo_gait_ff_replica_time`, `joint_reduction_ratio` declaration | `src/fourier_grx/robot/m4l/fi_robot_m4l_param.py` |
| Control period, FSA / IOBoard versions, upload frequencies, expected firmware | `config/m4l/config_M4L_P1_release.yaml`, `config/m4l/config_M4L_T1_release.yaml`, `config/m4l/config_M4L_T2_release.yaml` |
| Dispatch of `fi_fsa.version` to the v2 / v3 library | `fourier-core/src/fourier_core/hardware/fi_hardware_import.py` |
| Actuator type enum and comment groups | `fourier-core/src/fourier_core/predefine/actuator/fi_actuator_fi_fsa_type.py` |
| P1 type grouping conflict in PD conversion | `fourier-core/src/fourier_core/tool/pd_conversion.py` |
| v2 fast PD frame has position only; v2 fast position frame carries `velocity_ff` | `fourier-core/src/fourier_core/hardware/fi/fsa/fi_fsa_protocol_fast.py` |
| Control-mode dispatch to protocol frames; `output_velocity` passed as `velocity_ff` | `fourier-core/src/fourier_core/actuator/fi_actuator_fi_fsa_group.py`, `fourier-core/src/fourier_core/actuator/fi_actuator_fi_fsa.py` |
| Velocity fields in v3 PD / position frames | `fourier-core/src/fourier_core/hardware/fi/fsa/fi_fsa_v3_0.py` |
| Velocity feedforward injection and cleanup | `src/fourier_grx/task/m4l/fi_task_m4l_rotary_joint_velocity_feedforward.py`, `fi_task_m4l_rotary_joint_pd_ff.py`, `fi_task_m4l_rotary_joint_position_ff.py` |
| Per-actuator 0.2 s timeout, all-actuator 1.0 s timeout, protection switching | `src/fourier_grx/robot/m4l/fi_robot_m4l.py`, `src/fourier_grx/robot/robot_base/fi_robot_base.py` |
| Default 6 s host heartbeat timeout | `src/fourier_grx/comm/fi_dynalink_comm.py` |
| Node firmware version query and mismatch warning | `src/fourier_grx/robot/robot_real/fi_robot_real.py` |
| IO Board version notes and documentation (actual relay drive still requires the schematic) | `docs/ioboard.md`, `docs/ioboard/changelog.md` |
| Version baseline | `pyproject.toml` (`4.4.97`) |

## Related Pages

- [Joint Sequence](/fourier-grx-M4/docs/en/reference/joint_sequence)
- [Startup Configuration File](/fourier-grx-M4/docs/en/reference/config_file)
- [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection)
- [High-Damping Protection (Emergency Stop Response, M4LT2)](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping)
- [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation)
- [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters)
- [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety)
- [IO Board](/fourier-grx-M4/docs/en/ioboard)
