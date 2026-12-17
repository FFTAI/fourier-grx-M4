---
layout: default
title: Hardware System
nav_order: 1.5
has_children: true
has_toc: true
nav_exclude: true
---

# Hardware System

This section describes the hardware composition of the M4L series (P1 / T1 / T2), the assumptions the SDK makes about that hardware, and where those assumptions appear in code and configuration. It is intended for developers and field staff who need to confirm model differences, actuator protocols, training-parameter provenance, and the emergency-stop chain.

> ℹ️ The implementation baseline is `fourier-grx` **4.4.103** and `config/m4l/config_M4L_*_release.yaml`. Hardware specifications are governed by the specification sheet, drawings, and nameplate for the relevant model. This section is not a service manual and does not replace the robot manual.

## Scope

- Separate hardware specifications, code/configuration facts, design intent, and pending items so implementation values are not mistaken for hardware ratings.
- Cover only the three physical M4L models with the `Real` backend: P1, T1, and T2. `M4LZenoh` is not a physical model.
- Explain why the SDK is configured this way, which values must not be reused across models, and what must be checked on the robot.
- Do not provide disassembly, repair, harness-fabrication, or electrical-modification procedures; those belong in the service manual and robot manual.

## Applicable Models

| Name | `RobotName` | Backend | Nature |
|---|---|---|---|
| P1 | `M4LP1` | `Real` | Physical model |
| T1 | `M4LT1` | `Real` | Physical model |
| T2 | `M4LT2` | `Real` | Physical model |
| — | `M4LZenoh` | `Zenoh` | Backend/remote-client model, not a physical model |

`M4LZenoh` appears in client configurations such as `config_M4L_*_client.yaml`, uses `RobotZenoh` and `JointUnreal`, and does not connect directly to actuators. It does not correspond to a separate robot or actuator type; the client YAMLs set the same `robot.control_period` as the paired physical model (0.02/0.01/0.005 s for the P1/T1/T2 client configurations), but that is client configuration, not a separate hardware control period. Do not infer physical hardware from this name.

## Reading Paths

| Goal | Suggested order |
|---|---|
| Identify model and device differences for the first time | [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models) → [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation) |
| Compare one training task across models | [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters) → [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models) |
| On-site safety, emergency stop, and protection chain | [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety) → [IO Board](/fourier-grx-M4/docs/en/ioboard) |
| Replace an actuator or troubleshoot communication | [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation) → [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models) → [IO Board](/fourier-grx-M4/docs/en/ioboard) |
| Check actuator firmware/driver versions | [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation) → [Version Records](/fourier-grx-M4/docs/en/hardware/actuation/versions) |

## Quick Links

| Page | Question it answers | Evidence focus |
|---|---|---|
| [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models) | How do P1 / T1 / T2 differ in 8-joint layout, actuator types, FSA protocol, control period, expected firmware, emergency/timeout response, velocity-feedforward path, and IOBoard configuration? | Current implementation + configuration |
| [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation) | What are the actuator types, transmission conversions, FSA protocol and velocity feedforward, and observed version records? Which parameters have authoritative data, and which do not? | Current implementation + pending confirmation |
| [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters) | How does the same task differ across P1 / T1 / T2 in PD gains, gait frequency, feedforward, and availability? | Current implementation + design notes |
| [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety) | How are power, emergency stop, IOBoard, actuator timeout, and protection tasks connected? | Current implementation + specification + pending confirmation |
| [IO Board](/fourier-grx-M4/docs/en/ioboard) | What are the IOBoard pins, UDP API, battery indication, OTA, and firmware versions? | IO Board firmware and interface documentation |

[Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation) has four subpages: [Types and Models](/fourier-grx-M4/docs/en/hardware/actuation/types), [Transmission and Conversions](/fourier-grx-M4/docs/en/hardware/actuation/transmission), [Protocol and Velocity Feedforward](/fourier-grx-M4/docs/en/hardware/actuation/protocol), and [Version Records](/fourier-grx-M4/docs/en/hardware/actuation/versions). The table above lists only the section entry points.

IO Board remains at `docs/ioboard.md` with its subpages; it is not duplicated under `docs/hardware/`. This section only covers where it meets model configuration and the emergency-stop chain.

## Evidence Labels

This section uses four labels so readers can judge whether a statement can be used directly for selection, repair, or safety assessment.

| Label | Meaning | Rule of use |
|---|---|---|
| Specification | Manufacturer specification sheet, drawings, robot nameplate, or official manual | Used as a hardware parameter only when a specific document can be cited; otherwise the item is marked pending |
| Current implementation | `fourier-grx` 4.4.103 code and `config/m4l/*_release.yaml` | Describes what the SDK actually reads, sends, or checks; not a hardware limit |
| Design note | Design intent in code comments or task descriptions | Explains mechanisms and rationale; not automatically a hardware fact or a clinical conclusion |
| Pending confirmation | No authoritative source or no on-robot verification yet | Stated explicitly; never filled in with guesses, URDF values, or protection thresholds |

When using this section:

- URDF values and protection thresholds such as `joint_protect_effort` are software/model values. They must not be used to infer robot mass, rated torque, or peak torque.
- “Harmonic gait” is a task/gait-family name, not a harmonic reducer. A task named harmonic does not prove the transmission type.
- “Harmonic/planetary” groups in the actuator enum are code metadata, not confirmation of the reducer type or selection rationale. Use the hardware specification for that.
- Control periods, upload frequencies, and expected firmware versions are configuration facts. Whether a specific robot matches them must be checked from the startup log, board labels, and on-robot verification.

## Version and Scope

- Code version: `4.4.103` in `pyproject.toml`. The behavior described here is for that version; `4.4.103` is a software version, not a hardware version or model code.
- Configuration baseline: `config/m4l/config_M4L_P1_release.yaml`, `config_M4L_T1_release.yaml`, and `config_M4L_T2_release.yaml`. `debug`, `sdk`, `server`, and `offline` configurations may override control or communication parameters, so the matrix in this section does not automatically apply to them.
- Model scope: M4LP1, M4LT1, and M4LT2. Other robot families (such as GR3Mini and GRMini3) are out of scope.
- Hardware scope: only hardware facts relevant to SDK configuration, communication, protection, and task parameters. Structural strength, electrical design, harnesses, and repair procedures are out of scope.

## Related References

- [Joint Sequence](/fourier-grx-M4/docs/en/reference/joint_sequence): order, names, and address layout of the 8 joints.
- [Startup Configuration File](/fourier-grx-M4/docs/en/reference/config_file): `robot.control_period`, `fi_fsa`, `fi_ioboard`, and related settings.
- [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection): software protection for over-speed, position out of range, and actuator communication timeout.
- [High-Damping Protection (Emergency Stop Response, M4LT2)](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping): the T2 task that attempts to keep the rotary joints enabled and apply pure damping after an emergency stop; it is meaningful only while 38 V remains present and commands are deliverable.
- [IO Board](/fourier-grx-M4/docs/en/ioboard): IOBoard hardware, UDP API, battery indication, OTA, and firmware versions.
