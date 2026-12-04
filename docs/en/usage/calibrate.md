---
layout: default
title: Joint Zero Calibration
parent: Usage Guide
nav_order: 5.1
has_toc: true
nav_exclude: true
---

# Joint Zero Calibration

* TOC
{:toc}

This page is for engineers who perform M4L joint zero calibration in Debug Mode or Developer Mode. It covers the power-on sequence, task selection, locking-pin and safety requirements, verification, and troubleshooting.

## Purpose and Prerequisites

### Calibration Scope and Power-On Sequence

M4L rotary joints (hip/knee) use absolute encoders and retain their zero point across power cycles. Prismatic joints (leg length) use incremental encoders and must be recalibrated after every power-on.

> ⚠️ **After every power-on, run 4210 first; run 4120 only if rotary calibration is needed. Reversing the order invalidates joint position data.**

### Prerequisites

| Item | Requirement |
|------|-------------|
| Power | Robot power is connected |
| Control | Debug Mode: gamepad connected; Developer Mode: task interface available |
| Network | Connection is normal |
| Software | SDK is installed and `fourier-grx start` runs normally |
| Task state | No motion task is running |

### Safety and Locking Pins

> ⚠️ Calibration drives joints or disables them. Before starting, confirm the patient is off the device, the robot is suspended or stably supported, joint travel is unobstructed, and the emergency stop is within reach.

| Item | Requirement |
|------|-------------|
| Task exclusivity | Exit any motion task first; do not trigger another motion task during calibration |
| Locking pins | Insert the pins into the joint positioning holes and confirm alignment before manual zero setting (TID 4103 / 4203). Automatic calibration (TID 4120 / 4210) and manual calibration (TID 4121–4123) do not require pins. Remove all pins after calibration and before running any motion task |
| TID 4210 | The leg-length mechanism moves automatically; keep a safe distance and keep both robot legs free of external obstruction |
| TID 4120 | Rotary joints slowly travel to their mechanical limits and then drop under gravity when powered off; keep the joints unobstructed |
| TID 4103 / 4121–4123 | TID 4103 removes torque and reboots the actuators; TID 4121 powers off both legs, and TID 4122 / 4123 power off only the target leg. Support the robot reliably to prevent joint drop or unintended contact |

## Procedure

1. Power on the robot.
2. Start the program:

   ```bash
   fourier-grx start
   ```

3. Select the task: in Debug Mode, select it with the gamepad; in Developer Mode, send the corresponding TID through the task interface.
4. Run the power-on sequence: 4210 first, then 4120 if needed.
5. For manual zero setting or positioning, select 4203 / 4103 / 4121–4123 from the calibration task table and follow the locking-pin requirements above.
6. Verify the result as described in Verification.
7. To exit, press `Ctrl+C` twice: the first press does not end the process; the second confirms exit.
8. Wait for the terminal to confirm the process has ended; before leaving, make sure the robot has stopped and is safely supported.

## Calibration Tasks (TIDs and Triggers)

All calibration tasks have no configurable parameters. In Debug Mode, select them with the gamepad; in Developer Mode, trigger them by sending the TID through the task interface. See [Task Description](/fourier-grx-M4/docs/en/tasks) and the linked task pages for state interfaces and failure criteria.

| Task family | Task | TID | When to run | Notes |
|-------------|------|-----|-------------|-------|
| Power-on auto calibration | [Auto Calibrate (Prismatic Joints)](/fourier-grx-M4/docs/en/tasks/calibrate_home_prismatic_joint) | 4210 | First task after every power-on | Leg length contracts to minimum then zeroes; the movement phase lasts up to ~120 s and can finish earlier once all joints meet the arrival criteria |
| Power-on auto calibration | [Auto Calibrate (Rotary Joints)](/fourier-grx-M4/docs/en/tasks/rotary_joint_auto_calibrate) | 4120 | After 4210, as needed | Boundary detection → power-off drop → zero write; ~60 s |
| Manual zero setting | Manual Set Home (Prismatic Joints) | 4203 | After manual pin alignment | Writes the current measured position as the software zero |
| Manual zero setting | [Manual Set Home (Rotary Joints)](/fourier-grx-M4/docs/en/tasks/set_home_rotary_joint) | 4103 | After manual pin alignment | Actuator absolute-encoder zeroing and reboot; ~11 s |
| Manual positioning | [Manual Calibrate (Rotary Joints)](/fourier-grx-M4/docs/en/tasks/rotary_joint_manual_calibrate) | 4121 | When a custom zero posture is needed | Power off the joints, position them by hand, then write the zero point |
| Manual positioning | [Manual Calibrate · Left Leg (Rotary Joints)](/fourier-grx-M4/docs/en/tasks/rotary_joint_manual_calibrate) | 4122 | For single-leg positioning | Left leg only; the other leg remains under position control |
| Manual positioning | [Manual Calibrate · Right Leg (Rotary Joints)](/fourier-grx-M4/docs/en/tasks/rotary_joint_manual_calibrate) | 4123 | For single-leg positioning | Right leg only; the other leg remains under position control |

> Compatibility: TID 4122 / 4123 require `fourier-grx` v4.4.53 or later; from v4.4.97, TID 4203 refuses to write while any actuator remains enabled, so run ServoOff (TID 36) first. See the [changelog](/fourier-grx-M4/docs/en/changelog) for other version differences.

## Verification

After calibration, the terminal prints a deviation array for each joint. Both checks below must pass:

| Check | Criterion |
|-------|-----------|
| Task completion | The corresponding task's `flag_task_finish` is set; 4120 / 4121–4123 also set `flag_calibration` |
| Deviation array | The absolute value of each joint deviation is ≤ 1° (the printed values are in degrees) |

If the robot returns to IDLE while `flag_task_finish` is not set, the task ended in failure; this is not a successful calibration.

With 4122 / 4123, the robot-wide `flag_calibration` is set only after both legs are calibrated; see [Manual Calibrate (Rotary Joints)](/fourier-grx-M4/docs/en/tasks/rotary_joint_manual_calibrate) for the flag combination.

If any absolute deviation is > 1°, re-run the corresponding calibration task.

After calibration, check the zero posture and left/right symmetry without a patient before running any motion task.

## Troubleshooting

| Symptom | Action |
|---------|--------|
| Auto calibration timeout | Check the actuator for alarms; run Clear Fault (TID 34), Servo On (TID 35), and retry |
| Calibration completes but motion is abnormal | Re-run the calibration task for the affected direction |
| Repeated failures | Save the terminal log and contact technical support |

## Related Links

- [Task Description](/fourier-grx-M4/docs/en/tasks)
- [Auto Calibrate (Rotary Joints) TID 4120](/fourier-grx-M4/docs/en/tasks/rotary_joint_auto_calibrate)
- [Manual Calibrate (Rotary Joints) TID 4121–4123](/fourier-grx-M4/docs/en/tasks/rotary_joint_manual_calibrate)
- [Auto Calibrate (Prismatic Joints) TID 4210](/fourier-grx-M4/docs/en/tasks/calibrate_home_prismatic_joint)
- [Set Home (Rotary Joints) TID 4103](/fourier-grx-M4/docs/en/tasks/set_home_rotary_joint)
- [Servo On TID 35](/fourier-grx-M4/docs/en/tasks/servo_on), [Servo Off TID 36](/fourier-grx-M4/docs/en/tasks/servo_off), [Clear Fault TID 34](/fourier-grx-M4/docs/en/tasks/clear_fault)
- [Changelog](/fourier-grx-M4/docs/en/changelog)
