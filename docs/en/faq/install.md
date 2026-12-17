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

## SSH Disconnects During Installation or Update

**Symptom**: After running `fourier-grx install` or `fourier-grx update` over SSH, the terminal freezes after a while and reports that the connection is closed.

**Cause**: The deployment layer reconfigures the wired network: it sets the static address `192.168.137.220/24` and reactivates the connection with `nmcli connection down/up`. If SSH uses this wired connection, the session drops while the connection is rebuilt, and the installer may stop along with the session.

Stop all robot tasks and provide mechanical support before starting an installation or update.

**Solution**:

1. Prefer a local terminal on the robot's controller computer (with a monitor and keyboard attached).
2. If you can only work remotely, run the command inside a `tmux` session when `tmux` is already available; after the disconnect, reconnect with `ssh cat@192.168.137.220` and use `tmux attach` to return to the session and check progress.
3. After reconnecting, run `fourier-grx list` first to confirm the robot model and run type; only if the configuration is confirmed missing or wrong, run `fourier-grx config` to set it again.
4. Do not reinstall blindly just because the connection dropped: `fourier-grx install` first backs up the existing `~/fourier-grx` to `~/fourier-grx-bak`, overwriting any existing backup. If the previous run already left the only copy of the old configuration there, another install will overwrite it.

## Firmware Update Reports the Release Index Is Unavailable and Falls Back to Probing

**Symptom**: After running `fourier-grx update`, the following appears after `Checking for updates...`:

```text
发布索引不可用，退回逐个探测 / index unavailable, falling back to probing
```

**Cause**: Since v4.4.77, the client reads the release index `https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/manifest.json` to obtain the full version list, release class and `sha256` for the installed variant. If the device cannot reach this URL, it prints this message and falls back to the legacy version-by-version HEAD probe. This means **the release index could not be read**; it is not the same as a package download failure, and the command may still list versions found by probing.

**The most common cause is failed internet sharing from the host PC**: the Windows host did not share its internet connection with the LubanCAT controller, the shared adapter stopped working after a restart or network change, or IPv6 / DNS resolution is misconfigured, leaving the controller without internet access. Other possible causes include a device-side proxy or HTTPS certificate problem, an incorrect system clock, or a temporarily unavailable release index.

**Impact**:

- The fallback probe covers only limited version windows, so a device on an older release may not see some later patch versions;
- Candidates found by probing are labeled `release class unknown`, so official builds, internal builds and pre-releases cannot be distinguished;
- No `sha256` record is available in the index, so after selection the client prints `no sha256 in index, skipping verification` and skips download verification.

**Solution**:

1. First confirm that host internet sharing works: on the device, run `ping www.baidu.com`. If DNS resolution or connectivity fails, host internet sharing is usually not active; re-enable sharing as described in [Network Connection and Remote Login](/fourier-grx-M4/docs/en/usage/network_connection) (disable IPv6 on the Windows shared adapter if needed), or follow [Domain Name Resolution Fails When Downloading Firmware](#domain-name-resolution-fails-when-downloading-firmware).
2. Once the device has internet access, check HTTPS access to the release index:

    ```bash
    curl -I --max-time 10 https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/manifest.json
    ```

    A healthy response is `HTTP/1.1 200 OK` or `HTTP/2 200`. If `ping` works but the index still cannot be read, check the device proxy, system clock and certificate configuration, or retry later.
3. Wait for the fallback probe to finish. If it lists the intended version and the version number is confirmed correct, installation can still proceed, but it skips the `sha256` check and is not recommended when the package source cannot be verified. After restoring the network, run `fourier-grx update` again and confirm that the fallback warning is gone and candidates show their release class.
4. When the target version is known, run `fourier-grx update <version>` directly; if the index is still unavailable, verification is still skipped. For a fully offline device, download the `.deb` on a networked computer, confirm its `sha256` against the release index, copy it to the device, and follow [Firmware Update · Option 2](/fourier-grx-M4/docs/en/quickstart/firmware_update#option-2-manual-package-installation).

## Update Succeeds but the Robot Still Runs the Old Version

**Symptom**: `fourier-grx update` reports that the installation succeeded and `fourier-grx version` shows the new version number, but the robot still runs the old version.

**Cause**: `fourier-grx version` reports the dpkg package version, while the robot actually runs what is deployed in `~/fourier-grx/`. Since **v4.4.93**, only `update` on an interactive terminal continues into the deployment layer after `dpkg` succeeds; on a non-interactive terminal or with `FOURIER_GRX_NO_AUTO_INSTALL=1`, only the package is installed. If the new version has been deployed but the control program has not been restarted, the running process also remains on the old version.

**Solution**:

1. Check how the update was run. With a **client older than v4.4.93**, on a non-interactive terminal, or with `FOURIER_GRX_NO_AUTO_INSTALL=1`, run `fourier-grx install` as the logged-in user (without `sudo`) and choose to reuse the old configuration from `~/fourier-grx-bak`. If the interactive update has already completed automatic deployment, do not run `install` again; continue to the next step.
2. Once the robot is in a safe state, run `fourier-grx stop`, then restart with `fourier-grx start` or `fourier-grx background`, matching the previous launch method. You can also reboot the system.
3. Check the `fourier_grx version:` line at the start of the new startup log to confirm the running version; logs are under `~/fourier-grx/log/`.

## Avoid Running fourier-grx Management Commands with sudo

**Symptom**: After running management commands with `sudo fourier-grx ...`, configuration changes do not take effect and auto-start does not work as expected.

**Cause**: The tool uses `$HOME/fourier-grx` as its deployment directory and registers auto-start in the current user's `crontab`. With Ubuntu's default `sudo` configuration, `$HOME` changes to `/root`, so the commands read and write `/root/fourier-grx` and the `@reboot` entry goes into root's `crontab`; the logged-in user never sees those changes, and the entry may fail at boot because `/root/fourier-grx/run.sh` does not exist.

**Solution**:

1. Only system-level steps need `sudo`: `fourier-grx update` prompts for the password itself when it runs `dpkg`, and the deployment scripts elevate individual system operations on their own. Never put `sudo` in front of the whole command.
2. Run `install`, `config`, `list`, `start`, `stop`, `background`, `enable_service`, `disable_service`, `setup_uv`, and `web` as the logged-in user.
3. If `sudo` was already used by mistake, start with read-only checks: `ls ~/fourier-grx`, `sudo ls /root/fourier-grx`, `crontab -l`, and `sudo crontab -l` to see where the configuration and the auto-start entry went. If `/root/fourier-grx` exists, back it up with `sudo cp -a /root/fourier-grx ~/fourier-grx-sudo-bak`, then rerun `fourier-grx install` as the logged-in user and run `fourier-grx enable_service` again if needed. Until the state is clear and backed up, do not delete `/root/fourier-grx` or edit root's `crontab`.

## Robot Model Configuration Failure

**Symptom**: During installation, the installer prompts you to enter a number to configure the robot model, but reports a configuration error and exits after input.

**Solution**:

1. Confirm the input matches the prompt: the robot model and sub-version take **numeric IDs**, while the main version and run type also accept the letters **A/B/C**; do not type the option name as text
2. Restart the installer and reconfigure

## Domain Name Resolution Fails When Downloading Firmware

**Symptom**: When running download commands such as `wget` on the LubanCAT, it reports `Temporary failure in name resolution` or `Could not resolve host`, and the internet is unreachable.

**Solution**:

1. Confirm the image flashed is [20260805_ubuntu-22.04-desktop-arm64-lubancat-4.img.xz](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/20260805_ubuntu-22.04-desktop-arm64-lubancat-4.img.xz)
2. Run `ifconfig` and confirm the IP address is in the `192.168.137.xxx` subnet
3. Try `ping www.baidu.com`. If the ping fails, the host PC is not sharing its network with the LubanCAT successfully; restart network sharing on the host PC. For the configuration steps, see [Network Connection and Remote Login](/fourier-grx-M4/docs/en/usage/network_connection)
4. If resolution still fails, disable IPv6 on the Windows host's wired adapter connected to the LubanCAT; see [Disable IPv6 on the Windows Host's Wired Adapter](/fourier-grx-M4/docs/en/faq/network#disable-ipv6-on-the-windows-hosts-wired-adapter)
5. If none of the above restores access, reboot the whole system
