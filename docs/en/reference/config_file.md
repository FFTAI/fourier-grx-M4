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

> ℹ️ The “Default” column follows the bundled release / sdk configurations. When a field is entirely absent, the code applies its own fallback: `log_config` is `false`, `log_level` is `"error"`, `log_file` is `null`, `device_connected` is `false`, `mode` is `"debug"`, `hardware_type` is `"X64"`, `hardware_layer` is `"fourier-core"`, and `system` is `"Linux"`; `peripheral.joystick_type` is `"XBOX"` and all other `peripheral.use_*` keys are `false`; `communication.enable` is `false`, and `communication.period` / `record.period` are `1.0 s` (`communication.type` defaults to Zenoh when absent). Write the required values explicitly in custom configurations instead of relying on code fallbacks.

### Logging

| Parameter  | Description                                                                              | Type    | Default  | Options                                          | User-editable |
|------------|------------------------------------------------------------------------------------------|---------|----------|--------------------------------------------------|---------------|
| log_config | Whether to print startup configuration information                                        | boolean | false    | true, false                                      | Yes           |
| log_level  | Log level                                                                                 | string  | "none"   | "none", "trace", "debug", "warning", "error"     | Yes           |
| log_file   | Log file name prefix; the actual file appends `_YYYYMMDD_HHMMSS.log`, and null disables file logging | string  | null     | "filename", null                             | Yes           |

### Control System

| Parameter        | Description              | Type    | Default   | Options            | User-editable |
|------------------|--------------------------|---------|-----------|--------------------|---------------|
| device_connected | Whether a device is connected | boolean | true  | true, false        | Yes           |
| hardware_type    | Hardware type            | string  | "X64"     |                    | No            |
| hardware_layer   | Hardware layer implementation | string | "fourier-core" | "fourier-core", "Zenoh" | No |
| system           | System type              | string  | "Linux"   |                    | No            |
| mode             | Run mode (all bundled M4L configs use "debug") | string  | "debug" | "debug", "release" | No            |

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

The code also reads these `debug` switches (all boolean, default false): `print_joint_urdf_velocity_state`, `print_joint_urdf_effort_state`, `print_peripheral_virtual_keyboard`, `print_peripheral_virtual_mouse`, `print_peripheral_virtual_panel`, `print_joint_application_position_state`, `print_joint_application_velocity_state`, `print_joint_application_effort_state`.

### Sub-module Features

| Parameter             | Description                                                                               | Type    | Default | Options     | User-editable                          |
|-----------------------|-------------------------------------------------------------------------------------------|---------|---------|-------------|----------------------------------------|
| dynalink: enable      | Whether to enable the dynamic link data transfer feature                                  | boolean | true    | true, false | Yes                                    |
| sync: enable          | Whether to enable the internal sync subprocess (SyncClient; also the only entry that starts the legacy `comm` threads; requires dynalink:enable=true for robot data) | boolean | false   | true, false | No (not enabled in shipped configs)    |
| rerun: enable         | Whether to enable rerun plotting (requires dynalink:enable=true)                          | boolean | false   | true, false | Yes                                    |
| dds: enable           | Whether to enable the DDS subprocess (requires dynalink:enable=true)                      | boolean | false   | true, false | Yes (false in all shipped configs)     |
| comm: enable          | Whether to enable legacy communication adapter threads; starts inside the sync subprocess only when `sync.enable=true`, and needs the matching `comm.use_*` protocol switch | boolean | false   | true, false | No (no `comm` section is shipped)      |
| teleoperation: enable | Whether to enable the teleoperation subprocess (reads `teleoperation.hardware_type` etc.; current M4L tasks do not read the virtual teleoperation fields) | boolean | false   | true, false | Yes (no shipped config)                |
| pubsub: enable        | Whether to enable Zenoh PubSub state publishing                                           | boolean | false   | true, false | Yes (true in server configs)           |

### Resource Files

| Parameter      | Description                                                                                                          | Type    | Default                          | Options                | User-editable         |
|----------------|----------------------------------------------------------------------------------------------------------------------|---------|----------------------------------|------------------------|-----------------------|
| resource: path | Resource Files path                                                                                                  | string  | "~/fourier-grx/resource/m4l"    | "path/to/resource"     | Yes                   |
| record: enable | Whether to enable data logging (records joint positions, velocities, etc. for debugging; requires dynalink:enable=true) | boolean | false                          | true, false            | Yes                   |
| record: path   | Data log file path                                                                                                   | string  | "~/fourier-grx/record/m4l"      | "path/to/record_file"  | Yes                   |
| record: period | Data logging period                                                                                                  | float   | 0.02 (shipped release / debug; fallback 1.0 s) | seconds (s) | Yes                   |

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
| peripheral: use_virtual_keyboard        | Whether to enable virtual keyboard input (`grx/client` virtual keyboard fields) | boolean | false | true, false | Yes |
| peripheral: use_virtual_mouse           | Virtual mouse input; the current `fourier_core` config parser drops this key, so setting it in YAML has no effect | boolean | false      | true, false              | No (not forwarded by the parser) |
| peripheral: use_virtual_teleoperation   | Whether to use virtual teleoperation (current M4L tasks do not read this virtual peripheral) | boolean | false   | true, false              | Yes           |

### Robot

| Parameter             | Description       | Type   | Default   | Options                                                                 | User-editable |
|-----------------------|-------------------|--------|-----------|-------------------------------------------------------------------------|---------------|
| robot: name           | Robot name        | string | by model  | "M4LP1", "M4LT1", "M4LT2", "M4LZenoh"                 | No            |
| robot: backend        | Robot communication backend type | string | Required | "Real", "Zenoh" | No            |
| robot: control_period | Control period    | float  | Model-dependent: P1/Zenoh 0.02, T1 0.01, T2 0.005; server configs use 0.0025; fallback 0.02 | Unit: seconds (s) | No            |
| communication: enable | Whether to start the communication server (`SyncServer` and the communication loop) | boolean | true (shipped Real M4L release/debug/sdk/offline/dev; absent in server/client configs, fallback false, loop does not start) | true, false | No            |
| communication: type   | Communication backend type | string | "socket" in shipped Real M4L release/debug/sdk/offline/dev configs; defaults to Zenoh when absent (`config_M4L_Zenoh_debug.yaml` omits it; `*_server.yaml` / `*_client.yaml` have no `communication` section) | "socket", "zenoh" | No            |
| communication: period | Communication period | float | 0.02 (fallback 1.0 s) | Unit: seconds (top-level `communication` section) | No            |

> ⚠️ `robot.backend` has no automatic fallback. Use `"Real"` for `M4LP1` / `M4LT1` / `M4LT2`, and `"Zenoh"` for `M4LZenoh`. Startup fails if the name/backend pair is not registered (config validation only warns on a missing `backend`, but `RobotFactory` looks up `(name, None)` and raises an unregistered-robot error).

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
| fi_fsa: expected_firmware_version | Expected FSA firmware version; a mismatch logs a warning and sets `flag_version_check_error` | string | T2 "3.104.225.222"; unset for P1 / T1 | version string | Yes |
| fi_fsa: data_upload_frequency | FSA data upload frequency (v2_async only, P1/T1) | int | P1 200, T1 500 (fallback 500); T2 uses v3_async, fixed at 500 Hz and ignores this key | Hz | No |

> ℹ️ `fi_fsa.version` must match the actuator protocol on the actual robot; do not carry over a value from another model. See [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models) for the model-to-protocol mapping.

### IO Board

The IO board (IOBoard) reads the robot's battery status and emergency stop button signal. The SDK loads the matching driver from the `fi_ioboard` section of the startup configuration; the real-robot configurations for P1, T1, and T2 all declare this section (offline and client-only configurations excepted). Actual assembly, interfaces, and the emergency-stop chain are determined by the specification sheet and the robot itself — see [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models). For hardware interfaces, UDP commands, and Python usage, see [IO Board Documentation](/fourier-grx-M4/docs/en/ioboard); this section only lists the `fi_ioboard` configuration items on the M4 SDK side.

| Parameter                          | Description                 | Type   | Default      | Options | User-editable |
|------------------------------------|-----------------------------|--------|--------------|---------|---------------|
| fi_ioboard: version                | IOBoard library version     | string | "v1_async"   |         | No            |
| fi_ioboard: expected_firmware_version | Expected IOBoard firmware version; a mismatch logs a warning and sets `flag_version_check_error` | string | P1 / T1 "1.0.0.2", T2 "1.0.0.3" | version string | Yes |
| fi_ioboard: data_upload_frequency  | IOBoard data upload frequency | int  | 1            | Hz      | No            |

| Debug Parameter                | Description                         | Type    | Default | Options     | User-editable |
|--------------------------------|-------------------------------------|---------|---------|-------------|---------------|
| debug: print_ioboard_state     | Whether to print raw IOBoard state  | boolean | false   | true, false | Yes           |

### Zenoh

| Parameter              | Description                                                   | Type    | Default                        | Options         | User-editable |
|------------------------|---------------------------------------------------------------|---------|--------------------------------|-----------------|---------------|
| zenoh: authentication  | Whether to enable Zenoh authentication                        | boolean | false (code fallback false)    | true, false     | Yes           |
| zenoh: path            | Zenoh config directory (holds `user.yaml` and `credentials.txt`) | string | "~/fourier-grx/resource/zenoh" | "path/to/zenoh" | Yes           |
