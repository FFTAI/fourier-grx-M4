---
layout: default
title: Types and Models
parent: Actuators and Transmission
nav_order: 1
has_toc: true
nav_exclude: true
---

# Types and Models

* TOC
{:toc}

This page describes the eight-joint mapping, actuator type constants, and P1 type classification for the three M4L variants, and draws the boundary between protection thresholds and rated torque. The implementation baseline is `fourier-grx` **4.4.100** source; this page is not a datasheet for the actuators, reducers, or the complete robot.

> ⚠️ Do not infer robot payload, rated torque, or peak torque from URDF mass/inertia, joint protection thresholds, or PD gains. These quantities are not interchangeable.

## Joint Mapping and Actuator Types

An M4L robot has eight joint actuators:

| Index | Joint name | Type | Description |
|---|---|---|---|
| 0 | `left_hip_pitch_joint` | Rotary | Left hip pitch |
| 1 | `left_knee_pitch_joint` | Rotary | Left knee pitch |
| 2 | `right_hip_pitch_joint` | Rotary | Right hip pitch |
| 3 | `right_knee_pitch_joint` | Rotary | Right knee pitch |
| 4 | `left_thigh_length_joint` | Prismatic | Left thigh length |
| 5 | `left_shank_length_joint` | Prismatic | Left shank length |
| 6 | `right_thigh_length_joint` | Prismatic | Right thigh length |
| 7 | `right_shank_length_joint` | Prismatic | Right shank length |

For the joint index, name, and URDF mapping, see [Joint Sequence](/fourier-grx-M4/docs/en/reference/joint_sequence). For dimensions, mass, and joint ranges by model, see [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models). For model differences in training-task PD tiers and control periods, see [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters). The code calls joints 4–7 `prismatic`; mechanically they are the leg-length adjustment axes.

The actuator type constants differ by model:

| Model | `fi_fsa.version` | Rotary joints (0–3) | Prismatic joints (4–7) |
|---|---|---|---|
| M4LP1 | `v2_async` | `FSA_TYPE_60_20_120B` × 4 | `FSA_TYPE_36_11_50` × 4 |
| M4LT1 | `v2_async` | `FSA_TYPE_8029E` × 4 | `FSA_TYPE_36_14_80Z` × 4 |
| M4LT2 | `v3_async` | `FSA_TYPE_8029E` × 4 | `FSA_TYPE_36_14_80Z` × 4 |

P1 defines this type set in its own model parameters; T1 and T2 reuse the common M4L actuator initialization, and the T2 parameter class additionally states that its mechanical parameters match T1.

`fi_fsa.version` is the protocol implementation selected by the SDK, not the actuator firmware version; T2 declares the FSA firmware separately in `expected_firmware_version`. Type constants only describe the type and protocol version issued by software; they are not evidence of reducer form, rated torque, or mechanical generation. Observed firmware and driver versions are in [Version Records](/fourier-grx-M4/docs/en/hardware/actuation/versions).

## Type Constant Groups and P1 Classification

The actuator type enum is an `IntEnum` divided into groups by value range and comments:

| Values | Comment group in the enum | Representative types |
|---|---|---|
| 101–106 | Harmonic actuator (v1) | `802030`, `802029`, `601750`, etc. |
| 111–113 | Planetary actuator (v1) | `1307E`, `13014E`, `36B36E` |
| 121–122 | Harmonic actuator (v1 -> v2) | `60_20_120B`, `36_11_50` |
| 201–203 | Harmonic actuator (v2) | `601780Z`, `45_17_80Z`, `36_14_80Z` |
| 211–215 | Planetary actuator (v2) | `10043E`, `8029E`, `8010E`, etc. |
| 221–222 | Planetary actuator (v2.5) | `10020E`, `6029E` |
| 301–304 | Planetary actuator (v3) | `100_20_20E_B`, etc. |
| 311 | Harmonic actuator (v3) | `601750Z` |

The table lists enum definitions only; which types M4L actually uses, and whether the PD gain conversion table covers every type, must be checked in the implementation. The v1/v2/v3 labels are grouping labels in the enum comments and are unrelated to `fi_fsa.version` protocol values or robot mechanical generations.

The two types used by P1 fall where the comments conflict:

| Type | Comment in the type enum | Section heading in the PD gain conversion table | Conclusion |
|---|---|---|---|
| `FSA_TYPE_60_20_120B` (121) | Harmonic actuator (v1 -> v2) | Planetary actuator (v3), with `TODO: update with actual motor parameters` | Classification pending; cannot be called harmonic or planetary |
| `FSA_TYPE_36_11_50` (122) | Harmonic actuator (v1 -> v2) | Planetary actuator (v3), with `TODO: update with actual motor parameters` | Classification pending; cannot be called harmonic or planetary |

The PD gain conversion table places the two P1 handler functions and dispatch branches under a `# Planetary actuator (v3)` heading, and the dispatch chain ends with an empty `# Harmonic actuator (v3)` subsection. At least one comment is stale or inaccurate, but the repository alone cannot show which one is current. This page therefore calls the P1 rotary/prismatic actuators "type 121/122" and does not label them harmonic or planetary. Evidence needed to resolve this is item 1 in [Items for Hardware-Team Confirmation](/fourier-grx-M4/docs/en/hardware/actuation#items-for-hardware-team-confirmation).

## Protection Thresholds and Rated Torque

These three concepts have different definitions:

| Concept | Definition | Role |
|---|---|---|
| Rated torque | Torque allowed for continuous output under specified duty, temperature, and life conditions; defined by the actuator or reducer datasheet | Capability parameter |
| Peak torque | Higher short-duration output, usually limited by duration and thermal conditions; defined by the datasheet | Capability parameter |
| Protection threshold | Software limit that triggers a safety stop when measured effort exceeds it | Safety-policy parameter |

Values directly visible in the current implementation:

| Value | Source | Meaning | Usable as a specification? |
|---|---|---|---|
| `140.0` (rotary × 4) | `joint_protect_effort` | Over-effort protection threshold | No |
| `18.0` (prismatic × 4) | `joint_protect_effort` | Over-effort protection threshold; unit comment is `Nm or N` | No |
| `5.8 Nm` (36-14-80Z; T1 record, T2 stated mechanically identical) | T1 parameter-class description | Rated torque recorded in a code comment, also described as "approximately 5 Nm" | **Code comment, not a datasheet** |
| `about 5 A`, `about 1 A`, `about 1 Nm` | Same T1 description | Current limit and no-load observations | Code comment, not a datasheet |

The `5.8 Nm` record appears only in the T1 parameter-class description and corresponds to the `36-14-80Z` leg-length actuator. It gives no test conditions, continuous/peak definition, temperature rise, or life information, and does not state whether it applies to T2 or P1; the T2 "mechanically identical" statement is a code comment, and P1 uses a different type, so the value cannot be carried over.

The controller compares `abs(joint_group_measured_effort[i])` with `joint_protect_effort[i]` for each joint. If the value stays above the threshold for `joint_protection_debounce_period` (0.1 s), it sets the overload flag and switches to `TASK_SERVO_OFF`. This is a "trip after sustained exceedance" safety policy, not a measurement of rated or peak torque; none of the thresholds in the table can be used to infer robot or actuator capability parameters. Velocity and position protection are covered in [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection); the power, emergency-stop, and IO Board chain is covered in [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety) and [IO Board](/fourier-grx-M4/docs/en/ioboard).

## Related Pages

- [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation)
- [Items for Hardware-Team Confirmation](/fourier-grx-M4/docs/en/hardware/actuation#items-for-hardware-team-confirmation)
- [Transmission and Conversions](/fourier-grx-M4/docs/en/hardware/actuation/transmission)
- [Protocol and Velocity Feedforward](/fourier-grx-M4/docs/en/hardware/actuation/protocol)
- [Version Records](/fourier-grx-M4/docs/en/hardware/actuation/versions)
- [Joint Sequence](/fourier-grx-M4/docs/en/reference/joint_sequence)
- [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models)
