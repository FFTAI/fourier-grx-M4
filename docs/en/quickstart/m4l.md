---
layout: default
title: M4L Robot
parent: Quick Start
nav_order: 1.5
has_toc: true
nav_exclude: true
---

# M4L Robot

This page is for developers using an M4L-series robot (M4LT1, M4LT2, or M4LP1) for the first time. It covers power-on, login, starting the control program, gamepad operation, web debugging, and running the example programs.

* TOC
{:toc}

## Prerequisites

| Item | Requirement |
|------|-------------|
| Model | M4LT1 / M4LT2 / M4LP1. See [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models) for actuator models, control periods, and emergency-stop behavior. |
| Network | The controller's wired port uses static IP `192.168.137.220/24`. Images from 20260805 onward configure it automatically after flashing; on older images, `fourier-grx install` configures it during first-time installation. If no router is available, share WiFi from a laptop or tablet to the wired port as described in [Network Connection and Remote Login](/fourier-grx-M4/docs/en/usage/network_connection). |
| Gamepad | Connect a USB gamepad to the controller. |
| E-stop | Location: the red hardware emergency-stop button on the backpack. |

## Power-On and Login

### Power-On

1. Confirm the hardware emergency-stop button is released.
2. Press the power button on the backpack (battery icon).
3. Confirm all joint actuator indicators show a **slow purple blink** (normal operating state).

### Local Login

Connect an HDMI monitor and a USB keyboard/mouse to the controller. The system desktop appears after boot.

| Item | Value |
|------|-------|
| Username | `cat` |
| Password | `temppwd` |

### Remote Login

From a computer on the same subnet, log in over SSH:

```bash
ssh cat@192.168.137.220
```

Use the same credentials as local login.

## Starting the Control Program

The robot ships with the `fourier-grx` package preinstalled, but preinstallation is not a completed first-time installation: `dpkg` installs only the `fourier-grx` command, while `fourier-grx install` deploys the runtime content under `~/fourier-grx` and configures the wired static IP, robot model, and run mode. See [Firmware Installation](/fourier-grx-M4/docs/en/quickstart/firmware_install).

For version upgrades on an installed robot, use [Firmware Update](/fourier-grx-M4/docs/en/quickstart/firmware_update).

Confirm the USB gamepad (or keyboard) is connected to the controller, then start the control program on the controller:

```bash
fourier-grx start
```

The terminal shows the active task after startup. If the process exits immediately or reports an error, see [Troubleshooting](#troubleshooting).

## Gamepad Operation

The shipped M4L debug configs enable the keyboard (`use_keyboard: true`) and disable the gamepad (`use_joystick: false`) by default; to use a gamepad, set `use_joystick: true` and disable `use_keyboard` in the active config (see [Run Modes](/fourier-grx-M4/docs/en/reference/run_type)). Button labels depend on `peripheral.joystick_type`: the shipped default is `LUBANCAT`; with the XBOX layout, `square` is A, `triangle` is X, and `logo` is Logo. Other gamepads may use different names; confirm the active task in the `fourier-grx start` terminal before operating.

### Normal Operation

1. With `use_joystick: true`, press the walk shortcut (`triangle`; `X` on the XBOX layout) to enter **Walking Mode**.
2. The leg joints unlock and the robot is ready to walk.

### Faults and Emergency Stop

| Trigger | Software response | Recovery |
|---------|-------------------|----------|
| Gamepad `logo` button | Stops all motion immediately and disables all joints | Remove the fault, re-enable the joints, and switch tasks |
| Hardware e-stop (M4LT2) | Automatically switches to high-damping protection `TASK_ROTARY_JOINT_HIGH_DAMPING` (TID 4600) | Remove the trigger, then switch to another task manually, such as `TASK_STAND_CONTROL` |
| Hardware e-stop (M4LT1 / M4LP1) | The protection path switches to `TASK_SERVO_OFF` (TID 36); when commands are reachable, the joints no longer output torque | Remove the trigger, then re-enable the joints |

After a `logo` disable, the robot goes limp. Support the robot before pressing `logo` to prevent damage.

When M4LT2 enters high damping, the rotary joints stay enabled and output damping torque only while the 38 V bus remains powered and commands are reachable. Limbs can still move or sag slowly and require external support. The state of non-rotary joints depends on the previous task. The mode persists until you switch to another task manually.

High damping differs from the `logo` disable flow; neither disabling nor high damping is an independent physical power disconnect. See [High-Damping Protection Task](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping) and [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety) for details.

High-damping protection is available from `fourier-grx` v4.4.3 and applies to M4LT2 only; see the [Changelog](/fourier-grx-M4/docs/en/changelog) for other version differences.

## Web Debugging over the LAN

With the control program running, start the web debugging service on the controller:

```bash
fourier-grx web
```

`fourier-grx web` discovers the robot over UDP broadcast, so no IP is required. If discovery fails, for example across subnets, pass the robot IP:

```bash
fourier-grx web --host 192.168.137.220
```

Open `http://192.168.137.220:8000` in a browser on any computer in the same LAN.

| Feature | Description |
|---------|-------------|
| Live state | Connection state, active task, error codes, battery, IMU attitude, and joint position / velocity / torque, refreshed at about 10 Hz |
| Task dispatch | All task buttons, grouped; risky commands (servo off, reboot, set home) require confirmation; a persistent emergency-stop button sits in the lower-right corner |
| Virtual panel | Sliders, switches, and start / stop / pause / resume, as a substitute for the gamepad when tuning parameters and starting or stopping tasks |
| Run log | Every dispatched task command, joystick, and panel value is printed to the terminal running `fourier-grx web` |

> ⚠️ **Note**
>
> - Panel changes are **not sent automatically** — click **Send** on the card to dispatch them.
> - PAUSE stays set across task changes. RESUME clears it and may immediately resume trajectory playback. Walking and marking time can latch a pause and require task re-entry after RESUME.
> - A successful Web emergency stop request confirms local UDP transmission only. Check the robot state to verify execution.
> - Joystick and panel values are **latched** on the robot: the last value sent stays in effect until a new value overwrites it; switching tasks does not reset the latched values. Pressing **Reset** only returns the pointer to zero — **it does not stop the robot**.

For options and port details, see [Command Line Tool · `fourier-grx web`](/fourier-grx-M4/docs/en/reference/command_line_tool#fourier-grx-web-detailed-instructions).

> ℹ️ Patient management, training settings, reports, and EEG integration are provided by the on-site M4 upper computer. `fourier-grx web` is intended for engineering debugging and quick troubleshooting.

## Secondary Development

The development environment is built with `fourier-grx setup_uv` (Python 3.11) or `fourier-grx setup_uv_py310` (Python 3.10) and requires internet access; full setup and verification commands are in [Examples · Development Environment Setup](/fourier-grx-M4/docs/en/examples#development-environment-setup). The steps below assume the environment is set up.

### Sync the Example Code

```bash
git clone https://github.com/FFTAI/Wiki-GRx-Deploy.git --branch=FourierM4L
cd $HOME/Wiki-GRx-Deploy
```

### Start the SDK Control Program

Select the configuration file for your model:

| Model | Configuration file |
|-------|--------------------|
| M4LT1 | `$HOME/fourier-grx/config/m4l/config_M4L_T1_sdk.yaml` |
| M4LT2 | `$HOME/fourier-grx/config/m4l/config_M4L_T2_sdk.yaml` |
| M4LP1 | `$HOME/fourier-grx/config/m4l/config_M4L_P1_sdk.yaml` |

```bash
source $HOME/fourier-grx/.venv/bin/activate

# M4LT1
$HOME/fourier-grx/run.bin --config=$HOME/fourier-grx/config/m4l/config_M4L_T1_sdk.yaml

# M4LT2
$HOME/fourier-grx/run.bin --config=$HOME/fourier-grx/config/m4l/config_M4L_T2_sdk.yaml

# M4LP1
$HOME/fourier-grx/run.bin --config=$HOME/fourier-grx/config/m4l/config_M4L_P1_sdk.yaml
```

When the terminal prints `You can start playing with the robot right now.`, the program has started successfully.

### Run an Example Program

```bash
python $HOME/Wiki-GRx-Deploy/user/demo_walk.py
```

The example enters walking mode. Run it on the controller or on a computer in the same LAN with the same SDK environment installed.

## Verification

After completing the steps above, confirm each item:

| Check | Pass criterion |
|-------|----------------|
| Remote login | `ssh cat@192.168.137.220` opens a shell on the controller |
| Control program | `fourier-grx start` shows the active task in the terminal and the process stays running |
| Web debugging | `http://192.168.137.220:8000` opens in a browser and live state refreshes |
| Example program | `python $HOME/Wiki-GRx-Deploy/user/demo_walk.py` starts and the robot enters walking mode |

## Troubleshooting

| Symptom | Check / action | Reference |
|---------|----------------|-----------|
| `fourier-grx: command not found` | The package is not installed. Complete the `dpkg` installation and `fourier-grx install`, then select the model and run mode. | [Firmware Installation](/fourier-grx-M4/docs/en/quickstart/firmware_install) |
| Startup reports a missing configuration file or an unregistered model | Run `fourier-grx list` to inspect the active configuration, then `fourier-grx config` to reselect the model and run mode. | [Initialization Issues](/fourier-grx-M4/docs/en/faq/initialize), [Firmware Installation](/fourier-grx-M4/docs/en/quickstart/firmware_install) |
| Cannot ping or SSH to `192.168.137.220` | Check the cable and subnet. Older images may still use DHCP; use network sharing if no router is available. | [Network Connection and Remote Login](/fourier-grx-M4/docs/en/usage/network_connection) |
| Actuator self-check fails | Confirm the hardware e-stop is released, the actuators are powered, and the indicators show a slow purple blink. | [Initialization Issues · Actuator Self-Check Failure](/fourier-grx-M4/docs/en/faq/initialize#actuator-self-check-failure) |
| The gamepad does not respond or buttons differ | Check the USB connection. Confirm the active task shown in the `fourier-grx start` terminal and the button mapping for your gamepad. | [Gamepad Behavior](/fourier-grx-M4/docs/en/reference/task_lifecycle#9-gamepad-behavior) |
| The web page does not open | Confirm the computer is on the same subnet, port `8000` is free (or use `--port 8080`), and `--host` points to the robot; `--bind` must not be `127.0.0.1`. | [Command Line Tool · `fourier-grx web`](/fourier-grx-M4/docs/en/reference/command_line_tool#fourier-grx-web-detailed-instructions) |
| The robot does not move after an emergency stop | M4LT2 stays in high damping until another task is selected; after a `logo` disable or `TASK_SERVO_OFF`, re-enable the joints. | [High-Damping Protection](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping), [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety) |

## Related Links

- [Firmware Installation](/fourier-grx-M4/docs/en/quickstart/firmware_install): first-time installation, network configuration, and model selection
- [Firmware Update](/fourier-grx-M4/docs/en/quickstart/firmware_update): version upgrades for installed robots
- [Network Connection and Remote Login](/fourier-grx-M4/docs/en/usage/network_connection): network sharing and SSH login without a router
- [Command Line Tool](/fourier-grx-M4/docs/en/reference/command_line_tool): `fourier-grx start`, `web`, `config`, and related commands
- [Examples](/fourier-grx-M4/docs/en/examples): development environment, User API, and Developer API examples
- [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models): actuators, control periods, and protection behavior for each M4L model
