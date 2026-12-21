---
layout: default
title: Servo On
parent: Task Description
nav_order: 4.01
has_toc: true
nav_exclude: true
---

# Servo On

* TOC
{:toc}

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Servo On | **35** | Actuator control |

Task Description:

- Enables all actuators; motors begin outputting torque.

Task Parameters:

This task has no configurable parameters.

## Module Info

This task has no independent module commands and does not support per-joint control via the module interface.

## Interface Info

State Interface:

This is a generic `TaskRobotReal` actuator task; it does not write `task.flag_task_start` or `task.flag_task_finish` and only clears `task.flag_task_finish` on activation. The state machine returns to `TASK_IDLE` within a few control cycles; confirm completion through `task.robot_task_state` returning to 1 (`TASK_IDLE`).

| Parameter | Interface Mapping | Description |
|-----------|------------------|-------------|
| Task state | `task.robot_task_state` | 35 (`TASK_SERVO_ON`) while running; returns to `TASK_IDLE` (1) afterwards |
| Actuator enable state | `robot.flag_actuator_enables` | Per-actuator enable latch; set by `SERVO_ON` and cleared by `SERVO_OFF` |
| Robot servo-on flag | `robot.flag_robot_servo_on` | SET only when every actuator enable latch is SET |

Command Interface:

This task requires no additional command parameters. Send TID=35 to trigger it.

## Principle Explanation

### Algorithm Operation

This task is an **actuator control-mode state machine**, with no trajectory generation or closed-loop posture control:

1. **Enable command**: on `STAGE_INIT`, the workspace switches to `ACTUATOR_SPACE`. Every actuator receives `SERVO_ON`, while position, velocity, effort, and current targets are cleared so the enable command is not combined with stale motion targets.
2. **End the transient command**: during `STAGE_START` / `STAGE_RUN`, control modes return to `NONE` and the actuators retain their enabled state. The task computes no new output from joint errors.
3. **Exit**: after `STAGE_FINISH`, the task switches to `TASK_IDLE`; a subsequent standing or gait task must supply the actual position targets and PD gains.

“Enable complete” therefore means that this control-mode sequence has executed. It does not establish a particular robot posture or stable patient weight-bearing.

### Rehabilitation and Clinical Use

- This is a preparation or shutdown step, not a rehabilitation exercise in itself. Before enabling, complete the patient assessment and check straps and joint alignment. Stabilize the device with suspension, a support frame, or manual guarding to prevent sudden movement as torque is established.
- Enter a standing or gait task only after confirming `flag_robot_servo_on` / `flag_actuator_enables` are set. For abnormal noise, pain, visible misalignment, or an alarm during enabling, stop using the facility's emergency procedure rather than repeatedly retrying.
- The enable state fields only confirm the actuator enable latch is set; they do not establish that the patient can bear weight or begin training.

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

Compatibility: available since `fourier-grx` v2.0.5 (the earliest release in this repository’s public history); see the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
