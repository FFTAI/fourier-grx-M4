---
layout: default
title: Actuators and Transmission
parent: Hardware System
nav_order: 2
has_children: true
has_toc: true
nav_exclude: true
---

# Actuators and Transmission

* TOC
{:toc}

This section describes the actuator types, joint mapping, transmission conversion factors, FSA protocol and velocity-feedforward path for the three M4L variants (M4LP1, M4LT1, M4LT2), and records the observed version baselines. The implementation baseline is `fourier-grx` **4.4.103** source; this section is not a datasheet for the actuators, reducers, or the complete robot.

> ⚠️ Do not infer robot payload, rated torque, or peak torque from URDF mass/inertia, joint protection thresholds, or PD gains. These quantities are not interchangeable.

## Subpages

| Page | Question it answers |
|---|---|
| [Types and Models](/fourier-grx-M4/docs/en/hardware/actuation/types) | Which actuator type does each of the eight joints use? What are the type constants, the P1 classification conflict, and the protection-threshold boundary for P1/T1/T2? |
| [Transmission and Conversions](/fourier-grx-M4/docs/en/hardware/actuation/transmission) | What do the different "reduction ratio" values in code mean? How are actuator position/velocity converted to joint units? Why can prismatic-joint effort not be read as thrust? |
| [Protocol and Velocity Feedforward](/fourier-grx-M4/docs/en/hardware/actuation/protocol) | How do the v2/v3 fast-frame fields differ? In which modes can velocity feedforward reach the actuator? |
| [Version Records](/fourier-grx-M4/docs/en/hardware/actuation/versions) | What firmware and driver versions are installed? How are the P1/T1 and T2 baselines grouped? How are they queried? |

## Model and Actuator Overview

| Model | `fi_fsa.version` | Rotary actuators (0–3) | Prismatic actuators (4–7) |
|---|---|---|---|
| M4LP1 | `v2_async` | `FSA_TYPE_60_20_120B` × 4 | `FSA_TYPE_36_11_50` × 4 |
| M4LT1 | `v2_async` | `FSA_TYPE_8029E` × 4 | `FSA_TYPE_36_14_80Z` × 4 |
| M4LT2 | `v3_async` | `FSA_TYPE_8029E` × 4 | `FSA_TYPE_36_14_80Z` × 4 |

The type constants are code facts; classification conflicts, rating boundaries, and item-by-item pending questions are in [Types and Models](/fourier-grx-M4/docs/en/hardware/actuation/types) and [Items for Hardware-Team Confirmation](#items-for-hardware-team-confirmation). Observed firmware and driver versions are in [Version Records](/fourier-grx-M4/docs/en/hardware/actuation/versions).

## Evidence Labels

| Category | How this section treats it |
|---|---|
| Hardware specification | Only data that the hardware team can verify; any value without datasheet support is labeled with its source and pending status |
| Code/configuration fact | Type constants, parameter arrays, protocol frame fields, and branches directly readable in the 4.4.103 source |
| Verifiable mechanism | Behavior confirmed by a code path or protocol format, such as how protection trips or whether a velocity feedforward value enters the frame |
| Pending hardware confirmation | Conflicting evidence in the repository, code comments without a datasheet, or design intent that needs confirmation. No definitive conclusion is drawn |

## Items for Hardware-Team Confirmation

| # | Item | Current evidence and what is needed |
|---|---|---|
| 1 | Mechanical classification of P1 types 121/122 | The enum comment says harmonic actuator (v1 -> v2), while the PD gain conversion table places them under "planetary actuator (v3)" with a TODO; the BOM, reducer model, and datasheet are needed to determine which is current |
| 2 | Actual P1 reduction ratios | `28.8 / 80.0` is inherited from the base class and has no runtime reader; `120 / 50` are only gain-conversion factors in the PD gain conversion table; mechanical drawings or a datasheet are needed |
| 3 | Rated/peak torque and current | The repository has no record of continuous/peak torque, maximum speed, rated current, or test conditions for `8029E`, `36_14_80Z`, `60_20_120B`, or `36_11_50` |
| 4 | Scope of the `5.8 Nm` comment | It appears only in the T1 `36-14-80Z` class description; confirm whether T2 is identical and whether P1 `36_11_50` has a corresponding record |
| 5 | Prismatic-joint construction | The comment says "harmonic actuator + ball screw", and the 3 mm lead also comes only from the comment; reducer and screw efficiency, preload, self-locking condition, and holding force need a datasheet or measurement |
| 6 | Units of prismatic-joint effort | Does the `18.0` in `joint_protect_effort` compare actuator torque (Nm) or linear thrust (N), and is the `joint_kinetic_reduction_ratio = 1.0` pass-through intentional? |
| 7 | Reflected inertia and backlash | The repository has no motor inertia, reducer inertia, reflected inertia, backlash, or torsional stiffness for any joint; confirm whether the URDF can be an authoritative source |
| 8 | Firmware semantics of the v3 PD velocity field | In `SetPDPositionVelocityNoAck(p_rad, v_radps)`, is `v_radps` a target velocity or a feedforward velocity, and does the firmware form a feedforward torque as `kd × v`? |
| 9 | T1/T2 mechanical identity | Has the T2 parameter-class comment "mechanical parameters identical to T1" been confirmed by hardware, and what is the mechanical difference list between P1 and T1/T2? |

> ℹ️ Subpages reference items in this table by number; this table is authoritative. When adding or revising an item, check the subpages that cite it.

## Glossary

| Term | Meaning in this project | Do not confuse with |
|---|---|---|
| Harmonic reducer | A mechanical reduction mechanism made of a flexspline, circular spline, and wave generator; single-stage ratios are usually high and backlash is usually small; concerns include flexspline fatigue, starting friction, and torsional stiffness | Harmonic gait. The latter is a gait trajectory fitted with Fourier series, used in task names and the gait editor |
| Planetary reducer | A mechanical reduction mechanism made of a sun gear, planet gears, and ring gear; single-stage ratios are usually lower and can be increased with multiple stages; concerns include stages, backlash, efficiency, and axial size | Harmonic reducer. These are different transmission forms; the P1 classification is item 1 in the confirmation table |
| Protocol version | `fi_fsa.version` values `v2_async` / `v3_async`, which select the communication frame format | Mechanical generation. T1/T2 mechanical parameters are described as identical in a code comment, and P1 also uses the v2 protocol |
| Protection threshold | Software stop limits such as `joint_protect_effort` | Rated or peak torque. A threshold is a safety policy, not datasheet data |
| Reduction ratio | The input/output speed or torque ratio of a transmission | Kinematic conversion factor. The latter also includes degree/radian and screw-lead unit information |
| Backdriving | The load driving the actuator backward from the output side; depends on reducer type, ratio, friction, preload, and load direction, and a high ratio usually makes it harder | Self-locking, and also not backlash (lost motion or position hysteresis) |
| Self-locking | A system behavior in which the output cannot drive the input backward under a given load, friction, and mounting orientation; whether a ball screw self-locks depends on lead angle, friction coefficient, preload, and load direction | A hardware specification for every variant and pose; the prismatic comment claims self-locking but gives no holding force, self-locking torque, or test condition |
| Reflected inertia | Motor-side inertia referred to the output; for an ideal rigid transmission, `J_ref ≈ J_motor × N²`; the repository gives no motor, reducer, or reflected-inertia data for any model | Link mass and inertia in the URDF; these describe link dynamics and are not a substitute for actuator reflected inertia |

## Related Pages

- [Joint Sequence](/fourier-grx-M4/docs/en/reference/joint_sequence)
- [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models)
- [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters)
- [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection)
- [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety)
- [IO Board](/fourier-grx-M4/docs/en/ioboard)
