---
layout: default
title: Set Home (Rotary Joint)
parent: Task Description
nav_order: 4.06
has_toc: true
nav_exclude: true
---

# Set Home (Rotary Joint)

* TOC
{:toc}

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Set Home (Rotary Joint) | **4103** | Zero setting |

Task Description:

- Sets the mechanical zero point of the rotary joint actuators to their current position. Typically used to calibrate the actuator position.
- The task runs the following sequence automatically, takes about 11 seconds in total, and neither requires nor accepts command parameters:

| Step | Action | Description |
|----|----|----|
| 1 | Actuator power off (`SERVO_OFF`) | Torque output released; joints can be moved freely |
| 2 | Issue an absolute-encoder zeroing (`ABSOLUTE_ZERO`) | The actuator records the current position as its absolute zero |
| 3 | Hold for 1 second | Waits for the zero-point write to complete |
| 4 | Actuator reboot (`SERVO_REBOOT`) | The actuator is rebooted after the zeroing |
| 5 | Wait 10 seconds | Communication packet-loss warnings may appear during the reboot; this is normal |

> ⚠️ **Note**:
>
> - This task runs `SERVO_OFF` → `ABSOLUTE_ZERO` → `SERVO_REBOOT`; the rotary joints produce no torque throughout, so keep the robot suspended or safely supported.
> - Brief communication packet-loss warnings may appear during the reboot; this is normal.
> - Difference from Manual Calibrate (Rotary Joint, TID=4121): this task zeroes the **actuator** absolute encoder and reboots the actuator, whereas 4121 runs `SERVO_OFF` (all 8 actuators for 4121; the target leg's rotary actuators for 4122 / 4123) for manual positioning and records a **software application-layer** zero offset only for the rotary joints; it neither changes the actuator absolute zero nor reboots the actuator.

Task Parameters:

This task has no configurable parameters.

## Module Info

This task has no independent module commands and does not support per-joint control via the module interface.

## Interface Info

State Interface:

| Parameter | Interface Mapping | Notes |
|---|---|---|
| Task start flag | `task.flag_task_start` | Never set by this task: the algorithm moves from `STAGE_INIT` directly to `STAGE_PROCESS_01` and never rests at `STAGE_START` |
| Task finish flag | `task.flag_task_finish` | Set on reaching `STAGE_FINISH` |

Command Interface:

This task requires no command parameters. Send the corresponding TID to trigger it.

## Principle Explanation

### Algorithm Operation

The task modifies the **actuator-level absolute encoder zero** through a fixed state machine, rather than setting an application-layer averaged offset:

1. `SERVO_OFF` stops active torque before zeroing so that the write does not run concurrently with position control.
2. `ABSOLUTE_ZERO` writes the current encoder sample as the actuator's absolute zero, followed by a one-second wait. There is no averaging or posture recognition: whatever the current position is becomes the new zero.
3. `SERVO_REBOOT` restarts the actuators, followed by a ten-second wait so the new zero is consistent with the reloaded state. Current joint positions are then read and logged.

Unlike TID 4121, this task changes the actuator's stored absolute reference and reboots it. TID 4121 runs `SERVO_OFF` on all 8 actuators for manual positioning, averages position samples for the four rotary joints, and changes only the application-layer `home_position` offset; it neither changes the actuator absolute reference nor reboots the actuator. Neither method identifies anatomical hip or knee neutral from body landmarks.

### Rehabilitation and Clinical Use

- Because this task disables and reboots actuators, trained staff should perform it with the patient off the device and the robot suspended or reliably supported. It is not a posture-adjustment function during treatment.
- Set the standard mechanical zero specified by engineering. Do not use a patient's painful, contracted, or end-range posture as zero. Afterwards, verify left/right posture and joint directions unloaded before fitting the patient.
- If asymmetry or abnormal trajectories recur after calibration, stop clinical use and inspect the mechanical assembly, encoders, and calibration procedure rather than repeatedly re-zeroing to mask the problem.

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

Compatibility: TID 4103 has been available since `fourier-grx` v4.1.19; see the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
