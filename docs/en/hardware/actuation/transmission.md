---
layout: default
title: Transmission and Conversions
parent: Actuators and Transmission
nav_order: 2
has_toc: true
nav_exclude: true
---

# Transmission and Conversions

* TOC
{:toc}

This page explains the different "reduction ratio" quantities in code, the conversion from actuator position/velocity to joint units, and the effort pass-through boundary for prismatic joints. The implementation baseline is `fourier-grx` **4.4.101** source; this page is not a datasheet for the actuators, reducers, or the complete robot.

> ⚠️ The conversion factors on this page are for kinematics or gain tuning only. They must not be used to infer reducer ratio, rated torque, or robot thrust.

## Reduction Ratios and Conversion Factors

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

The `reduction_ratio` values in the PD gain conversion table (`80` for `36_14_80Z`, `120` for `60_20_120B`, `50` for `36_11_50`) only participate in the pseudo-PD-to-position/velocity-gain formula. The P1 functions also carry a TODO saying actual motor parameters still need updating. The P1 parameter class does not override the base class `joint_reduction_ratio`, so the array remains `28.8` for rotary and `80.0` for prismatic; the repository has no runtime reader for this field. Neither `28.8 / 80.0` nor `120 / 50` can serve as the actual P1 reduction ratio or a hardware specification. Evidence needed to resolve this is item 2 in [Items for Hardware-Team Confirmation](/fourier-grx-M4/docs/en/hardware/actuation#items-for-hardware-team-confirmation).

## Prismatic Joints

The P1 and T1 prismatic-joint parameter classes contain the same comment: the prismatic axis uses a harmonic actuator plus ball screw, with a very high ratio, very high friction, and a self-locking function, so the output force cannot be calculated accurately; the efficiency value is set only for convenient comparison, and the simulation-to-robot gap is large, so the code uses the actuator torque directly.

Prismatic-joint static thrust is often written as `F ≈ T × 2π / l × η`, where `T` is actuator output torque, `l` is screw lead, and `η` is combined transmission efficiency. The code comment gives a lead of `0.003 m` (3 mm), but the formula is commented out in the repository and is not used. It omits friction, preload, and efficiency losses in the reducer and screw; the difference between static and dynamic friction near self-locking; elastic deformation; the difference between the torque measurement point and the thrust application point; and temperature, lubrication, and wear effects. The result is only an estimate for an ideal rigid body with constant efficiency, not the joint's actual output force or rated thrust.

For all three M4L models, `joint_kinetic_reduction_ratio` is currently `1.0`, including the prismatic joints. The joint layer passes the actuator-reported effort through unchanged: it does not multiply by `2π / l` or apply efficiency.

- The prismatic-joint effort reported by software is in actuator-torque units, not a linear thrust in newtons.
- The prismatic entry `18.0` in `joint_protect_effort` is compared against this pass-through value; it cannot be read as an 18 N thrust limit.
- The parameter comment writes the unit as `Nm or N`, consistent with the absence of a torque-to-thrust conversion; the exact meaning is item 6 in [Items for Hardware-Team Confirmation](/fourier-grx-M4/docs/en/hardware/actuation#items-for-hardware-team-confirmation).
- T2's `2π / 0.003` only changes the kinematic unit conversion; it does not change the effort pass-through.

The "harmonic actuator plus ball screw" wording is also affected by the classification conflict: the P1 `36_11_50` is placed in a planetary-actuator section in the PD gain conversion table, while the T1/T2 `36_14_80Z` is called a harmonic actuator in both the type enum and the PD gain conversion table, still only in comments. What can be confirmed is that the comment says this and the code passes effort through; the reducer classification and actual transmission efficiency of the prismatic axis are items 1 and 5 in [Items for Hardware-Team Confirmation](/fourier-grx-M4/docs/en/hardware/actuation#items-for-hardware-team-confirmation).

## Related Pages

- [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation)
- [Items for Hardware-Team Confirmation](/fourier-grx-M4/docs/en/hardware/actuation#items-for-hardware-team-confirmation)
- [Types and Models](/fourier-grx-M4/docs/en/hardware/actuation/types)
- [Protocol and Velocity Feedforward](/fourier-grx-M4/docs/en/hardware/actuation/protocol)
- [Version Records](/fourier-grx-M4/docs/en/hardware/actuation/versions)
- [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection)
