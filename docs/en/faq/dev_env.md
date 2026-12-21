---
layout: default
title: Development Environment Issues
parent: FAQ
nav_order: 6.6
nav_exclude: true
---

# Development Environment Issues

This page is for developers configuring the User API and Python development environment on the robot's main controller or a workstation on the same LAN; it covers troubleshooting for communication failures and missing runtime dependencies.

## User API Communication Issue

**Symptom**: A User API example stays at `等待连接到机器人...` ("waiting to connect to the robot") for a long time, or never prints `已连接到机器人 <robot IP>:5566`.

Troubleshoot in the following order.

### 1. Network Connection

- Connect to the robot over the wired Ethernet port; disconnect Wi-Fi while troubleshooting to avoid routing conflicts between the two interfaces.
- Confirm the workstation and the robot are on the same subnet. The robot's default static address is `192.168.137.220/24`; configure the workstation with an address in the same subnet, such as another address in `192.168.137.0/24`.
- Broadcast discovery does not cross routers, so the robot cannot be discovered automatically across subnets.

For static address and interface configuration, see [Network Configuration](/fourier-grx-M4/docs/en/faq/network#external-network-access).

### 2. Communication Configuration and Ports

On the robot's main controller, check the communication fields in the active configuration:

```yaml
dynalink:
  enable: true

communication:
  enable: true
  type: "socket"
```

- `communication.enable` must be `true`; the User API uses the socket backend, so `communication.type` is `"socket"`.
- The robot listens on UDP `5566` (data) and uses UDP `9527` (broadcast) for auto-discovery; allow both ports through the firewalls on the workstation and the robot.

The M4L Real-backend (P1 / T1 / T2) `release`, `debug`, and `sdk` configurations shipped with the package have communication enabled. A custom configuration without a `communication` section must add one. For field semantics and data flow, see [Communication Interface](/fourier-grx-M4/docs/en/reference/communication#configuration-parameters).

### 3. Configuration and Service Status

1. Run `fourier-grx list` to check the active `config file path` and run type; the User API examples use the `sdk` run type.
2. Confirm the control program is running: the `fourier-grx start` terminal keeps showing the current task and the process stays up. When started with `fourier-grx background`, check the latest log under `~/fourier-grx/log/`.
3. If the configuration path or run type is wrong, run `fourier-grx config` to reselect them, then restart the control program.

For command details, see [Command-Line Tool](/fourier-grx-M4/docs/en/reference/command_line_tool).

### 4. If the Connection Still Fails

Collect the following information and contact technical support:

- Full `fourier-grx list` output, including the `config file path` and run type
- `fourier-grx version` output
- IP addresses and subnet masks of the workstation and the robot
- The `dynalink` and `communication` sections of the active configuration
- The latest log under `~/fourier-grx/log/`
- The full error message printed by the client

## Dependency Issue

**Symptom**: Importing `fourier_grx` fails with `ImportError: GLIBC_2.34 not found`.

**Cause**: The `fourier_grx` wheels/binaries target the Ubuntu 22.04 build baseline and require glibc 2.34 or later; they cannot be loaded on an older runtime.

### Check the glibc Version

```bash
ldd --version | head -n 1
```

The version in the output must be `2.34` or later; Ubuntu 22.04 LTS meets this requirement.

### Resolution

| Scenario | Action |
|----------|--------|
| The OS is too old | Upgrade to Ubuntu 22.04 LTS or a later version that meets the glibc requirement, then run `fourier-grx setup_uv` to rebuild the environment |
| The old OS must be kept | Install and run the wheels in an environment that matches the build baseline, such as an Ubuntu 22.04 container or a host with glibc ≥ 2.34 |
| Compiling source locally | Install `build-essential` for the compiler and headers |

```bash
sudo apt update && sudo apt install build-essential
```

`build-essential` provides only the compiler toolchain; it does not upgrade glibc and does not fix this import error.

System requirements (as stated in the `fourier-grx` repository README):

- Recommended: Ubuntu 22.04 LTS
- Minimum: glibc 2.34 (the deployment scripts used by `fourier-grx setup_uv`, `release/setup_uv_env.sh` / `release/setup_uv_env_py310.sh`, do not check the distribution or glibc version; verify it yourself. The source-repository `shells/setup_uv_env.sh`, invoked by `install_env.sh`, checks `ldd --version` and prints `请在 Ubuntu 22.04 或更高版本系统上进行开发。` and exits 1 when below 2.34)
- Other distributions and unverified versions: unverified

## `setup_uv` / `setup_uv_py310` Failure

**Symptom**: Running `fourier-grx setup_uv` or `fourier-grx setup_uv_py310` reports one of:

- `错误：未找到 $FOURIER_GRX_HOME 目录，请确认 fourier-grx 已正确安装` (directory not found)
- `错误：uv 安装失败` (uv installation failed)
- `错误：uv 虚拟环境创建失败` (virtual environment creation failed)
- `警告：未找到 $FOURIER_GRX_HOME/whl 目录，跳过 whl 包安装` (wheel directory missing; skipping wheel installation)
- Importing `fourier_grx` still fails after activating the environment (for glibc, see the previous section)

**Troubleshooting**:

1. Confirm that the package and deployment layer are installed first: `~/fourier-grx` must exist and `fourier-grx list` must show a configuration; if not, follow [Firmware Installation](/fourier-grx-M4/docs/en/quickstart/firmware_install).
2. Confirm network access and tools: `ping www.baidu.com`, `curl -I https://astral.sh/uv/install.sh`, `uv --version`. After the script installs `uv`, the command may live in `~/.local/bin`; log in again or run `source ~/.local/bin/env` before retrying.
3. Check Python and disk space: `python3 --version` (3.11 or 3.10) and `df -h`. If virtual environment creation fails, confirm whether `~/fourier-grx/.venv/bin/activate` exists; back up and rebuild a partial directory.
4. Check whether `~/fourier-grx/whl/` exists. `setup_uv_env.sh` / `setup_uv_env_py310.sh` install `fourier_core-*.whl` and `fourier_grx-*.whl` from that directory only when it exists; when it is missing they print a warning and skip wheel installation (the zip produced by the current `Makefile` does not include a `whl/` directory). If that warning appears, put matching wheels into `~/fourier-grx/whl/` yourself or install `fourier-core` / `fourier-grx` from the `fourier-grx` source repository; reinstalling the `.deb` alone does not create that directory.
5. `torch` download or installation failures usually mean the PyTorch package index is unreachable or disk space is insufficient; check proxy/network and disk, then rerun the same `setup_uv` command. If `ImportError: GLIBC_2.34 not found` still appears, use the previous section.

## Related Links

- [User API Examples](/fourier-grx-M4/docs/en/examples/user): how to run them and expected output
- [Communication Interface](/fourier-grx-M4/docs/en/reference/communication): communication fields, ports, and network recommendations
- [Network Configuration](/fourier-grx-M4/docs/en/faq/network): static IP and wired/wireless network switching
- [Development Environment Setup](/fourier-grx-M4/docs/en/examples#development-environment-setup): `setup_uv` and wheel location
- [Command-Line Tool](/fourier-grx-M4/docs/en/reference/command_line_tool): `list`, `start`, `background`, and `config`
