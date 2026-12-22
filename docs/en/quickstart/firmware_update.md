---
layout: default
title: Firmware Update
parent: Quick Start
nav_order: 1.3
has_toc: true
nav_exclude: true
---

# Firmware Update

* TOC
{:toc}

This page describes how to upgrade `fourier-grx` on a device that has completed first-time installation; for a new device or one that has not completed installation, see [Firmware Installation](/fourier-grx-M4/docs/en/quickstart/firmware_install).

## Prerequisites

- The device has completed first-time installation, the wired interface uses the static IP `192.168.137.220/24`, and `fourier-grx` runs normally.
- The device can reach the internet when using `fourier-grx update`; otherwise use the manual installation below.
- Record the current configuration for comparison after the update:

```bash
fourier-grx list
```

> ⚠️ **Note**
>
> - The deployment layer always re-runs `setup_static_ipv4.sh`, resetting the wired interface to static IP `192.168.137.220/24`, gateway `192.168.137.1`, and DNS `8.8.8.8,8.8.4.4`. Record any custom values before updating.
> - The script restarts the wired connection and drops any SSH session carried over it. Prefer a local terminal on the robot controller or run the command inside `tmux`; stop robot tasks and provide mechanical support before updating. See [SSH Disconnects During Installation or Update](/fourier-grx-M4/docs/en/faq/install#ssh-disconnects-during-installation-or-update).

## Option 1: Use `fourier-grx update` (Recommended)

`fourier-grx update` reads the installed deb for the current version and variant (`X-Variant`), queries the release index `grx/manifest.json`, and lists every later version of that variant in one request with its release class (official release / internal build / pre-release).

If the index is unavailable, it falls back to version-by-version probing and labels those candidates as having an unknown release class. When the index records a `sha256` for the selected version, the package is verified before `sudo dpkg -i`; otherwise a notice is printed and verification is skipped.

> ℹ️ **Version Compatibility**
>
> v4.4.93 added automatic deployment for `update` on an interactive terminal (earlier clients require `fourier-grx install` after `dpkg`), v4.4.77 switched the version list to the release index, v4.4.53 introduced the `<version>-prerelease` syntax (earlier versions require `sudo dpkg -i` for pre-release packages), and v4.4.78 added provenance fields to `fourier-grx version`; see the [Changelog](/fourier-grx-M4/docs/en/changelog) for full details.

| Purpose | Command | Example |
|---------|---------|---------|
| List newer versions and install interactively | `fourier-grx update` | — |
| Install a specific version | `fourier-grx update <version>` | `fourier-grx update 4.4.53` |
| Install a pre-release build | `fourier-grx update <version>-prerelease` | `fourier-grx update 4.4.53-prerelease` |
| Show command help | `fourier-grx update --help` | — |

The interactive list is sorted by ascending version and marks the last entry `← 最新 latest`; each entry shows its release class. Enter a number to install that version, press Enter to install the latest, or enter `n` to cancel.

When a version is specified, the variant is read from the installed package. Pre-release builds never appear in the automatic probe and must be named explicitly; that form replaces the last segment of the variant with `prerelease` while keeping the model segment from the installed package. See [Command Line Tool · Pre-release Channel](/fourier-grx-M4/docs/en/reference/command_line_tool#pre-release-channel) for channel rules.

After `dpkg` succeeds, automatic deployment backs up the existing `~/fourier-grx` to `~/fourier-grx-bak` (overwriting any previous backup), unpacks the new version, and reuses the configuration found there. If the new version has no matching configuration file, it prompts for the robot model, version, and run mode instead.

On a non-interactive terminal or with `FOURIER_GRX_NO_AUTO_INSTALL=1`, `update` stops at the package layer and `fourier-grx install` must be run separately.

## Option 2: Manual Package Installation

Use this option when the device cannot reach the internet (`fourier-grx update` probing fails) or when a specific historical version is required. Unlike [Firmware Installation](/fourier-grx-M4/docs/en/quickstart/firmware_install), this flow does not require the pre-install network-mode change; refer to the installation page for other installation and model-configuration details.

1. Download the matching `.deb` from the [Firmware Releases](/fourier-grx-M4/docs/en/release) page (the example uses 4.4.53; replace the URL with the required version); if the device has no internet access, download it on a networked computer and copy it to the controller:

    ```bash
    wget https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.53-linux-arm64-cpu-m4l-blaze.deb
    ```

2. Install the package:

    ```bash
    sudo dpkg -i fourier-grx-xxx.deb  # replace xxx with the version number
    ```

3. Deploy the runtime as the logged-in user, without `sudo`:

    ```bash
    fourier-grx install
    ```

If `~/fourier-grx-bak` contains a usable configuration, `fourier-grx install` asks whether to reuse the robot model, version, and run mode from it; if you choose to reconfigure or no old configuration exists, enter the values recorded by `fourier-grx list` before the update. See [Firmware Installation · Robot Model Configuration](/fourier-grx-M4/docs/en/quickstart/firmware_install#robot-model-configuration) for model and run-mode details, and [The Two Layers of Installation](/fourier-grx-M4/docs/en/reference/command_line_tool#the-two-layers-of-installation) for backup and deployment behavior.

> ⚠️ **Note**
>
> Running `dpkg -i` alone does not make the robot run the new version. `fourier-grx` runs what is deployed in `~/fourier-grx/`, so step 3 is required.

## Verify

1. Start the control program; if it is still running, stop it first:

    ```bash
    fourier-grx stop       # if the control program is still running
    fourier-grx start      # or fourier-grx background
    ```

2. Compare the configuration and version:

    ```bash
    fourier-grx list
    fourier-grx version
    ```

The robot model, version, and run mode from `fourier-grx list` should match the values recorded before the update. `fourier-grx version` reports the package version and provenance fields:

```text
version: 4.4.103
branch:  m4-lfs
variant: linux-arm64-cpu-m4l-blaze
release: stable（正式版本 official release）
commit:  615eb4b31c20-clean
built:   2026-12-22T07:05:02Z
```

3. Check the `fourier_grx version:` line at the start of the new startup log to confirm the version the control program actually runs; logs are under `~/fourier-grx/log/`. `fourier-grx version` reports the package version and cannot replace this step.

## Troubleshooting

| Symptom | Action |
|---------|--------|
| `fourier-grx update` cannot read the release index or fails probing | Confirm the device has internet access. If `index unavailable, falling back to probing` appears, failed host internet sharing is the most common cause and fallback candidates lack release class and `sha256` verification. Restore network access as described in [Network Connection and Remote Login](/fourier-grx-M4/docs/en/usage/network_connection) and retry; see [Release Index Unavailable and Falling Back to Probing](/fourier-grx-M4/docs/en/faq/install#firmware-update-reports-the-release-index-is-unavailable-and-falls-back-to-probing). If it still fails, use Option 2. |
| The SSH session drops | Reconnect, then run `fourier-grx list` to check the configuration before doing anything else. Do not rerun `fourier-grx install` just because the connection dropped. See [SSH Disconnects During Installation or Update](/fourier-grx-M4/docs/en/faq/install#ssh-disconnects-during-installation-or-update). |
| The update reports success but the robot still runs the old version | If only the package layer was installed, run `fourier-grx install`, then stop and restart the control program and check the startup log. See [Update Succeeds but the Robot Still Runs the Old Version](/fourier-grx-M4/docs/en/faq/install#update-succeeds-but-the-robot-still-runs-the-old-version). |
| The dpkg frontend lock is held | Reboot and rerun `fourier-grx update`; do not delete `/var/lib/dpkg/lock-frontend` or other lock files. See [Firmware Update Reports That the dpkg Frontend Lock Is Held](/fourier-grx-M4/docs/en/faq/install#firmware-update-reports-that-the-dpkg-frontend-lock-is-held). |
| The robot model or run mode is wrong | Run `fourier-grx config` and select again; see [Firmware Installation · Robot Model Configuration](/fourier-grx-M4/docs/en/quickstart/firmware_install#robot-model-configuration). |

## Related Links

- [Firmware Releases](/fourier-grx-M4/docs/en/release): version list and release notes
- [Firmware Installation](/fourier-grx-M4/docs/en/quickstart/firmware_install): first-time installation and robot model configuration
- [Command Line Tool](/fourier-grx-M4/docs/en/reference/command_line_tool): `update` usage, the two installation layers, and the pre-release channel
- [Installation Issues](/fourier-grx-M4/docs/en/faq/install): SSH disconnects, dpkg locks, and updates that do not take effect
- [Network Connection and Remote Login](/fourier-grx-M4/docs/en/usage/network_connection): share a network and log in over SSH without a router
- [Run Mode](/fourier-grx-M4/docs/en/reference/run_type): Developer Mode vs. Release Mode
