---
layout: default
title: Manual Calibrate (Rotary Joint)
parent: Task Description
nav_order: 4.08
has_toc: true
nav_exclude: true
---

# Manual Calibrate (Rotary Joint)

* TOC
{:toc}

This page describes the rotary-joint manual calibration tasks (TID 4121 / 4122 / 4123): execution flow, interfaces, failure criteria, and rollback, for engineers calling task interfaces in developer mode.

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Manual Calibrate (Rotary Joint)<br>`TASK_ROTARY_JOINT_MANUAL_CALIBRATE` | **4121** | Calibration |
| Manual Calibrate (Rotary Joint, Left Leg)<br>`TASK_ROTARY_JOINT_MANUAL_CALIBRATE_LEFT_LEG` | **4122** | Calibration |
| Manual Calibrate (Rotary Joint, Right Leg)<br>`TASK_ROTARY_JOINT_MANUAL_CALIBRATE_RIGHT_LEG` | **4123** | Calibration |

This task writes the sampled mean to the application-layer `home_position` as the 0 rad reference after manual positioning; use it for on-site calibration where a custom zero posture is required.

Difference from Auto Calibrate (TID 4120):

| | Manual Calibrate (TID 4121) | Auto Calibrate (TID 4120) |
|---|---|---|
| Zero-point determination | The operator manually positions the joints | The robot drives to the mechanical limits and retracts |
| Applicable scenarios | Quick on-site calibration, known zero posture | Standard power-on calibration, first-time use |
| Suspension required | No (depends on the target zero posture) | Yes (both feet off the ground) |

### Prerequisites

1. On activation the control program switches all actuators to `SERVO_ON` and then executes ServoOff as part of the sequence (all 8 actuators for 4121; only the target leg's rotary actuators for 4122 / 4123); no prior manual TID 35 is required.
2. The target zero posture of the rotary joints is confirmed.

> ⚠️ After servo off, the affected actuators produce no torque. Operate with the patient off the device, the robot suspended or reliably supported, and the motion space clear to prevent gravity-driven drops. ServoOff for 4121 passes no actuator index and sends `SERVO_OFF` to all 8 actuators (including the prismatic actuators); 4122 / 4123 send `SERVO_OFF` only to the target leg's rotary actuators [0,1] / [2,3]. On activation `TaskM4LBase.function_on_activate` first sends `SERVO_ON` to all actuators, so the other leg in a single-leg task does not retain its prior control state (its target control mode is changed to `SERVO_ON`) and may still exert torque; do not touch it while positioning.

## Task Parameters

This task has no configurable parameters and no independent module commands; per-joint control through the module interface is not supported.

## Interface Info

### State Interface

| Parameter | Interface Mapping |
|---|---|
| Task start flag | `task.flag_task_start` |
| Task finish flag | `task.flag_task_finish` |

`flag_task_start` is set for the single control cycle in which the ServoOff component is in `STAGE_START` (a pulse at the start of the servo-off flow) and stays CLEAR afterwards; `flag_task_finish` is set only when SetHome has committed without failure. On a sampling or write failure it stays CLEAR, calibration flags are not set, and the task returns to TASK_IDLE (ServoOff is already active).

### Command Interface

This task takes no command parameters; send the corresponding TID to trigger it.

## Current Behavior and Limits

### Execution Flow

| Step | TID | Behavior |
|---|---|---|
| 1 | — | Executes ServoOff: 4121 sends `SERVO_OFF` to all 8 actuators (including the prismatic actuators), while 4122 / 4123 send `SERVO_OFF` only to the target leg's rotary actuators [0,1] / [2,3]; the operator positions the target rotary joints at the zero posture by hand and holds them still |
| 2 | 4105 | Set Home: starts from INIT, samples for about 1 s (50/100/200 cycles at 50/100/200 Hz), checks every sample and the mean for finiteness, calls `set_home_position()` to write the mean to the application-layer `home_position`, and restores the original direction and application offset |

On success, the joint targets are reset to the measured positions in the new coordinate frame so the next task does not jump to an old target; `flag_task_finish` and the corresponding calibration flags are set, and the task returns to IDLE.

### Single-Leg Variants (4122 / 4123)

| TID | Scope | Other Leg |
|---|---|---|
| 4122 | Left-leg rotary joints (indices 0-1) | Not sent `SERVO_OFF`; activation still sends `SERVO_ON` (may exert torque) |
| 4123 | Right-leg rotary joints (indices 2-3) | Not sent `SERVO_OFF`; activation still sends `SERVO_ON` (may exert torque) |

Each single-leg task records `flag_calibration_left_leg` / `flag_calibration_right_leg`; the robot-wide `flag_calibration` is set only after both legs are calibrated. Running 4121 sets both leg flags and the robot-wide flag together, so "4122 followed by 4123" and "one run of 4121" produce the same flags.

### Repeated Commands and Re-entry

A repeated command does not reset component stages in the task state machine; ManualCalibrate still forces SetHome to start from INIT before ServoOff→SetHome, and SetHome fully resets samples and failure at STAGE_START, so samples from a previous run are not reused.

### Usage Restrictions

- Prismatic joint zero points **must** be recalibrated after every power-on (TID=4210); this task does not affect them.
- Do not trigger this task while a motion task is running; exit the current task before calibrating.

## Failure and Exception Handling

Any condition below is a calibration failure: no zero point is written, no commit is made, and `flag_task_finish` and the calibration flags are not set.

| Failure Stage | Criterion | Result | Recovery |
|---|---|---|---|
| SetHome sampling (4105) | A sampling cycle (PROCESS_02) has a non-finite measured position; the mean is non-finite before writing; or SetHome reaches FINISH without a commit | Does not accumulate non-finite samples, write home, or commit. ManualCalibrate detects `STAGE_ERROR` / `flag_failure` / FINISH-without-commit, prints no success message, logs `calibration aborted - SetHome failed: ...`, and returns to TASK_IDLE (ServoOff is already active) | Check the actuator state and resend the task |
| SetHome write (4105) | `set_home_position()` returns failure or raises an exception | Enters the failure state immediately without commit; keeps `STAGE_ERROR` / `flag_failure` and logs `home calibration failed: ...`; an uncommitted provisional home is rolled back on deactivation | Exit and resend the task |

On failure, deactivation rolls back the uncommitted provisional home and restores the zero point and direction configuration from before the write. Rollback proceeds joint by joint, so one joint's persistent failure does not prevent the other joints from being restored.

### Result Verification

- Success: `flag_task_finish` is set, SetHome has committed, and the corresponding calibration flags are set; application-layer positions use the newly written zero as reference. The task itself does not verify final posture error, so still check the zero posture and left/right symmetry unloaded afterwards.
- Failure: `flag_task_finish` stays CLEAR. The robot may already be back in IDLE; **IDLE with `flag_task_finish` clear means a failed shutdown, not a successful calibration**.

## Principle

### Algorithm Operation

Manual calibration assigns zero-posture selection to the operator and coordinate writing to the state machine:

1. **Scope**: 4121 calibrates all four rotary joints, but ServoOff passes no actuator index, so all 8 actuators (including the prismatic actuators) receive `SERVO_OFF`; single-leg variants (4122 / 4123) send `SERVO_OFF` only to the target leg's rotary actuators [0,1] / [2,3] and calibrate only that side's rotary joints, with the other side outside the calibration flow.
2. **Mean estimate**: the mean of about one second of encoder positions, `q̄ = (1/N) Σ q_i`, reduces the effect of quantization and jitter in a single sample; once the mean passes the finiteness check, it is written to the application-layer `home_position` as the new 0 rad reference, with the original direction and application offset retained. If the previous run did not commit and a backup exists, the original rollback backup is preserved and never overwritten by a provisional home=0/average; if it committed or no backup exists, the current valid values are backed up again.
3. **Commit and prevent jumps**: after commit, targets are rebuilt in the new coordinate frame so the next task's position commands start continuously from the current posture instead of jumping to an old target; a failure does not commit or set `flag_task_finish`, and the uncommitted provisional home is rolled back on deactivation.

Calibration quality depends on the manually selected posture and on how still the device is during sampling. The algorithm does not judge posture correctness and does not convert a patient's comfortable posture into a standard mechanical zero.

### Rehabilitation and Clinical Use

- Staff familiar with the standard zero perform the task after the patient is off the device. During single-leg calibration the other leg may still hold torque, so support it reliably and guard against contact.
- Do not use the patient's limb to define the device zero or treat the patient's current comfortable posture as the standard zero. Keep the device still during sampling and verify standing and gait reference postures unloaded afterwards.
- Implement patient adaptation through approved parameters such as knee restriction, not by changing the device zero, which would break coordinate consistency across tasks.

See the [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide) for rehabilitation procedures and safety boundaries.

## Related Tasks

- [Set Home (Rotary Joint) TID=4103](/fourier-grx-M4/docs/en/tasks/set_home_rotary_joint): writes the actuator absolute encoder zero and reboots the actuator.
- [Auto Calibrate (Rotary Joint) TID=4120](/fourier-grx-M4/docs/en/tasks/rotary_joint_auto_calibrate): drives to the mechanical limits, powers off, and sets zero.
- [Auto Calibrate (Prismatic Joint) TID=4210](/fourier-grx-M4/docs/en/tasks/calibrate_home_prismatic_joint): required after every power-on for leg-length joints.
- [Joint Zero Calibration](/fourier-grx-M4/docs/en/usage/calibrate): power-on calibration sequence and operating entry points.
- [Servo On TID=35](/fourier-grx-M4/docs/en/tasks/servo_on), [Servo Off TID=36](/fourier-grx-M4/docs/en/tasks/servo_off), [Clear Fault TID=34](/fourier-grx-M4/docs/en/tasks/clear_fault).

> Compatibility: this page describes `fourier-grx` v4.4.91 and later (introduced in v4.4.22; 4122 / 4123 added in v4.4.53). v4.4.22–v4.4.90 did not check samples or the mean for finiteness, and a failed SetHome was not guaranteed to leave `flag_task_finish` CLEAR; see the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
