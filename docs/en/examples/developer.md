---
layout: default
title: Developer API Examples
parent: Examples
nav_order: 2.2
has_toc: true
nav_exclude: true
---

# Developer API Examples

* TOC
{:toc}

The Fourier-GRX Developer API is a secondary development interface provided for low-level development.
It calls the underlying hardware interfaces directly and is intended for low-level development work.

To guarantee real-time performance, these examples must be run on the robot controller.

These examples use the M4L Developer configuration: the current `fourier-grx` provides M4L implementation and configurations only. The legacy M4 `fourier-m4` is no longer maintained; see [Fourier-M4 Firmware](/fourier-grx-M4/docs/en/release/fourier-m4).

## How to Run

> ⚠️ A Developer-interface example *is* the robot control program: it initializes the hardware and runs the control loop inside its own process.
> Stop the running `fourier-grx` main program first, otherwise two processes will contend for the same actuators:
>
> ```bash
> # Stop the main program on the robot controller
> fourier-grx stop
> ```

1. Start the example on the robot controller to take direct control:
    ```bash
    # Activate the development environment (virtual environment at $HOME/fourier-grx/.venv)
    source $HOME/fourier-grx/.venv/bin/activate

    # Clone the example code repository (if not already cloned)
    git clone https://github.com/FFTAI/fourier-grx-M4.git

    # Enter the demo directory and run an example; --config specifies the config file for your robot model
    cd fourier-grx-M4/demo/developer
    python demo_{example_name}.py --config=config_M4L_T1_developer.yaml
    ```

   The bundled `config_M4L_T1_developer.yaml` is for M4LT1; for other models, copy it and adjust `robot.name`, `fi_fsa`, `fi_ioboard`, and related fields.
   On startup the script reads the `--config` file and initializes the hardware (`control_system.developer_mode(...)`), then prints a dictionary with the `fourier_core` / `fourier_grx` versions; the control loop runs on a background thread inside the example's own process. The script ends once the example's algorithm function returns; `demo_move_joint.py` explicitly calls `os._exit(0)` after the final target is sent. If the process does not exit by itself, press `Ctrl+C` in the terminal.
   A relative `--config` path is resolved against the current working directory, so either run from `demo/developer` or pass an absolute path.

### Notes

1. The Developer API requires deeper knowledge of robot internals.
2. It is recommended to become familiar with the User API before using the Developer API.
3. Make sure to back up important configuration files.
4. When debugging, it is recommended to operate in a safe environment.

## Interface Examples

### System Control Examples

| Example Name   | Description                          | Code Path                            |
|----------------|--------------------------------------|--------------------------------------|
| Servo On       | Enable robot actuators               | `demo/developer/demo_servo_on.py`         |
| Servo Off      | Disable robot actuators              | `demo/developer/demo_servo_off.py`        |
| Servo Reboot   | Reboot robot actuators               | `demo/developer/demo_servo_reboot.py`     |
| State Monitor  | Print robot state information        | `demo/developer/demo_print_state.py`      |
| Parameter Config | Set joint PD parameters (control mode and kp / kd) | `demo/developer/demo_set_pid.py`          |
| Set Home       | Sends TID 999; M4L does not register this task, the script warns and ignores it — use 4103 / 4203 instead (see the notes in the script) | `demo/developer/demo_set_home.py`         |

### Motion Control Examples

| Example Name  | Description                                   | Code Path                          |
|---------------|-----------------------------------------------|------------------------------------|
| Move Joint    | Move the four rotary joints to preset targets ([-0.2, 0.2, -0.2, 0.2] rad) over about 2 s at 50 Hz; prismatic joints stay inactive | `demo/developer/demo_move_joint.py`     |
