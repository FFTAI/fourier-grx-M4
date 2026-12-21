---
layout: default
title: Auto Calibrate (Prismatic Joint)
parent: Task Description
nav_order: 4.09
has_toc: true
nav_exclude: true
---

# Auto Calibrate (Prismatic Joint / Leg-Length Adjustment Joint)

* TOC
{:toc}

This page describes the execution flow, interfaces, and failure handling of the prismatic-joint (leg-length adjustment) zero calibration task (TID 4210) for engineers calling task interfaces in developer mode.

## Task Info

| Task | Task ID (TID) | Control |
|---|---|---|
| Auto Calibrate (Prismatic Joint) | **4210** | Calibration |

Calibration drives the prismatic joints along the positive actuator direction against their mechanical limits and writes the measured position as the software coordinate zero. If the 120 s sweep limit expires before every joint detects its limit, AutoCalibrate still proceeds to power off and writes the measured position at that moment (see below); that result does not establish that the mechanical limit was reached. After a normal arrival, a leg-length command of `0.0` corresponds to that limit, and larger values move toward the other end.

0.2 m is the sweep command relative to the entry position, not the joint's actual displacement: the prismatic stroke is about 0.098 m, so the command keeps pressing toward the mechanical hard stop after the joint reaches it.

Prismatic joints use incremental encoders, so the zero references and leg-length information are lost at power-off.

> ⚠️ **Note**: The prismatic joints press against their mechanical limits throughout calibration. Before starting, confirm the patient is off the device, the robot is suspended or stably supported, both legs are free of external obstruction, and no one is beneath the robot.
>
> Directions are given in the actuator coordinate frame: the M4L leg-length motor axis is opposite to the leg-length command direction (see the `× -1.0` convention of TID 4206), so the positive actuator direction corresponds to decreasing leg length.

## Task Parameters

This task has no configurable parameters and no independent module commands; per-joint control through the module interface is not supported.

The model-specific thresholds are listed under [Prismatic-Joint Upper-Limit Criterion](/fourier-grx-M4/docs/en/hardware/task_parameters#prismatic-joint-upper-limit-criterion); sweep duration and arrival timing are listed under [Prismatic-Joint Calibration](/fourier-grx-M4/docs/en/hardware/task_parameters#prismatic-joint-calibration).

## Interface Info

### State Interface

| Parameter | Interface Mapping |
|---|---|
| Task start flag | `task.flag_task_start` |
| Task finish flag | `task.flag_task_finish` |

`flag_task_start` is set only for the single control cycle in which 4204 is in `STAGE_START` (the pulse after activation moves `INIT→START`, before entering the `PROCESS_01` sweep) and stays CLEAR once the sweep starts; `flag_task_finish` is set when 4203 reaches `STAGE_FINISH` (including the 120 s timeout path). The composite task switches back to `TASK_IDLE` on the same cycle that SetHome reaches `STAGE_FINISH`, so 4203's `STAGE_FINISH` branch does not run and 4210 does not set `robot.flag_calibration`; only standalone 4203 sets that flag.

### Command Interface

Send TID 4210 to trigger the task; it takes no command parameters. Calibration cannot be interrupted or tuned from panel parameters.

## Current Behavior and Limits

Calibration runs in three consecutive steps: when every joint meets an arrival criterion, the sweep ends early and proceeds to servo off and zeroing; if not all joints meet it by the 120 s limit, MoveMax still advances and AutoCalibrate continues to servo off and zeroing (see [Sweep Timeout Behavior](#sweep-timeout-behavior)).

### Execution Flow

| Step | TID | Task | Behavior |
|---|---|---|---|
| 1 | 4204 | Move to maximum position (internal step) | Issues a 0.2 m sweep command along the positive actuator axis over a 120 s S-curve; each joint holds once it meets either arrival criterion, the sweep ends early when all joints have met it, and the 120 s expiry also advances to step 2 |
| 2 | — | Actuator power off | Reuses `TaskRobotRealServoOff` to prepare for software zeroing |
| 3 | 4203 | Set prismatic joint home | Writes the current measured position as the software zero. If any actuator is still enabled, it refuses to write, logs an error, and returns to IDLE without backing up or writing `Joint.home_position`; run `TASK_SERVO_OFF` (TID 36) first |

### Sweep Timeout Behavior

If the sweep reaches its 120 s limit without either arrival criterion being met for every joint, `TaskM4LPrismaticJointMoveMax` does not verify that `joint_reach_max_position` is all `True`; it moves directly to `STAGE_PROCESS_02`→`STAGE_FINISH`. `TaskM4LPrismaticJointAutoCalibrate` then proceeds as usual to `TaskRobotRealServoOff` (TID 36) and `TaskM4LPrismaticJointSetHome` (4203), writes the measured position at that moment as the software zero, and finally sets `flag_task_finish`. The code neither aborts calibration nor declares failure after the timeout, so this result must not be treated as a successful arrival calibration; on a ~120 s duration, check for mechanical resistance, actuator alarms, and assembly and re-run 4210.

### Arrival Criteria

| Criterion | Trigger condition |
|---|---|
| Torque + velocity | Measured torque reaches the model-specific threshold (P1 ≥ 5.5 Nm, T1 / T2 ≥ 6.0 Nm) and velocity ≤ 0.001 m/s, accumulated over 0.2 s of qualifying control cycles (the current implementation does not reset this timer when the condition breaks) |
| Velocity only | `motion_ratio` ≥ 0.20 and velocity ≤ 0.001 m/s, held continuously for 25 s; any cycle above the velocity threshold or below the ratio restarts the timer |

Either criterion marks that joint as arrived. The velocity-only criterion covers contact where torque does not build up; the 0.20 lower bound avoids the naturally low reference velocity at the start of the S-curve. In the tail of the travel (r > 0.8295) the reference velocity also drops below the threshold for about 20.5 s, so the 25 s window is longer than that interval and prevents a premature arrival call before the joint touches the limit.

### Position Protection

During the sweep, the position-protection window is the union of the hardware limits and the measured position at activation, expanded by a 0.25 m margin; the 0.2 m sweep command is smaller than this margin. Raw encoder readings on an uncalibrated joint also fall inside the window, so they do not trigger protection on the first sweep step.

### Normal Completion

After every joint arrives (or the sweep reaches its 120 s limit), the actuators are powered off and 4203 writes the measured positions as the software zero. The task returns to the idle task (`TASK_IDLE`) and synchronizes the joint targets to the new measured positions, preventing a jump when the next task enables servo. The result is only a leg-length-adjustment coordinate origin, not an anatomical leg length.

### Usage Limits

- Run this task first after every power-on; when rotary calibration is needed, follow the order 4210 → 4120 ([Joint Zero Calibration](/fourier-grx-M4/docs/en/usage/calibrate#calibration-scope-and-power-on-sequence)).
- Locking pins are not required for this task. Remove all pins after calibration and before any motion task ([Joint Zero Calibration · Safety and Locking Pins](/fourier-grx-M4/docs/en/usage/calibrate#safety-and-locking-pins)).
- Do not trigger other motion tasks during calibration.

### Rehabilitation Use

Do not use calibration to stretch a patient's limb. After calibration, check left/right travel and target positions so that a zero error is not mistaken for an anatomical leg-length difference. Stop and investigate on premature stopping, prolonged contact with the stop, abnormal noise, or marked left/right discrepancy. See the [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide) for the clinical workflow and stop criteria.

## Failure and Exception Handling

If calibration is aborted or the result is invalid, do not start leg-length adjustment or another motion task; troubleshoot with the table below.

| Stage / Condition | System behavior | Recovery |
|---|---|---|
| Position protection during the sweep (4204) | If the measured position stays outside the protection window for 0.1 s, `flag_robot_position_protection` is set, the controller switches to `TASK_SERVO_OFF`, and the state is latched; until cleared, other task commands are forced back to `TASK_SERVO_OFF` | Remove the mechanical obstruction or external load, write `clear_flag_robot_position_protection`, Servo On again (TID 35), and resend 4210. See [Velocity and Position Protection](/fourier-grx-M4/docs/en/reference/protection) |
| Set home (4203) while an actuator is still enabled | Logs an error, returns to IDLE, and does not back up or write `Joint.home_position`; ServoOff is not run automatically | Run `TASK_SERVO_OFF` (TID 36), then resend 4210 |
| Sweep (4204) reaches the 120 s limit | MoveMax moves directly to `PROCESS_02`→`FINISH`; AutoCalibrate proceeds to ServoOff and 4203, writes the measured position at that moment as the software zero, and sets `flag_task_finish` | Not a successful arrival calibration; check for mechanical resistance and actuator alarms and re-run 4210 |
| Emergency stop or communication timeout | The controller switches tasks through the protection chain and calibration stops; no zero is written if the set-home step has not committed | Clear the corresponding protection flag or fault, Servo On again (TID 35), and resend 4210. See [Velocity and Position Protection](/fourier-grx-M4/docs/en/reference/protection) |

See [Sweep Timeout Behavior](#sweep-timeout-behavior) for what the system does on timeout. Do not treat it as a successful calibration; check for mechanical resistance, actuator alarms, and assembly, then retry.

General recovery order: read `robot.flag_actuator_error` / the terminal error-code log and the protection flags, remove the mechanical or load cause, run Clear Fault (TID 34) or clear the specific protection flag, Servo On again (TID 35), and resend 4210. After `task.flag_task_finish` is set, verify the result as described in [Joint Zero Calibration · Verification](/fourier-grx-M4/docs/en/usage/calibrate#verification); IDLE with `flag_task_finish` clear means a failed shutdown, not a successful calibration; if the task ended by the 120 s timeout, a set `flag_task_finish` still does not make it a successful arrival calibration (see the table above).

## Related Tasks

- [Adjust Length (Prismatic Joint) TID=4206](/fourier-grx-M4/docs/en/tasks/move_length_prismatic_joint): absolute leg-length commands; uses the zero written by this task and the `× -1.0` direction convention.
- [Auto Calibrate (Rotary Joint) TID=4120](/fourier-grx-M4/docs/en/tasks/rotary_joint_auto_calibrate): run after this task when rotary calibration is needed.
- [Joint Zero Calibration](/fourier-grx-M4/docs/en/usage/calibrate): power-on sequence, locking pins and safety requirements, and result verification.
- [Servo Off TID=36](/fourier-grx-M4/docs/en/tasks/servo_off), [Clear Fault TID=34](/fourier-grx-M4/docs/en/tasks/clear_fault).
- [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide).
- [Task Description](/fourier-grx-M4/docs/en/tasks): all task IDs and categories.

## Principle

### Algorithm Operation

Calibration detects real mechanical contact during a slow S-curve sweep rather than moving for a fixed time.

1. **Trajectory**: with entry position `x0`, the target is `x0 + 0.2 m` over a 120 s quintic profile: `r=clip(t/T,0,1)`, `s(r)=6r⁵−15r⁴+10r³`, `x_ref=x0+0.2·s(r)`. Zero first and second derivatives at both ends reduce start and end shock.
2. **Error limiting**: each target is constrained to ±0.0005 m around the measured position, preventing an excessive reference gap when feedback lags. Once a joint meets an arrival criterion, it holds the measured position captured at detection.
3. **Arrival detection**: the torque + velocity criterion is primary and the velocity-only criterion is the fallback; thresholds, accumulation, and reset rules are in [Arrival Criteria](#arrival-criteria). Either criterion marks the joint as arrived.
4. **Set zero**: after all joints arrive or the sweep reaches its 120 s limit, the actuators are disabled, the measured positions become the prismatic software zero, and the next task's control targets are synchronized.

The algorithm cannot distinguish a normal mechanical stop from an external obstruction, so people and obstacles must be cleared before execution.

> Compatibility: the task has been available since `fourier-grx` v4.1.17, and this page describes v4.4.97 and later. See the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
