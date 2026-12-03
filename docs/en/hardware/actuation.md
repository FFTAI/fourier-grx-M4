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

This page describes the actuator types, joint mapping, and transmission concepts (reduction ratio, backdriving, reflected inertia) for the three M4L variants: M4LP1, M4LT1, and M4LT2. It uses `fourier-grx` **4.4.97** source as the implementation baseline. It is not a datasheet for the actuators, reducers, or the complete robot.

To keep implementation details separate from hardware specifications, this page labels evidence as follows:

| Category | How this page treats it |
|---|---|
| Hardware specification | Only data that the hardware team can verify; any value without datasheet support is labeled with its source and pending status |
| Code/configuration fact | Type constants, parameter arrays, protocol frame fields, and branches directly readable in the 4.4.97 source |
| Verifiable mechanism | Behavior confirmed by a code path or protocol format, such as how protection trips or whether a velocity feedforward value enters the frame |
| Pending hardware confirmation | Conflicting evidence in the repository, code comments without a datasheet, or design intent that needs confirmation. No definitive conclusion is drawn |

> ⚠️ This page does not infer robot payload, rated torque, or peak torque from URDF mass/inertia, joint protection thresholds, or PD gains. These quantities are not interchangeable.

This page also does not fill in design intent. Implementation choices mentioned in code comments are paraphrased only as written and are not expanded into selection rationale; motivations that need confirmation are listed in the checklist at the end.

## Actuator Types and Joint Mapping

An M4L robot has eight joint actuators. The joint sequence is:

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

| Model | `fi_fsa.version` | Rotary joints (0–3) | Prismatic joints (4–7) | Type source |
|---|---|---|---|---|
| M4LP1 | `v2_async` | `FSA_TYPE_60_20_120B` × 4 | `FSA_TYPE_36_11_50` × 4 | `fi_robot_m4l_p1.py` |
| M4LT1 | `v2_async` | `FSA_TYPE_8029E` × 4 | `FSA_TYPE_36_14_80Z` × 4 | Inherited `_init_actuator()` from `fi_robot_m4l.py` |
| M4LT2 | `v3_async` | `FSA_TYPE_8029E` × 4 | `FSA_TYPE_36_14_80Z` × 4 | Inherited `fi_robot_m4l.py`; parameter class states mechanical parameters match T1 |

The table only describes the type constants and protocol versions used by the software. It does not by itself prove the reducer type, rated torque, or mechanical generation. `fi_fsa.version` is the protocol implementation selected by the SDK, not the actuator firmware version; T2, for example, declares the FSA firmware version separately in `expected_firmware_version`. The T2 parameter class states that "mechanical parameters and algorithm tuning are identical to M4LT1"; this is a code-comment statement. P1 uses a different set of type constants.

## How the Type Constants Are Grouped, and Where the Evidence Conflicts

`ActuatorFIFSAType` is an `IntEnum` divided into groups by value range and comments:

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

The table lists enum definitions only. It does not mean that M4L uses these types, nor that `pd_conversion.py` covers every type. The v1/v2/v3 labels here are grouping labels in the enum comments; they are not `fi_fsa.version` protocol values and cannot be treated directly as robot mechanical generations.

The two types used by P1 fall exactly where the evidence conflicts:

| Type | Comment in `fi_actuator_fi_fsa_type.py` | Section heading in `pd_conversion.py` | Conclusion |
|---|---|---|---|
| `FSA_TYPE_60_20_120B` (121) | Harmonic actuator (v1 -> v2) | Planetary actuator (v3), with `TODO: update with actual motor parameters` | Classification pending; cannot be called harmonic or planetary |
| `FSA_TYPE_36_11_50` (122) | Harmonic actuator (v1 -> v2) | Planetary actuator (v3), with `TODO: update with actual motor parameters` | Classification pending; cannot be called harmonic or planetary |

In `pd_conversion.py`, the two P1 handler functions and dispatch branches are placed under a `# Planetary actuator (v3)` heading, while the dispatch chain ends with an empty `# Harmonic actuator (v3)` subsection. At least one of these comments is stale or inaccurate, but the repository alone cannot show which one. **On this page, the P1 rotary/prismatic actuators are called "type 121/122", not "harmonic actuator" or "planetary actuator".**

There is also a numerical difference that needs checking: `RobotM4LP1Param` does not override the base class `joint_reduction_ratio`, so the array remains `28.8` for rotary and `80.0` for prismatic. The P1 actuator type table, however, is `60_20_120B` (treated as `120` in `pd_conversion`) and `36_11_50` (treated as `50`). In this repository's Python source, `joint_reduction_ratio` has no runtime reader; it is only defined. Therefore:

- `28.8 / 80.0` cannot be treated as the actual P1 reduction ratio;
- `120 / 50` cannot be used to prove the mechanical reduction ratio either;
- neither pair is currently a P1 hardware specification.

## Reduction Ratio, Kinematic Conversion, and Effort Conversion

"Reduction ratio" maps to more than one quantity in the code. They serve different purposes and must not be conflated:

| Name | Code location | Purpose | Usable for torque/thrust conversion? |
|---|---|---|---|
| `joint_reduction_ratio` | `fi_robot_m4l_param.py` | Nominal values: rotary `28.8`, prismatic `80.0` in the base class; no runtime reader in this repository | No |
| `joint_kinematic_reduction_ratio` | Joint parameter passed to `fi_joint_base.py` | Unit conversion between actuator position/velocity and joint position/velocity | No, kinematic only |
| `joint_kinetic_reduction_ratio` | Joint parameter passed to `fi_joint_base.py` | Conversion between actuator effort and joint effort; currently `1.0` for all M4L joints | Currently a pass-through, no conversion |
| `reduction_ratio` in `pd_conversion` | `tool/pd_conversion.py` | Converts pseudo PD gains into actuator position/velocity-loop gains | No, gain tuning only |

### The Kinematic Factor Is Not the Reducer Nameplate

`joint_kinematic_reduction_ratio` differs across the three models because the FSA position units differ:

- On v2 (P1, T1), rotary joints use `180/π` to convert the FSA actuator-end angle from degrees to radians. Prismatic joints use `360 / 0.003` to convert degrees to meters; `0.003 m` is the ball-screw lead given in the code comment.
- On v3 (T2), rotary joints use `1.0` because the code comment states that v3 already outputs radians with the reduction ratio applied. Prismatic joints use `2π / 0.003`, corresponding to a screw angle expressed in radians.

These factors combine an **angle-unit conversion** with a **screw lead**. They are **not the reducer ratio itself**. For example, `360 / 0.003 = 120000` has units of degrees per meter; it is not a 120000:1 reduction ratio.

The `reduction_ratio` values in `pd_conversion.py` (such as `80` for `36_14_80Z`, `120` for `60_20_120B`, and `50` for `36_11_50`) only participate in the pseudo-PD-to-position/velocity-gain formula. The P1 functions also carry a TODO saying the actual motor parameters still need updating. These numbers are therefore not even confirmed motor-plus-reducer parameters, let alone a basis for load or torque calculations.

### Backdriving and Self-Locking

Backdriving means the load drives the actuator backward from the output side. It depends on the reducer type, ratio, friction, preload, and load direction; no single ratio determines it. A high reduction ratio usually makes backdriving harder, but "hard to backdrive" is not the same as "self-locking".

Self-locking is a system-level result: under a given load, friction, and mounting orientation, the output cannot drive the input backward. The current repository has only code comments in the prismatic-joint parameter class claiming that the mechanism "has a self-locking function". They give no self-locking torque, holding force, or test condition. Therefore:

- "Self-locking" cannot be treated as a hardware specification for every variant and every pose;
- it cannot be used to infer holding force or rated load;
- backdriving is also not the same as backlash. Backlash is lost motion in the transmission, not reverse-drive capability.

Whether a ball screw is self-locking depends on lead angle, friction coefficient, preload, and load direction. The name "ball screw" alone is not enough. Harmonic and planetary reducers also vary in backdrive behavior with design and number of stages; the category name cannot replace a measurement.

### Reflected Inertia

Reflected inertia is the motor-side inertia referred to the load side. For an ideal rigid transmission:

```text
J_ref ≈ J_motor × N²
```

where `N` is the transmission ratio. A high ratio magnifies rotor inertia by the square of the ratio at the output, so the inertia felt at the output can be much larger than the load inertia alone. A real system also includes reducer, screw, and load inertia, and is affected by efficiency, compliance, and friction.

The current repository gives no motor inertia, reducer inertia, or reflected inertia for any model. Link mass and inertia in the URDF describe link dynamics; they are not a substitute for actuator reflected inertia and cannot be used to infer actuator specifications.

## Harmonic and Planetary Reducers

These are different mechanical transmission types:

| Item | Harmonic reducer | Planetary reducer |
|---|---|---|
| Basic structure | Flexspline, circular spline, wave generator | Sun gear, planet gears, ring gear |
| Single-stage ratio | Usually can be high | Usually lower per stage; multiple stages can increase it |
| Backlash and backdrive | Depends on flexspline, preload, and load; backlash is often small | Depends on gear machining, preload, and number of stages |
| Common concerns | Flexspline fatigue, starting friction, torsional stiffness | Stages, backlash, efficiency, axial size |

The table is a general concept, not a measured comparison for any model. The repository can confirm only the comment groups on the type constants and the function section headings in `pd_conversion.py`; these give contradictory classifications for the two P1 types. This page therefore does not describe any P1, T1, or T2 reducer as a "confirmed harmonic/planetary configuration", and does not state a selection rationale. Confirmation requires the hardware team's BOM, reducer model, and datasheet.

Also note the distinction: a **harmonic reducer** is a mechanical transmission component; **harmonic gait** in this documentation refers to a gait trajectory fitted with Fourier series. They are unrelated.

## Prismatic Joints: Limits of the Code-Comment "Harmonic Actuator Plus Ball Screw" Conversion

The prismatic-joint parameter classes for P1 and T1 contain the same code comment:

> Because a harmonic actuator plus ball-screw transmission is used, the ratio is extremely high, friction is very large, and the mechanism has a self-locking function, the output-force calculation is inaccurate. Therefore, the transmission-efficiency value here was set by guesswork, only for convenient comparison; it cannot solve for the actual output force. There is a large gap between simulation and the real robot, and they cannot be made consistent. For convenience of real-robot development, the actuator torque value is used directly.

This comment appears in the P1 and T1 parameter classes in `src/fourier_grx/robot/m4l/fi_robot_m4l_param.py`. It is an **implementation note from the code author**, not a tested hardware specification: the comment itself says the efficiency value is assumed and the output force cannot be derived from it.

### Why the Formula Cannot Be Used Directly

A ball screw converts screw rotation into linear motion of the nut or push rod. The lead `l` is the linear travel per screw revolution. Balls roll between the screw and nut, so friction is usually lower than in a sliding screw; however, preload, lubrication, load, and mounting direction all affect efficiency, so the structural name alone cannot determine self-locking or thrust.

The static thrust of a prismatic joint is often written as:

```text
F ≈ T × 2π / l × η
```

where `T` is actuator output torque, `l` is the screw lead, and `η` is the combined transmission efficiency. The code comment gives a lead of `0.003 m` (3 mm), but the formula is commented out in the repository and is not used. The ideal formula omits at least:

- friction, preload, and efficiency losses in the reducer and ball screw of the described transmission;
- the large difference between static and dynamic friction near self-locking;
- elastic deformation of the screw, nut, and joint structure;
- the difference between the actuator torque measurement point and the linear thrust application point;
- efficiency changes from temperature, lubrication, and wear.

Even with `T` and `l`, the result is only an estimate for an ideal rigid body with constant efficiency. It is not the joint's actual output force or rated thrust.

### What the Code Actually Does

For all three M4L models, `joint_kinetic_reduction_ratio` is currently `1.0`, including the prismatic joints. The joint layer therefore passes the actuator-reported effort through unchanged: it does not multiply by `2π / l` and does not apply efficiency.

- The prismatic-joint effort reported by software remains a value in actuator-torque units, not a linear thrust in newtons.
- The prismatic entry `18.0` in `joint_protect_effort` is compared against this pass-through value; it cannot be read as an "18 N thrust limit".
- The parameter comment writes the unit as `Nm or N`, consistent with the implementation not having completed a torque-to-thrust conversion. The exact meaning needs hardware confirmation.
- T2's `2π / 0.003` only changes the kinematic unit conversion; it does not change the effort pass-through.

The "harmonic actuator plus ball screw" wording in this comment is also affected by the type-classification conflict described above: the comment calls it a harmonic actuator, but the P1 `36_11_50` type constant is placed in a planetary-actuator section in another file. For T1/T2, `36_14_80Z` is called a harmonic actuator in both the enum and `pd_conversion.py`, but that agreement is still only comments, not a datasheet. **What can be confirmed is that the comment says this and that the code passes effort through; what cannot be confirmed is the reducer classification and actual transmission efficiency of the prismatic axis.**

## Rated Torque, Peak Torque, and Protection Thresholds

These three concepts are not interchangeable:

- **Rated torque**: the torque allowed for continuous output under specified duty, temperature, and life conditions, defined by the actuator or reducer datasheet.
- **Peak torque**: a higher short-duration output, usually limited by duration and thermal conditions, also defined by the datasheet.
- **Protection threshold**: a software limit that triggers a safety stop when measured effort exceeds it. It is a safety-policy parameter, not an actuator-capability parameter.

The values directly visible in the current source are:

| Value | Source | Meaning | Usable as a specification? |
|---|---|---|---|
| `140.0` (rotary × 4) | `joint_protect_effort` | Over-effort protection threshold | No |
| `18.0` (prismatic × 4) | `joint_protect_effort` | Over-effort protection threshold; unit comment is `Nm or N` | No |
| `5.8 Nm` (36-14-80Z; T1 record, T2 stated mechanically identical) | T1 parameter-class docstring | Rated torque recorded in a code comment, also described as "approximately 5 Nm" | **Code comment, not a datasheet** |
| `about 5 A`, `about 1 A`, `about 1 Nm` | Same T1 docstring | Current limit and no-load observations | Code comment, not a datasheet |

The `5.8 Nm` record appears only in the `RobotM4LT1Param` class docstring and is explicitly tied to the `36-14-80Z` leg-length actuator. It gives no test conditions, continuous/peak definition, temperature rise, or life information, and does not say whether it applies to T2 or P1. The T2 parameter class states that mechanical parameters match T1, but that is a code comment, not independent hardware confirmation. P1 uses a different type and cannot inherit this value.

The protection logic itself is verifiable: the controller compares `abs(joint_group_measured_effort[i])` with `joint_protect_effort[i]` for each joint. If the value stays above the threshold for `joint_protection_debounce_period` (0.1 s), it sets the overload flag and switches to `TASK_SERVO_OFF`. This is a "trip after sustained exceedance" safety policy, not a measurement of rated or peak torque. `140.0` cannot be used to infer robot or actuator peak torque, and `18.0` cannot be used to infer rated prismatic thrust. Velocity and position protection are covered separately in [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection); the full power, emergency-stop, and IO Board chain is covered in [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety) and [IO Board](/fourier-grx-M4/docs/en/ioboard).

Other torque values, including the rated torque, peak torque, and maximum current of `8029E`, `60_20_120B`, and `36_11_50`, have no verifiable specification record in the repository and are pending hardware-team confirmation.

## FSA Protocol Versions and Velocity Feedforward

The three robots use two FSA communication protocols: P1 and T1 use `v2_async`, T2 uses `v3_async`. The control loop uses fast frames by default (`ActuatorFIFSAGroup(..., use_fast=True)`). The fast-frame fields for position and velocity feedforward are not the same:

| Protocol and mode | Fields actually packed in the fast frame | Is velocity feedforward in the frame? | Result |
|---|---|---|---|
| v2 POSITION | Command word + position + `velocity_ff` + `current_ff` (`>Bfff`) | Yes | POSITION tasks with feedforward enabled can send `v_ff` |
| v2 PD | Command word + position (`>Bf`) | No; the code keeps a `velocity` argument but notes `TODO: add velocity to the command` | A PD task using this feedforward mixin computes velocity, but it is dropped during packing |
| v3 POSITION | `p_rad` + `v_ff_radps` + `t_ff_Nm` | Yes | POSITION tasks with feedforward enabled can send `v_ff` |
| v3 PD | `p_rad` + `v_radps` | Yes | A PD task using this feedforward mixin can send target velocity |

The third v3 POSITION field is named `t_ff_Nm` in the API, while the caller passes `current_ff`. This page discusses only the velocity field and does not draw a conclusion about the firmware semantics of that field.

The conclusion above applies to the fast frames used by the M4L control loop. The v2 JSON `set_pd_control` interface definition does contain a `velocity` field, but it is not on the current fast control path; this does not mean PD feedforward is effective in actual P1/T1 control.

Within the fast path, the difference is only in the PD frame: the v2 PD fast frame has no velocity field, while the v3 PD fast frame does. The v2 POSITION frame has always included `velocity_ff`, so it is incorrect to summarize this as "P1/T1 have no velocity feedforward".

At the task layer, `v_ff` is obtained by numerically differentiating the position target actually being sent, clipped by `joint_protect_velocity` (joints whose value is `numpy.inf` are not clipped), and written as the joint target velocity. In POSITION mode it is sent as the driver's velocity feedforward: v2 uses degrees per second, while v3 uses `v_ff_radps` (radians per second). In PD mode the task comment treats it as a feedforward torque equivalent after `kd` weighting. The distinction is:

- **The task layer does compute and set a velocity target.**
- **The v2 PD fast frame cannot carry it**, so PD feedforward in a P1/T1 task using this mixin is lost at protocol packing.
- **The v3 PD fast frame can carry it**, so a T2 task using this mixin can send the target velocity.
- This describes frame capability only; the firmware semantics and actual effect of `v_radps` remain pending, and it does not mean the v3 actuator has higher torque, speed, or control performance.

`algo_gait_ff_replica_time` is not a hardware-latency parameter either. It is `0.10 s` on P1/T1 and `0` on T2. Its comment explicitly says it only advances the reference trajectory displayed by the host to improve visual timing alignment and **does not modify the actual joint target**. It must not be interpreted as actuator response time or mechanical lag.

## Glossary

| Term | Meaning in this project | Do not confuse with |
|---|---|---|
| Harmonic reducer | A mechanical reduction mechanism made of a flexspline, circular spline, and wave generator | Harmonic gait. The latter is a gait trajectory fitted with Fourier series, used in task names and the gait editor |
| Protocol version | `fi_fsa.version` values `v2_async` / `v3_async`, which select the communication frame format | Mechanical generation. T1/T2 mechanical parameters are described as identical in a code comment, and P1 also uses the v2 protocol |
| Protection threshold | Software stop limits such as `joint_protect_effort` | Rated or peak torque. A threshold is a safety policy, not datasheet data |
| Reduction ratio | The input/output speed or torque ratio of a transmission | Kinematic conversion factor. The latter also includes degree/radian and screw-lead unit information |
| Backdriving | The load driving the actuator backward | Self-locking. Self-locking is a system behavior under specific load and friction conditions, not an inevitable property of every high-ratio mechanism |
| Reflected inertia | Motor-side inertia referred to the output, scaled by the square of the transmission ratio | Link inertia in the URDF. The latter is a link-dynamics parameter |

## Items for Hardware-Team Confirmation

The following questions cannot be answered from the current repository alone. The hardware team should confirm them per model:

1. **Mechanical classification of P1 types 121/122**: Are `60_20_120B` and `36_11_50` harmonic or planetary reducers? Which comment is current: the one in `fi_actuator_fi_fsa_type.py` or the one in `pd_conversion.py`?
2. **Actual P1 reduction ratios**: Are `120` and `50` in `pd_conversion.py` the mechanical reduction ratios? Is the inherited `28.8 / 80.0` in `RobotM4LP1Param` only a legacy field?
3. **Rated and peak torque**: continuous/peak torque, maximum speed, rated current, and test conditions for `8029E`, `36_14_80Z`, `60_20_120B`, and `36_11_50`.
4. **Scope of the `5.8 Nm` comment**: Does it apply only to the T1 `36-14-80Z`? Is T2 identical? Is there a corresponding record for the P1 `36_11_50`?
5. **Prismatic-joint construction**: Does every model use a "harmonic actuator + ball screw"? Is the screw lead 3 mm? What are the reducer and screw efficiency, preload, self-locking condition, and holding force?
6. **Units of prismatic-joint effort**: Does the `18.0` in `joint_protect_effort` compare actuator torque (Nm) or linear thrust (N)? Is the current `joint_kinetic_reduction_ratio = 1.0` pass-through intentional?
7. **Reflected inertia and backlash**: motor inertia, reducer inertia, reflected inertia, backlash, and torsional stiffness for each joint. Is the URDF an authoritative source for these parameters?
8. **Firmware semantics of the v3 PD velocity field**: In `SetPDPositionVelocityNoAck(p_rad, v_radps)`, is `v_radps` a target velocity or a feedforward velocity? Does the firmware form a feedforward torque as `kd × v`?
9. **T1/T2 mechanical identity**: Has the T2 parameter-class comment "mechanical parameters identical to M4LT1" been confirmed by hardware? What is the mechanical difference list between P1 and the other two?
