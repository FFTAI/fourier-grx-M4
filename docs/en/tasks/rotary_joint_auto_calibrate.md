---
layout: default
title: Auto Calibrate (Rotary Joint)
parent: Task Description
nav_order: 4.07
has_toc: true
nav_exclude: true
---

# Auto Calibrate (Rotary Joint)

* TOC
{:toc}

This page describes the execution flow, interfaces, and failure criteria of the rotary joint (hip/knee) zero-point auto calibration task (TID 4120) for engineers calling task interfaces in developer mode.

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Auto Calibrate (Rotary Joint) | **4120** | Calibration |

### Prerequisites

1. On activation the control program switches all actuators to `SERVO_ON`; no prior manual TID 35 is required.
2. The prismatic joints (leg length) have been calibrated (TID=4210).
3. The robot is suspended, or the rotary joint motion space is confirmed unobstructed.

> ⚠️ Calibration drives the rotary joints against their mechanical limits and lets them drop under gravity after servo off. Perform it only with the patient off the device, the robot's feet off the ground, and the motion space unobstructed. Never use it to measure or forcibly improve a patient's range of motion.

### Execution Flow

| Step | TID | Task | Behavior |
|---|---|---|---|
| 1 | 4104 | Border detection and return | Sweeps hips toward MIN and knees toward MAX; retracts to a safe position after contact |
| 2 | — | Joint servo off | Disables all actuators so the joints settle to rest under gravity; runs on normal success and after a failure abort |
| 3 | 4105 | Set Home | Runs only after steps 1–2 succeed: samples for about 1 s (50/100/200 cycles at 50/100/200 Hz), validates each measured value and the average before writing, then calls `set_home_position()` to write the application-layer `home_position` (the 0 rad reference); non-finite values fail without commit |

## Task Parameters

This task has no configurable parameters and no independent module commands; per-joint control through the module interface is not supported.

## Interface Info

### State Interface

| Parameter | Interface Mapping |
|---|---|
| Task start flag | `task.flag_task_start` |
| Task finish flag | `task.flag_task_finish` |

`flag_task_start` is set only for the single control cycle in which the border-detection component is in `STAGE_START` (after `INIT→START` and before entering the `PROCESS_01` sweep) and stays CLEAR afterwards; `flag_task_finish` is set only after step 3 commits. On any failure, `flag_task_finish` stays CLEAR.

### Command Interface

This task takes no command parameters; send TID 4120 to trigger it.

## Current Behavior and Limits

### Success Path

SetHome writes the application-layer `home_position` and restores the original application direction and offset. Finite measured positions are synchronized to the joint targets so the next task does not inherit sweep/return targets. The task returns to IDLE.

### Repeated Commands and Re-entry

AutoCalibrate sets the corresponding stage to `INIT` at every Border→ServoOff (normal or failure) and ServoOff→SetHome transition, and SetHome fully resets samples and failure at STAGE_START. A repeated command therefore cannot skip servo off or reuse samples from the previous run; these resets run only at transitions/START, not every cycle. Reactivating from IDLE clears the failure state and sample cache and restarts from INIT.

### Position Protection

During the sweep, the position-protection window is the union of the hardware limits and the measured position at activation, expanded by a 0.25 rad margin, and the current command target is merged every cycle without clamping to the nominal limits, so a return target outside those limits due to a drifted zero stays inside the protection window. Overshoot commands beyond the software limits are retained so the joint can press against the mechanical hard stop. Raw encoder readings on an uncalibrated joint do not trigger protection.

### Usage Restrictions

- Rotary joint zero points survive power-off, so this task is **optional**; run it after each power-on or when the zero point is lost, before starting other motion tasks.
- Prismatic joint zero points **must** be recalibrated after every power-on (TID=4210).
- Do not trigger this task while a motion task is running; exit the current task first.

> Compatibility: this page describes `fourier-grx` v4.4.102 and later. Since v4.4.102 the position protection window merges the command target each cycle without clamping it to the nominal limits, covering return targets outside those limits when the zero has drifted, and T1 / T2 register the task separately. Since v4.4.101 the return target is no longer clipped to the nominal mechanical limits, so with a drifted zero the correct target may lie outside those limits; an unreachable target still fails through the Phase 3 timeout. In v4.4.0–v4.4.90, a border/return timeout still proceeded to SetHome and wrote the zero point; in v4.4.49–v4.4.58, protection bounds were the activation position ± 0.25 rad, so a sweep could falsely trip mid-way and overshoot commands were clamped; in v4.4.59–v4.4.93, an uncalibrated joint could falsely trigger protection on the first sweep step. See [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) for version history.

## Failure and Exception Handling

Any condition below is a calibration failure: no zero point is written, no commit is made, and `flag_task_finish` is not set.

| Failure Stage | Criterion | Result | Recovery |
|---|---|---|---|
| Border detection/return (4120) | Border detection does not detect all mechanical limits within 60 s; the return does not reach its target or settle within tolerance before the 60 s timeout; measured position/velocity/effort or a joint command is NaN/inf | Stops writing new PD targets and hands over to ServoOff; finite measured positions are synchronized to the joint targets, then the task returns to IDLE with `flag_task_finish` CLEAR. Logs: `calibration failed: ...` plus `calibration aborted - ...` | Follow Recovery After Failure |
| Pre-SetHome check (4120) | After ServoOff and before SetHome, a rotary joint measured position is NaN/inf | Aborts without entering SetHome or writing the zero point; returns to IDLE | Follow Recovery After Failure |
| Border detection/return (standalone 4104) | Any border/return failure criterion above | Stops writing new PD targets, requests ServoOff (TID=36), and returns to IDLE after it completes; no zero point is written and `flag_task_finish` stays CLEAR. Logs: `calibration failed: ...` plus `border/return failed (...)`; no `calibration aborted` | Follow Recovery After Failure |
| SetHome sampling (4120) | Any sampling cycle (PROCESS_02) has a non-finite measured position; the average is non-finite before writing; or SetHome reaches FINISH without a commit | Does not accumulate non-finite samples, write home, or commit. Logs `calibration aborted - SetHome failed: ...` and returns to TASK_IDLE (already servoed off); an uncommitted provisional home is rolled back and the previous zero/direction configuration is restored on deactivation | Send TID 4120 again |
| SetHome internal component (4105, inside 4120 / 4121–4123 only) | The write returns failure or raises an exception | Keeps `STAGE_ERROR` / `flag_failure`; does not commit or set `robot.flag_calibration` or `flag_task_finish`; deactivation rolls back the uncommitted provisional home. Log: `home calibration failed: ...` | Exit and resend 4120 or 4121–4123 (4105 is not registered standalone and is rejected if sent directly) |

### Recovery After Failure

1. Check `robot.flag_actuator_error` and the terminal actuator-alarm log.
2. Execute Clear Fault (TID=34).
3. Servo On again (TID=35), then resend this task.

The robot may already be back in IDLE after a failure; **IDLE with `flag_task_finish` clear means a failed shutdown, not a successful calibration**.

### Result Verification

- Success: `flag_task_finish` is set, SetHome has committed, and `robot.flag_calibration` is set; application-layer positions use the newly written zero as reference. The task itself does not verify final posture error, so still check the zero posture and left/right symmetry unloaded afterwards.
- Failure: when this task fails, `flag_task_finish` stays CLEAR, the robot returns to IDLE after ServoOff, and no zero point is written; joint positions still show a significant offset, or subsequent motion tasks show obvious asymmetry. Log keywords are listed in the table above.

## Principle

### Algorithm Operation

1. **Boundary detection and return**: the sweep and return speed is capped at `0.20 rad/s`, so each control cycle changes the command by at most `0.20·dt` (`0.004 / 0.002 / 0.001 rad` at 50 / 100 / 200 Hz); hips sweep toward MIN and knees toward MAX. Each joint independently requires `|τ| ≥ threshold` (50 N·m hip, 15 N·m knee, identical on all models) and `|ω| ≤ 0.01 rad/s` for 0.2 s before its target is frozen. After detection, joints return by fixed angular offsets, complete when the command reaches its target and the measurement is within 0.05 rad, then `SERVO_OFF` runs. The boundary is a machine reference, not a patient range of motion.
2. **Average and zero**: every sampling cycle checks that the measured position is finite; a non-finite value fails immediately without accumulation. After about 1 s, `q̄ = (1/N) Σ q_i` is computed, checked again, written to the application-layer `home_position`, and the original direction and offset are restored. The transformed encoder reading then corresponds to the new 0 rad. STAGE_START fully resets samples and failure; if the previous run did not commit and a backup exists, the original rollback backup is preserved; if it committed or no backup exists, the current home/direction/offset is backed up again.
3. **Target synchronization**: on success and on the ServoOff shutdown after a border/return failure, finite measured positions are synchronized to the joint targets so the next task does not inherit sweep targets. A SetHome failure does not synchronize targets; it rolls back the uncommitted provisional home, restores the previous zero/direction configuration, and lets the next task establish targets. Rollback proceeds joint by joint, so one joint's persistent rollback failure does not block recovery of the others; non-finite measurements are skipped.

The algorithm estimates a device coordinate reference. It does not recognize patient anatomy or adjust the mechanical boundary to clinical range limits.

### Rehabilitation and Clinical Use

- After calibration, check the zero posture and left/right symmetry unloaded before fitting and standing preparation.
- On border/return timeout, excessive position error, or abnormal resistance, stop and follow the fault procedure rather than repeating sweeps to force completion.
- For patients with contracture, bony block, or postoperative restrictions, standard mechanical calibration is still required; clinical adaptation belongs in the approved restriction and training parameters.

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

## Related Tasks

- [Set Home (Rotary Joint) TID=4103](/fourier-grx-M4/docs/en/tasks/set_home_rotary_joint): writes the actuator absolute encoder zero and reboots the actuator.
- [Manual Calibrate (Rotary Joint) TID=4121](/fourier-grx-M4/docs/en/tasks/rotary_joint_manual_calibrate): writes the application-layer zero after manual positioning.
- [Auto Calibrate (Prismatic Joint) TID=4210](/fourier-grx-M4/docs/en/tasks/calibrate_home_prismatic_joint): required after every power-on for leg-length joints.
- [Joint Zero Calibration](/fourier-grx-M4/docs/en/usage/calibrate): power-on calibration sequence and operating entry points.
- [Servo On TID=35](/fourier-grx-M4/docs/en/tasks/servo_on), [Servo Off TID=36](/fourier-grx-M4/docs/en/tasks/servo_off), [Clear Fault TID=34](/fourier-grx-M4/docs/en/tasks/clear_fault).
