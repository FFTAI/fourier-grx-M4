---
layout: default
title: Clear Fault
parent: Task Description
nav_order: 4.04
has_toc: true
nav_exclude: true
---

# Clear Fault

* TOC
{:toc}

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Clear Fault | **34** | Actuator control |

Task Description:

- Sends the `CLEAR_FAULT` command to all actuators to clear resettable error states; if the error codes disappear, the robot can resume operation; otherwise diagnose the hardware fault and run Servo Reboot (TID 41) only when an actuator restart is actually required.

Task Parameters:

This task has no configurable parameters.

## Module Info

This task has no independent module commands and does not support per-joint control via the module interface.

## Interface Info

Status interface:

This is a generic `TaskRobotReal` actuator task; it does not write `task.flag_task_start` or `task.flag_task_finish` and only clears `task.flag_task_finish` on activation. The state machine returns to `TASK_IDLE` within a few control cycles; confirm completion through `task.robot_task_state` returning to 1 (`TASK_IDLE`).

| Parameter | Interface Mapping | Notes |
|-----------|------------------|-------|
| Task state | `task.robot_task_state` | 34 (`TASK_CLEAR_FAULT`) while running; returns to `TASK_IDLE` (1) afterwards |
| Actuator error state | `robot.flag_actuator_error` | Per-actuator boolean array on M4L; all entries should be `false` after clearing |
| Actuator error log | Terminal log | Prints `Actuator i has error! Error code: ...` when an actuator reports an error |

> Note: the `grx.robot_error_codes` field is declared in the interface, but the current `fourier-grx` control loop does not populate it (it remains an empty list), so it cannot confirm the clear result. Use `robot.flag_actuator_error` and the terminal error-code log instead.

Command interface:

This task requires no additional command parameters; sending TID=34 triggers it. On M4L, receiving TID=34 and activating the task attempts to clear the per-actuator communication-timeout latch; if any actuator is still timing out, the clear is ignored (`clear ignored` in the log), and the latch remains and re-triggers on later cycles. After clearing, confirm that `robot.flag_actuator_error` is all `false`; if errors persist, the hardware fault must be diagnosed.

## Principle Explanation

### Algorithm Operation

This task resets latched fault bits; it is not a fault-diagnosis algorithm:

1. Every actuator receives `CLEAR_FAULT`, requesting removal of resettable fault states, while motion targets are cleared.
2. The task then writes zero effort and returns to `NONE`, preventing the clear operation from being combined with the previous task's torque output, before switching to `TASK_IDLE`.
3. The host uses `robot.flag_actuator_error` and the terminal error-code log to determine whether the latched bits really cleared; while an actuator still reports an error, the M4L robot protection also sets `robot.flag_robot_error` and switches the current task back to `TASK_IDLE`. Task completion alone does not prove that every fault disappeared.

Overcurrent, overtemperature, encoder faults, communication loss, and mechanical obstruction each have physical causes that this task neither identifies nor repairs. Non-resettable faults remain reported, making a post-clear error-code check part of the control workflow.

### Rehabilitation and Clinical Use

- Stop training and protect the patient before clearing a fault. Record the fault code, active task, posture, and symptoms. Clear only after the cause is understood and safe recovery has been confirmed.
- Successful clearing does not mean the patient can immediately resume the same intensity. Recheck straps, joint clearance, zero references, and device status, then restart with a low-risk preparation action.
- For recurrent or unexplained faults, or faults accompanied by pain or mechanical abnormalities, end the session and arrange engineering inspection. Do not force operation by clearing repeatedly.

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

Compatibility: available since `fourier-grx` v2.0.5 (the earliest release in this repository’s public history); see the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
