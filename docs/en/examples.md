---
layout: default
title: Examples
nav_order: 2
has_children: true
has_toc: true
nav_exclude: true
---

# Examples

* TOC
{:toc}

This page explains where the examples come from, what environment they require, and where to start.

The examples are available in two locations:

- The `demo/` directory in this repository contains User API, Developer API, raw UDP socket examples, and the offline gait trajectory editor. The interface pages below explain how to obtain and run them.
- The `FourierM4L` branch of the external [Wiki-GRx-Deploy](https://github.com/FFTAI/Wiki-GRx-Deploy.git) repository provides additional M4L-specific examples. The `FourierM4` branch belongs to the legacy `fourier-m4` (no longer maintained); the current `fourier-grx` provides no M4 robot implementation.

These examples cover different levels of development. Choose them according to the interface type, robot model, and runtime environment.

## Example Entry Points

- [User API Examples](/fourier-grx-M4/docs/en/examples/user): For high-level application development. Can run on the robot's main controller or any other computer on the same LAN.
- [Developer API Examples](/fourier-grx-M4/docs/en/examples/developer): For low-level development. Must run on the robot's main controller.
- [Raw UDP Socket Examples](/fourier-grx-M4/docs/en/examples/user#udp-raw-socket-examples-no-sdk-required): Talk to the robot using only the Python standard library and need no `fourier_grx` SDK installation — useful for quickly checking the protocol on a machine without the SDK environment.
- [Gait Trajectory Editor (offline)](/fourier-grx-M4/demo/gait-editor/): Drag joint trajectories, preview the gait animation, and export CSV / JSON at a chosen frequency; does not connect to the real robot.
- For interface field descriptions and protocol details, refer to the [Reference Guide](/fourier-grx-M4/docs/en/reference) alongside these examples.

## External Example Code Repository

Use the following commands to clone the M4L examples from `Wiki-GRx-Deploy`. You do not need to clone this external repository to run the examples under `demo/` in this repository.

### M4L Series Robots

```bash
# Run in the $HOME directory of the robot's main controller
git clone https://github.com/FFTAI/Wiki-GRx-Deploy.git --branch=FourierM4L
cd $HOME/Wiki-GRx-Deploy
```

> ℹ️ Cloning into `$HOME` is recommended, so the examples sit next to the `fourier-grx` installation directory.

> ℹ️ **Legacy M4**: the `FourierM4` branch belongs to the legacy `fourier-m4` (no longer maintained). The current `fourier-grx` configurations and code cover M4L only and provide no M4 robot implementation; see [Fourier-M4 Firmware](/fourier-grx-M4/docs/en/release/fourier-m4) for its legacy installation method and support status.

## Development Environment Setup

The `fourier-grx` tool provides the `fourier-grx setup_uv` command, which sets up a [uv](https://docs.astral.sh/uv/)-based Python 3.11 development environment for robot secondary development with a single command.

```bash
# 1. Build the development environment on the robot's main controller (internet access required)
fourier-grx setup_uv

# 2. Activate it (the virtual environment always lives in $HOME/fourier-grx/.venv)
source $HOME/fourier-grx/.venv/bin/activate

# 3. Check that fourier_grx imports cleanly — no output means success
python -c "import fourier_grx"
```

Notes:

- For a Python 3.10 environment, use `fourier-grx setup_uv_py310` instead; the virtual environment location stays the same.
- `setup_uv` / `setup_uv_py310` install CPU-only `torch`, and install `fourier_core-*.whl` / `fourier_grx-*.whl` from `$HOME/fourier-grx/whl` when that directory exists. The zip/deb produced by the current build scripts does not include a `whl/` directory; when it is missing the script prints a warning and skips wheel installation. To set the environment up by hand, install the remaining dependencies listed in the `pyproject.toml` of the `fourier-grx` source repository, then install `fourier-core` / `fourier-grx` from source or from matching wheels.
- To tell whether the environment is ready: if `python -c "import fourier_grx"` succeeds, the SDK examples in this repository will run. The examples under `demo/udp` do not need this environment at all.
