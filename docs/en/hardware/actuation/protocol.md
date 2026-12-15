---
layout: default
title: Protocol and Velocity Feedforward
parent: Actuators and Transmission
nav_order: 3
has_toc: true
nav_exclude: true
---

# Protocol and Velocity Feedforward

* TOC
{:toc}

This page explains the fast-frame field differences between the `v2_async` protocol used by P1/T1 and the `v3_async` protocol used by T2, and whether velocity feedforward can enter the frame. The implementation baseline is `fourier-grx` **4.4.100** source; this page is not a datasheet for actuator firmware or robot performance.

## FSA Frames and Velocity Feedforward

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
- This describes frame capability only; the firmware semantics and actual effect of `v_radps` are item 8 in [Items for Hardware-Team Confirmation](/fourier-grx-M4/docs/en/hardware/actuation#items-for-hardware-team-confirmation), and this does not mean the v3 actuator has higher torque, speed, or control performance.

`algo_gait_ff_replica_time` affects host display only: it is `0.10 s` on P1/T1 and `0` on T2. Its comment says it advances the reference trajectory displayed by the host to improve visual timing alignment and does not modify the actual joint target; it is unrelated to actuator response time or mechanical lag.

## Related Pages

- [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation)
- [Items for Hardware-Team Confirmation](/fourier-grx-M4/docs/en/hardware/actuation#items-for-hardware-team-confirmation)
- [Types and Models](/fourier-grx-M4/docs/en/hardware/actuation/types)
- [Transmission and Conversions](/fourier-grx-M4/docs/en/hardware/actuation/transmission)
- [Version Records](/fourier-grx-M4/docs/en/hardware/actuation/versions)
- [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters)
