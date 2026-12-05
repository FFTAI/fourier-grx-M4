---
layout: default
title: Startup Configuration File
parent: Reference Guide
nav_order: 3.5
has_toc: true
nav_exclude: true
---

# Startup Configuration File

* TOC
{:toc}

The Startup Configuration File is used in the Fourier-GRX SDK to configure the startup parameters for the robot. Users can customize the robot behavior by modifying this file.

## Startup Configuration File Path

When starting `fourier-grx`, the path to the Startup Configuration File must be specified via the `--config` parameter.
When using `fourier-grx start` to launch the robot, the specific configuration file in use can be found in `~/fourier-grx/run.sh`.

Which configuration file is used depends on the `robot_type`, `robot_version`, and `run_type` fields in `run.sh`.
These fields can be changed either via the `fourier-grx config` command line tool or by editing `run.sh` directly.

For example, if you want to start the robot with a custom configuration file `config_M4L_T1_custom.yaml`, set the `run_type` field in `run.sh` to `custom`:

```bash
robot_type="M4L"
robot_version="T1"

run_type="custom"

# When starting the robot with `fourier-grx start`, ~/fourier-grx/config/m4l/config_M4L_T1_custom.yaml will be used as the configuration file.
```

## Startup Configuration File Contents

The Startup Configuration File is a YAML-formatted file that contains various robot configuration parameters. The following sections describe the available options.

> ℹ️ The “Default” column follows the bundled release / sdk configurations. When a field is entirely absent, the code applies its own fallback: for example `log_level` falls back to `"error"`, `peripheral.use_virtual_panel` / `peripheral.use_virtual_user` fall back to `false`, and `communication.period` / `record.period` fall back to `1.0 s`. Write the required values explicitly in custom configurations instead of relying on code fallbacks.

### Logging

| Parameter  | Description                                                                              | Type    | Default  | Options                                          | User-editable |
|------------|------------------------------------------------------------------------------------------|---------|----------|--------------------------------------------------|---------------|
| log_config | Whether to print startup configuration information                                        | boolean | false    | true, false                                      | Yes           |
| log_level  | Log level                                                                                 | string  | "none"   | "none", "trace", "debug", "warning", "error"     | Yes           |
| log_file   | Log file storage path; applies only to content explicitly directed to the log file        | string  | ""       | "filename", null                                 | Yes           |

### Control System

| Parameter        | Description              | Type    | Default   | Options            | User-editable |
|------------------|--------------------------|---------|-----------|--------------------|---------------|
| device_connected | Whether a device is connected | boolean | true  | true, false        | Yes           |
| hardware_type    | Hardware type            | string  | "X64"     |                    | No            |
| system           | System type              | string  | "LINUX"   |                    | No            |
| mode             | Run mode                 | string  | "debug"   | "debug", "release" | No            |

### Debug

| Parameter                                       | Description                                                    | Type    | Default | Options     | User-editable |
|-------------------------------------------------|----------------------------------------------------------------|---------|---------|-------------|---------------|
| debug: print_imu_state                          | Whether to print raw IMU state information                     | boolean | false   | true, false | Yes           |
| debug: print_joint_position_state               | Whether to print raw joint position state information          | boolean | false   | true, false | Yes           |
| debug: print_joint_velocity_state               | Whether to print raw joint velocity state information          | boolean | false   | true, false | Yes           |
| debug: print_joint_effort_state                 | Whether to print raw joint torque state information            | boolean | false   | true, false | Yes           |
| debug: print_joint_current_state                | Whether to print raw joint current state information           | boolean | false   | true, false | Yes           |
| debug: print_joint_urdf_position_state          | Whether to print joint position state corresponding to the URDF file | boolean | false | true, false | Yes        |
| debug: print_peripheral_virtual_joystick        | Whether to print virtual joystick peripheral state information | boolean | false   | true, false | Yes           |
| debug: print_peripheral_virtual_teleoperation   | Whether to print virtual teleoperation peripheral state information | boolean | false | true, false | Yes         |
| debug: allow_clear_flag_calibration             | Whether `clear_flag_robot_calibration` may clear the robot calibration flag | boolean | false | true, false | Debug only  |
| debug: prismatic_joint_move_offset_max          | MoveOffset single-command relative-adjustment limit in meters, capped at 0.098 | float | 0.02 | (0, 0.098] | Debug only |

### Sub-module Features

| Parameter             | Description                                                                               | Type    | Default | Options     | User-editable                          |
|-----------------------|-------------------------------------------------------------------------------------------|---------|---------|-------------|----------------------------------------|
| dynalink: enable      | Whether to enable the dynamic link data transfer feature                                  | boolean | true    | true, false | Yes                                    |
| sync: enable          | Whether to enable data synchronization (requires dynalink:enable=true)                    | boolean | false   | true, false | No (not yet available)                 |
| rerun: enable         | Whether to enable rerun plotting (requires dynalink:enable=true)                          | boolean | false   | true, false | Yes                                    |
| comm: enable          | Whether to enable legacy communication adapter (requires dynalink:enable=true)            | boolean | false   | true, false | No (not yet available)                 |
| teleoperation: enable | Whether to enable teleoperation (requires dynalink:enable=true)                           | boolean | false   | true, false | Yes (contact technical support to use) |

### Resource Files

| Parameter      | Description                                                                                                          | Type    | Default                          | Options                | User-editable         |
|----------------|----------------------------------------------------------------------------------------------------------------------|---------|----------------------------------|------------------------|-----------------------|
| resource: path | Resource Files path                                                                                                  | string  | "~/fourier-grx/resource/m4l"    | "path/to/resource"     | Yes                   |
| record: enable | Whether to enable data logging (records joint positions, velocities, etc. for debugging; requires dynalink:enable=true) | boolean | false                          | true, false            | Yes                   |
| record: path   | Data log file path                                                                                                   | string  | "~/fourier-grx/record/m4l"      | "path/to/record_file"  | Yes                   |

### Peripherals

| Parameter                               | Description                       | Type    | Default    | Options                  | User-editable |
|-----------------------------------------|-----------------------------------|---------|------------|--------------------------|---------------|
| peripheral: use_joystick                | Whether to use joystick control   | boolean | false      | true, false              | Yes           |
| peripheral: joystick_type               | Joystick type                     | string  | "LUBANCAT" | "XBOX", "PS4", "PS5", "GAMESIR", "LUBANCAT" | Yes       |
| peripheral: use_keyboard                | Whether to use keyboard control   | boolean | false      | true, false              | Yes           |
| peripheral: keyboard_type               | Keyboard type                     | string  | "STANDARD" | "STANDARD"               | Yes           |
| peripheral: use_virtual_panel           | Whether to enable the virtual panel (panel parameters dispatched from the web host / handheld) | boolean | true | true, false | Yes |
| peripheral: use_virtual_user            | Whether to enable virtual user parameters (leg length etc. dispatched from the web host / handheld) | boolean | true | true, false | Yes |
| peripheral: use_virtual_joystick        | Whether to use virtual joystick (legacy key)   | boolean | false      | true, false              | Yes           |
| peripheral: use_virtual_teleoperation   | Whether to use virtual teleoperation | boolean | false   | true, false              | Yes           |

### Robot

| Parameter             | Description       | Type   | Default   | Options                                                                 | User-editable |
|-----------------------|-------------------|--------|-----------|-------------------------------------------------------------------------|---------------|
| robot: name           | Robot name        | string | by model  | "M4LP1", "M4LT1", "M4LT2", "M4LZenoh"                 | No            |
| robot: backend        | Robot communication backend type | string | Required | "Real", "Zenoh" | No            |
| robot: control_period | Control period    | float  | Model-dependent: P1/Zenoh 0.02, T1 0.01, T2 0.005 | Unit: seconds; corresponding to 50/100/200 Hz | No            |
| communication: period | Communication period | float | 0.02   | Unit: seconds (top-level `communication` section) | No            |

> ⚠️ `robot.backend` has no automatic fallback. Use `"Real"` for `M4LP1` / `M4LT1` / `M4LT2`, and `"Zenoh"` for `M4LZenoh`. Startup fails if the name/backend pair is not registered.

> ℹ️ **Robot Model Notes**
>
> Select the model that matches the actual robot. For actuator models, protocols, control periods, and protection behavior, see [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models).

### Sensors

> ℹ️ The current version of the M4L series robots does not integrate external sensor configuration items such as IMU. Sensor data (e.g., battery status) is obtained via the IO board; see [IO Board](#io-board) for related configuration.

### Actuators

| Parameter              | Description                     | Type           | Default      | Options     | User-editable       |
|------------------------|---------------------------------|----------------|--------------|-------------|---------------------|
| actuator: comm_enable  | Whether to enable actuator communication | array(boolean) | [true, ...] | true, false | Yes (edit with care)|

| Parameter        | Description      | Type   | Default      | Options | User-editable |
|------------------|------------------|--------|--------------|---------|---------------|
| fi_fsa: version  | FSA library version | string | Model-dependent: P1 / T1 "v2_async", T2 "v3_async" | "v2_async", "v3_async" | No            |

> ℹ️ `fi_fsa.version` must match the actuator protocol on the actual robot; do not carry over a value from another model. See [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models) for the model-to-protocol mapping.

### IO Board

The IO board (IOBoard) reads the robot's battery status and emergency stop button signal. The SDK loads the matching driver from the `fi_ioboard` section of the startup configuration; the real-robot configurations for P1, T1, and T2 all declare this section (offline and client-only configurations excepted). Actual assembly, interfaces, and the emergency-stop chain are determined by the specification sheet and the robot itself — see [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models). For hardware interfaces, UDP commands, and Python usage, see [IO Board Documentation](/fourier-grx-M4/docs/en/ioboard); this section only lists the `fi_ioboard` configuration items on the M4 SDK side.

| Parameter                          | Description                 | Type   | Default      | Options | User-editable |
|------------------------------------|-----------------------------|--------|--------------|---------|---------------|
| fi_ioboard: version                | IOBoard library version     | string | "v1_async"   |         | No            |
| fi_ioboard: data_upload_frequency  | IOBoard data upload frequency | int  | 1            | Hz      | No            |

| Debug Parameter                | Description                         | Type    | Default | Options     | User-editable |
|--------------------------------|-------------------------------------|---------|---------|-------------|---------------|
| debug: print_ioboard_state     | Whether to print raw IOBoard state  | boolean | false   | true, false | Yes           |
