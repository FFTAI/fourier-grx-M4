---
layout: default
title: Actuators and Transmission
parent: Hardware System
nav_order: 2
has_toc: true
nav_exclude: true
---

# Actuators and Transmission

* TOC
{:toc}

This page describes the actuator types, joint mapping, transmission conversion factors, and FSA velocity-feedforward path for the three M4L variants (M4LP1, M4LT1, M4LT2). It is for developers who check the implementation or diagnose transmission and effort issues. The implementation baseline is `fourier-grx` **4.4.98** source; this page is not a datasheet for the actuators, reducers, or the complete robot.

> ⚠️ Do not infer robot payload, rated torque, or peak torque from URDF mass/inertia, joint protection thresholds, or PD gains. These quantities are not interchangeable.

Evidence is labeled as follows:

| Category | How this page treats it |
|---|---|
| Hardware specification | Only data that the hardware team can verify; any value without datasheet support is labeled with its source and pending status |
| Code/configuration fact | Type constants, parameter arrays, protocol frame fields, and branches directly readable in the 4.4.98 source |
| Verifiable mechanism | Behavior confirmed by a code path or protocol format, such as how protection trips or whether a velocity feedforward value enters the frame |
| Pending hardware confirmation | Conflicting evidence in the repository, code comments without a datasheet, or design intent that needs confirmation. No definitive conclusion is drawn |

## Implementation Facts

### Joint Mapping and Actuator Types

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

`fi_fsa.version` is the protocol implementation selected by the SDK, not the actuator firmware version; T2 declares the FSA firmware separately in `expected_firmware_version`. Type constants only describe the type and protocol version issued by software; they are not evidence of reducer form, rated torque, or mechanical generation.

### Type Constant Groups and P1 Classification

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

The PD gain conversion table places the two P1 handler functions and dispatch branches under a `# Planetary actuator (v3)` heading, and the dispatch chain ends with an empty `# Harmonic actuator (v3)` subsection. At least one comment is stale or inaccurate, but the repository alone cannot show which one is current. This page therefore calls the P1 rotary/prismatic actuators "type 121/122" and does not label them harmonic or planetary.

### Reduction Ratios and Conversion Factors

"Reduction ratio" maps to several quantities in the code, each with a different purpose:

| Name | Definition | Purpose | Usable for torque/thrust conversion? |
|---|---|---|---|
| `joint_reduction_ratio` | Model parameter definition (base class) | Nominal values: rotary `28.8`, prismatic `80.0` in the base class; no runtime reader in this repository | No |
| `joint_kinematic_reduction_ratio` | Joint parameter definition, used by the joint control layer | Unit conversion between actuator position/velocity and joint position/velocity | No, kinematic only |
| `joint_kinetic_reduction_ratio` | Joint parameter definition, used by the joint control layer | Conversion between actuator effort and joint effort; currently `1.0` for all M4L joints | Currently a pass-through, no conversion |
| `reduction_ratio` (PD gain conversion) | PD gain conversion table | Converts pseudo PD gains into actuator position/velocity-loop gains | No, gain tuning only |

`joint_kinematic_reduction_ratio` differs across the three models because the FSA position units differ:

- v2 (P1, T1): rotary joints use `180/π` to convert the FSA actuator-end angle from degrees to radians. Prismatic joints use `360 / 0.003` to convert degrees to meters; `0.003 m` is the ball-screw lead given in the code comment.
- v3 (T2): rotary joints use `1.0` because the comment states that v3 outputs radians with the reduction ratio already applied. Prismatic joints use `2π / 0.003`, corresponding to a screw angle in radians.

These factors combine an angle-unit conversion with a screw lead. They are not the reducer ratio itself. `360 / 0.003 = 120000` has units of degrees per meter; it is not a 120000:1 reduction ratio.

The `reduction_ratio` values in the PD gain conversion table (`80` for `36_14_80Z`, `120` for `60_20_120B`, `50` for `36_11_50`) only participate in the pseudo-PD-to-position/velocity-gain formula. The P1 functions also carry a TODO saying actual motor parameters still need updating. The P1 parameter class does not override the base class `joint_reduction_ratio`, so the array remains `28.8` for rotary and `80.0` for prismatic; the repository has no runtime reader for this field. Neither `28.8 / 80.0` nor `120 / 50` can serve as the actual P1 reduction ratio or a hardware specification.

### Prismatic Joints

The P1 and T1 prismatic-joint parameter classes contain the same comment: the prismatic axis uses a harmonic actuator plus ball screw, with a very high ratio, very high friction, and a self-locking function, so the output force cannot be calculated accurately; the efficiency value is set only for convenient comparison, and the simulation-to-robot gap is large, so the code uses the actuator torque directly.

Prismatic-joint static thrust is often written as `F ≈ T × 2π / l × η`, where `T` is actuator output torque, `l` is screw lead, and `η` is combined transmission efficiency. The code comment gives a lead of `0.003 m` (3 mm), but the formula is commented out in the repository and is not used. It omits friction, preload, and efficiency losses in the reducer and screw; the difference between static and dynamic friction near self-locking; elastic deformation; the difference between the torque measurement point and the thrust application point; and temperature, lubrication, and wear effects. The result is only an estimate for an ideal rigid body with constant efficiency, not the joint's actual output force or rated thrust.

For all three M4L models, `joint_kinetic_reduction_ratio` is currently `1.0`, including the prismatic joints. The joint layer passes the actuator-reported effort through unchanged: it does not multiply by `2π / l` or apply efficiency.

- The prismatic-joint effort reported by software is in actuator-torque units, not a linear thrust in newtons.
- The prismatic entry `18.0` in `joint_protect_effort` is compared against this pass-through value; it cannot be read as an 18 N thrust limit.
- The parameter comment writes the unit as `Nm or N`, consistent with the absence of a torque-to-thrust conversion; the exact meaning is item 6 in the confirmation table.
- T2's `2π / 0.003` only changes the kinematic unit conversion; it does not change the effort pass-through.

The "harmonic actuator plus ball screw" wording is also affected by the classification conflict: the P1 `36_11_50` is placed in a planetary-actuator section in the PD gain conversion table, while the T1/T2 `36_14_80Z` is called a harmonic actuator in both the type enum and the PD gain conversion table, still only in comments. What can be confirmed is that the comment says this and the code passes effort through; the reducer classification and actual transmission efficiency of the prismatic axis are items 1 and 5 in the confirmation table.

### Protection Thresholds and Rated Torque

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

### FSA Frames and Velocity Feedforward

P1 and T1 use `v2_async`; T2 uses `v3_async`. The control loop uses fast frames by default (`ActuatorFIFSAGroup(..., use_fast=True)`); the table below covers fast frames only:

| Protocol and mode | Fields actually packed in the fast frame | Is velocity feedforward in the frame? | Result |
|---|---|---|---|
| v2 POSITION | Command word + position + `velocity_ff` + `current_ff` (`>Bfff`) | Yes | POSITION tasks with feedforward enabled can send `v_ff` |
| v2 PD | Command word + position (`>Bf`) | No; the code keeps a `velocity` argument but notes `TODO: add velocity to the command` | A PD task using this feedforward mixin computes velocity, but it is dropped during packing |
| v3 POSITION | `p_rad` + `v_ff_radps` + `t_ff_Nm` | Yes | POSITION tasks with feedforward enabled can send `v_ff` |
| v3 PD | `p_rad` + `v_radps` | Yes | A PD task using this feedforward mixin can send target velocity |

The third v3 POSITION field is named `t_ff_Nm` in the API while the caller passes `current_ff`; this page discusses only the velocity field and does not draw a conclusion about that field's firmware semantics. The v2 JSON `set_pd_control` interface contains a `velocity` field, but it is not on the current fast control path. Within the fast path, the difference is only in the PD frame: the v2 PD frame has no velocity field, while the v3 PD frame does. The v2 POSITION frame has always included `velocity_ff`.

At the task layer, `v_ff` is obtained by numerically differentiating the position target actually being sent, clipped by `joint_protect_velocity` (joints whose value is `numpy.inf` are not clipped), and written as the joint target velocity. In POSITION mode it is sent as the driver's velocity feedforward: v2 uses degrees per second, while v3 uses `v_ff_radps` (radians per second). In PD mode the task comment treats it as a feedforward torque equivalent after `kd` weighting.

- The task layer does compute and set a velocity target.
- The v2 PD fast frame cannot carry it, so PD feedforward in a P1/T1 task using this mixin is lost at protocol packing.
- The v3 PD fast frame can carry it, so a T2 task using this mixin can send the target velocity.
- This describes frame capability only; the firmware semantics and actual effect of `v_radps` are item 8 in the confirmation table, and this does not mean the v3 actuator has higher torque, speed, or control performance.

`algo_gait_ff_replica_time` affects host display only: it is `0.10 s` on P1/T1 and `0` on T2. Its comment says it advances the reference trajectory displayed by the host to improve visual timing alignment and does not modify the actual joint target; it is unrelated to actuator response time or mechanical lag.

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
