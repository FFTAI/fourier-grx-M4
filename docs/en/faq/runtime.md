---
layout: default
title: Runtime and Protection Issues
parent: FAQ
nav_order: 6.8
nav_exclude: true
---

# Runtime and Protection Issues

* TOC
{:toc}

## Actuator Error and Return to IDLE

**Symptom**: The log prints `Actuator <i> has error! Error code: <code>`, the task returns to `TASK_IDLE`, and the robot stops the current motion.

**Resolution**:

1. Stop training and provide mechanical support; record the actuator index and error code.
2. Use [Actuator Error Codes](/fourier-grx-M4/docs/en/reference/actuator_error_code) to identify the error type; the host can read `robot.flag_actuator_error` (per-actuator error flags). In the current implementation `grx.robot_error_codes` stays an empty list, so use the log for error codes.
3. For a resettable error, run TID 34 as described in [Clear Fault](/fourier-grx-M4/docs/en/tasks/clear_fault); after clearing, confirm the log stops printing that actuator error and the corresponding entry in `robot.flag_actuator_error` returns to 0.
4. If the code remains or recurs, do not repeatedly clear and force operation. Check actuator power, cabling, mechanical obstruction and node communication, and escalate to engineering if needed; a successful clear does not mean the patient can immediately resume the original training intensity.

## Torque, Velocity or Position Protection Triggered

**Symptom**: One of the following appears:

- `Joint <n> effort too high! ... Entering protection state (servo off).` (joint overload; task switches to `TASK_SERVO_OFF`)
- `Joint <n> velocity too high! ... Entering protection state (servo off).` (velocity protection; task switches to `TASK_SERVO_OFF`)
- `Joint <n> position out of range! ... Entering protection state (servo off).` (position protection; task switches to `TASK_SERVO_OFF`)
- `Torque Protection, over torque ... Exiting to Idle Task.` (task-level torque protection; the task exits to `TASK_IDLE`)

**Resolution**:

1. Robot-side overload / velocity / position protection switches the task to `TASK_SERVO_OFF` (actuators disabled), while task-level torque protection exits the task to `TASK_IDLE`; provide mechanical support and stop training immediately.
2. Read the corresponding flag to identify the protection: joint overload uses `flag_robot_over_load`, velocity protection uses `flag_robot_velocity_protection`, position protection uses `flag_robot_position_protection`, and task-level torque protection uses `flag_robot_torque_protection`; thresholds, position envelopes and latching behavior are described in [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection) and the [User API](/fourier-grx-M4/docs/en/reference/user).
3. Inspect obstruction, cables, patient posture, task parameters or unexpected external force using the joint index and measured values; do not clear the flag before the cause is understood.
4. After eliminating the cause, write the corresponding clear field on `robot/client`: `clear_flag_robot_over_load`, `clear_flag_robot_torque_protection`, `clear_flag_robot_velocity_protection`, or `clear_flag_robot_position_protection`, then re-enable following the safety procedure and verify at low risk. The clear-fault task (TID 34) clears actuator fault codes and does not clear these four robot protection flags. Velocity / position protections are latched; until cleared, other task commands are overridden back to `TASK_SERVO_OFF`. Overload and task-level torque protection also keep their flags latched; confirm the cause is gone before clearing.

## Actuator Communication Timeout Protection

**Symptom**: The log prints `Actuator communication timeout!`, or M4LT2 switches to the high-damping protection task while M4LT1/P1 switches to `TASK_SERVO_OFF`.

**Resolution**:

1. Any actuator timing out continuously for **0.2 s** triggers protection. A partial actuator loss latches `flag_robot_actuator_timeout`; all actuators timing out simultaneously for ≥ 1.0 s follows the e-stop button / total power-loss path.
2. Check the disconnected actuator's power, cable and switch/port connection; inspect its indicator state and the `flag_actuator_timeout` / `flag_actuator_accessible` telemetry.
3. After recovery, write `clear_flag_robot_actuator_timeout` or run the clear-fault task (TID 34). A clear request is rejected while any actuator is still timing out, which is expected protection behavior.
4. M4LT2 in the high-damping task does not resume motion automatically; after confirming safety, switch tasks manually as described in [High-Damping Protection](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping). See [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection) for the complete trigger and clear flow.

## Program Exits Immediately After Startup or Crashes

**Symptom**: The controller prints `main program exception: ...` with a Python traceback, or the terminal closes and the process exits immediately. If it exits on a configuration, self-check or resource error, follow [Initialization Issues](/fourier-grx-M4/docs/en/faq/initialize) first.

**Resolution**:

1. Keep the complete terminal output and read the latest log under `~/fourier-grx/log/`; logging is enabled by default as described in [Program Run Logging](/fourier-grx-M4/docs/en/usage/run_log).
2. Record `fourier-grx version`, `fourier-grx list`, the active configuration path and what was executed before the failure.
3. Confirm no leftover process holds the device, run `fourier-grx stop`, and start again as before; when using background mode, inspect the log file.
4. If the same traceback recurs, do not mask it by repeatedly reinstalling or clearing faults; provide the log, version, configuration and reproduction steps to technical support.

## `fourier-grx web` Cannot Start or the Browser Cannot Open It

**Symptom**: `fourier-grx web` fails to start, or a browser on the same LAN cannot access the page.

**Resolution**:

1. Check whether default port `8000` is occupied; if so use `fourier-grx web --port 8080`.
2. Confirm parameter meanings: `--host` is the robot IP (not the local PC IP), and `--bind` is the web listen address. On a LAN, do not set `--bind` to `127.0.0.1`.
3. If auto-discovery fails, specify the robot directly: `fourier-grx web --host 192.168.137.220`; confirm the PC and robot are on the same subnet and allow UDP `5566` / `9527`.
4. Confirm the controller is running before using `fourier-grx web`; see [Command-Line Tool](/fourier-grx-M4/docs/en/reference/command_line_tool#fourier-grx-web-detailed-instructions).

## Auto-Start Not Working or Still Attempted After Uninstall

**Symptom**: The controller does not start after reboot, or after `fourier-grx uninstall` the system still tries to start the old `run.sh`.

**Resolution**:

1. Run `fourier-grx enable_service` as the logged-in user (without `sudo`) and check that `crontab -l` contains `@reboot .../fourier-grx/run.sh`; `sudo` writes the entry into root's crontab.
2. Check that `auto_start=1` in `~/fourier-grx/run.sh` and that the configuration shown by `fourier-grx list` exists; inspect the latest log under `~/fourier-grx/log/` to identify why startup failed. See [Auto-Start on Boot](/fourier-grx-M4/docs/en/usage/auto_start).
3. Run `fourier-grx disable_service` before uninstalling. `fourier-grx uninstall` removes `~/fourier-grx` and the zip archive but does not automatically remove an existing crontab entry; if it was already uninstalled, check `crontab -l` and remove the residual `run.sh` line.

## Related Links

- [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection)
- [High-Damping Protection (Emergency Stop Response, M4LT2)](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping)
- [Actuator Error Codes](/fourier-grx-M4/docs/en/reference/actuator_error_code)
- [Clear Fault](/fourier-grx-M4/docs/en/tasks/clear_fault)
- [Program Run Logging](/fourier-grx-M4/docs/en/usage/run_log)
- [Command-Line Tool · `fourier-grx web`](/fourier-grx-M4/docs/en/reference/command_line_tool#fourier-grx-web-detailed-instructions)
