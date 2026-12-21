---
layout: default
title: Set Home
parent: Task Description
nav_order: 4.05
has_toc: true
nav_exclude: true
---

# Set Home (All Joints)

This page states the availability of TID 999 on M4L and maps it to the dedicated calibration tasks by joint type, for developers and commissioning engineers who configure calibration through the task interface or gamepad.

## Not Implemented

| Task | Task ID (TID) | Control |
|---|---|---|
| Set Home | **999** | Zero setting |

> ⚠️ **This task is not implemented on M4L.** TID 999 is defined in the general robot task table `TaskMenuGRX.TASK_SET_HOME`; `TaskMenuM4L` (the 4000–4999 range) has no matching implementation. Sending 999 neither moves a joint nor establishes a zero reference.
>
> The generic `TaskMenuRobotReal.TASK_SET_HOME` (TID 32) is registered under `RobotName.Base`, but the FSA actuator control-mode mapping has no `SET_HOME` entry, so it is not a valid M4L calibration entry point either; use the calibration tasks in the table below.

## Replacement Tasks

| Replacement task | TID | When to use | Behavior and constraints |
|---|---|---|---|
| [Auto Calibrate (Prismatic Joint)](/fourier-grx-M4/docs/en/tasks/calibrate_home_prismatic_joint) | 4210 | First task after every power-on | Sweeps against the mechanical limit and writes the software zero; the movement phase lasts up to ~120 s, and on timeout it still powers off and writes the current measured position as zero (see the task page) |
| Manual Set Home (Prismatic Joints) | 4203 | After manual locking-pin alignment | Writes the current measured position as the software zero; refuses to write while any actuator is enabled (v4.4.97+), so run TID 36 first |
| [Auto Calibrate (Rotary Joint)](/fourier-grx-M4/docs/en/tasks/rotary_joint_auto_calibrate) | 4120 | Standard rotary calibration after 4210, or when the zero is lost | Boundary detection → power-off drop → application-layer zero write; both feet off the ground |
| [Set Home (Rotary Joint)](/fourier-grx-M4/docs/en/tasks/set_home_rotary_joint) | 4103 | After manual locking-pin alignment, for an actuator-level absolute zero | Servo off → absolute-encoder zeroing → actuator reboot; ~11 s |
| [Manual Calibrate (Rotary Joint)](/fourier-grx-M4/docs/en/tasks/rotary_joint_manual_calibrate) | 4121 | Custom zero posture with both legs positioned by hand | All 8 actuators are powered off; after positioning, ~1 s of samples is averaged into the application-layer zero for the four rotary joints |
| [Manual Calibrate · Left Leg (Rotary Joint)](/fourier-grx-M4/docs/en/tasks/rotary_joint_manual_calibrate) | 4122 | Left-leg positioning only; the right leg stays in support | Only the left leg's rotary joints are powered off and zeroed |
| [Manual Calibrate · Right Leg (Rotary Joint)](/fourier-grx-M4/docs/en/tasks/rotary_joint_manual_calibrate) | 4123 | Right-leg positioning only; the left leg stays in support | Only the right leg's rotary joints are powered off and zeroed |

## Migration

1. Replace every 999 command in host code or operating procedures with the TID above that matches the joint and scenario; do not keep 999 as a calibration entry point.
2. When 4120 is needed, run 4210 before 4120; reversing the order invalidates joint position data.
3. Insert and align the locking pins before manual zero setting (4103 / 4203); manual positioning (4121–4123) does not require pins. Remove all pins after calibration and before any motion task.
4. Exit any motion task before triggering calibration. The replacement tasks power joints off or drive them against mechanical limits; see [Joint Zero Calibration](/fourier-grx-M4/docs/en/usage/calibrate) for the safety requirements.
5. Verify the result as described in [Joint Zero Calibration](/fourier-grx-M4/docs/en/usage/calibrate), and follow its troubleshooting steps on failure. For 4103, 4120, 4121–4123, and 4210, returning to IDLE without setting `task.flag_task_finish` means a failed shutdown, not a successful calibration; standalone 4203 sets the robot calibration flag `robot.flag_calibration` (reported as `robot.flag_robot_calibration`) on completion but never writes `flag_task_finish` (it stays CLEAR), so its failure cannot be judged from that flag alone.

## Related Tasks

- [Joint Zero Calibration](/fourier-grx-M4/docs/en/usage/calibrate): power-on sequence, locking-pin requirements, verification, and troubleshooting.
- [Task Description](/fourier-grx-M4/docs/en/tasks): M4L task table, TID version differences, and unexpanded tasks.
- [Servo On TID=35](/fourier-grx-M4/docs/en/tasks/servo_on), [Servo Off TID=36](/fourier-grx-M4/docs/en/tasks/servo_off), [Clear Fault TID=34](/fourier-grx-M4/docs/en/tasks/clear_fault): enable and recovery operations around calibration.

Compatibility: TID 999 has been an interface placeholder in the general task table since `fourier-grx` v2.2.14; see the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
