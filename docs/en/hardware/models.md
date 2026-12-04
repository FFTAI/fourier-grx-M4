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

This page is for developers configuring models, checking firmware, and troubleshooting communication; it compares the device identity, joint layout, actuator constants, FSA and IOBoard baselines, protection response, and velocity-feedforward path of P1 / T1 / T2. Values come from the `Real` backend in `fourier-grx` 4.4.97 and `config/m4l/config_M4L_*_release.yaml`, with the release configuration as the baseline; mechanical specifications and ratings are listed under [Pending Hardware Specification Confirmation](#pending-hardware-specification-confirmation).

> ⚠️ Actuator constants, control periods, and expected firmware describe how the software is configured and checked; they are not robot capability, rated torque, or mechanical limits.

## Model Identity

| Name | `RobotName` | Backend | Nature |
|---|---|---|---|
| P1 | `M4LP1` | `Real` | Physical model |
| T1 | `M4LT1` | `Real` | Physical model |
| T2 | `M4LT2` | `Real` | Physical model |
| — | `M4LZenoh` | `Zenoh` | Remote-client model, not a physical model |

`M4LZenoh` uses `RobotZenoh` and `JointUnreal` and appears in client configurations such as `config_M4L_*_client.yaml`. The client YAMLs set `robot.control_period` for the paired model (0.02 / 0.01 / 0.005 s); that is client configuration, not a separate hardware control period.

## 8-Joint Layout

P1 / T1 / T2 use four joints per leg and eight joints total: two rotary joints per leg (hip pitch and knee pitch) plus two prismatic joints per leg (thigh length and shank length). The joint order matches [Joint Sequence](/fourier-grx-M4/docs/en/reference/joint_sequence).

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

> ℹ️ The M4L table in Joint Sequence lists only `70–73` / `50–53` (T1 / T2); P1 has the same joint order and uses the actuator IPs in the left column.

## Parameter Matrix

| Item | P1 (`M4LP1`) | T1 (`M4LT1`) | T2 (`M4LT2`) |
|---|---|---|---|
| Rotary actuator constant | `FSA_TYPE_60_20_120B` (121) | `FSA_TYPE_8029E` (212) | `FSA_TYPE_8029E` (212) |
| Prismatic actuator constant | `FSA_TYPE_36_11_50` (122) | `FSA_TYPE_36_14_80Z` (203) | `FSA_TYPE_36_14_80Z` (203) |
| FSA protocol/library version (`fi_fsa.version`) | `v2_async` | `v2_async` | `v3_async` |
| Control period (`robot.control_period`) | 0.02 s (50 Hz) | 0.01 s (100 Hz) | 0.005 s (200 Hz) |
| FSA data upload frequency | 200 Hz | 500 Hz | 500 Hz |
| Debounce cycles for 0.2 s | 10 | 20 | 40 |
| Debounce cycles for 1.0 s | 50 | 100 | 200 |
| Expected FSA firmware | Not declared in release config | Not declared in release config | `3.104.225.222` |
| Emergency input (IOBoard `emergency_state`) | `TASK_SERVO_OFF` | `TASK_SERVO_OFF` | `TASK_ROTARY_JOINT_HIGH_DAMPING` |
| Any actuator timing out for 0.2 s | Switches to `TASK_SERVO_OFF`; reachable actuators disable, timed-out actuators are not guaranteed to receive it; partial timeout latched | Same as P1 | Switches to high damping; only reachable rotary joints receive the damping command; partial timeout latched |
| All actuators timing out for 1.0 s | Switches to `TASK_SERVO_OFF`; delivery is not guaranteed when all are unreachable | Same as P1 | Switches to high damping; no damping guarantee when all are unreachable |
| Host heartbeat timeout (default 6 s) | Switches to `TASK_SERVO_OFF` | Same as P1 | Switches to `TASK_ROTARY_JOINT_HIGH_DAMPING` |
| PD-mode velocity feedforward (`v_ff`) | Dropped at protocol layer | Dropped at protocol layer | Velocity field can be sent; firmware semantics and actual effect pending |
| POSITION-mode velocity feedforward (`v_ff`) | Carried and sent in the protocol frame | Carried and sent in the protocol frame | Carried and sent in the protocol frame |

> ℹ️ Debounce cycles are derived in code from `control_period`: the confirmation time in seconds divided by the period, at least one cycle. They are implementation values, not hardware sample rates.

> ℹ️ The control period is the upper control-loop period; FSA upload frequency is the actuator data-return rate. A higher upload rate does not mean the control loop runs at that rate. In `*_server.yaml`, all three models set the control period to 0.0025 s (400 Hz), a server/special-run configuration; this page uses `*_release.yaml` as the baseline. In the release configurations, `communication.period` and `record.period` are both 0.02 s (50 Hz).

> ℹ️ The P1 / T1 release configurations do not declare `fi_fsa.expected_firmware_version`, so startup does not compare FSA firmware. This does not mean there is no firmware requirement; the installed version is set by the factory configuration and hardware specification.

> ℹ️ T1 / T2 do not override `_init_actuator()`, so their actuator types and IPs are inherited from `RobotM4L`; P1 overrides that method and uses a different set of constants and the `161–164` / `171–174` addresses.

> ⚠️ "Task switched" is an FSM-level action, not proof that an actuator received the command. `SERVO_OFF` and high-damping commands still go over the actuator UDP link; an actuator that is timing out may retain its last mode and target. The actuator's own communication-loss watchdog behavior is not confirmed; if all actuators are unreachable, do not assume any of them received a protection command.

> ⚠️ The T2 high-damping task does not control the 38 V bus: only while 38 V remains present and commands are deliverable does it apply PD damping to the rotary joints with `kp ≈ 0` and a higher `kd`, with the target position following the current measured position. The prismatic joints receive no high-damping command and are `NONE` on the standalone path; their actual state depends on the previous mode and target, so do not assert that they have no active support; high damping does not cover all eight joints. P1 / T1 `TASK_SERVO_OFF` is a disable flow; when commands are reachable, the robot loses active support. For on-site response, see [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety) and [High-Damping Protection](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping).

## Actuator Type Boundary

The actuator constants in the matrix are code facts, not a complete mechanical specification.

| Item | P1 | T1 / T2 |
|---|---|---|
| Enum-comment grouping | `60_20_120B` and `36_11_50` are under "harmonic actuator" | `8029E` is under "planetary actuator"; `36_14_80Z` is under "harmonic actuator" |

> ⚠️ The grouping comes only from comments in `fourier-core/src/fourier_core/predefine/actuator/fi_actuator_fi_fsa_type.py`. `fourier-core/src/fourier_core/tool/pd_conversion.py` instead places P1's `60_20_120B` / `36_11_50` under a "planetary actuator (v3)" heading with a "TODO: update with actual motor parameters" note; the two sources conflict, so this cannot determine the reducer type, number of stages, reduction ratio, or selection rationale. See [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation).

"Harmonic gait" is the name of a gait family and does not mean the model uses a harmonic reducer; a harmonic reducer is a mechanical component whose type, ratio, precision, and life must come from the hardware specification.

`RobotM4LParam` declares `joint_reduction_ratio = 28.8 / 80.0`, but current code does not reference that array; this page does not interpret it as a mechanical reduction ratio. The actual ratio, transmission type, and efficiency are pending hardware specification confirmation.

## Velocity Feedforward: Protocol Path

Velocity feedforward travels from the task to the protocol frame in three stages:

1. `TaskM4LRotaryJointVelocityFeedforwardMixin` numerically differentiates the actual position target to obtain `v_ff` and writes it to the joint target velocity.
2. The joint converts the target velocity to the actuator side using the kinematic reduction ratio and direction; the actuator places it in `output_velocity`.
3. The FSA group selects a frame format according to the control mode:
   - POSITION: the v2 fast position frame packs `position`, `velocity_ff`, and `current_ff`; v3 calls `SetPositionNoAck(p_rad, v_ff_radps, t_ff_Nm)`.
   - PD: the v2 fast PD frame packs only `position` and ignores the `velocity` argument; v3 calls `SetPDPositionVelocityNoAck(p_rad, v_radps)`.

| Mode | P1 / T1 (v2) | T2 (v3) |
|---|---|---|
| POSITION + `v_ff` | Protocol frame carries `velocity_ff` | Protocol frame carries `v_ff_radps` |
| PD + `v_ff` | Protocol frame has position only; velocity is dropped | Protocol frame carries position and velocity |

> ℹ️ PD + feedforward tasks can run on P1 / T1, but the velocity component never reaches the actuator, so the effect equals no feedforward; a selectable task does not mean the feedforward is effective. Although the POSITION frame carries `v_ff`, the actual tracking benefit still depends on the firmware and robot-level tuning and must be verified on each model.

`robot_param.algo_gait_ff_replica_time` is a different quantity: 0.10 s on P1 / T1 and 0 on T2. It only advances the gait reference trajectory shown by the host for better visual timing; it does not modify the joint target and is not feedforward.

## Expected IOBoard Versions

All three models initialize one IOBoard at `192.168.137.131`, use the `v1_async` library from `fi_ioboard`, and upload data at 1 Hz.

| Model | Expected IOBoard firmware |
|---|---|
| P1 | `1.0.0.2` |
| T1 | `1.0.0.2` |
| T2 | `1.0.0.3` |

The expected version is used only for the startup check, and a mismatch is only a warning; the actual firmware may be newer or older. For each robot, use the node version printed at startup, the board label, and an on-robot emergency-stop test.

Compatibility: according to the [firmware changelog](/fourier-grx-M4/docs/en/ioboard/changelog), the emergency button on `1.0.0.2` cuts the 38 V relay directly; from `1.0.0.3` onward it only reports `emergency_state`, with the host software responding, and `1.0.0.4` keeps that behavior. If a T2 robot actually runs `1.0.0.2`, pressing the emergency button cuts 38 V; even if the software switches to the high-damping task, the actuators have lost their bus supply and cannot output damping torque. The actual relay drive, board differences, and per-unit firmware still require the hardware schematic, device specification, and on-robot checks; for per-model behavior, see [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety), and for the board and version differences, see [IO Board](/fourier-grx-M4/docs/en/ioboard).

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

## Implementation References

- Models and joints: `src/fourier_grx/robot/m4l/fi_robot_m4l.py`, `fi_robot_m4l_p1.py`, `fi_robot_m4l_t2.py`, `fi_robot_m4l_param.py`.
- Parameter baseline: `config/m4l/config_M4L_P1_release.yaml`, `config/m4l/config_M4L_T1_release.yaml`, `config/m4l/config_M4L_T2_release.yaml`; version in `pyproject.toml` (`4.4.97`).
- FSA dispatch and frame formats: `fourier-core/src/fourier_core/hardware/fi_hardware_import.py`, `fourier-core/src/fourier_core/hardware/fi/fsa/fi_fsa_protocol_fast.py`, `fourier-core/src/fourier_core/hardware/fi/fsa/fi_fsa_v3_0.py`.
- Actuator constants and grouping: `fourier-core/src/fourier_core/predefine/actuator/fi_actuator_fi_fsa_type.py`, `fourier-core/src/fourier_core/tool/pd_conversion.py`.
- Control-mode dispatch: `fourier-core/src/fourier_core/actuator/fi_actuator_fi_fsa_group.py`, `fourier-core/src/fourier_core/actuator/fi_actuator_fi_fsa.py`.
- Velocity feedforward: `src/fourier_grx/task/m4l/fi_task_m4l_rotary_joint_velocity_feedforward.py`, `fi_task_m4l_rotary_joint_pd_ff.py`, `fi_task_m4l_rotary_joint_position_ff.py`.
- Protection timeouts, heartbeat, and firmware check: see [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety); the firmware query is in `src/fourier_grx/robot/robot_real/fi_robot_real.py`.

## Related Pages

- [Joint Sequence](/fourier-grx-M4/docs/en/reference/joint_sequence)
- [Startup Configuration File](/fourier-grx-M4/docs/en/reference/config_file)
- [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection)
- [High-Damping Protection (Emergency Stop Response, M4LT2)](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping)
- [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation)
- [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters)
- [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety)
- [IO Board](/fourier-grx-M4/docs/en/ioboard)
