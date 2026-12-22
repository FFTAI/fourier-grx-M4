---
layout: default
title: Command-Line Tool
parent: Reference Guide
nav_order: 3.7
has_toc: true
nav_exclude: true
---

# Command-Line Tool

`fourier-grx` is the management entry point for the Fourier-GRX-M4 SDK: it deploys the runtime, starts and stops the robot, updates packages, and starts the web debugging interface. This page is written for developers working on the robot's controller computer. It lists every sub-command and documents the installation layers plus the behavior and options of `update`, `version`, and `web`.

## Sub-commands

Run `fourier-grx` in a terminal to list all sub-commands.

| Sub-command       | Description                                                                                         |
|-------------------|-----------------------------------------------------------------------------------------------------|
| `version`         | Display the version plus provenance (branch, variant, release class, commit, build time)            |
| `install`         | Deploy the Fourier-GRX-M4 SDK runtime environment and configure the robot model and run type         |
| `uninstall`       | Remove the `~/fourier-grx` deployment directory                                                     |
| `config`          | Configure the SDK startup parameters                                                                |
| `list`            | List the current SDK startup parameters                                                             |
| `start`           | Start the SDK runtime environment and the robot                                                     |
| `stop`            | Stop the SDK runtime environment and the robot (forcefully kills related processes)                 |
| `enable_service`  | Enable the service so the robot control program starts automatically on reboot                       |
| `disable_service` | Disable the service so the robot control program does not start automatically on reboot              |
| `background`      | Run the SDK runtime environment and robot program in the background                                 |
| `setup_uv`        | Create the uv development environment (Python 3.11) and install the required dependencies            |
| `setup_uv_py310`  | Same as above, using Python 3.10                                                                    |
| `update`          | Check the server for newer versions, then interactively select and install/deploy one                |
| `web`             | Start the web debugging host, accessed from a browser on the same LAN                                |

## The Two Layers of Installation

Installing `fourier-grx` involves two layers with distinct responsibilities; neither replaces the other.

| Layer | Command | Effect |
|-------|---------|--------|
| Package layer | `sudo dpkg -i fourier-grx-<version>-<variant>.deb` | Unpacks the archive into `/usr/share/fourier-grx/` and installs the `fourier-grx` command itself |
| Deployment layer | `fourier-grx install` | Deploys `/usr/share/fourier-grx/fourier-grx.zip` into `~/fourier-grx/`, sets up the runtime, and prompts for the robot model, version, and run type |

After the package layer succeeds, `fourier-grx update` automatically runs the deployment layer and reuses the existing configuration, so an update is normally a single command. On a non-interactive terminal or with `FOURIER_GRX_NO_AUTO_INSTALL=1`, `update` stops at the package layer.

> ⚠️ **Note**
>
> Running `dpkg -i` alone does **not** make the robot use the new version: what actually runs is the old content in `~/fourier-grx/`. Run `fourier-grx install` afterwards.

`fourier-grx install` performs these steps in order:

1. If `~/fourier-grx` already exists, backs the whole directory up to `~/fourier-grx-bak` (any previous backup is overwritten).
2. Deletes `~/fourier-grx` and unpacks `/usr/share/fourier-grx/fourier-grx.zip` into it.
3. Runs `setup.sh` to configure the system environment.
4. Runs `config.sh --from-bak`: if the backup holds a usable configuration, asks whether to reuse it; otherwise goes through the interactive selection.

## `fourier-grx update` Detailed Instructions

`update` fetches the available versions from the Fourier server, downloads and installs the selected `.deb`, and runs the deployment layer after a successful install by default.

### Usage

```bash
fourier-grx update                        # List newer versions from the release index and install interactively
fourier-grx update <version>              # Install a specific version; the variant is read from the installed package
fourier-grx update <version>-<channel>    # Install a specific channel build, e.g. 4.4.53-prerelease
fourier-grx update --help                 # Show help information
```

The variant is the package's platform/model identifier (the deb `X-Variant` field), e.g. `linux-arm64-cpu-m4l-blaze`. The installed package supplies it automatically, and it cannot be passed as an argument.

### Where the Version List Comes From

| Source | Behavior |
|--------|----------|
| Release index | Since client v4.4.77, reads `grx/manifest.json` from the server (maintained by the release pipeline). One request returns every published version of this variant with its release class and `sha256`; entries are in ascending version order with no window limit |
| Fallback probe | When the index cannot be fetched (offline, older server), probes version by version over HTTP HEAD: `patch + 1` through `patch + 20` of the current minor version (stops after 5 consecutive 404s), the next `minor` (`patch` 0–10, stops after 3), and `minor 0` of the next `major` (`patch` 0–5, stops after 3) |
| No newer entry in the index | Additionally spot-checks the immediately next version number with one HEAD request, in case a package was uploaded without being registered in the index |

The fallback probe covers only those windows, so a device on an older release may not see some later patch versions. HEAD confirms only that a package exists, not its release class, so candidates found this way are labeled **release class unknown** rather than being mislabeled as beta or stable. The message `index unavailable, falling back to probing` usually means the device has no internet access, most often because host internet sharing failed; see [Installation Issues](/fourier-grx-M4/docs/en/faq/install#firmware-update-reports-the-release-index-is-unavailable-and-falls-back-to-probing).

### Workflow

1. Reads the installed version number and variant from the deb record.
2. Fetches the release index and collects all versions of this variant newer than the installed one, with their `sha256`; falls back to version-by-version probing when the index is unavailable.
3. Lists the candidates and marks the latest: index entries show their release class, probe entries show **release class unknown**.
4. Prompts for a version number: press Enter to install the latest, or enter `n` to cancel.
5. Downloads the selected `.deb` and verifies it against the `sha256` recorded in the index; a mismatch aborts the installation, while a version with no checksum record is reported and installed without verification. Then runs `sudo dpkg -i` and, after a successful install, the deployment layer by default.

### Example Output

An excerpt of the list and prompt follows (version numbers are illustrative):

```text
Current version : 4.4.71
Current variant  : linux-arm64-cpu-m4l-blaze

Found the following newer versions:
  [1] v4.4.72  fourier-grx-4.4.72-linux-arm64-cpu-m4l-blaze.deb  [正式版本 · 长期支持]
  [2] v4.4.73  fourier-grx-4.4.73-linux-arm64-cpu-m4l-blaze.deb  [内测构建]
  ...
  [7] v4.4.78  fourier-grx-4.4.78-linux-arm64-cpu-m4l-blaze.deb  [正式版本 · 长期支持]
  ...
  [31] v4.4.103  fourier-grx-4.4.103-linux-arm64-cpu-m4l-blaze.deb  [正式版本 · 长期支持]  ← latest

Select the version number to install (press Enter for latest [31], or n to cancel):
```

Release-class labels are printed in Chinese: `[正式版本 · 长期支持]` is an official, long-term-supported release, `[内测构建]` an internal build, and `[预发布]` a pre-release. After you choose, the client prints `Downloading: …`, `checksum ok: <sha256>`, and `Installing: …`.

### Pre-release Channel

Pre-release builds carry `prerelease` as the last segment of both the file name and the `X-Variant`, keeping the model segment unchanged — e.g. `fourier-grx-4.4.53-linux-arm64-cpu-m4l-prerelease.deb`. A `blaze` suffix identifies the delivery channel, not official status; the release class of each version is recorded in the [changelog](/fourier-grx-M4/docs/en/changelog).

The automatic probe builds file names from the installed package's `X-Variant` (`...-blaze`), so it never finds a pre-release package. Pre-release packages can only be installed explicitly; this form replaces the last segment of the variant with `prerelease` while the model part still comes from the installed package:

```bash
fourier-grx update 4.4.53-prerelease
```

The syntax requires client v4.4.53 or later; on earlier versions, install pre-release packages manually with `sudo dpkg -i <deb>`.

### Notes

- **Packages without variant information**: some early debs have no `X-Variant` field. `update` reports an error and exits, and there is no argument to pass the variant manually. Install a newer `.deb` with `sudo dpkg -i` first, then run `fourier-grx update`.
- **Network**: the update process requires access to the Fourier package server; make sure the network connection is working.
- **Permissions**: only system-level steps (installing the `dpkg` package, `apt`, `nmcli`, etc.) need `sudo`, and `update` prompts for the password itself when it runs `dpkg`. Do not put `sudo` in front of the whole `fourier-grx` management command: `install`, `config`, `list`, and the rest run as the logged-in user — see [Avoid Running fourier-grx Management Commands with sudo](/fourier-grx-M4/docs/en/faq/install#avoid-running-fourier-grx-management-commands-with-sudo).

## `fourier-grx version` Detailed Instructions

`version` prints the installed package's version number and provenance fields.

```text
version: 4.4.103
branch:  m4-lfs
variant: linux-arm64-cpu-m4l-blaze
release: stable（正式版本 official release）
commit:  615eb4b31c20-clean
built:   2026-12-22T07:05:02Z
```

| Field | Meaning |
|-------|---------|
| `version` | dpkg package version |
| `branch` | Branch the build was made from |
| `variant` | Platform / model / build type; decides which packages `fourier-grx update` matches |
| `release` | Release class: `stable` (official, long-term supported), `beta` (internal build), `prerelease` |
| `commit` | 12-character commit id; a `-dirty` suffix means the working tree had uncommitted changes, and such packages must not be shipped |
| `built` | Build time (UTC) |

The values come from the deb metadata, so `dpkg -s fourier-grx` shows the same information. Packages from 4.4.77 and earlier lack `X-Release-Class` / `X-Commit`; the command then prints only the fields that exist plus a note about the older package. If fourier-grx was not installed with dpkg, it prints an error and exits non-zero.

## `fourier-grx web` Detailed Instructions

`web` starts a LAN web debugging interface on the robot's controller computer; see [M4L Robot · Web Debugging over the LAN](/fourier-grx-M4/docs/en/quickstart/m4l#web-debugging-over-the-lan).

```bash
fourier-grx web                            # Auto-discover the robot, listen on 0.0.0.0:8000
fourier-grx web --host 192.168.137.220     # Skip auto-discovery and set the robot IP directly
fourier-grx web --port 8080                # Change the web service port
fourier-grx web --bind 127.0.0.1           # Change the web service bind address
```

| Option | Default | Description |
|--------|---------|-------------|
| `--host` | none | The robot's IP address; when omitted, the robot is discovered automatically via UDP 9527 broadcasts |
| `--robot-port` | `5566` | The robot's UDP data port |
| `--bind` | `0.0.0.0` | The web service bind address; leave the default to allow LAN access |
| `--port` | `8000` | The web service listen port |

> ⚠️ **Note**: `--host` points at the robot, `--bind` at the web service itself. They are different things — do not mix them up.

Once started, open `http://<robot-IP>:8000` in a browser on any computer in the same LAN, and press `Ctrl+C` to quit.

## Related Links

- [Firmware Installation](/fourier-grx-M4/docs/en/quickstart/firmware_install): first-time installation
- [Firmware Update](/fourier-grx-M4/docs/en/quickstart/firmware_update): version upgrade
- [Installation Issues](/fourier-grx-M4/docs/en/faq/install): `sudo` usage, robot still running the old version after an update, and related troubleshooting
- [Changelog](/fourier-grx-M4/docs/en/changelog): release records for each version
