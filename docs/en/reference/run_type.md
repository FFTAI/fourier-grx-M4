---
layout: default
title: Run Modes
parent: Reference Guide
nav_order: 3.6
has_toc: true
nav_exclude: true
---

# Run Modes

* TOC
{:toc}

When installing or reconfiguring `fourier-grx`, you can select different run types. The relevant commands are:

- `fourier-grx list`: List the current configuration parameters, including the run type
- `fourier-grx install`: Install the program software; you will be prompted to select a run type during installation
- `fourier-grx config`: Reconfigure the startup parameters

The available run types are listed below:

- ✅ Available
- ❌ Not available
- ⚠️ Not yet released; functionality incomplete

| No. | Run Modes         | Config Value  | Description                                                                      | End User | Developer |
|-----|------------------|---------------|----------------------------------------------------------------------------------|----------|-----------|
| 1   | release mode     | release       | For factory-deployed robots; uses the **host PC** for robot control by default   | ✅       | ❌        |
| 2   | debug mode       | debug         | For developer debugging; shipped Real-backend M4L configs use the **keyboard** by default | ❌       | ✅        |
| 3   | Teleoperation    | teleoperation | Described in the `config.sh` menu as "gamepad + Pico"; no teleoperation config file is shipped, so selecting it is rejected for the missing `config_<model>_<version>_teleoperation.yaml` | ❌       | ❌        |
| A   | developer mode   | sdk           | For developers using the **SDK** library for debugging                            | ❌       | ✅        |
| B   | server mode      | server        | For the SDK PubSub API; exchanges data with the server over Zenoh                    | ❌       | ✅        |
| C   | Offline debug    | offline       | For **offline** debugging; for internal testing only                              | ❌       | ❌        |

## Debug Mode

The shipped Real-backend M4L debug configs set `use_keyboard: true` and `use_joystick: false`, so the keyboard invokes internal algorithms by default. The currently selected and confirmed task status is printed in the terminal; to see it, start the program from a terminal window. With the keyboard enabled, the arrow keys cycle tasks, Enter confirms, and `ESC` directly triggers `TASK_SERVO_OFF` (36).
To use a joystick instead, set `use_joystick: true` and disable the keyboard in the active config. Task switching then uses combinations of the `L1`, `L2`, `R1`, and `R2` buttons.

- `L1` cycles through task selections; **double-click** `L2` within 0.3 s to confirm and execute a task
- `R1` cycles through module selections; **double-click** `R2` within 0.3 s to confirm and execute a module

> ℹ️ **Note**:
>
> For detailed descriptions of tasks and modules, and for more task function information, refer to the `task/client Interface Protocol (Command Information)` section of the [Reference Guide User API](/fourier-grx-M4/docs/en/reference/user).

On M4L real robots (M4LT1 / M4LT2 / M4LP1), `task_shortcuts` maps `logo` → 36 (`TASK_SERVO_OFF`), `square` → 4020 (`TASK_STAND_CONTROL`), and `triangle` → 4129 (`TASK_ROTARY_JOINT_FORWARD_WALK`); both `cross` and `circle` are `None`, and there is no clear-fault (34) gamepad shortcut. The keyboard shortcut `esc` also maps to 36.

Button labels depend on `peripheral.joystick_type`:

- XBOX: `logo` → Logo button; `square` → A; `triangle` → X (`cross` → Y and `circle` → B are unbound).
- LUBANCAT (default in the shipped M4L configs): `logo` → `BTN_MODE`; `square` → `BTN_TL`; `triangle` → `BTN_NORTH` (see `GamePadControllerLubancat` and `PeripheralJoystick.upload`).

| Feature Name             | Task ID | Has Module | Description                              | Shortcut key and label |
|--------------------------|---------|------------|------------------------------------------|-----------------------------|
| Actuator disable (soft e-stop) | 36 | No        | Disable all robot actuators              | `logo` (XBOX: Logo; LUBANCAT: `BTN_MODE`) |
| Stand posture control    | 4020    | No         | Slowly move all joints back to standing posture | `square` (XBOX: A; LUBANCAT: `BTN_TL`) |
| Passive forward walking  | 4129    | No         | Passive forward walking task (4111 before v4.4.69) | `triangle` (XBOX: X; LUBANCAT: `BTN_NORTH`) |

## Developer Mode

In developer mode, users can refer to the open development interface for secondary development.
The development interface and example programs can be found at:

- Development interface: [Reference Guide](/fourier-grx-M4/docs/en/reference)
- Example programs: [Wiki-GRx-Deploy](https://github.com/FFTAI/Wiki-GRx-Deploy)
