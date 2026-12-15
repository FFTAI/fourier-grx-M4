---
layout: default
title: Initialization Issues
parent: FAQ
nav_order: 6.3
nav_exclude: true
---

# Initialization Issues

## Configuration File Error

**Symptom**: Robot initialization fails with a configuration file error.

**Solution**:

1. Confirm the robot model is configured correctly — see [Firmware Installation](/fourier-grx-M4/docs/en/quickstart/firmware_install)
2. Restart the robot and try again

## Startup Error Quick Reference

### Configuration File Not Found: `FourierConfig [Errno 2] No such file or directory`

**Symptom**: Startup reports `FourierConfig [Errno 2] No such file or directory` and `Please check config file exist`, and exits while reading the YAML file.

**Resolution**:

1. Run `fourier-grx list` first and check the active `config file path`, including the model and run type in the path
2. If the path contains a wrong model (for example, an M4L robot set to a non-existent T3) or the `run_type` has no matching config file (for example, M4L ships no `teleoperation` config), run `fourier-grx config` and select a combination that is actually shipped with the package
3. When using a custom YAML, confirm the file exists first and is placed at `~/fourier-grx/config/<lowercase-model>/config_<model>_<version>_<run_type>.yaml`
4. For path rules see [Startup Configuration File](/fourier-grx-M4/docs/en/reference/config_file); for commands see [Command-Line Tool](/fourier-grx-M4/docs/en/reference/command_line_tool)

`fourier-grx start` checks that the configuration file exists before launching the controller and exits with an error instead of starting when it is missing. `fourier-grx config` rejects model/run-mode combinations that are not shipped in the package and keeps the previous configuration unchanged. If an install or configuration step is interrupted, the updated scripts prefer restoring the previous settings from `~/fourier-grx-bak/run.sh`.

Do not reinstall the SDK just for this error — reinstalling only redeploys the shipped content and does not fix a wrong model or `run_type` selection.

### `ValueError: Robot not registered`

**Symptom**: The configuration file loads, but startup fails with `ValueError: Robot not registered: ('M4L', 'Real')`.

**Cause**: `robot.name` and `robot.backend` must **exactly match** a registered pair (case-sensitive). The valid M4L combinations are:

- `name: "M4LP1"` + `backend: "Real"`
- `name: "M4LT1"` + `backend: "Real"`
- `name: "M4LT2"` + `backend: "Real"`
- `name: "M4LZenoh"` + `backend: "Zenoh"`

`M4L` is only the series name and is not a valid `name`; `backend` must not be left empty, and values such as `real` or `zenoh` with different casing do not match. See [Startup Configuration File · Robot](/fourier-grx-M4/docs/en/reference/config_file#robot).

### Resource Path Errors: `Resource path ... not exists` / `m4l.urdf does not exist` / `no trajectory files found`

**Symptom**: Startup reports `Resource path <path> not exists`, model loading reports `m4l.urdf does not exist`, or the trajectory playback task reports `no trajectory files found`.

**Resolution**:

1. Check `resource.path` in the configuration file; the shipped M4L configurations use `~/fourier-grx/resource/m4l`
2. Confirm that both `m4l.urdf` and the `trajectory/` directory exist under `~/fourier-grx/resource/m4l`; copying only the trajectories and omitting the URDF breaks model loading
3. See [Resource Files](/fourier-grx-M4/docs/en/reference/resource_file) for the resource directory, and [Startup Configuration File · Resource Files](/fourier-grx-M4/docs/en/reference/config_file#resource-files) for the setting

When `Resource path ... not exists` appears, the program falls back to `resource/<lowercase robot.name>` under the current working directory (for example, `resource/m4lt2` for M4LT2), not to the shipped `resource/m4l` directory. The failure therefore usually reappears as `m4l.urdf does not exist` or `no trajectory files found`.

## Actuator Self-Check Failure

**Symptom**: `self-check` fails, reporting that the actuator at the specified IP cannot be reached.

![Self-check error](/fourier-grx-M4/assets/images/self_check_error.png)

**Troubleshooting**:

1. Check actuator power status (normally it should show a **purple breathing light**)
2. Confirm the wired network connection and static IP configuration
3. Check the integrity of all cable connections
