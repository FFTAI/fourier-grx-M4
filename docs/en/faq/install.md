---
layout: default
title: Installation Issues
parent: FAQ
nav_order: 6.2
nav_exclude: true
---

# Installation Issues

## Installation Interrupted

**Symptom**: The installer exits due to an accident or misoperation.

**Solution**: Simply re-run the installer. Any previously installed content will be cleaned up automatically.

## Firmware Update Reports That the dpkg Frontend Lock Is Held

**Symptom**: After running `fourier-grx update`, the package is downloaded and passes verification, but the installation stage reports an error and exits:

```text
dpkg: 错误: dpkg 前端锁 已被另一个 pid 为 7310 的进程加锁
错误：安装失败 / Error: Installation failed
```

The PID above is only an example and may differ on your device. This error means that another process is holding the dpkg frontend lock.

**Solution**:

1. Save your other work and make sure no system update or software installation is in progress.
2. Run `sudo reboot` to restart the system.
3. Log in again after the restart, rerun `fourier-grx update`, and select the version you were trying to install.

> Note: Do not manually delete `/var/lib/dpkg/lock-frontend` or any other dpkg lock files, as doing so can corrupt the package-management state.

## Robot Model Configuration Failure

**Symptom**: During installation, the installer prompts you to enter a number to configure the robot model, but reports a configuration error and exits after input.

**Solution**:

1. Confirm the input matches the prompt: the robot model and sub-version take **numeric IDs**, while the main version and run type also accept the letters **A/B/C**; do not type the option name as text
2. Restart the installer and reconfigure
