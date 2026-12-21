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

`fourier-grx start` checks that the configuration file exists before launching the controller and exits with an error instead of starting when it is missing. `fourier-grx config` rejects model/run-mode combinations that are not shipped in the package and keeps the previous configuration unchanged. Since `fourier-grx` v4.4.100, an interrupted install restores the previous settings automatically from `~/fourier-grx-bak/run.sh` only during the `config.sh` phase (on configuration failure, script exit, or INT / TERM / HUP); an interruption during extraction or `setup.sh` does not restore `run.sh`, and the previous settings remain in `~/fourier-grx-bak/run.sh` (see [Installation Issues](/fourier-grx-M4/docs/en/faq/install)). A failed `fourier-grx config` write keeps the existing `run.sh`.

Do not reinstall the SDK just for this error — reinstalling only redeploys the shipped content and does not fix a wrong model or `run_type` selection.

### `ValueError: Robot not registered`

**Symptom**: The configuration file loads, but startup fails with `ValueError: Robot not registered: ('M4L', 'Real')`.

**Cause**: `robot.name` and `robot.backend` must **exactly match** a registered pair (case-sensitive). The valid M4L combinations are:

- `name: "M4LP1"` + `backend: "Real"`
- `name: "M4LT1"` + `backend: "Real"`
- `name: "M4LT2"` + `backend: "Real"`
- `name: "M4LZenoh"` + `backend: "Zenoh"`

`M4L` is only the series name and is not a valid `name`; `backend` must not be left empty, and values such as `real` or `zenoh` with different casing do not match. See [Startup Configuration File · Robot](/fourier-grx-M4/docs/en/reference/config_file#robot).

### Resource Path Errors: `path ... not exists` / `m4l.urdf does not exist` / `no trajectory files found`

**Symptom**: Startup reports `Resource path <path> not exists! Set to use current dir path.`, model loading reports `m4l.urdf does not exist`, or the trajectory playback task reports `trajectory load failed: no trajectory files found in <dir>`.

**Resolution**:

1. Check `resource.path` in the configuration file; the shipped M4L configurations use `~/fourier-grx/resource/m4l`
2. Confirm that both `m4l.urdf` and the `trajectory/` directory exist under `~/fourier-grx/resource/m4l`; copying only the trajectories and omitting the URDF breaks model loading
3. See [Resource Files](/fourier-grx-M4/docs/en/reference/resource_file) for the resource directory, and [Startup Configuration File · Resource Files](/fourier-grx-M4/docs/en/reference/config_file#resource-files) for the setting

When the `path ... not exists!` warning appears, the program falls back to `resource/<lowercase robot.name>` under the current working directory (for example, `resource/m4lt2` for M4LT2), not to the shipped `resource/m4l` directory. The failure therefore usually reappears as `m4l.urdf does not exist` or `no trajectory files found`.

### Pre-launch Exit Codes and Configuration Validation Errors

`fourier-grx start` checks the deployed files and configuration before launching the controller. The following errors exit before entering the control loop:

| Output / Error | Cause | Resolution |
|----------------|-------|------------|
| `fourier-grx is not installed, please install it first` (exit code 2) | `~/fourier-grx/run.bin` is missing; the deployment layer is not installed | Run `fourier-grx install` after `sudo dpkg -i` |
| `fourier-grx is not configured` / `Please run 'fourier-grx config' first` (exit code 3) | Robot model/version/run type is not configured in `run.sh` | Run `fourier-grx config` and select again |
| `ERROR: config file not found: ...` (exit code 3) | The model/run-type configuration file does not exist | Follow "Configuration File Not Found" above and [Firmware Installation](/fourier-grx-M4/docs/en/quickstart/firmware_install) |
| `Config is empty. Please provide a valid config YAML file.` | The configuration is empty or cannot be parsed | Restore the shipped config or choose a shipped combination with `fourier-grx config` |
| `Config missing required field: 'robot.name'` (or `'robot'` / other required paths) | Custom YAML is missing a required field | Add the field according to [Startup Configuration File](/fourier-grx-M4/docs/en/reference/config_file) |
| `Config field 'robot.name' must be a non-empty string` / invalid `robot.control_period` type or value | Invalid field type, format or value | Fix the field and restart; `control_period` must be positive |
| `FourierConfig Error: Invalid file type. Please use .json or .yaml file.` | The `--config` file is not `.yaml` or `.json` | Use a `.yaml` shipped config or restore the matching configuration file |

> Custom configurations missing `robot.backend` or `mode` may only log a default-value warning and continue. If the model or runtime behavior differs from expectation, first check whether these optional fields are set explicitly; `fourier-grx list` confirms the active configuration path.

## Actuator Self-Check Failure

**Symptom**: `self-check` fails, reporting that the actuator at the specified IP cannot be reached.

![Self-check error](/fourier-grx-M4/assets/images/self_check_error.png)

**Troubleshooting**:

1. Check actuator power status (normally it should show a **purple breathing light**)
2. Confirm the wired network connection and static IP configuration
3. Check the integrity of all cable connections

The exact startup log line helps locate the node:

| Log | Node | What to check |
|-----|------|---------------|
| `Sensor USB IMU init failed!` | USB IMU | USB connection, interface power and whether the system detects the device |
| `Sensor FI FSE init failed!` | FSE sensor | Sensor cable, power, node ID and communication configuration |
| `Actuator init failed!` | FSA actuator | Actuator power, communication cable, static-IP subnet; confirm no accidental use of an `offline`/`client` config |
| `Robot initialize fail!` + `<id> has no response!` | Joint PD parameter download timeout | Identify the actuator by the logged ID; check its power, cable and address, then restart and retry |
| `Self-check fail! Please check all devices are connected correctly!` | A device still fails after repeated retries | Use the preceding specific log to identify the node; do not only reboot the whole robot and ignore the node ID |

> M4L triggers communication timeout protection **0.2 s** after any single actuator starts timing out (M4LT2 enters high damping; M4LT1/P1 switch to `TASK_SERVO_OFF`). If one leg drops during self-check or operation, restore power/cabling first, then handle the latched flag as described in [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection).

## Firmware Version Mismatch or Node No Response

**Symptom**: During startup, the `Node Version Information:` section may contain:

```text
[IOBoard 0] ip=... no response
[FSA Actuator 0] firmware version mismatch: expected=..., actual=...
[FSE Sensor 0] no response
```

The result is also published as `flag_version_check_error` and `version_check_error_info` and can be read from `grx/server`.

**Resolution**:

1. Confirm that the node type, index and IP match the current model; see [Version Records](/fourier-grx-M4/docs/en/hardware/actuation/versions) for actuator/IOBoard/FSE version records and query methods.
2. On `firmware version mismatch`, compare `expected_firmware_version` in the config with the actual `actual` value. If the expectation belongs to another model baseline, do not flash firmware to match it — restore the correct model configuration. P1/T1 (baseline A: `0.3.12.25` / `0.2.10.20`) and T2 (baseline B: `3.104.225.222`) firmware must not be cross-flashed.
3. If a firmware upgrade is genuinely needed, follow the matching model/baseline [Actuator Firmware](/fourier-grx-M4/docs/en/release/actuator) page and verify the version; record the current firmware, driver and protocol versions before upgrading.
4. On `no response`, check node power, cabling and network address first. Actuators do not necessarily answer ICMP `ping`; confirm with the ARP table and UDP 2334 query rather than treating failed `ping` as proof that the node is offline.
5. Version warnings usually do not block startup, but eliminate them before training, and avoid features that depend on firmware semantics (such as velocity feedforward and high damping) while versions are mismatched.
