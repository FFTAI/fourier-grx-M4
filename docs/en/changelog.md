---
layout: default
title: Changelog
nav_order: 8
has_toc: true
nav_exclude: true
---

# Changelog

This document records all significant updates to the Fourier-GRX-M4 SDK and its documentation.

> **Versioning**
>
> - This page carries two independent version series: documentation site versions `v1.2.x`, which advance with page, navigation and content revisions, and firmware versions `fourier-grx 4.4.x`, which advance with package builds. They evolve independently and do not map one-to-one.
> - Entries are listed newest first; releases sharing a date are ordered by version number, descending.
> - Release entries keep only user-visible changes, installation and compatibility. Build metadata (sha256, `X-Commit`, branch, test counts) lives in the matching section of the [firmware release page](/fourier-grx-M4/docs/en/release/fourier-grx); this page does not duplicate it.
> - Historical entries keep the format they were published in and are not retrofitted to the current template.

## December 2026

### v1.2.101 (2026-12-30)

**fourier-grx 4.4.104 internal build** on the `blaze` channel. **4.4.103** remains the latest official release with long-term support.

- The bundled M4L T2 startup script defaults to the `release` configuration with virtual panel and virtual user input enabled. Check the active mode if the upgrade retained your previous settings.
- The Web panel now holds PAUSE until RESUME clears it. Playback may resume immediately. The emergency stop interface reports local send failures. Check the robot state to confirm execution after sending.
- The Web panel preserves edits made during a request. Persistent faults produce fewer duplicate logs while protection actions and watchdog checks continue at their original frequency.
- The UDP walk example retries stop requests and waits for task completion feedback. The hardware documentation now references the 4.4.104 source.

Install the internal build with `fourier-grx update 4.4.104`. See the [firmware release notes](/fourier-grx-M4/docs/en/release/fourier-grx#44104).

### v1.2.100 (2026-12-22)

**Release**

- 📦 **`fourier-grx` v4.4.103 re-released as an official build**: rebuilt from the `v4.4.103` source with `CHANNEL=stable` and published over the same artifact name, so the package's `X-Release-Class` is now `stable`. The earlier same-named object with the `beta` marker has been overwritten; `fourier-grx update` downloads by the new checksum in the index, so devices that installed the earlier package get the re-release when upgrading to the same version. Rebuild dependencies were pinned to the first build's package versions, and the only source difference is `release/channels.json`, which is not packaged
- ✅ **Install and start verified before upload**: in an Ubuntu 22.04 container, `dpkg -i`, `fourier-grx install`, and a 35-second `fourier-grx start` were run; the version and provenance fields were correct, and after installation the control and communication loops kept running with "You can start playing with the robot right now." in the log and no `ERROR` / `Traceback`. The online object and index were overwritten only after verification passed
- 🏷️ **Tag `v4.4.103` moved to the re-release commit**: it matches the package's `X-Commit`. The tag was force-updated; clones that fetched `v4.4.103` before must run `git fetch --tags --force`
- 📄 The 4.4.103 sections of both release pages now record the re-released package identity, and four `fourier-grx version` sample outputs (Chinese and English) are updated to the new values; `doc_version` is aligned to v1.2.100

**Release page**: [Fourier-GRX firmware 4.4.103](/fourier-grx-M4/docs/en/release/fourier-grx#44103) (official release · long-term support)

### v1.2.99 (2026-12-22)

**Release**

- 📌 **4.4.103 recognised as an official release**: joins 4.4.40, 4.4.43, 4.4.72 and 4.4.78 under long-term support and becomes the recommended version for new deployments. The ledger `fourier-grx/release/channels.json` and the docs mirror `tools/channels.json` record `channel=stable` / `lts=true`; the 4.4.103 row becomes the bold "official release · long-term support", and internal builds 4.4.79–4.4.102 move to "no longer supported"
- ✅ **Release index synced**: `scripts/release_meta.py promote --version 4.4.103` updated `manifest.json` and the artifact's `.meta.json` on COS; `latest[linux-arm64-cpu-m4l-blaze].stable` moves from 4.4.78 to 4.4.103, with all other artifact records unchanged
- ⚠️ **Package not rebuilt**: the 4.4.103 package's `X-Release-Class` is still the `beta` baked in at build time, so `fourier-grx version` on it still prints internal-build wording; release class is defined by the ledger and release index
- 📄 Chinese and English release pages, the release summary pages (`docs/{,en/}release.md`), and the official-release lists at the top of the release page and in the pre-release section now list five versions; the 4.4.103 section is rewritten as "official release (recognised from an internal build)"; site `firmware_version` is now 4.4.103 and `doc_version` is aligned to v1.2.99; DocsGPT benchmark cases update the official list and recommended version

### v1.2.98 (2026-12-17)

**Release type**: `fourier-grx` **v4.4.103 internal build (`blaze` channel, not an official release)**; the current official release remains **4.4.78**, and this build does not replace it.

**User-visible changes**

- **Explicit zero control parameters are now forwarded (fourier-core 3.3.2)**: `JointBase.flash_control_pid()` now tests with `is not None`, so explicit `0.0` values in position / velocity / effort / PD modes are no longer skipped, while `None` still keeps the actuator's existing value
- **Stand task damping warm-up `Kp=0` takes effect**: the 0.2 s warm-up of Stand Motion Control (4020) and Knee-Restricted Stand (4300) now truly runs with `Kp=0` (only `Kd` damping) and restores the medium tier afterwards; the compatibility notes on the stand task pages are updated
- **Hardware baseline sync**: hardware pages and task/runtime baselines now reference `fourier-grx` 4.4.103

**Installation and compatibility**

- Package `fourier-grx-4.4.103-linux-arm64-cpu-m4l-blaze.deb` (`linux/arm64`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.103`
- Built in an Ubuntu 22.04 environment
- ⚠️ No real-machine installation or motion was validated; whether `Kp=0` reaches the actuator during warm-up still needs confirmation with support and an emergency stop ready
- 🏷 **Site version**: `doc_version` is now v1.2.98

**Release page**: [Fourier-GRX firmware 4.4.103](/fourier-grx-M4/docs/en/release/fourier-grx#44103) (internal build · Active)

### v1.2.97 (2026-12-17)

**Release type**: `fourier-grx` **v4.4.102 internal build (`blaze` channel, not an official release)**; the current official release remains **4.4.78**, and this build does not replace it.

**User-visible changes**

- **Rotary calibration position protection window covers return targets**: calibration tasks such as 4104 / 4120 merge the current command target into the protection window each cycle without clamping it to the nominal limits, so a knee return target outside those limits under a drifted zero no longer falsely trips position protection and powers off
- **T1 / T2 rotary auto-calibration registered separately**: adds `TaskM4LT2RotaryJointAutoCalibrate`; calibration algorithm return fields and task flags are renamed (`allow_position_target_beyond_limits`, `request_global_servo_off_on_failure`), the unused uncalibrated beyond-limits switch is removed, and behavior is unchanged
- **Hardware baseline sync**: hardware pages and task/runtime baselines now reference `fourier-grx` 4.4.102; the compatibility note in [Auto Calibrate (Rotary Joint)](/fourier-grx-M4/docs/en/tasks/rotary_joint_auto_calibrate) is updated

**Installation and compatibility**

- Package `fourier-grx-4.4.102-linux-arm64-cpu-m4l-blaze.deb` (`linux/arm64`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.102`
- Built in an Ubuntu 22.04 environment
- ⚠️ No real-machine rotary calibration was validated; drifted-zero scenarios still require mechanical support and an emergency stop ready
- 🏷 **Site version**: `doc_version` is now v1.2.97

**Release page**: [Fourier-GRX firmware 4.4.102](/fourier-grx-M4/docs/en/release/fourier-grx#44102) (internal build · Active)

### v1.2.96 (2026-12-17)

**Documentation Update**

- 📦 **Installation and update troubleshooting expanded**: [Installation Issues](/fourier-grx-M4/docs/en/faq/install) now covers old-configuration recovery after interruption, network/system environment preparation failures, download/checksum/version-selection failures, and missing configuration combinations / unusable old configurations; [Development Environment Issues](/fourier-grx-M4/docs/en/faq/dev_env) adds `setup_uv` / `setup_uv_py310` failure troubleshooting
- 🚀 **Initialization troubleshooting expanded**: [Initialization Issues](/fourier-grx-M4/docs/en/faq/initialize) adds pre-launch exit codes and configuration validation errors, self-check log classification by node, and firmware mismatch / node no-response guidance
- 🛡️ **New runtime and protection FAQ**: [Runtime and Protection Issues](/fourier-grx-M4/docs/en/faq/runtime) covers actuator errors, torque/velocity/position protection, actuator communication timeout, program crashes, `fourier-grx web`, and auto-start/uninstall residue
- 🧭 **FAQ navigation updated**: `docs/en/faq.md` registers the new entries, adds the previously missing "release index unavailable" link, and includes the runtime/protection category
- 🏷 **Site version**: `doc_version` is now v1.2.96

### v1.2.95 (2026-12-17)

**Site Update**

- 🖼️ **DocsGPT chat widget supports image uploads**: site config adds `docsgpt.allowed_file_extensions` with `.png` / `.jpg` / `.jpeg` / `.webp`; the widget include passes it as `allowedFileExtensions`, enabling the attach button, drag-and-drop and paste-to-attach
- 🧪 **Verification**: adds config/template regression tests; uploading a 1×1 PNG to `POST /api/store_attachment` returns `SUCCESS` from the backend `ImageParser` (attachments apply only to the current question and are not added to the knowledge index)
- 🏷 **Site version**: `doc_version` is now v1.2.95

### v1.2.94 (2026-12-17)

**Documentation Update**

- 🛠 **New update troubleshooting entry**: [Installation Issues](/fourier-grx-M4/docs/en/faq/install) adds "Firmware Update Reports the Release Index Is Unavailable and Falls Back to Probing", explaining that failed host internet sharing is the most common cause, with `ping` / `curl` checks, the impact of fallback probes lacking release class and `sha256` verification, and retry / offline manual-install paths
- 🔗 **Cross-links updated**: the [Firmware Update](/fourier-grx-M4/docs/en/quickstart/firmware_update) troubleshooting table and the [Command-Line Tool](/fourier-grx-M4/docs/en/reference/command_line_tool) version-source notes now describe the message and link to the troubleshooting entry
- 🏷 **Site version**: `doc_version` is now v1.2.94

### v1.2.93 (2026-12-16)

**Release type**: `fourier-grx` **v4.4.101 internal build (`blaze` channel, not an official release)**; the current official release remains **4.4.78**, and this build does not replace it.

**User-visible changes**

- **Rotary return target no longer clipped to nominal limits**: the Phase 3 return target of 4104 / 4120 is now frozen command + return offset; with a drifted zero, the correct target can lie outside the nominal mechanical limits, avoiding clamping at the boundary and writing a wrong zero; unreachable targets still fail through the Phase 3 timeout
- **Hardware baseline sync**: hardware pages and task/runtime baselines now reference `fourier-grx` 4.4.101

**Installation and compatibility**

- Package `fourier-grx-4.4.101-linux-arm64-cpu-m4l-blaze.deb` (`linux/arm64`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.101`
- Built in an Ubuntu 22.04 environment
- ⚠️ No real-machine rotary calibration was validated; drifted-zero scenarios still require mechanical support and an emergency stop ready
- 🏷 **Site version**: `doc_version` is now v1.2.93

**Release page**: [Fourier-GRX firmware 4.4.101](/fourier-grx-M4/docs/en/release/fourier-grx#44101) (internal build · Active)

### v1.2.92 (2026-12-15)

**Release type**: `fourier-grx` **v4.4.100 internal build (`blaze` channel, not an official release)**; the current official release remains **4.4.78**, and this build does not replace it.

**User-visible changes**

- **Installation/configuration interruptions no longer lose `run.sh` settings**: the bundled `run.sh` now defaults to M4L / T2 / debug and validates that the config file exists before launch; `config.sh` accepts only shipped configurations and writes atomically, and `--auto` fails explicitly in a non-interactive terminal with no previous config; on install or configuration failure the previous settings in `~/fourier-grx-bak/run.sh` are restored first, falling back to the package backup only when no valid previous configuration exists
- **Hardware implementation baseline sync**: hardware system pages and task/runtime baselines now use `fourier-grx` 4.4.100

**Installation and compatibility**

- Package `fourier-grx-4.4.100-linux-arm64-cpu-m4l-blaze.deb` (`linux/arm64`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.100`
- Built in an Ubuntu 22.04 environment
- ⚠️ No real-machine installation or configuration was validated; configuration checks and interruption recovery still require the usual confirmation on a target device
- 🏷 **Site version**: `doc_version` is now v1.2.92

**Release page**: [Fourier-GRX firmware 4.4.100](/fourier-grx-M4/docs/en/release/fourier-grx#44100) (internal build · Active)

### v1.2.91 (2026-12-07)

**Release type**: `fourier-grx` **v4.4.99 internal build (`blaze` channel, not an official release)**; the current official release remains **4.4.78**, and this build does not replace it.

**User-visible changes**

- **Restore the original Harmonic hip-amplitude levels**: reverts the 4.4.97 remapping, so levels 1 / 2 / 3 / 4 use the original `ys_gait_land_1..4` tables directly again and the hip spans return to 30.1° / 36.1° / 40.1° / 45.1° (0° knee restriction); `land_N` in `gait_name` maps one-to-one to the original tables again, and `param_1` again matches `robot_gait_length_level`
- Host configurations tuned against the 4.4.97 remapping and relying on the blended old level 3 curve must re-check the amplitude level after upgrading

**Installation and compatibility**

- Package `fourier-grx-4.4.99-linux-arm64-cpu-m4l-blaze.deb` (`linux/arm64`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.99`
- Built in an Ubuntu 22.04 environment
- ⚠️ No real-machine walking was validated; the restored levels still require the usual confirmation of direction, amplitude and left/right symmetry
- 🏷 **Site version**: `doc_version` is now v1.2.91

**Release page**: [Fourier-GRX firmware 4.4.99](/fourier-grx-M4/docs/en/release/fourier-grx#4499) (internal build · Active)

### v1.2.90 (2026-12-05)

**Licensing**

- 📄 **Documentation moved to CC BY-NC-SA 4.0**: documentation text and original illustrations under `docs/` are publicly readable, may be shared and adapted non-commercially, and may not be used commercially; commercial permission must be obtained from Fourier Intelligence
- 💻 **Code unified under MIT**: `demo/`, site code, `tools/` and `tests/` use MIT; the GPLv3+ headers in 30 demo Python files were replaced with MIT, resolving the conflict with the root license
- 🧾 **License boundaries documented**: adds [License and Usage Terms](/fourier-grx-M4/docs/en/license), [NOTICE.md](https://github.com/FFTAI/fourier-grx-M4/blob/main/NOTICE.md) and `LICENSE-code`, clarifying brand assets, third-party components and gait reference data; README, footer and contributing guide are updated

**Hardware Documentation Structure**

- 🧩 **Actuators split into a section group**: "Actuators and Transmission" is now a second-level group with four subpages: "Types and Models", "Transmission and Conversions", "Protocol and Velocity Feedforward", and "Version Records"; the new version record logs the observed M4LP1 firmware `0.3.12.25` and driver `0.2.10.20` (8/8 units), plus the M4LT2 left-leg firmware/driver `3.104.225.222` (4/4 units; the right leg was removed for repair and is recorded as the same as the left leg), marks M4LT1 as pending spot check, and documents the UDP query method and interpretation boundaries
- 📦 **Actuator firmware release page**: adds the bilingual "Actuator Firmware" page with COS downloads and file sizes for baseline A (P1/T1) and baseline B (T2); it records only confirmed downloadable objects and does not provide unverified upgrade steps

### v1.2.89 (2026-12-05)

**Documentation Update**

- 🔍 **Source consistency pass**: compared against the `fourier-grx` 4.4.98 and `fourier-core` sources and corrected the decimal value of the `OPDFault` actuator error (`0x800` = **2048**, previously 2049), the effective prismatic PD gains used by the leg-length task (`algo_prismatic_pd_kp/kd` = 10 / 1, not the 100 / 1 algorithm-class default), and assist-PD pages that described the soft tier as the softest (soft has higher Kp/Kd than buttery)
- 🧭 **Baselines**: hardware pages now use `fourier-grx` **4.4.98** as their implementation baseline; the task lifecycle and runtime architecture pages are re-based on 4.4.98, and the safety override table now includes the per-actuator 0.2 s communication timeout protection
- 🧾 **Configuration defaults**: the startup configuration reference now distinguishes bundled release / sdk defaults from the code fallbacks used when a field is absent, so release / sdk values are not mistaken for code defaults
- 🗂 **Reference sidebar completion**: adds a “Runtime & Tasks” group containing Runtime Architecture and Task Lifecycle and Switching, fixing their absence from the sidebar
- 🏷 **Site version**: `doc_version` is now v1.2.89

### v1.2.88 (2026-12-04)

**Release type**: `fourier-grx` **v4.4.98 internal build (`blaze` channel, not an official release)**; the current official release remains **4.4.78**, and this build does not replace it.

**User-visible changes**

- **Configurable MoveOffset limit**: the default single relative-adjustment limit of 4207 remains ±0.02 m; the debug setting `debug.prismatic_joint_move_offset_max` can explicitly relax it up to 0.098 m, with invalid or non-positive values falling back to the default
- **Trajectory deployment workflow**: adds SFTP temporary-file upload with atomic rename, playlist-rescan triggers, same-name replacement precautions, and the recommended sequence of previewing with 4704 before executing 4700–4703 at low speed; trajectory playback behavior is unchanged

**Installation and compatibility**

- Package `fourier-grx-4.4.98-linux-arm64-cpu-m4l-blaze.deb` (`linux/arm64`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.98`
- Built in an Ubuntu 22.04 environment; MoveOffset keeps its default ±0.02 m limit unless the configuration is changed
- ⚠️ No real-machine adjustment or SFTP upload was validated; any hardware adjustment with a relaxed limit requires mechanical support and an emergency stop ready

**Release page**: [Fourier-GRX firmware 4.4.98](/fourier-grx-M4/docs/en/release/fourier-grx#4498) (internal build · Active)

### v1.2.87 (2026-12-03)

**Documentation Update**

- 🧩 **New Hardware System section**: adds a Chinese/English [Hardware System](/fourier-grx-M4/docs/en/hardware) entry with four page groups — [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models), [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation), [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters) and [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety) — covering model and device parameters, actuator model identifiers and transmission interfaces, how the same task's parameters differ across models, and the power, emergency-stop and protection chain
- 🗂️ **IO Board grouped under Hardware System**: [IO Board](/fourier-grx-M4/docs/en/ioboard) and its child pages now sit under Hardware System, forming a three-level sidebar (Hardware System → IO Board → child pages) while keeping the existing URLs
- 🔗 **Site-wide entry points**: the landing page "Popular documentation" grid and the README documentation index add a Hardware System entry after Quick Start, with the sidebar and bilingual cross-links updated
- 🔧 **Parameter corrections**: task pages now distinguish the P1 forward-load threshold (50 J) and prismatic contact threshold (5.5 Nm), describe T2 PD feedforward consistently as a velocity field available in the v3 frame with firmware semantics/effect pending, and warn that protection commands are not guaranteed to reach unreachable actuators
- ⚠️ **Pending hardware confirmation**: mechanical specifications, component classification and design intent remain subject to hardware-team confirmation; the pages treat only what the source code and configuration can verify as fact and do not infer whole-robot or rated values from the URDF or protection thresholds

### v1.2.86 (2026-12-03)

**Documentation Update**

- 🛠 **Installation and update troubleshooting**: the Chinese/English [Installation Issues](/fourier-grx-M4/docs/en/faq/install) pages add three entries — SSH disconnecting during installation or update, the update reporting success while the robot still runs the old version, and avoiding `sudo` for `fourier-grx` management commands — and the FAQ category navigation is updated to match; the English page now also covers the Chinese-only "cannot resolve the domain name when downloading firmware" entry
- 🚀 **Startup error quick reference**: the Chinese/English [Initialization Issues](/fourier-grx-M4/docs/en/faq/initialize) pages add a "Startup error quick reference" section and register it in the FAQ category navigation
- ⏱ **4210 duration correction**: the [usage guide](/fourier-grx-M4/docs/en/usage/calibrate) now states that the movement phase of prismatic-joint auto calibration (TID 4210) lasts up to approximately 120 s instead of about 20 s, finishing earlier once all joints meet the arrival criteria, matching the 120 s motion period in the task implementation

### v1.2.85 (2026-12-03)

**Documentation Update**

- 🛠 **Installation troubleshooting**: the Chinese/English [Installation Issues](/fourier-grx-M4/docs/en/faq/install) page now covers `fourier-grx update` failing after download and verification because another process holds the `dpkg frontend lock`: restart the system and rerun the update. The FAQ category navigation is updated, with an explicit warning not to delete dpkg lock files manually

### v1.2.84 (2026-12-03)

**Release type**: `fourier-grx` **v4.4.97 internal build (`blaze` channel, not an official release)**; the current official release remains **4.4.78**, and this build does not replace it.

**User-visible changes**

- **Harmonic hip-amplitude levels remapped**: new levels 1 / 2 / 4 use old levels 2 / 3 / 4, and new level 3 averages the old level 3 / 4 Fourier coefficients; `land_N` in `gait_name` denotes the current panel level, with the actual source in `source.table`
- **`param_8` supports zero double support**: DSP forward walk accepts an explicit `0.0`; the unset sentinel is now `-1`, and negative or NaN / ±Inf values restore the default `0.2`; the Web debug page includes matching parameter guidance
- **4203 refuses writes while enabled**: prismatic SetHome refuses the write and returns to IDLE while any actuator is still enabled, without automatically powering off, and the 4210 sequence is unchanged; adds a default-disabled calibration-flag debug clear entry and an uncalibrated target-limit bypass
- **`TypeError` fix**: the task-base error-log call no longer raises `TypeError` for unsupported robot types

**Installation and compatibility**

- Package `fourier-grx-4.4.97-linux-arm64-cpu-m4l-blaze.deb` (`linux/arm64`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.97`
- Built in an Ubuntu 22.04 environment; `libstdc++` requires at most `GLIBC_2.34` and `libgcc_s` at most `GLIBC_2.35`
- ⚠️ No real motion or calibration writes were validated on hardware; the new Harmonic levels, zero double support and calibration guards still require hardware validation

**Release page**: [Fourier-GRX firmware 4.4.97](/fourier-grx-M4/docs/en/release/fourier-grx#4497) (internal build · Active)

### v1.2.83 (2026-12-02)

**Documentation Update**

- 🆕 **New task page**: adds the Chinese/English [Joint Trajectory Playback](/fourier-grx-M4/docs/en/tasks/trajectory_playback) page covering 4700–4704 task info, JSON / CSV / NPZ formats, playlist switching and state fields, assist modes, the 4704 Planner and safety behavior; the task table, task index and the sidebar "Trajectory Playback" group are updated accordingly
- 🛡 **Protection docs**: [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection) now documents per-actuator 0.2 s communication timeout protection, latching and clearing, telemetry fields, and the Planner / trajectory-playback protection envelope; [High-Damping Protection](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping) adds the partial actuator-loss trigger and activation-log wording
- 🗂️ **Resources and API**: [Resource Files](/fourier-grx-M4/docs/en/reference/resource_file) documents the `trajectory/` directory; the [User API](/fourier-grx-M4/docs/en/reference/user) documents the offline semantics of `flag_actuator_accessible` and the trajectory playback state fields
- 📝 **Calibration update logs**: the prismatic and rotary auto-calibration pages note the v4.4.94 protection-window change to "hardware limits ∪ current measured position ± margin"
- ✅ All **11** documentation/example safe tests and the release-table consistency check pass

### v1.2.82 (2026-12-02)

**Release**

- `fourier-grx` **v4.4.96 internal build (not an official release)**: `fourier-grx-4.4.96-linux-arm64-cpu-m4l-blaze.deb` (built 2026-12-02 CST, branch `m4-lfs`, package `X-Commit` = `6537fce17845-clean`, `X-Release-Class` = `beta`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.96`, sha256 `1d7f1815ab707294f926d9c22d04b42d4a7c0b7f0a72f3535f0a524f0a40e6eb`
- Adds M4L trajectory playback tasks **4700–4704** (PD / PD + velocity feedforward / assist PD / assist DT / planner), with JSON/CSV/NPZ playlists, runtime picker switching, pause/stop, and a planner that previews without driving the joints
- Gait assist DT auto-adjust is now time-normalized, so forward walk, mark time and trajectory playback change assistance at the same rate across 50/100/200 Hz control periods
- Removes the unused Aurora branch from `TaskM4LBase`; adds M4L reference trajectories (stand, 40% forward, standard forward) and trajectory-playback documentation
- All **246** main-repository and **11** documentation/example safe tests pass; new regression tests cover trajectory loading, model, playback, PD_FF, assistance and the planner
- The [firmware release table](/fourier-grx-M4/docs/en/release/fourier-grx) gains a 4.4.96 row and notes section (internal build · Active); the current official release remains **4.4.78**

### v1.2.81 (2026-12-02)

**Release**

- `fourier-grx` **v4.4.95 internal build (not an official release)**: `fourier-grx-4.4.95-linux-arm64-cpu-m4l-blaze.deb` (built 2026-12-02 CST, branch `m4-lfs`, package `X-Commit` = `3a8942ee3bdb-clean`, `X-Release-Class` = `beta`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.95`, sha256 `e6dabceb77c9e726ad89b41e339621d47fc9460fea3436ecb1a3bb49608ab1a9`
- Adds per-actuator 0.2 s communication timeout protection: any actuator that times out continuously triggers protection (high damping on M4LT2, `TASK_SERVO_OFF` on M4LT1/P1), a partial loss latches `flag_robot_actuator_timeout`, and new telemetry (`flag_actuator_timeout`, `actuator_timeout_count`, etc.) supports clearing the latch
- Fixes fsa v3 self-check and subscription watchdog: `fast_watchdog` now performs a real `GetPVCTTe`, the subscription uses `subs_data.cnt`, and devices that fail `EnableSubscribe` are excluded from the watchdog (avoiding an SDK segfault)
- Fixes fsa v2 PVCT/error timeout overwriting each other and the version-query JSON truncation / port / field issues (P1 firmware versions now display correctly)
- All **90** main-repository and **5** documentation/example safe tests pass; M4LP1/M4LT2 hardware validated the missing-actuator self-check and 0.2 s protection
- The [firmware release table](/fourier-grx-M4/docs/en/release/fourier-grx) gains a 4.4.95 row and notes section (internal build · Active); the current official release remains **4.4.78**

### v1.2.80 (2026-12-01)

**Release**

- `fourier-grx` **v4.4.94 internal build (not an official release)**: `fourier-grx-4.4.94-linux-arm64-cpu-m4l-blaze.deb` (built 2026-12-01 CST, branch `m4-lfs`, package `X-Commit` = `eacd8d1dcefc-clean`, `X-Release-Class` = `beta`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.94`, sha256 `d0a54d9fc522210e83a62c3f5ffad0a18ecd0d46020963bba855665a8b6aaca2`
- Prismatic auto-calibration now initialises its position-protection window from the union of the hardware limits and the current measured position, ± margin. This fixes ServoOff latching before any motion when the pre-calibration measurement is still in the raw encoder frame; already-calibrated joints keep their previous window
- Adds **3** offline regression tests (uncalibrated start for MoveMax / MoveMin, and unchanged window when the start is inside the limits); all **54** main-repository and **5** documentation/example safe tests pass
- Adds an Ubuntu 22.04 Docker build environment (`scripts/build_in_docker.sh`) and `release.sh --docker`; the build script checks that the bundled C++ runtime does not require glibc newer than 2.35, so an Ubuntu 24.04 build host can no longer produce a binary that fails on Ubuntu 22.04 devices
- The [firmware release table](/fourier-grx-M4/docs/en/release/fourier-grx) gains a 4.4.94 row and notes section (internal build · Active); the current official release remains **4.4.78**

### v1.2.79 (2026-12-01)

**Release**

- `fourier-grx` **v4.4.93 internal build (not an official release)**: `fourier-grx-4.4.93-linux-arm64-cpu-m4l-blaze.deb` (built 2026-12-01 CST, branch `m4-lfs`, package `X-Commit` = `7c4ea8e7f478`, `X-Release-Class` = `beta`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.93`, sha256 `c76322475d515ef1e32f40a86416bbdd08aa3d3a7fe6899d7521d7995b294db9`
- On an interactive terminal, `fourier-grx update` now completes the deployment layer automatically after a successful `dpkg` install and silently reuses the existing configuration, so one command normally finishes an update. `FOURIER_GRX_NO_AUTO_INSTALL=1` disables it; non-interactive terminals keep the two-step flow
- The deployment layer is a single shared implementation, leaving `fourier-grx install` behavior unchanged; `config.sh` gains `--auto`; the postinst no longer prints the manual-install reminder during automatic deployment
- Adds **5** regression tests for script safety, the auto-deploy switch, TTY detection and config reuse. All **51** main-repository and **5** documentation/example safe tests pass
- The [firmware release table](/fourier-grx-M4/docs/en/release/fourier-grx) gains a 4.4.93 row and notes section (internal build · Active); the current official release remains **4.4.78**

## November 2026

### v1.2.78 (2026-11-30)

**Release**

- `fourier-grx` **v4.4.92 internal build (not an official release)**: `fourier-grx-4.4.92-linux-arm64-cpu-m4l-blaze.deb` (built 2026-11-30 19:23 CST, branch `m4-lfs`, package `X-Commit` = `f651efa8276c`, `X-Release-Class` = `beta`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.92`, sha256 `939b9e07a63f313f8a63288c92c40519b191bc839a52c44a7872752e13e631c3`
- Socket auto discovery broadcasts the real address on every non-loopback IPv4 interface. Clients prefer the UDP source address and reject `127.*`, fixing remote hosts connecting to themselves after receiving `127.0.1.1`
- Broadcast failures now retain periodic sleeping, eliminating a potential busy loop; missing-interface warnings are emitted only on state transition. The unused ZMQ sync client, server and test entry are removed, with config comments and Chinese/English communication docs synchronized
- Adds tests for discovery address selection, broadcast targets, failure pacing and warning deduplication. All **46** main-repository and **5** documentation/example safe tests pass
- The [firmware release table](/fourier-grx-M4/docs/en/release/fourier-grx) gains a 4.4.92 row and notes section (internal build · Active); the current official release remains **4.4.78**

### v1.2.77 (2026-11-29)

**Release**

- `fourier-grx` **v4.4.91 internal build (not an official release)**: `fourier-grx-4.4.91-linux-arm64-cpu-m4l-blaze.deb` (built 2026-11-29 14:46 CST, branch `m4-lfs`, package `X-Commit` = `6385e0ab40bf`, `X-Release-Class` = `beta`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.91`, sha256 `7be519b3b45f9060b97d834f9d104f2879d7ce97c1da4c7d48440ebe77fc7dc2`
- Border/return timeouts and non-finite calibration inputs abort instead of proceeding to a zero write. SetHome validates samples, averages and every home/direction/offset write return value or exception, without committing failures. Rollback proceeds per joint so a persistent single-joint failure does not block restoration of the others
- The FSM validates invalid/unregistered TIDs and resolves deferred component commands; task, enable, self-check and target-current telemetry are published, and the CLI exits explicitly after cleanup. Rotary sine amplitude defaults to 0.2 rad, the prismatic test sweeps downward from the current pose, and test tasks widen position protection with their trajectories
- `fourier-core` fixes virtual-user enablement being tied to the virtual panel. Internal sync no longer leaks external-host heartbeats, and ZMQ publishes write fields. A source-development entry and SDK configs are added, while examples cover IDLE, stop/pause, stopping and heartbeat handling
- All **39** main-repository safe tests and **5** documentation/example tests pass. Tests use a temporary working directory and clean generated files afterwards. Chinese and English calibration, communication, lifecycle and example docs are synchronized
- The [firmware release table](/fourier-grx-M4/docs/en/release/fourier-grx) gains a 4.4.91 row and notes section (internal build · Active); the current official release remains **4.4.78**

### v1.2.76 (2026-11-27)

**Release**

- `fourier-grx` **v4.4.90 internal build (not an official release)**: `fourier-grx-4.4.90-linux-arm64-cpu-m4l-blaze.deb` (built 2026-11-27 14:38 CST, branch `m4-lfs`, package `X-Commit` = `f4567f89ed81`, `X-Release-Class` = `beta`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.90`, sha256 `4d0e81e73e08e3f099483d335fb183464157e749925baf28360c67445af9079a`
- Added knee-restricted high-lift PD/dt assist **4308 / 4309** with Planners **4508 / 4509**, high-lift assist Planners **4411 / 4412**, and harmonic knee-restricted PD/dt assist **4310 / 4311** with Planners **4510 / 4511**. The stricter of the coefficient-table and virtual-user knee restrictions wins. Zenoh/P1/T1/T2 registration counts are **61 / 75 / 75 / 76**
- Prismatic MoveMax / MoveMin and rotary border detection now default the PD target to a copy of the measured position instead of zeros, preventing a jump toward zero from a nonzero initial posture
- Verified all new TIDs, model types, multiple-inheritance routing, panel/user mappings and Planner compute-only paths. Additional harmonic restriction and cache regeneration, high-lift knee floors and initial targets of all three calibration models pass
- Documentation corrections cover default DSP for normal forward assist, VHIP for in-place assist, assist-ratio default 0.0, high-lift Beta windows and actual-height solving, control periods, harmonic default cadence level 3 and Planner lightweight activation. A total of 30 Chinese/English page pairs were revised
- Added the passive harmonic entry (4131) and four high-lift / harmonic assist pages to the knee-restriction group, clearly distinguishing coefficient-table and additional virtual-user restrictions. Fixed new pages disappearing from the sidebar because their `nav_order` exceeded 4.30; the group is now ordered consistently as 4.291–4.296
- The [firmware release table](/fourier-grx-M4/docs/en/release/fourier-grx) gains a 4.4.90 row and notes section (internal build · Active); the current official release remains **4.4.78**

### v1.2.75 (2026-11-27)

**Release**

- `fourier-grx` **v4.4.89 internal build (not an official release)**: `fourier-grx-4.4.89-linux-arm64-cpu-m4l-blaze.deb` (built 2026-11-27 11:52 CST, branch `m4-lfs`, package `X-Commit` = `ca0cd29bbb86`, `X-Release-Class` = `beta`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.89`, sha256 `e6e0ea425730e216a8356fc31ea79ccdb84b11d9a686997fd952563563bf5f5c`
- Added knee-restricted high-lift executing task **4307**, plus normal and knee-restricted high-lift Planners **4410 / 4507**. Task 4307 reuses 4134's high-lift trajectory and panel parameters; the larger left/right restriction becomes a shared minimum knee angle, and `param_6` has no effect. Planners generate and report references without driving the joints
- The knee-angle floor is restored after high-lift IK, binomial base smoothing and Gaussian smoothing, preventing post-processing from violating the restriction. P1/T1/T2 task registration counts are **65 / 65 / 66**
- Verified at 200/100/50 Hz with restrictions of 0/0.2/0.35/0.6/1.0 rad: outputs are finite and knee angles respect the floor. Actual lift is about 10 cm in regular 0/0.2/0.35 rad cases. With larger knee angles, base DSP may already exceed the target; lift-only solving retains the trajectory and reports that the target was not reached
- Chinese and English high-lift, Planner, task-index and generator-mapping pages are synchronized. The firmware release table gains a 4.4.89 row and notes section (internal build · Active); the current official release remains **4.4.78**

### v1.2.74 (2026-11-26)

**Release**

- 📦 `fourier-grx` **v4.4.88 internal build (not an official release)**: `fourier-grx-4.4.88-linux-arm64-cpu-m4l-blaze.deb` (built 2026-11-26 20:23 CST, branch `m4-lfs`, package `X-Commit` = `51fe35cfb43f`, `X-Release-Class` = `beta`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.88`, sha256 `9fcf7a972d6c9195100129f96d270be970602312a20c3cd135bf40bf0923d232`
- 🔧 **High lift now solves for final actual height**: actual mode targets 10 cm by default. A bisection solver finds the raw lift target that brings the smoothed steady-state peak within ±5 mm, verified at 50/200 Hz and 0.25–1.0 m/s
- 🔧 **Smoothing is normalized by step time**: Gaussian sigma defaults to 0.08×T_step and binomial base smoothing to 0.10×T_step, with absolute times still supported, preventing speed-dependent smoothing drift
- 🔧 **Angular acceleration becomes a diagnostic**: actual mode is unlimited by default, with optional `lift_acc_limit`. `lift_height_reached` / `lift_acc_cap_met` expose the outcome, raw target and sigma. Peak mode preserves the original IK-target semantics and 500 deg/s² default cap
- 🛠️ Added a fixed-cap vs automatic-solve comparison animation. Task docs now explain actual/peak semantics, tolerance and diagnostic fields
- 📋 [Firmware release table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.88 row and notes section (internal build · Active); the current official release remains **4.4.78**. English and Chinese kept in sync

### v1.2.73 (2026-11-26)

**Release**

- 📦 `fourier-grx` **v4.4.87 internal build (not an official release)**: `fourier-grx-4.4.87-linux-arm64-cpu-m4l-blaze.deb` (built 2026-11-26 18:05 CST, branch `m4-lfs`, package `X-Commit` = `0dd07e804d45`, `X-Release-Class` = `beta`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.87`, sha256 `75d2b706e762674e3f3fead1f5fd48a7374e2c14f0f24f8928084e696fd088d4`
- ✨ **New high-lift DSP assist tasks 4136 / 4137**: 4136 adjusts PD and 4137 adjusts dt, using the same trajectory as 4134. `param_3` sets the lift target and `param_4` the assist ratio. Both support P1/T1/T2/Zenoh, bringing task counts to 62 / 62 / 63
- 🔧 **Smoother high-lift trajectories**: Beta lift window defaults to `lift_shape=4.0`, with peak phase 0.42. A Gaussian sigma search in seconds limits angular acceleration to 500 deg/s² by default, while legacy smootherstep and unlimited modes remain available
- 🔧 **Default lift target changed to 15 cm**: actual peaks depend on joint reachability and acceleration limits—about 9.8 / 10.0 cm in 50 / 200 Hz generation checks, so the target is not a measured lift height
- 🛠️ Added a DSP vs DSP high-lift comparison animation. Chinese and English task docs now cover 4136 / 4137, panel mappings, algorithm details and version notes
- 📋 [Firmware release table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.87 row and notes section (internal build · no longer supported); the current official release remains **4.4.78**. English and Chinese kept in sync

### v1.2.72 (2026-11-24)

**Documentation Updates**

- 🆕 **New guide pages**: runtime architecture, task lifecycle and switching, therapist guide for rehab training, EEG brain-computer-interface integration, and the M4L quick start, in both languages
- 🗂️ **Site redesign and navigation**: applied the Kimi Design documentation theme; motion tasks split into passive and assist groups, second-level sidebar groups added, page naming and terminology unified, and assist modes relabelled "PD mode" and "dt mode"
- 📋 **Firmware version table**: support status refreshed to "supported" for the seven internal builds `fourier-grx` 4.4.79-4.4.86, in both languages

**Tooling and process**

- 🤖 **DocsGPT assistant added to the docs site**: floating bottom-right entry with bilingual copy, Fourier brand icon and source citations; only the published agent's public key is used, model keys never enter the repository
- 🧪 **New answer-quality benchmark** `tools/docsgpt-benchmark/`: 66 question/answer cases whose expectations are quoted from the documentation with sources, graded in answer and retrieval tiers, with CI gates and an anchor-validity audit; baseline and known gaps are listed in its README
- 🔁 **Documentation sync moved into CI**: merges to `main` are synced into DocsGPT incrementally per file by `.github/workflows/docs-sync.yml`; the sync token is exchanged for internal credentials at the edge for two endpoints only, and the publicly exposed DocsGPT surface was narrowed to the five endpoints the assistant actually calls

### v1.2.71 (2026-11-23)

**Release**

- 📦 `fourier-grx` **v4.4.86 internal build (not an official release)**: `fourier-grx-4.4.86-linux-arm64-cpu-m4l-blaze.deb` (built 2026-11-23 16:49 CST, branch `m4-lfs`, package `X-Commit` = `725d965268d8`, `X-Release-Class` = `beta`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.86`, sha256 `a35aa7d80a79b47f7e9fb7662cedc14a9dcf14991ccb8d5642c5c9fc28f06fdc`
- 🔧 **Rehab adds `assist_ratio` and `active_ratio`**: the former reports the effective assist ratio—the clamped command in manual mode or the torque-adjusted value in DT automatic mode. The latter is only a reserved field fixed at 0 and must not be used to assess patient participation. Both clear on task exit, with Chinese and English User API docs updated
- 🔧 **Non-harmonic assist forward walking now defaults to DSP**: 4116 / 4118 change their default generator from VHIP to DSP, matching normal forward walking; knee-restriction assist tasks inherit the default
- 🛠️ **New assist experiment-matrix and analysis tooling**: covers PD/DT and DSP/Harmonic matrices, automatic assist, tracking error, smoothness and kinematic active-ratio feasibility. The recorder now uses the correct passive harmonic TID 4131 instead of the stale 4113
- 📄 Roughly 752 MB of raw telemetry is excluded as local artifacts rather than committed to Git history; analysis scripts and selected comparison plots are included
- 📋 [Firmware release table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.86 row and notes section (internal build · no longer supported); the current official release remains **4.4.78**. English and Chinese kept in sync

### v1.2.70 (2026-11-20)

**Release**

- 📦 `fourier-grx` **v4.4.85 internal build (not an official release)**: `fourier-grx-4.4.85-linux-arm64-cpu-m4l-blaze.deb` (built 2026-11-20 18:00 CST, branch `m4-lfs`, package `X-Commit` = `8235360da62e`, `X-Release-Class` = `beta`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.85`, sha256 `caac567d219ce51dab2f2d7f10db38ea125baeaee954262d1540ccf95b834cc7`
- ✨ **New high-lift DSP forward-walk tasks 4134 / 4135**: re-solve swing-leg IK for target ground clearance, with velocity feedforward on 4135. `param_3` sets the final lift target in cm, defaulting to 10 cm and clipped to 5–25 cm. Chinese and English task pages and task-table entries are added; comparison tooling covers Harmonic / DSP / DSP+lift and 10/15 cm lift
- 🔧 **Rock PD ramp after standing settles**: standing and knee-restriction standing ramp linearly from medium over 1.0 s to kp `[5000,2500,5000,2500]` / kd `[120,60,120,60]`. Progress remains capped at 99.9% during the ramp, with completion reported only at rock. Task pages document the behaviour and recommend unloaded validation first
- 🔧 **Gait PD outputs now use one decimal place**: load-driven climbing, assist interpolation and the standing ramp share the same quantisation. The minimum nonzero climbing increment is now 0.1, still reaching hard exactly without overshoot
- ✅ Verified the complete standing state machine on all three models, P1/T1 load climbing and assist interpolation, and registration / 15 cm trajectory generation for 4134/4135. Task counts are 60 / 60 / 61
- 📋 [Firmware release table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.85 row and notes section (internal build · no longer supported); the current official release remains **4.4.78**. English and Chinese kept in sync

### v1.2.69 (2026-11-18)

**Documentation Cleanup**

- 🗂️ **Navigation and grouping**: task pages are reordered as Basic Control → Zero/Calibration → Motion → Knee Restriction → Leg-Length Adjustment → Planner → Emergency Protection, with `nav_order` 4.01–4.30. Two decimal places are used throughout to avoid the numeric collision between `4.1` and `4.10`. `docs/tasks.md` now sets `has_children`, so the sidebar can expand all task pages, and the module notes move out of the task index into a dedicated Robot Modules section.
- 📄 **Formatting**: front matter now follows the order `layout` / `title` / `parent` / `nav_order` / `has_children` / `has_toc` / `nav_exclude`. The ineffective `toc` / `toc_min_header` / `toc_max_header` metadata is removed, and task pages gain a real `* TOC` / `{:toc}` table of contents. Pseudo-headings in `run_type`, `reference/user`, `usage/calibrate`, and `usage/data_record` are converted to proper heading levels, and H1s in `reference/user` and related pages are corrected.
- 🔗 **Links and content**: fixed the relative links to version-history pages in `docs/release.md`, the duplicate User entry in the examples index, and the M4 / M4L wording in `docs/tasks.md`; Chinese task pages now use consistent full-width punctuation.
- 🌐 **Bilingual parity**: heading structure and task TIDs match across 72 Chinese/English page pairs. Internal links, anchors, and table parsing were checked across 146 pages, with no broken internal links found.

### v1.2.68 (2026-11-17)

**Release**

- 📦 `fourier-grx` **v4.4.84 internal build (not an official release)**: `fourier-grx-4.4.84-linux-arm64-cpu-m4l-blaze.deb` (built 2026-11-17 17:40 CST, branch `m4-lfs`, package `X-Commit` = `0115c4d32bbb`, `X-Release-Class` = `beta`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.84`, sha256 `b959f5726935d64d2dff8dd0f4a9cca6d5fa658cd0f45f24c9428f68ca3b840b`
- 🔧 **Visual timing compensation for PD_FF tasks on P1/T1**: `algo_gait_ff_replica_time=0.10 s`, moving total reference compensation from 0.06 s to 0.16 s at 100 Hz. Only PD_FF activation enables it; normal gait, POSITION_FF and Planner tasks do not, and T2 uses 0. Only the host reference curve changes, actual joint targets do not, and repeated activation does not accumulate it
- 🔧 **T2 PD FF classes now have separate implementations** for future model-specific tuning, without changing TIDs, task-registration counts or runtime semantics
- 🛠️ **New gait development tools**: `AlgorithmGaitGeneratorDSPHighLift` re-solves swing-leg IK for target ground clearance over the original DSP output and applies zero-phase smoothing; the comparison animation shows Harmonic / DSP / DSP+lift together. These are development-only tools, not registered robot tasks, and do not affect existing control
- ✅ Verified compensation scope across normal / POSITION_FF / Planner / PD_FF tasks, repeated activation and unchanged actual targets. HighLift produced an actual lift peak of about 0.149 m in the default scenario, with finite position and velocity outputs
- 📋 [Firmware release table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.84 row and notes section (internal build · no longer supported); the current official release remains **4.4.78**. English and Chinese kept in sync

### v1.2.67 (2026-11-16)

**Release**

- 📦 `fourier-grx` **v4.4.82 internal build (not an official release)**: `fourier-grx-4.4.82-linux-arm64-cpu-m4l-blaze.deb` (built 2026-11-16 19:52 CST, branch `m4-lfs`, package `X-Commit` = `bb1df43ad2f7`, `X-Release-Class` = `beta`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.82`, sha256 `02759129137da0c5a62d5967c3247bd96ce2cd06441215da2df44e966ae26017`
- 🔧 **Retuned target periods for the six harmonic-walk cadence levels**: levels 1–6 now target **5.25 / 5.00 / 4.50 / 4.00 / 3.50 / 3.00 s per stride**, with the fastest level slowed from 2.45 s to 3.0 s. At 50 Hz the actual periods are 5.24 / 5.00 / 4.50 / 4.00 / 3.50 / 3.00 s, or about 22.9 / 24.0 / 26.7 / 30.0 / 34.3 / 40.0 steps/min. Only playback timing changes; curve coefficients, PD tiers and protection thresholds are untouched
- 📄 Updated the cadence documentation for harmonic walk 4131, assist 4132 / 4133, feedforward variants and planners 4407–4409. Chinese and English task tables and the User API `gait_speed_level` / `gait_stride_time_s` examples now use the new quantisation
- ✅ Verified frame counts, actual periods and cadence at every level under 50 / 100 / 200 Hz. The real control model regenerates after a level change and reuses its cache otherwise; task registration remains 58 / 58 / 59
- 📋 [Firmware release table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.82 row and notes section (internal build · no longer supported); the current official release remains **4.4.78**. English and Chinese kept in sync

### v1.2.66 (2026-11-13)

**Release**

- 📦 `fourier-grx` **v4.4.81 internal build (not an official release)**: `fourier-grx-4.4.81-linux-arm64-cpu-m4l-blaze.deb` (built 2026-11-13 13:11 CST, branch `m4-lfs`, package `X-Commit` = `a558587fb3a7`, `X-Release-Class` = `beta`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.81`, sha256 `2b1b3fa98e6ad4a104c85ac6d6dc4e514f1c05abcadce907117a01e71b097e39`
- ✨ **New harmonic assist planners 4408 / 4409**: plan-only counterparts of 4132 PD assist and 4133 cadence assist, with identical panel mappings and automatic-assist preview on 4409. Both register on P1/T1/T2/Zenoh, generating and reporting reference trajectories, cadence and gait levels without sending control targets. The Planner page and dynalink `gait_*` field docs are updated
- 🐛 **Fixed missing buffer initialization on Planner activation**: the non-enabling path now initializes input / output buffers, resets the torque-protection counter and applies robot parameters, preventing position-protection updates from accessing a nonexistent `robot_joint_target_position`. Actuators are still not re-enabled. Both new planners were verified to make zero joint writes, and all 15 M4LT2 Planner classes passed register / activate / deactivate regression checks
- 🐛 **Fixed the model-specific registration path of 4132 / 4133**: the two executing tasks from 4.4.79 called model-parameter hooks absent from their inheritance chain; they now set the load-detection threshold directly from the actual model. Load detection remains disabled in both tasks, and their trajectories and assist algorithms are unchanged
- 📋 [Firmware release table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.81 row and notes section (internal build · no longer supported); the current official release remains **4.4.78**. English and Chinese kept in sync

### v1.2.65 (2026-11-13)

**Release**

- 📦 `fourier-grx` **v4.4.80 internal build (not an official release)**: `fourier-grx-4.4.80-linux-arm64-cpu-m4l-blaze.deb` (built 2026-11-13 12:30 CST, branch `m4-lfs`, package `X-Commit` = `3fcd774d30dd`, `X-Release-Class` = `beta`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.80`, sha256 `06529b98ef17c8388070dce23a21e0e9ed359622547c55000acc354642f51593`
- 🔧 **Less repeated work in the control loop**: forward-walk, mark-time and harmonic models reuse trajectories while waiting to start when the generation-parameter signature is unchanged, and always regenerate after a parameter change. Motion-progress and standing-countdown logs are deduplicated by percentage or time step, and harmonic tasks skip unchanged cadence commands. Review and tests with real algorithm objects confirmed cache hits and invalidation; task registration remains 56 / 56 / 57 across the three models
- 🛠️ **Complete task-exit cleanup and calibration lifecycle**: POSITION_FF restores PID values and velocity feedforward is cleared on exit; transient actuator modes are cleared only within each task's actuator scope. Normal and Planner tasks reset report fields on exit while the finish event survives Idle. Calibration component switches now run full deactivation / activation, software home setting no longer re-enables actuators, and unfinished calibration rolls back software home, direction and offset
- ⬇️ **The slow-network download fix now ships in the package**: the post-4.4.79 updater change adds `curl -C -` resume, up to 5 retries and a 600 s per-attempt cap from this version onwards; the index sha256 is still verified before installation
- 📋 [Firmware release table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.80 row and notes section (internal build · no longer supported); the current official release remains **4.4.78**. English and Chinese kept in sync

### v1.2.64 (2026-11-13)

**Release**

- 📦 `fourier-grx` **v4.4.79 internal build (not an official release)**: `fourier-grx-4.4.79-linux-arm64-cpu-m4l-blaze.deb` (built 2026-11-13 10:48 CST, branch `m4-lfs`, package `X-Commit` = `f20a677606c1`, `X-Release-Class` = `beta`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.79`, sha256 `c28dc804838cba1f3938eda368a49984cfdd0e10f4e0e1e69618d3a583cf5f67`
- ✨ **New harmonic-coefficient assist forward-walk tasks 4132 / 4133**: 4132 adjusts PD (assist ratio interpolates gains between buttery and soft, applied once at task start, load detection and auto climbing disabled); 4133 adjusts cadence (assist ratio maps to playback speed 0.5–1.0×, can auto-adjust against "actuator torque vs Pinocchio gravity compensation", PD fixed at the medium tier). Panel levels match 4131 with the assist ratio on `param_4`; two task pages added, and the task table, the 4131 page and the dynalink `gait_*` field docs are updated
- 🔧 **Fixed `fourier-grx update` downloads failing on slow networks** (`release/deb_run.sh`): the old code had a hard 300 s cap with no resume and no retry, so the 325 MB package always failed on a slow link (reproduced during this release's install verification: 59% in 300 s). Downloads now use `curl -C -` resume with up to 5 retries and a 600 s per-attempt cap, with integrity still guaranteed by the sha256 check against the index. Note the fix landed after this release (commit `a11864b2`) and ships from 4.4.80 onwards
- 📋 [Firmware release table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.79 row and notes section (internal build · no longer supported); the current official release remains **4.4.78**. English and Chinese kept in sync

### v1.2.63 (2026-11-04)

**Release**

- 📦 `fourier-grx` **v4.4.78 re-released as an official release**: rebuilt with `make ROBOT=m4l CHANNEL=stable` and uploaded over the artifact of the same name, so the embedded `X-Release-Class` is now `stable`, `X-Commit` is `ea95ec2c04ba-clean`, `X-Build-Time` is `2026-11-04T08:26:34Z`, sha256 `8acc34f192e58358b249875e4191fcd9ac57d4be33daa62830803c200711a91b`. The earlier `beta`-marked artifact (sha256 `d9e16897…`) was replaced, and `fourier-grx version` now prints `release: stable（正式版本 official release）`
- 🔧 **Fixed `ALLOW_OVERWRITE=1` being ignored by `make upload_cos`**: the object-existence check in the Makefile refused unconditionally while its own message told users to pass that variable, leaving a manual `coscmd` call as the only way to re-release one version. It now honours the flag and prints an overwrite warning; without it the behaviour is unchanged and still refuses up front, so `coscmd`'s interactive prompt cannot hang a script or CI job
- ✅ **The re-release path was verified on this machine**: `fourier-grx update 4.4.78` downloaded the package, verified it against the new checksum in the index and reinstalled over the same version; all 12 metadata and provenance checks pass afterwards. A field-by-field diff of the release index shows only the 4.4.78 entry changed — sha256 / size / url of the other 63 artifacts are untouched
- 🏷️ **Tag `v4.4.78` moved to the re-release commit**: it pointed at the version-bump commit `1127cfbb` and now points at `ea95ec2c`, matching the current artifact's `X-Commit`, so `git describe` and the tag-derived commit that `release_meta.py` records now agree with the release index. This was a forced tag update — clones that already fetched `v4.4.78` need `git fetch --tags --force` to refresh the local ref
- 📄 The only source difference between the two builds is `release/channels.json` and `scripts/release_meta.py`, neither of which is packaged, so motion-control behaviour is identical. The 4.4.78 sections on both release pages now record the post-re-release package identity, and four `fourier-grx version` sample outputs across the Chinese and English pages carry the new values. English and Chinese kept in sync

### v1.2.62 (2026-11-04)

**Release class**

- 📌 **4.4.78 recognised as an official release**: it joins 4.4.40, 4.4.43 and 4.4.72 under long-term support and becomes the recommended version for new deployments. The `release/channels.json` ledger records `channel=stable` / `lts=true`, and the table row turns into a bolded "Official · Long-term support" row
- 🔧 **`scripts/release_meta.py` gains a `promote` subcommand**: recognising an already published internal build means updating the COS `manifest.json` and that artifact's `.meta.json` as well as the ledger — `publish` takes `channel` from the package's `X-Release-Class`, and `rebuild` prefers those authoritative records, so a ledger-only edit gets reset to `beta` by the next rebuild. The command refuses when the ledger has no stable entry, and `prerelease` / `test` artifacts of the same version are never promoted in passing
- ✅ **The release index is in sync**: 4.4.78 now reads `channel=stable` / `lts=true` in `manifest.json`, `latest[linux-arm64-cpu-m4l-blaze].stable` moved from 4.4.72 to 4.4.78, and a field-by-field diff shows the other 63 artifacts unchanged in sha256 / size / url; `fourier-grx update` now labels 4.4.78 as `[正式版本 · 长期支持]` (official, long-term supported)
- ⚠️ **The package was not rebuilt at that point**: that change touched only the ledger and the release index, so the embedded `X-Release-Class` of 4.4.78 was still `beta` and `fourier-grx version` kept printing "internal build" on it. The `stable` re-release recorded in v1.2.63 removes that inconsistency
- 📄 Eight statements of the official-version set across the Chinese and English release pages, the release overview and the command-line reference now list all four versions; the per-section note "The current official release remains 4.4.72" was reworded to "The latest official release at the time was 4.4.72". English and Chinese kept in sync

### v1.2.61 (2026-11-04)

**Fixes**

- 🐛 **Fixed the firmware release table rendering as raw text**: the previous revision placed the generator's HTML comment markers directly against the table, but kramdown treats an HTML comment as block-level raw HTML and swallows everything up to the next blank line, so the table was never parsed as Markdown — the live page showed the bare pipe characters, with the separator row's `--` typeset as `—`. Both release pages now keep one blank line on each side of every marker
- 🔧 **`tools/gen_release_table.py` now validates its own layout**: assembly is normalised to "blank line → marker → blank line → table → blank line → marker → blank line", and the check runs before writing, so this class of layout regression can no longer ship silently
- 📄 Rendering only — the table data (row order, dates, release class, support status) is identical to v1.2.60. English and Chinese kept in sync

### v1.2.60 (2026-11-04)

**Release**

- 📦 `fourier-grx` **v4.4.78 internal build (not an official release)**: `fourier-grx-4.4.78-linux-arm64-cpu-m4l-blaze.deb` (built 2026-11-04 11:38, branch `m4-lfs`, package `X-Commit` = `1127cfbbd4fa`, `X-Release-Class` = `beta`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.78`
- ✨ **`fourier-grx version` now reports provenance**: besides the version it prints `branch` / `variant` / `release` / `commit` / `built`, so one command identifies the exact commit and delivery channel. Packages older than 4.4.77 print a note about the missing fields instead of blank values, and a machine without the package now exits non-zero like the other subcommands
- 🔧 **`make upload_cos` refuses to overwrite an existing object**: `coscmd` prompts for confirmation before overwriting, which hangs scripts and CI; it now aborts with the alternatives spelled out, and `ALLOW_OVERWRITE=1` opts in. Small metadata objects (`.sha256` / `.meta.json` / `manifest.json`) are idempotent and may still be overwritten
- 🔧 **The release script drives this documentation site**: after uploading and verifying the remote it runs `tools/gen_release_table.py --write` against both release pages — the 4.4.78 table row was written by that script
- 📋 [Firmware release table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.78 row and notes section (internal build · no longer supported); the current official release remains **4.4.72**
- 📄 Both release pages get a 4.4.78 notes section; the table region on each page is delimited by generation markers. English and Chinese kept in sync

### v1.2.59 (2026-11-04)

**Tooling and process**

- 🔧 The version table on the firmware release pages is now generated by a repository script from the release index `manifest.json` plus the official-release ledger: rows are only ever added, the Release Type and Support columns are refreshed from the data source, and the bolding rule follows automatically. The table sits between `BEGIN/END GENERATED` markers — do not hand-edit rows inside that region.
- ➕ The generator offers `--check` (drift detection, non-zero exit when out of sync, CI-ready), `--write` (regenerate), `--manifest <file>` (offline validation) and `--print-latest`. The release script in the `fourier-grx` repository now calls it automatically after a successful upload.
- 📋 `tools/channels.json` mirrors `fourier-grx/release/channels.json` and is only a fallback for when the code checkout is not visible; `--check` reports when the two disagree.
- 📄 The contributing guide documents the generated region and adds a pre-submission check (Chinese and English).
- ℹ️ From the next firmware build onwards `fourier-grx version` will also print branch / variant / release class / commit / build time; v4.4.77 still prints the version number only.

### v1.2.58 (2026-11-04)

**Release**

- 📦 `fourier-grx` **v4.4.77 internal build (not an official release)**: `fourier-grx-4.4.77-linux-arm64-cpu-m4l-blaze.deb` (built 2026-11-04 11:01, branch `m4-lfs`, package `X-Commit` = `9904486a0f39`, `X-Release-Class` = `beta`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (reads the release index) or `fourier-grx update 4.4.77`
- ✨ **`fourier-grx update` now reads the release index**: one request returns every later version of the variant, each labelled with its release type (official / internal build / pre-release), and the download is verified against the index `sha256` before `dpkg -i` runs; the client falls back to the old probing when the index is unavailable. This also removes the old probe's blind spot — it only looked at "current version + 20 patch numbers", so a device on 4.4.53 could never see anything past 4.4.73. Measured: one check went from 26 HEAD requests / ~5.7 s to a single GET / ~0.5 s
- ✨ **Packages carry their own identity**: the deb metadata gains `X-Release-Class`, `X-Commit` (suffixed `-dirty` when the working tree was not clean) and `X-Build-Time`, so any device can be traced to an exact commit and official releases are distinguishable from internal builds inside the package
- 🔧 **Build and release pipeline**: every build ends with an automatic artifact check (required control fields, version identical across source / `uv.lock` / installed metadata, version string embedded in the binary), so a failing artifact never reaches the upload; releases run through `scripts/release.sh`, which rolls back the local commit and tag if any step fails; `make` now declares its default goal explicitly (the added guard rule had made a bare `make` a no-op that still reported success)
- 📋 [Firmware release table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.77 row and a notes section (internal build · no longer supported); the current official release remains **4.4.72**
- 📄 The command line tool and firmware update pages were rewritten around `fourier-grx update`: where the version list comes from, the workflow, example output, and the note that a device needs one `dpkg` install before the new check applies. English and Chinese kept in sync

### v1.2.57 (2026-11-03)

**Release**

- 📦 `fourier-grx` **v4.4.76 is an internal blaze build, not an official release**: `fourier-grx-4.4.76-linux-arm64-cpu-m4l-blaze.deb` (built 2026-11-03 17:37, branch `m4-lfs`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.76`
- ✨ **The standing arrival check now waits for the robot to settle**: standing and knee-restriction standing used to enter the hold stage the moment the interpolation timer expired, while the measured position still lagged the target by a dynamic error — switching then discarded the support torque tied to that error and read as a twitch. The target now has to stay put for 0.2 s in a row («position change within the window ≤ 0.01 rad and |velocity| ≤ 0.05 rad/s on every rotary joint»), a renewed movement restarts the window, and a 2.5 s cap lets the task through with a warning so it can never hang. Until then `motion_ratio` is capped at 99.9% and `flag_task_finish` is delayed to match; `flag_settle_check = False` or a missing position feedback restores the time-only behaviour. The test deliberately uses the position change inside the window rather than the error against the standing posture, because under load the PD steady-state error `tau/kp` is never zero
- ✨ **Faster hand-off into the gait start position**: forward walking and mark time now take 2.5 s instead of 5.0 s to move from the current posture to the gait start position. The parameter is defined in seconds and converted through `control_period`, so the real duration is the same at 50 / 100 / 200 Hz, and the knee-restriction, assist, feedforward and harmonic-coefficient variants that share the control model inherit the change
- 🔧 Implementation cleanups found in review: `post_ramp_t` and `settle_t` now share the single `self.dt` time base; the stage transition reads `flag_settled` so the flag is no longer write-only; the comment example now matches the real `motion_to_stand_period` (5 s)
- 📋 The [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.76 row (internal build · no longer supported) and release notes; the current official release remains **4.4.72**
- 📄 The standing task description now covers the settle check and the 99.9% completion cap; the settle change is recorded on the standing and knee-restriction standing pages and the shorter hand-off on the forward walk, mark time, harmonic walk and two knee-restriction pages — 14 pages in total. Chinese and English pages updated in sync

### v1.2.56 (2026-11-03)

**Release**

- 📦 `fourier-grx` **v4.4.75 is an internal blaze build, not an official release**: `fourier-grx-4.4.75-linux-arm64-cpu-m4l-blaze.deb` (built 2026-11-03 16:29, branch `m4-lfs`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.75`
- ✨ **A 0.1 s debounce was added to task-level torque protection**: standing, forward walking, mark time, the knee-restriction variants and the harmonic-coefficient walk used to trip on the first over-limit reading, so a momentary spike such as a heel strike could end a task by mistake. The limit must now be exceeded continuously for 0.1 s and a single cycle back below the limit resets the count; the cycle count comes from `control_period` (5/10/20 cycles at 50/100/200 Hz) so the window is always 100 ms, matching `joint_protection_debounce_period` on the robot side. Everything after a trip and the v4.4.74 flag latching are unchanged, and the actuator overload protection is untouched
- 🔧 The debounce counter became a class attribute that is cleared on task activation, so tasks that override `function_on_activate()` without calling `super()` cannot hit a missing attribute
- 📋 The [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.75 row (internal build · no longer supported) and release notes; the current official release remains **4.4.72**
- 🔧 The standing task pages wrongly said the trip sets the "overload flag" — it is the torque-protection flag; corrected in 6 places across the Chinese and English pages, and seven task pages now describe the trigger as "exceeded for 0.1 s" rather than "exceeded, exit immediately". Chinese and English pages updated in sync

### v1.2.55 (2026-11-03)

**Release**

- 📦 `fourier-grx` **v4.4.74 is an internal blaze build, not an official release**: `fourier-grx-4.4.74-linux-arm64-cpu-m4l-blaze.deb` (built 2026-11-03 15:21, branch `m4-lfs`, `X-Variant` = `linux-arm64-cpu-m4l-blaze`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.74`
- 🐛 **The over-torque protection flag is now latched**: stand, forward walk, mark time and their variants used to clear `flag_robot_torque_protection` on task exit, but since the same cycle already switches to the idle task the flag lasted a single control cycle and a 50 Hz host polling loop could miss the event entirely. The automatic clearance is removed, so the flag stays set until the host writes `clear_flag_robot_torque_protection`, matching how the overload, velocity and position flags latch. The protection action is unchanged (movement still stops and the task switches to `TASK_IDLE`); the log line moves to warning and names the clear field. See the [User API reference](/fourier-grx-M4/docs/en/reference/user#robotserver-interface-protocol-state-information)
- 🔧 The stand task's inline torque check duplicated `_check_torque_protection()` in the base class and now calls the base implementation; behaviour is identical
- 📋 The [firmware version table](/fourier-grx-M4/docs/release/fourier-grx) gains the 4.4.74 row (internal build · no longer supported) and its release notes; the current official release remains **4.4.72**. Seven task pages — stand, forward walk, mark time, the three knee-restriction variants and the harmonic-coefficient walk — record this release. Chinese and English pages updated in sync

### v1.2.54 (2026-11-03)

**Documentation changes**

- 📋 The [Fourier-GRX Firmware](/fourier-grx-M4/docs/en/release/fourier-grx) version table now splits the old single column into **Release Type** (official vs. internal build) and **Support** (long-term supported vs. no longer supported), so the two aspects are stated independently; on official rows the version number and release type are also set in bold.
- ✅ **Long-term support scope clarified**: the three official releases 4.4.40, 4.4.43, and 4.4.72 are all kept under long-term support (4.4.40 and 4.4.43 were previously mislabelled as unsupported); internal builds are not covered.
- 📄 Each official release section now carries a "Release type · Support" marker, and the release index and pre-release channel notes state the same long-term-support policy. Chinese and English pages updated in sync

### v1.2.53 (2026-11-03)

**Documentation correction**

- 📋 **Fourier-GRX release classification unified**: only **4.4.40, 4.4.43, and 4.4.72** are genuine official releases. Earlier descriptions that presented other `blaze` packages as official or stable have been corrected to internal builds / not official releases.
- ⚠️ **4.4.73 reclassified**: although the package is delivered through the `blaze` directory, it is not an official release; the current official release remains **4.4.72**.
- 📄 The [Firmware Releases](/fourier-grx-M4/docs/en/release) and [Fourier-GRX Firmware](/fourier-grx-M4/docs/en/release/fourier-grx) version tables now distinguish official from internal builds, and historical changelog, task, and command-line references have been synchronized. Chinese and English pages updated in sync

### v1.2.52 (2026-11-02)

**Release**

- 📦 `fourier-grx` **v4.4.73 was an internal blaze build, not an official release**: `fourier-grx-4.4.73-linux-arm64-cpu-m4l-blaze.deb` (built 2026-11-02 17:37, branch `m4-lfs`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.73`
- 📋 The [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.73 row and release notes; 4.4.73 is an internal build, while 4.4.72 remains the current official release and stays under long-term support. Highlights: M4L tasks now clear velocity and effort commands when dispatching PD or position targets, preventing values left by the previous task from affecting the next one. Feedforward variants still write their valid velocity feedforward afterwards, preserving feedforward behaviour. The missing clearance in the high-damping task's component path was also fixed.
- 📄 The Chinese and English emergency-stop high-damping task pages record this release. Chinese and English pages updated in sync

### v1.2.51 (2026-11-02)

**Release**

- 📦 The pre-release channel moves to `fourier-grx` **v4.4.73**: `fourier-grx-4.4.73-linux-arm64-cpu-m4l-prerelease.deb` (built 2026-11-02 17:26, branch `m4-lfs`); install with `fourier-grx update 4.4.73-prerelease`
- 🐛 **Stale velocity and effort commands are cleared on task switching**: M4L rotary and prismatic-joint tasks now write `velocity=0` and `effort=0` whenever they dispatch PD or position targets, preventing feedforward from a previous task from continuing to affect the next one. Coverage includes standing, walking, marching, assist, test, border-and-return, movement, and emergency-stop high-damping tasks.
- 🔧 **Feedforward behaviour is unchanged**: PD and POSITION feedforward variants still apply the differentiated velocity feedforward after dispatch and retain protection-speed clamping, so the new zeroing does not overwrite it.
- 📄 The "current pre-release" line on the [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) page points at 4.4.73. Chinese and English pages updated in sync

## October 2026

### v1.2.50 (2026-10-29)

**Release**

- 📦 `fourier-grx` **v4.4.72 is now officially released**: `fourier-grx-4.4.72-linux-arm64-cpu-m4l-blaze.deb` (built 2026-10-29 17:28, branch `m4-lfs`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.72`
- 📋 The [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.72 row and release notes; 4.4.71 moves to "No longer supported". Highlights: standing and knee-restriction standing switch to the medium PD tier (P1: kp 350 / kd `[25×4]`; T1/T2: kp 500 / kd `[30×4]`); P1 medium-tier hip damping drops from 30 to 25, also affecting the adjust-dt assist tasks and knee-restriction variants. The 0.2 s pure-damping warm-up and the baseline and hard tiers used by other tasks are unchanged.
- 📄 Six task pages — standing, knee-restriction standing, forward-walk and mark-time adjust-dt assist, and their knee-restriction variants — document this release. Chinese and English pages updated in sync

### v1.2.49 (2026-10-29)

**Release**

- 📦 The pre-release channel moves to `fourier-grx` **v4.4.72**: `fourier-grx-4.4.72-linux-arm64-cpu-m4l-prerelease.deb` (built 2026-10-29 17:17, branch `m4-lfs`); install with `fourier-grx update 4.4.72-prerelease`
- 🔧 **Standing and knee-restriction standing now use the medium PD tier**: M4LP1 moves from baseline kp `[250×4]` / kd `[25×4]` to kp `[350×4]` / kd `[25×4]`; M4LT1 / M4LT2 move from kp `[350×4]` / kd `[35,25,35,25]` to kp `[500×4]` / kd `[30×4]`. The 0.2 s pure-damping warm-up is unchanged, with the medium tier restored afterwards; the baseline and hard tiers used by other tasks are unchanged.
- 🔧 **M4LP1 medium-tier hip damping drops from 30 to 25**: kd `[30,25,30,25]` → `[25×4]`, with kp unchanged at `[350×4]`. Besides the standing tasks above, this also applies to the forward-walk and mark-time adjust-dt assist tasks and their knee-restriction variants.
- 📄 The "current pre-release" line on the [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) page points at 4.4.72. Chinese and English pages updated in sync

### v1.2.48 (2026-10-28)

**Release**

- 📦 `fourier-grx` **v4.4.71 was an internal blaze build, not an official release**: `fourier-grx-4.4.71-linux-arm64-cpu-m4l-blaze.deb` (built 2026-10-28 16:53, branch `m4-lfs`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.71`
- 📋 The [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.71 row and release notes; 4.4.70 moves to "No longer supported". Highlights: **the v4.4.70 tuning is reverted** (hard tier kp `[1000×4]` / kd `[60×4]`, gait smoothing filter cutoff 2.5 Hz, total delay compensation 0.06 s, load-detection PD ramp floor 0.01 — back to the 4.4.69 values); the emergency-stop high-damping task (TID 4600, M4LT2 only) now logs which trigger fired; and ⚠️ the keyboard walking default stays at 0.5 m/s rather than being reverted with the rest. Apart from those two items the source is identical to 4.4.69, file by file.
- 📄 The high-damping task page gains a trigger-to-log-text table; the passive forward-walk, passive marching, assisted forward-walk (adjust-PD / adjust-dt) and harmonic forward-walk task pages record the reversion; and the 8 stale cycle-count statements across the protection, high-damping and automatic / manual calibration pages are now stated in seconds. Chinese and English pages updated in sync

### v1.2.47 (2026-10-28)

**Release**

- 📦 The pre-release channel moves to `fourier-grx` **v4.4.71**: `fourier-grx-4.4.71-linux-arm64-cpu-m4l-prerelease.deb` (built 2026-10-28 16:42, branch `m4-lfs`); install with `fourier-grx update 4.4.71-prerelease`
- 🔧 **The v4.4.70 tuning is reverted, back to v4.4.69 values**: hard tier kp `[1000×4]` / kd `[60×4]` (T1/T2; P1 stays 500 / 45), gait smoothing filter cutoff 8.0 → 2.5 Hz, total delay compensation 0.03 → 0.06 s, load-detection PD ramp floor 0.1 → 0.01. Compared file by file against `v4.4.69` — the revert is clean apart from the speed item below.
- ⚠️ **The keyboard walking default speed stays at 0.5 m/s and was not reverted with the rest**: it took effect in v4.4.70 and has shipped, so flipping it back to 0.25 would make cadence oscillate between releases. Use the panel or host velocity parameter for a slower pace.
- ✨ **The emergency-stop high-damping task now reports which trigger fired** (TID 4600, M4LT2 only). Previously every path logged "Emergency stop detected". Reasons are now derived from `flag_emergent_stop` and `flag_host_heartbeat_timeout`, joined with " and " when both hold, and reported as a manual activation when neither does. Because `flag_emergent_stop` is **shared** by the ioboard stop button and the all-actuator communication timeout, `flag_all_actuator_timeout` is consulted as well: when set, the message reads "Emergency stop or all-actuator communication timeout" (both can be true at once, so it states the ambiguity rather than asserting one cause), otherwise "Emergency stop (ioboard button)" — matching the three trigger sources listed on [that task page](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping).
- 🐛 **8 stale cycle-count statements corrected in the docs**: after the seconds-based refactor and M4LT2's move to 200 Hz, phrasings such as "debounced over 5 control cycles", "timed out for ≥ 50 consecutive control cycles" and "sampled for about 1 second (50 control cycles)" only held at 50 Hz (it is 200 cycles on T2 now). They are now stated in seconds with the cycle count derived from the control period, across the [protection](/fourier-grx-M4/docs/en/reference/protection), emergency-stop high-damping, and automatic / manual calibration pages (4 pages per language). Historical changelog figures are left as they were at the time.
- 📄 The "current pre-release" line on the [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) page points at 4.4.71. Chinese and English pages updated in sync

### v1.2.46 (2026-10-28)

**Release**

- 📦 `fourier-grx` **v4.4.70 was an internal blaze build, not an official release**: `fourier-grx-4.4.70-linux-arm64-cpu-m4l-blaze.deb` (built 2026-10-28 13:34, branch `m4-lfs`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.70`
- 📋 The [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.70 row and release notes; 4.4.69 moves to "No longer supported". Highlights: the hard tier rises to kp `[1500×4]` / kd `[90×4]` (T1/T2, P1 unchanged; hip ζ=0.77 unloaded, knee ζ=1.37 overdamped); the gait smoothing filter cutoff moves 2.5 → 8.0 Hz and the total delay compensation 0.06 → 0.03 s; the load-detection PD ramp floor goes 0.01 → 0.1; and ⚠️ **the keyboard-initiated walking default speed doubles from 0.25 to 0.5 m/s (cadence doubles at the same step length)**. The stiffer hard tier tightens the 140 N·m over-torque trip from about 8° of tracking error to about 5.3°.
- 📄 The passive forward-walk, passive marching, assisted forward-walk (adjust-PD / adjust-dt) and harmonic forward-walk task pages document this release, each worded to what actually applies to that task: the assist tasks still use the medium tier throughout so the hard change does not reach them, and marching in place and the harmonic task are unaffected by the keyboard speed change. Chinese and English pages updated in sync

### v1.2.45 (2026-10-28)

**Release**

- 📦 The pre-release channel moves to `fourier-grx` **v4.4.70**: `fourier-grx-4.4.70-linux-arm64-cpu-m4l-prerelease.deb` (built 2026-10-28 13:23, branch `m4-lfs`); install with `fourier-grx update 4.4.70-prerelease`
- 🔧 **hard PD tier retuned again** (M4LT1 / M4LT2; T2 inherits T1): kp `[1000×4]` → `[1500,1500,1500,1500]`, kd `[60×4]` → `[90,90,90,90]`. From the CRBA inertias: hip ζ=0.77 unloaded / 0.64 loaded, knee ζ=1.37 / 1.28 (overdamped); natural frequency 4.11 Hz at the hip, 7.29 Hz at the knee. M4LP1 unchanged (hard stays kp 500 / kd 45 — verified the new algorithm default does not leak into it).
  > ⚠️ With the higher stiffness, the position tracking error needed to reach the 140 N·m over-torque protection falls from about 8° to about **5.3°**, so protection is entered more readily under strong external resistance.
- 🔧 **Gait trajectory shaping retuned for 200 Hz** (forward walk and marching in place): the smoothing filter cutoff goes 2.5 → **8.0 Hz**, cutting group delay from about 59 ms (T1) / 61 ms (T2) to 15 ms / 17 ms — the filter is now nearly transparent and command tracking tighter; the total reference-trajectory delay compensation is halved from 0.06 s to **0.03 s** accordingly (that compensation is dominated by the filter's group delay — 3 frames at 100 Hz, 6 at 200 Hz).
- 🔧 **The load-detection PD ramp floor** rises from 0.01 to **0.1**: the body still follows the 2.0 s exponential time constant, the tail now keeps closing in via the floor, so 350 → 1500 converges in about 8.7 s (T2) / 10.1 s (T1); the ceiling remains the remaining gap, so there is no overshoot.
- ⚠️ **Behaviour change: keyboard-initiated walking default speed 0.25 → 0.5 m/s.** Applied in the keyboard branches of forward walking, assisted forward walking (adjust-PD) and assisted forward walking (adjust-dt); the knee-restriction, harmonic and feedforward variants inherit it. Since `T_step = step_length / walk_velocity`, **step duration halves and cadence doubles** at the same step length. The previous 0.25 was below the 0.5 default of both gait generators and is now aligned with them.
- 📄 The "current pre-release" line on the [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) page points at 4.4.70. Chinese and English pages updated in sync

### v1.2.44 (2026-10-26)

**Release**

- 📦 `fourier-grx` **v4.4.69 was an internal blaze build, not an official release**: `fourier-grx-4.4.69-linux-arm64-cpu-m4l-blaze.deb` (built 2026-10-26 18:07, branch `m4-lfs`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.69`
- 📋 The [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.69 row and release notes; 4.4.68 moves to "No longer supported". Highlights: four new feedforward variants of the sinusoidal-trajectory and harmonic forward-walk tasks (feedforward family grows from 4 to 8); ⚠️ **the rotary-joint TIDs were regrouped** — the four basic action tasks move from 4110–4113 to 4128–4131 and PD + feedforward variants take over 4110–4113, so a given TID now maps to a different task and hosts must be updated; web task grouping is now segmented per block so locomotion and feedforward tasks are no longer mislabelled as calibration.
- 📄 The [tasks list](/fourier-grx-M4/docs/en/tasks) gains a "Rotary joint TID changes in v4.4.69" mapping table; the passive forward-walk, passive marching and harmonic forward-walk task pages have their TIDs and update logs updated; references in [run types](/fourier-grx-M4/docs/en/reference/run_type) and the [user-data interface](/fourier-grx-M4/docs/en/reference/user) corrected. Chinese and English pages updated in sync

### v1.2.43 (2026-10-26)

**Release**

- 📦 The pre-release channel moves to `fourier-grx` **v4.4.69**: `fourier-grx-4.4.69-linux-arm64-cpu-m4l-prerelease.deb` (built 2026-10-26 17:56, branch `m4-lfs`); install with `fourier-grx update 4.4.69-prerelease`
- ✨ **Four new feedforward tasks**: the sinusoidal-trajectory and harmonic-coefficient forward-walk tasks each gain POSITION and PD feedforward variants (TID 4124, 4110, 4127, 4113), growing the feedforward family from 4 to 8 tasks. The `JointControlMode.PD` that `sin_wave` had hardcoded is now a class attribute, which the POSITION variants override.
- ⚠️ **Rotary-joint TIDs regrouped (breaking change for integrators)**: the four basic action tasks at 4110–4113 (sinusoidal trajectory / passive forward walking / passive marching in place / harmonic forward walking) move to **4128–4131**, and the vacated 4110–4113 are taken by the corresponding PD + feedforward variants; the POSITION variants shift to 4125 / 4126. **A given TID now maps to a different task** — hosts must follow the [mapping table on the tasks page](/fourier-grx-M4/docs/en/tasks); otherwise a host that still calls 4111 will get the feedforward variant instead of passive forward walking. Assist tasks (4114–4119) and calibration tasks (4120–4123) are unchanged.
- 🐛 **Web task grouping fixed**: the grouping was derived from numeric ranges (`<4114` basic, `<4120` assist, `<4200` calibration), so after the regrouping all eight feedforward tasks and the four locomotion tasks at 4128–4131 would have shown up under "rotary joint · calibration". Now segmented per block.
- 🔧 Cleaned up references invalidated by the regrouping: harmonic planner docs 4113 → 4131, the harmonic feedforward variants' Zenoh registration note, and the menu's trailing annotations (which read the wrong way round); `user.md` now lists all four feedforward variants among the tasks that publish the gait fields, and "quantised to whole 20 ms frames" is corrected to scale with the control period (5 ms steps on the 200 Hz M4LT2).
- 📄 The "current pre-release" line on the [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) page points at 4.4.69; the [tasks list](/fourier-grx-M4/docs/en/tasks), [run types](/fourier-grx-M4/docs/en/reference/run_type), [user-data interface](/fourier-grx-M4/docs/en/reference/user) and the individual task pages have their TIDs updated (historical changelog bullets keep the numbering of their time). Chinese and English pages updated in sync

### v1.2.42 (2026-10-26)

**Documentation**

- 🐛 Corrected an inaccurate statement in the v4.4.68 notes: the docs said "the mark-time task keeps 0.12 s", but in fact **both the forward-walk and mark-time tasks were reduced to 0.06 s** (`fourier-grx` `8dda97da`).
- 📋 Why they differed: that change landed after the `v4.4.68` tag commit (the tag points at `ac193cf1`, where mark_time is still 0.12 s), but it **is present in the released deb binaries** (run.bin was built at 16:54 and 17:05, both after the change). The behaviour of the published 4.4.68 packages is as described here.
- 📄 Chinese and English pages updated in sync.

### v1.2.41 (2026-10-26)

**Release**

- 📦 `fourier-grx` **v4.4.68 was an internal blaze build, not an official release**: `fourier-grx-4.4.68-linux-arm64-cpu-m4l-blaze.deb` (built 2026-10-26 17:08, branch `m4-lfs`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.68`
- 📋 The [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.68 row and release notes; 4.4.67 moves to "No longer supported". Highlights: the M4LT2 control rate is raised to 200 Hz (`control_period` 0.01 → 0.005; T1 stays at 100 Hz, P1 at 50 Hz); the hard tier is retuned to kp `[1000×4]` / kd `[60×4]` and the medium tier kp unified to `[500×4]`; the feedforward tasks (TID 4124–4127) now actually apply velocity feedforward, which never ran on their dispatch path; the joint home-position averaging window is defined in seconds; FSA v3 error codes are filtered by severity before they raise protection (⚠️ behaviour change: a level-1 warning no longer switches the task to IDLE)
- 📄 The passive forward-walk / mark-time task pages and the forward-walk / mark-time assist-adjust (adjust_dt) task pages document this release
- 📄 Chinese and English pages updated in sync

### v1.2.40 (2026-10-26)

**Release**

- 📦 The pre-release channel moves to `fourier-grx` **v4.4.68**: `fourier-grx-4.4.68-linux-arm64-cpu-m4l-prerelease.deb` (built 2026-10-26 16:57, branch `m4-lfs`); install with `fourier-grx update 4.4.68-prerelease`
- ✨ **M4LT2 control rate raised to 200 Hz**: `control_period` changes from `0.01` to `0.005` in each config (M4LT1 stays at 100 Hz, M4LP1 at 50 Hz). The halved loop delay allows higher position gains; protection debouncing, emergency-stop confirmation, the load-detection filter and PD ramp, and the gait smoothing filter are all defined in seconds, so their durations are unchanged once converted to cycle counts
- 🔧 **hard tier retuned** (T1/T2): kp `[800,1000,...]` → `[1000×4]`, kd `[80,50,...]` → `[60×4]` (hip ζ=0.63 unloaded / 0.52 loaded, knee ζ=1.12 / 1.04 overdamped); medium tier kp unified to `[500×4]` (kd stays `[30×4]`). M4LP1 unchanged
- 🐛 **The feedforward tasks' velocity feedforward never actually ran**: `TaskM4LRotaryJointVelocityFeedforwardMixin` injected `v_ff` only in `function_component`, but these four tasks (TID 4124–4127) are scheduled as `STANDALONE` by default, so the hook was never called. A `function_standalone` hook has been added
- 🐛 **The joint home-position averaging window** is now defined in seconds (`position_sample_time = 1.0 s`): it was a fixed 50 cycles, so the averaging duration would have shrunk from 1.0 s to 0.25 s at the higher rate, leaving encoder noise under-averaged
- 🔧 The forward-walk and mark-time reference-trajectory total delay compensation is reduced from `0.12 s` to `0.06 s` for both tasks (converted to a frame index from the control period); the delay-compensation component terms in `forward_walk` / `mark_time`, which were overwritten by a later assignment and had no effect when changed, have been removed
- 🐛 fourier-core (internal repository) `f09669e`: the FSA v3 error-code parser now **filters by severity** — only entries with `err_level ≥ 2` (warning-that-limits-function / error) are raised as faults and trigger protection; plain warnings (level 1) and informational entries are logged only, and status bits undefined in the error dictionary (persistent actuator status bits) are not treated as faults by default (⚠️ behaviour change vs 4.4.67: a level-1 warning no longer switches the task to IDLE, which reduces nuisance trips)
- 📄 The "current pre-release" line on the [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) page updated accordingly

### v1.2.39 (2026-10-23)

**Release**

- 📦 `fourier-grx` **v4.4.67 was an internal blaze build, not an official release**: `fourier-grx-4.4.67-linux-arm64-cpu-m4l-blaze.deb` (built 2026-10-23 08:57, branch `m4-lfs`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.67`
- 📋 The [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.67 row and release notes; 4.4.66 moves to "No longer supported". Highlights: the FSA v3 clear-fault interface is implemented (previously a no-op); the v3 error-code parser that always returned None is fixed, so the actuator-error protection works again on M4LT2 (⚠️ behaviour change)
- 📄 Chinese and English pages updated in sync

### v1.2.38 (2026-10-23)

**Release**

- 📦 The pre-release channel moves to `fourier-grx` **v4.4.67**: `fourier-grx-4.4.67-linux-arm64-cpu-m4l-prerelease.deb` (built 2026-10-23 08:46, branch `m4-lfs`); install with `fourier-grx update 4.4.67-prerelease`
- 🐛 What changed (fourier-core `46854a6`): **the FSA v3 clear-fault interface is now implemented** (it was a no-op; faults are now cleared via Disable → Enable(NONE)); **fixed the v3 error-code parser returning None unconditionally** — actuator error codes now propagate to the robot layer again, so the actuator-error protection actually triggers on M4LT2 (⚠️ behaviour change: an actuator fault on T2 now switches the task to IDLE); error codes are decoded and logged only on change, eliminating log spam at the 500 Hz subscription rate
- 📄 The "current pre-release" line on the [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) page updated accordingly

### v1.2.37 (2026-10-22)

**Release**

- 📦 `fourier-grx` **v4.4.66 was an internal blaze build, not an official release**: `fourier-grx-4.4.66-linux-arm64-cpu-m4l-blaze.deb` (built 2026-10-22 20:44, branch `m4-lfs`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.66`
- 📋 The [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.66 row and release notes; 4.4.65 moves to "No longer supported". Highlights: a new medium PD tier used end-to-end by the assist_adjust_dt tasks instead of hard (⚠️ behaviour change — the assist feel is softer); T1/T2 hard-tier hip kd raised to 80 (ζ 0.94)
- 📄 The assist-adjust task pages document the medium tier

### v1.2.36 (2026-10-22)

**Release**

- 📦 The pre-release channel moves to `fourier-grx` **v4.4.66**: `fourier-grx-4.4.66-linux-arm64-cpu-m4l-prerelease.deb` (built 2026-10-22 20:32, branch `m4-lfs`); install with `fourier-grx update 4.4.66-prerelease`
- ✨ What changed: **a new medium PD tier — the assist_adjust_dt Forward Walk / Mark Time tasks now use medium instead of hard for the whole task** — in the human-led, robot-follows assist scenario the hard tier was too stiff and fought the user; the medium tier is kp `[400,500,400,500]` / kd `[30×4]` on T1/T2 and kp `[350×4]` / kd `[30,25,30,25]` on M4LP1, and it no longer ramps with load detection; **T1/T2 hard-tier hip kd raised from 50 to 80**, eliminating the underdamped hard tier (no-load hip ζ 0.47 → 0.94, loaded 0.77)
- 📄 The "current pre-release" line on the [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) page updated accordingly

### v1.2.35 (2026-10-22)

**Release**

- 📦 `fourier-grx` **v4.4.65 was an internal blaze build, not an official release**: `fourier-grx-4.4.65-linux-arm64-cpu-m4l-blaze.deb` (built 2026-10-22 12:00, branch `m4-lfs`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.65`
- 📋 The [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.65 row and release notes; 4.4.64 moves to "No longer supported". Highlights: new feedforward variants of Forward Walk / Mark Time (TID 4124–4127, POSITION_FF / PD_FF); hard tier retuned to kp `[800,1000]` / kd `[40,50]`; the POSITION chain forwards velocity_ff end to end
- 📄 The [Forward Walk (Passive)](/fourier-grx-M4/docs/en/tasks/forward_walk_passive) and [Mark Time (Passive)](/fourier-grx-M4/docs/en/tasks/mark_time_passive) pages document the new variants

### v1.2.34 (2026-10-22)

**Release**

- 📦 The pre-release channel moves to `fourier-grx` **v4.4.65**: `fourier-grx-4.4.65-linux-arm64-cpu-m4l-prerelease.deb` (built 2026-10-22 11:49, branch `m4-lfs`); install with `fourier-grx update 4.4.65-prerelease`
- ✨ What changed: **new feedforward variants of Forward Walk / Mark Time (TID 4124–4127)** — the velocity feedforward is derived by numerically differentiating the actually-commanded target and clamped to the protection velocity; the POSITION_FF variants run the position loop + v_ff (PID values centralised in the robot parameter class, M4LP1 tuned separately), the PD_FF variants keep PD + v_ff (kd × target velocity as an equivalent feedforward torque — note the FSA v2 fast protocol has no velocity field, so the feedforward is inert on P1/T1 and active on T2). Also: the POSITION chain now forwards velocity_ff end to end (fourier-core `ad7f1c0`); **the hard tier is retuned to kp `[800,1000]` / kd `[40,50]`** (knee ζ=0.93; hip ζ=0.47, underdamped — as tuned on the real robot); forward walk gains an optional track-deviation statistic (off by default)
- 📄 The "current pre-release" line on the [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) page updated accordingly

### v1.2.33 (2026-10-21)

**Release**

- 📦 `fourier-grx` **v4.4.64 was an internal blaze build, not an official release**: `fourier-grx-4.4.64-linux-arm64-cpu-m4l-blaze.deb` (built 2026-10-21 16:00, branch `m4-lfs`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.64`
- 📋 The [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.64 row and release notes; 4.4.63 moves to "No longer supported". Highlights: zero-displacement guard for the prismatic move_length / move_offset tasks (fixes NaN commands); move_min / move_max command clamp relaxed 0.25 → 0.5 mm per cycle
- 📄 Chinese and English pages updated in sync

### v1.2.32 (2026-10-21)

**Release**

- 📦 The pre-release channel moves to `fourier-grx` **v4.4.64**: `fourier-grx-4.4.64-linux-arm64-cpu-m4l-prerelease.deb` (built 2026-10-21 15:47, branch `m4-lfs`); install with `fourier-grx update 4.4.64-prerelease`
- 🔧 What changed: **zero-displacement guard for the prismatic move_length / move_offset tasks** — with a zero target displacement the sweep period becomes 0 and the old code produced NaN position commands; the task now holds the current position and completes immediately; **the per-cycle command-change clamp of prismatic move_min / move_max is relaxed from 0.25 mm to 0.5 mm**, speeding up torque build-up once the joint is pressed against the hard stop (note the value is per-cycle: 25 mm/s on P1 at 50 Hz, 50 mm/s on T1/T2 at 100 Hz)
- 📄 The "current pre-release" line on the [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) page updated accordingly

### v1.2.31 (2026-10-20)

**Release**

- 📦 `fourier-grx` **v4.4.63 was an internal blaze build, not an official release**: `fourier-grx-4.4.63-linux-arm64-cpu-m4l-blaze.deb` (built 2026-10-20 21:56, branch `m4-lfs`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.63`
- 📋 The [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.63 row and release notes; 4.4.62 moves to "No longer supported". Highlight: the gait smoothing filter and delay compensation are defined in physical units and scale with the control period, completing the adaptation to the T1/T2 100 Hz control rate (50 Hz models essentially unchanged)
- 📄 Chinese and English pages updated in sync

### v1.2.30 (2026-10-20)

**Release**

- 📦 The pre-release channel moves to `fourier-grx` **v4.4.63**: `fourier-grx-4.4.63-linux-arm64-cpu-m4l-prerelease.deb` (built 2026-10-20 21:35, branch `m4-lfs`); install with `fourier-grx update 4.4.63-prerelease`
- 🔧 What changed: **the gait-trajectory smoothing filter and delay compensation are now defined in physical units and scale with the control period** — the smoothing filter's hardcoded alpha=0.25 becomes a 2.5 Hz cutoff folded through a first-order EMA (equivalent to 0.2696 at 50 Hz, close to the old value; identical frequency response at 100 Hz), and the total delay compensation's hardcoded -6 frames becomes 0.12 s of physical time (still -6 frames at 50 Hz, -12 at 100 Hz — same delay in seconds). This completes the adaptation to the 100 Hz control rate introduced in 4.4.62; 50 Hz models are essentially unchanged
- 📄 The "current pre-release" line on the [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) page updated accordingly

### v1.2.29 (2026-10-20)

**Release**

- 📦 `fourier-grx` **v4.4.62 was an internal blaze build, not an official release**: `fourier-grx-4.4.62-linux-arm64-cpu-m4l-blaze.deb` (built 2026-10-20 20:38, branch `m4-lfs`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.62`
- 📋 The [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.62 row and release notes; 4.4.61 moves to "No longer supported". Highlights: the T1/T2 control rate goes to 100 Hz (⚠️ behaviour change, with the timing-adaptation prerequisites shipping in this same version); hard-tier hip kp raised to 700; the load-detection PD ramp rounding stall is fixed (kp/kd now reach the hard tier exactly); M4LP1 is unaffected
- 📄 Chinese and English pages updated in sync

### v1.2.28 (2026-10-20)

**Release**

- 📦 The pre-release channel moves to `fourier-grx` **v4.4.62**: `fourier-grx-4.4.62-linux-arm64-cpu-m4l-prerelease.deb` (built 2026-10-20 20:27, branch `m4-lfs`); install with `fourier-grx update 4.4.62-prerelease`
- 🔧 What changed: **M4LT1/T2 control rate raised from 50 Hz to 100 Hz** (`control_period: 0.02 → 0.01`; prerequisites included: calibration-task dt wiring fix and time-based protection debounce / load detection, so timing behaviour at 100 Hz matches 50 Hz; the 400 Hz SDK server configs and the 50 Hz communication loop are unchanged); **hard-tier hip kp raised from 500 to 700** (kd 50 unchanged); **the load-detection PD ramp no longer stalls on integer rounding** — previously kp froze at ~450 and kd never moved, now a 0.01 minimum step carries both exactly to the hard tier; T1/T2 baseline kd made symmetric `[35,25,35,25]`. M4LP1 is unaffected (control rate stays 50 Hz, baseline 250/25, hard hip kp 500 / kd 45)
- 📄 The "current pre-release" line on the [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) page updated accordingly

### v1.2.27 (2026-10-20)

**Release**

- 📦 `fourier-grx` **v4.4.61 was an internal blaze build, not an official release**: `fourier-grx-4.4.61-linux-arm64-cpu-m4l-blaze.deb` (built 2026-10-20 18:59, branch `m4-lfs`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.61`
- 📋 The [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.61 row and release notes; 4.4.60 moves to "No longer supported". Highlights: the T1/T2 rotary baseline gain becomes a standalone medium tier (softer start-up — ⚠️ behaviour change); hard-tier hip kd raised to 50; M4LP1 unaffected
- 📄 Chinese and English pages updated in sync

### v1.2.26 (2026-10-20)

**Release**

- 📦 The pre-release channel moves to `fourier-grx` **v4.4.61**: `fourier-grx-4.4.61-linux-arm64-cpu-m4l-prerelease.deb` (built 2026-10-20 18:48, branch `m4-lfs`); install with `fourier-grx update 4.4.61-prerelease`
- 🔧 What changed: **the M4LT1/T2 rotary baseline gain becomes a standalone medium tier** (kp `[350×4]`, kd `[35,25,55,25]`, tuned per leg on real hardware) instead of starting directly from the hard tier — softer no-load start-up, more compliant feel; the load-detection auto-adjust still ramps toward the hard tier. Hard-tier hip kd goes from 45 to 50 (no-load ζ 0.67 → 0.75). A new `algo_rotary_pd_medium` tier is declared (not yet referenced by any task mapping). M4LP1 is unaffected (baseline stays 250/25, hard hip kd 45)
- 📄 The "current pre-release" line on the [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) page updated accordingly

### v1.2.25 (2026-10-20)

**Release**

- 📦 `fourier-grx` **v4.4.60 was an internal blaze build, not an official release**: `fourier-grx-4.4.60-linux-arm64-cpu-m4l-blaze.deb` (built 2026-10-20 17:13, branch `m4-lfs`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.60`
- 📋 The [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.60 row and release notes; 4.4.59 moves to "No longer supported". Highlight: hip-joint hard-tier kd raised from 30 to 45, eliminating the no-load high-frequency vibration (ζ 0.45→0.67); ⚠️ behaviour change — all T1 / T2 rotary tasks get more hip damping and feel steadier
- 📄 Chinese and English pages updated in sync

### v1.2.24 (2026-10-20)

**Release**

- 📦 The pre-release channel moves to `fourier-grx` **v4.4.60**: `fourier-grx-4.4.60-linux-arm64-cpu-m4l-prerelease.deb` (built 2026-10-20 16:43, branch `m4-lfs`); install with `fourier-grx update 4.4.60-prerelease`
- 🔧 What changed: **hip-joint hard-tier kd raised from 30 to 45**, eliminating the no-load high-frequency vibration. Pinocchio CRBA analysis shows the hip's effective inertia is 2.25 kg·m² (about 3× the knee's); at kp=500 / kd=30 the hip's damping ratio was ζ=0.45 (underdamped, phase margin only 19°) — with kd=45 it becomes ζ=0.67, PM≈41°. The knee keeps kd=30 (J=0.72 kg·m², ζ=0.79 already adequate). M4LP1 baseline (250/25) unaffected; M4LT1/T2 baseline (hard copy) follows automatically. Stall torque unchanged (kp untouched); extra heat dissipation negligible (< 1 W during normal walking)
- 📄 The "current pre-release" line on the [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) page updated accordingly

### v1.2.23 (2026-10-20)

**Release**

- 📦 `fourier-grx` **v4.4.59 was an internal blaze build, not an official release**: `fourier-grx-4.4.59-linux-arm64-cpu-m4l-blaze.deb` (built 2026-10-20 14:48, branch `m4-lfs`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.59`
- 📋 The [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.59 row and release notes; 4.4.58 moves to "No longer supported". Highlights: fixes the prismatic-joint auto calibration not moving the motor and a position-protection false trigger mid-sweep in the rotary calibration (both present since v4.4.49 — **machines whose prismatic joints were auto-calibrated on v4.4.49 – 4.4.58 should be recalibrated after upgrading**); otherwise identical to 4.4.58
- 📄 The [Prismatic Joint Zero Calibration](/fourier-grx-M4/docs/en/tasks/calibrate_home_prismatic_joint) and [Rotary Joint Auto Calibration](/fourier-grx-M4/docs/en/tasks/rotary_joint_auto_calibrate) pages drop the "official release pending" notes and link to the release page

### v1.2.22 (2026-10-20)

**Release**

- 📦 The pre-release channel moves to `fourier-grx` **v4.4.59**: `fourier-grx-4.4.59-linux-arm64-cpu-m4l-prerelease.deb` (built 2026-10-20 14:37, branch `m4-lfs`); install with `fourier-grx update 4.4.59-prerelease`
- 🔧 What changed: **fixed the prismatic-joint auto calibration not moving the motor**. The task-layer output clamp introduced in v4.4.49 (to stop gait generators from commanding beyond hardware limits) broke the calibration sweep design of "commanding ±0.2 m past the software limits to press the joint against the mechanical hard stop" — the prismatic stroke is only 0.098 m, so once the joint is at/near the limit the clamped target equals the measured position, the motor never moves, and the velocity-only criterion then falsely reports arrival and zeroes the wrong point. Calibration sweep tasks (prismatic MoveMin / MoveMax, rotary BorderAndReturn) are now exempt from the clamp and regain their overshoot commands; the rotary sweep's position-protection bounds are widened from "position at activation ± 0.25 rad" to "hardware limits ± margin" so a long sweep no longer trips the protection into servo-off mid-way; the MoveMax arrival log text is fixed (min→max); the progress log now prints in 1% steps instead of every control cycle (≈6000 → ≈100 lines per sweep)
- 📄 Update logs on the [Prismatic Joint Zero Calibration](/fourier-grx-M4/docs/en/tasks/calibrate_home_prismatic_joint) and [Rotary Joint Auto Calibration](/fourier-grx-M4/docs/en/tasks/rotary_joint_auto_calibrate) pages and the "current pre-release" line on the [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) page updated accordingly

### v1.2.21 (2026-10-20)

**Release**

- 📦 `fourier-grx` **v4.4.58 was an internal blaze build, not an official release**: `fourier-grx-4.4.58-linux-arm64-cpu-m4l-blaze.deb` (built 2026-10-20 13:34, branch `m4-lfs`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.58`
- 📋 The [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.58 row and release notes; 4.4.57 moves to "No longer supported". Highlight: the velocity-only arrival timer of the prismatic-joint calibration goes from 5 s to 25 s, removing the premature "arrived" call up to ~3.5 mm before the hard stop in the tail of the sweep; otherwise identical to 4.4.57
- 📄 The [Prismatic Joint Zero Calibration](/fourier-grx-M4/docs/en/tasks/calibrate_home_prismatic_joint) page drops the "official release pending" note and links to the release page

### v1.2.20 (2026-10-20)

**Release**

- 📦 The pre-release channel moves to `fourier-grx` **v4.4.58**: `fourier-grx-4.4.58-linux-arm64-cpu-m4l-prerelease.deb` (built 2026-10-20 13:23, branch `m4-lfs`); install with `fourier-grx update 4.4.58-prerelease`
- 🔧 What changed: **the velocity-only arrival timer of the prismatic-joint calibration goes from 5 s to 25 s**. In the tail of the 120 s S-curve profile (r > 0.8295) the reference velocity naturally drops below the 0.001 m/s threshold for about 20.5 s, so with a 5 s continuous window a joint that had not yet touched the limit could be falsely declared "arrived" — at the latest around start + 104.5 s, roughly 3.5 mm before the hard stop — corrupting the zero calibration. A 25 s window exceeds that tail window and eliminates the false trigger; the cost is that the low-torque fallback now fires 25 s (instead of 5 s) after contact
- 📄 The arrival-criteria table and update log on the [Prismatic Joint Zero Calibration](/fourier-grx-M4/docs/en/tasks/calibrate_home_prismatic_joint) page and the "current pre-release" line on the [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) page updated accordingly

### v1.2.19 (2026-10-19)

**Release**

- 📦 `fourier-grx` **v4.4.57 was an internal blaze build, not an official release**: `fourier-grx-4.4.57-linux-arm64-cpu-m4l-blaze.deb` (built 2026-10-19 17:49, branch `m4-lfs`); install with `fourier-grx update` (auto probe) or `fourier-grx update 4.4.57`
- 📋 The [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) gains the 4.4.57 row and release notes; 4.4.54 moves to "No longer supported". Highlights: the M4LP1 start-up crash is fixed (affected range v4.4.52 – 4.4.56-prerelease — **on P1, upgrade directly to v4.4.57**); the Harmonic-Coefficient Forward Walk task 4113 and planner 4407 become generally available; the rotary-joint PD hard-tier kp is flattened to `[500,500,500,500]` (lower T1 / T2 start-up stiffness — ⚠️ behaviour change)
- ℹ️ Everything from the v4.4.55 / v4.4.56 prerelease cycles ships as an internal blaze build in this version; 4.4.55 and 4.4.56 never got their own official releases
- 📄 The [Harmonic-Coefficient Forward Walk](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic) and [Planner](/fourier-grx-M4/docs/en/tasks/planner) pages drop the "official release pending" notes and link to the release page

### v1.2.18 (2026-10-19)

**Release**

- 📦 The pre-release channel moves to `fourier-grx` **v4.4.57**: `fourier-grx-4.4.57-linux-arm64-cpu-m4l-prerelease.deb` (built 2026-10-19 17:35, branch `m4-lfs`); install with `fourier-grx update 4.4.57-prerelease`
- 🔧 What changed: **the rotary-joint PD hard-tier kp is flattened to 500**. In the M4LP1 and M4LT1/T2 parameter classes the hard tier goes from `[600,500,600,500]` (hip/knee split) to `[500,500,500,500]`; kd stays `[30,30,30,30]`. On M4LT1 / M4LT2 the rotary baseline gain is a copy of the hard tier, so the start-up gain of every rotary task (stand / forward walk / mark time / calibration / test) drops from hip 600 · knee 500 to a flat 500 — the motion feels softer. M4LP1 keeps its soft `[250×4]` baseline; only its load-ramp target changes to a flat 500. The buttery / soft compliance interpolation of the assist_adjust_pd tasks is unaffected
- 📄 Version notes on the [Harmonic-Coefficient Forward Walk](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic), [Planner](/fourier-grx-M4/docs/en/tasks/planner) and [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) pages updated accordingly

### v1.2.17 (2026-10-19)

**Documentation Improvements**

- Rewrote the root README with the repository scope, online documentation links, documentation navigation, example categories, directory structure, and contribution information
- Completed the Chinese and English Quick Start indexes with device-state-based routes to the existing installation, upgrade, flashing, and model workflows, plus post-installation next steps
- Clarified the roles of the local `demo/` examples and the external `Wiki-GRx-Deploy` examples, and fixed child-page navigation configuration on the Chinese examples index
- Expanded the Chinese and English contributing guides with issue-reporting details, bilingual synchronization, front matter, and pre-submission check requirements

### v1.2.16 (2026-10-16)

**Release and defect fix**

- 📦 The pre-release channel moves to `fourier-grx` **v4.4.56**: `fourier-grx-4.4.56-linux-arm64-cpu-m4l-prerelease.deb` (built 2026-10-16 12:35, branch `m4-lfs`); install with `fourier-grx update 4.4.56-prerelease`
- 🐛 Fixed the M4LP1 control thread exiting right after start: the joint-protection debounce counters and thresholds were initialised in `RobotM4L._init_actuator()`, but `RobotM4LP1` overrides that method wholesale without calling `super()`, so `flag_joint_over_load_protection_counter_threshold` was never created and the control thread raised `AttributeError` on the first control cycle. The counters are now initialised in the base constructor, where a variant override of `_init_actuator()` cannot skip them; the velocity and position protection counters sat on the same risk (hidden only because their reads are behind an enable switch) and are fixed the same way. M4LT1 / M4LT2 do not override the method and were never affected
- ⚠️ **Do not install `4.4.55-prerelease` on M4LP1**; the defect is present in v4.4.52 through v4.4.55. On P1 use `4.4.56-prerelease` or later
- 📄 Version notes on the [Harmonic-Coefficient Forward Walk](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic), [Planner](/fourier-grx-M4/docs/en/tasks/planner) and [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) pages updated accordingly

### v1.2.15 (2026-10-16)

**Release**

- 📦 A **prerelease build of `fourier-grx` v4.4.55** has been built and uploaded to the pre-release channel: `fourier-grx-4.4.55-linux-arm64-cpu-m4l-prerelease.deb` (built 2026-10-16 11:35, branch `m4-lfs`, `X-Variant` = `linux-arm64-cpu-m4l-prerelease`)
- ⬇️ Install with `fourier-grx update 4.4.55-prerelease`, then run `fourier-grx install` to deploy. The package is not found by the argument-free automatic probe of `fourier-grx update` and is not listed in the [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx)
- ✨ Contents: the [Harmonic-Coefficient Forward Walk](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic) task (TID 4113) and its [planner](/fourier-grx-M4/docs/en/tasks/planner) (TID 4407), 5 new gait level echo fields in `rehab/server`, and a widened deactivation clear covering `rehab.gait_*`
- ✅ Shipped as an internal blaze build in **v4.4.57** (2026-10-19); the download link is in the [firmware version table](/fourier-grx-M4/docs/en/release/fourier-grx) (4.4.55 / 4.4.56 never got their own official releases)

### v1.2.14 (2026-10-16)

**Documentation Updates**

- ➕ Added the **Harmonic-Coefficient Forward Walk planner (TID 4407)** to the [Planner](/fourier-grx-M4/docs/en/tasks/planner) page: the plan-only counterpart of 4113. The three panel levels (`param_1` amplitude / `param_2` knee restriction / `param_3` cadence) are still applied every control cycle, but no joint commands are sent, so the host can preview the joint envelopes of all 4 × 4 = 16 curves and the 6 cadence levels before the patient starts moving. Includes the full reported-field table and the 4 × 4 envelope table
- 🔧 Documented two previously undocumented planner behaviours: although the planner does not drive the joints, it still merges the trajectory into the joint position protection envelope every control cycle (widening only, restored on reset); and the deactivation clear now covers all `rehab.gait_*` level echo fields
- 📡 The publisher of the 5 gait echo fields in the `rehab/server` status table is now listed as "4113 / 4407" instead of "4113"
- 🔧 Fixed the description of the 4 reference-trajectory array fields in `rehab/server`: added the element order **[hip_L, knee_L, hip_R, knee_R]** (length 4 for every gait task — verified across 4111 / 4112 / 4113 / 4116 / 4117 / 4301 / 4302 / 4401 / 4407 / 4501, the whole family is consistent), and corrected the scope of `reference_joint_position_max/min` from "the entire trajectory" to "the cyclic segment (start and end transitions excluded)", matching what the code actually does
- ✅ The above became generally available with **v4.4.57** (2026-10-19; previously shipped through the 4.4.55 – 4.4.57 prerelease builds)

### v1.2.13 (2026-10-16)

**Documentation Updates**

- ➕ Added the task page [Harmonic-Coefficient Forward Walk](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic) (TID 4113, M4L): replays Fourier harmonic-coefficient gait curves with three orthogonal panel levels — **hip swing amplitude** (`param_1`), **knee restriction** (`param_2`) and **cadence** (`param_3`); cadence spans 22.9 ~ 49.2 steps/min, i.e. the required 2.45 ~ 5.25 s per stride. Chinese and English pages added, along with the task table and index entries
- 📡 Documented 5 new gait echo fields in the `rehab/server` status table: `gait_name`, `gait_amplitude_level`, `gait_knee_restriction_deg`, `gait_speed_level`, `gait_stride_time_s`
- ⚠️ This feature is available from `fourier-grx` v4.4.55 (this entry was written before the version number was assigned and said "later than v4.4.54"; it is now fixed as v4.4.55, see v1.2.15); once a later build ships, add its download link to the [Fourier-GRX firmware](/fourier-grx-M4/docs/en/release/fourier-grx) table

### v1.2.12 (2026-10-15)

**Documentation Updates**

- 📦 `fourier-grx` v4.4.54 was an internal blaze build, not an official release (see the [Fourier-GRX Firmware](/fourier-grx-M4/docs/en/release/fourier-grx#4454) release page); v4.4.53 moved to unsupported. This is a bug-fix release: torque protection works again in the knee-restriction tasks 4301 / 4302, the assist coefficient is adjustable again in 4303 / 4304 / 4305, mark time (4112) honours the panel pause command, and the `communication` section was added to `*_sdk.yaml` so the SDK User API UDP channel works again
- 🔧 Retracted the "this interface has no effect" notes on the 6 affected task pages and restored the "Pause motion flag" parameter and interface-mapping rows that had been removed from the 4112 page (both languages)

---

### v1.2.11 (2026-10-15)

**Documentation fixes**

- 🔧 **Command Line Tool**: removed the non-existent `setup_conda` in favour of `setup_uv` / `setup_uv_py310` and added the `web` sub-command; corrected `fourier-grx update <variant>` to `update <version>` and `update <version>-<channel>` (the variant is always read automatically and cannot be passed as an argument); added "The Two Layers of Installation" explaining that `sudo dpkg -i` only updates `/usr/share/fourier-grx/` while `fourier-grx install` deploys the new version into `~/fourier-grx/`; added the `fourier-grx web` option table (`--host` is the robot IP, `--bind` is the web listen address, `0.0.0.0:8000` by default)
- 📦 The Fourier-GRX latest version on the [Firmware Releases](/fourier-grx-M4/docs/en/release) page corrected from 4.4.43 to **4.4.53**; added a "Pre-release Channel" section to the [Fourier-GRX Firmware](/fourier-grx-M4/docs/en/release/fourier-grx#pre-release-channel) page — `-prerelease` replaces only the build-type segment at the end of `X-Variant`, keeping the model segment, which is why the automatic probe never finds pre-release builds; v4.4.52 was never officially released and has no download link
- 🆕 Added a "Web Debugging over the LAN" section to the [M4L Robot](/fourier-grx-M4/docs/en/quickstart/m4l#web-debugging-over-the-lan) quick start: starting `fourier-grx web` and auto discovery, live state, task dispatch, the virtual panel, the run log, and a safety note about latched values
- 🔧 **Firmware Update**: documented `fourier-grx update <version>-prerelease`; noted that `fourier-grx install` first backs `~/fourier-grx` up to `~/fourier-grx-bak` and prefers to reuse the old configuration, and that network parameters are reset unconditionally to the static IP
- 🔧 **Run Type**: added run type `B` server mode (`server`); the offline debug mode (`offline`) number corrected from `B` to `C`
- 🔧 **Configuration File**: corrected the defaults and options of `dynalink: enable`, `joystick_type`, `keyboard_type`, `robot: name` and the communication period, and added `use_virtual_panel` / `use_virtual_user`
- 🔧 Development environment FAQ: minimum GLIBC corrected from 2.33 to 2.34
- 🗑️ Removed the empty "Video Tutorial" sections from the M4 / M4L quick start pages
- 🔗 Download link audit: builds earlier than 4.4.40 (including 4.4.41) have been removed from the download server (404 confirmed); the Download column of those 32 versions on the [Firmware Releases page](/fourier-grx-M4/docs/en/release/fourier-grx) now reads "Delisted" while the version rows and their release notes stay available; the `wget` examples in the quick start pages now use 4.4.53, which is still online
- 🐞 **Task documentation corrections**: the "pause motion" interface `grx.virtual_panel_command_pause` documented for TID 4112 is never read by that task and has been removed from its parameter and interface tables; in the knee-restriction family, torque protection (4301 / 4302) and the assist coefficient (4303 / 4304 / 4305) are not wired into the algorithm call in the current firmware, and the pages now state this explicitly together with a substitute task; the behaviour after a torque-protection trigger is corrected from "pauses the task" to "exits immediately and returns to `TASK_IDLE`"; the missing `rehab.step_frequency` state interface was added to 12 gait task pages; `dsp_ratio` is now marked as not applicable on tasks that use the vhip gait generator
- 🔧 **Sample code**: the conda instructions in `demo/user` and `demo/developer` were replaced with `setup_uv` and `source $HOME/fourier-grx/.venv/bin/activate`; `demo_set_home.py` and `demo_test_joint.py` send TID 999 / 902, which no M4L task registers, and now explain this and point to the substitutes (4103 / 4203, 4100 / 4200); `demo/udp/demo_get_state.py` now drains the receive queue continuously (state is pushed at roughly 250 packets/s, so receiving one packet per sleep only ever prints data that is seconds old); `config_M4L_T1_developer.yaml` gained the missing `fi_ioboard` section, and the meaning of `log_level: "none"` is corrected (it means every message is logged, not silence)
- 🔧 **Version attribution in task changelogs**: corrected to "the first release that contains the change" — the knee-restriction family v4.2.5 → v4.2.6, stand motion control v3.0.3 → v3.1.1, 4103 / 4206 v4.1.18 → v4.1.19; servo on / off / reboot and clear-fault already existed in v2.0.5, the earliest release in the public history, so those entries no longer claim an "added in" version
- 🌐 **Language switching**: fixed the "EN" button on the Chinese home page (which sits at the site root) pointing back at the current page, and the "中文" button on the English home page pointing at a page that does not exist

---

### v1.2.10 (2026-10-14)

**Documentation Updates**

- 📦 `fourier-grx` v4.4.53 was an internal blaze build, not an official release: its release notes and download link have been added, and v4.4.51 moved to unsupported (see the [Fourier-GRX Firmware](/fourier-grx-M4/docs/en/release/fourier-grx) release page)
- 📖 The pre-release channel syntax `fourier-grx update <version>-prerelease` is available since v4.4.53; earlier versions must install manually with `sudo dpkg -i`
- ℹ️ v4.4.52 was never officially released; the version number goes directly from 4.4.51 to 4.4.53

---

### v1.2.9 (2026-10-14)

**Documentation Updates**

- 📖 **Release entries backfilled**: added the Chinese and English release notes for the three internal blaze builds v4.4.49 (built-in web debugging host, configuration preserved on upgrade), v4.4.50 (web UI second-level grouping / Chinese parameter labels / virtual user leg length commands), and v4.4.51 (virtual panel draft mode) — three internal blaze builds, none of them official releases
- 🆕 **New task documentation**: left-leg / right-leg separate manual rotary joint calibration `TASK_ROTARY_JOINT_MANUAL_CALIBRATE_LEFT_LEG` (4122) / `TASK_ROTARY_JOINT_MANUAL_CALIBRATE_RIGHT_LEG` (4123); the Chinese and English task indexes and the manual calibration task page are updated accordingly; these two tasks are available since v4.4.53
- ℹ️ **About v4.4.52 / v4.4.53**: these two versions currently provide pre-release builds only (not listed in the download lists on this page). Pre-release builds are not discovered by the automatic probing of `fourier-grx update` and must be installed explicitly: `fourier-grx update <version>-prerelease` (e.g. `fourier-grx update 4.4.53-prerelease`). Download links will be added following this page's conventions once they ship

---

### v1.2.8 (2026-10-10)

**Documentation Updates**

- 📖 Added documentation for the new gait task parameter interfaces (corresponding to `fourier-grx` v4.4.48): Base height base_height (`grx.virtual_panel_command_param_6`), step lift height step_height (`grx.virtual_panel_command_param_7`, forward-walk tasks only), and double-support ratio dsp_ratio (`grx.virtual_panel_command_param_8`, forward-walk tasks only, effective only for the DSP gait generator); covers the forward walk, assist forward walk, knee-restriction forward walk, mark time, and assist mark time task pages, with Chinese and English documentation updated in sync

---

### v1.2.7 (2026-10-10)

**New Features**

- 📈 The `rehab/server` interface adds a `step_frequency` field: gait tasks (forward-walk / mark-time families) and trajectory Planner tasks automatically derive and report cadence (steps/min) in real time, updating with step length / speed commands and automatically cleared to 0 on task exit. The host PC can use it for cadence display and training-volume statistics (see [User API](/fourier-grx-M4/docs/en/reference/user) for details)

**Version Updates**

- 📦 `fourier-grx` updated to `4.4.47` (see the [Fourier-GRX Firmware](/fourier-grx-M4/docs/en/release/fourier-grx) release page)

---

### v1.2.6 (2026-10-10)

**Improvements**

- ⚙️ Overload protection (over_load) now debounced by 5 control cycles: the protection triggers only when the joint effort exceeds the threshold for 5 consecutive control cycles (100 ms), preventing false triggers from current/torque measurement spikes; for sustained overload, the safety semantics of re-forcing servo-off every 5 cycles are preserved

**Version Updates**

- 📦 `fourier-grx` updated to `4.4.46` (see the [Fourier-GRX Firmware](/fourier-grx-M4/docs/en/release/fourier-grx) release page)

---

### v1.2.5 (2026-10-10)

**Improvements**

- ⚙️ Velocity protection threshold calibrated from 15 rad/s to **4.5 rad/s** (~258°/s): based on hardware measurements — normal gait peaks at ~3.5 rad/s and the maximum manual pull speed is ~240–260°/s; the old value exceeded the actuator's physical speed limit and could never trigger
- ⚙️ Position protection margin calibrated from 0.35 rad to **0.25 rad** (~14.3°): based on hardware measurements — a deviation beyond 15° is already the extreme, covering the worst-case tracking error of ~0.21 rad
- ⚙️ Position protection bounds and task-layer target positions are now clamped to the hardware joint limits, preventing out-of-limit commands under extreme parameter combinations

**Fixes**

- 🐛 Fixed a safety hazard where the gait generator's `atan2` branch jump caused violent joint whipping: during long-step + slow-speed stop transitions the measured joint velocity could reach 12.5 rad/s; per-frame unwrap reduces it to 0.95 rad/s

**Version Updates**

- 📦 `fourier-grx` updated to `4.4.45` (see the [Fourier-GRX Firmware](/fourier-grx-M4/docs/en/release/fourier-grx) release page)

---

### v1.2.4 (2026-10-08)

**New Features**

- 🛡️ Added joint velocity protection: continuously monitors the velocity of the 4 rotary joints; if the velocity exceeds the threshold (default 15 rad/s, tunable on hardware) for 5 consecutive control cycles, all actuators are disabled and the robot enters the protection state
- 🛡️ Added joint position protection: if a joint position goes far beyond the reasonable motion range published by the active task (which adapts automatically to the task and gait parameters), all actuators are disabled and the robot enters the protection state
- 🔧 Both protections set independent flags (`flag_robot_velocity_protection` / `flag_robot_position_protection`) and latch the protection state; the host can clear them via `clear_flag_robot_velocity_protection` / `clear_flag_robot_position_protection` to resume control
- 📖 See the [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection) documentation

**Fixes**

- 🐛 Fixed the overload protection (`flag_robot_over_load`) clear request not taking effect: previously, after the host wrote `clear_flag_robot_over_load`, the robot-side flag was never cleared and was set again at the next communication cycle

**Version Updates**

- 📦 `fourier-grx` updated to `4.4.44` (see the [Fourier-GRX Firmware](/fourier-grx-M4/docs/en/release/fourier-grx) release page)

---

## September 2026

### v1.2.3 (2026-09-01)

**Optimizations**

- ⚙️ Refined host heartbeat timing logic: the heartbeat timeout now starts counting from the **first** received `host_heartbeat_counter`; before that, disconnect protection is not triggered

**Version Updates**

- 📦 `fourier-grx` updated to `4.4.43` (see the [Fourier-GRX Firmware](/fourier-grx-M4/docs/en/release/fourier-grx) release page)

---

## August 2026

### v1.2.2 (2026-08-28)

**New Features**

- 🛡️ Added host heartbeat and disconnect protection:
  - New writable field `host_heartbeat_counter` in the `comm` topic; the host keeps writing it to maintain the connection
  - New read-only fields `host_heartbeat_timeout` (default 6.0 s) and `host_heartbeat_connection_lost`
  - Automatically triggers emergent stop on timeout: standard robots enter `TASK_SERVO_OFF`, M4LT2 enters high-damping soft braking
  - The HEX protocol `HEART_BEAT` command also refreshes the heartbeat timer
  - See the [Communication Interface](/fourier-grx-M4/docs/en/reference/communication) documentation for details

**Version Updates**

- 📦 `fourier-grx` updated to `4.4.42` (see the [Fourier-GRX Firmware](/fourier-grx-M4/docs/en/release/fourier-grx) release page)

---

### v1.2.1 (2026-08-12)

**Version Updates**

- 📦 `fourier-grx` updated to `4.4.40` (see the [Fourier-GRX Firmware](/fourier-grx-M4/docs/en/release/fourier-grx) release page)

---

### v1.2.0 (2026-08-07)

**Documentation Updates**

- 📖 English documentation fully completed and synchronized:
  - All Task Description pages synced with the latest Chinese content, and missing English pages translated
  - English FAQ and Usage Guide restructured to match the Chinese child-page layout (from a single consolidated page to index + child pages)
  - Quickstart, Firmware Releases, and Examples pages synced with recent Chinese changes
- 📖 Firmware release support policy updated: on the [Fourier-GRX Firmware](/fourier-grx-M4/docs/en/release/fourier-grx) page, only the latest version is marked as "Active"; all historical versions are now marked "No longer supported" (downloads and release notes remain available for reference)
- 📖 New task pages: [Manual Calibrate (Rotary Joint)](/fourier-grx-M4/docs/en/tasks/rotary_joint_manual_calibrate) (TID 4121) and [Move by Offset (Prismatic Joint)](/fourier-grx-M4/docs/en/tasks/move_offset_prismatic_joint) (TID 4207); task index order updated accordingly
- 📖 New [Network Connection and Remote Login](/fourier-grx-M4/docs/en/usage/network_connection) guide: sharing a network without a router, automatic static IP (`192.168.137.220`) on the 20260805 image, web terminal (`:7681`), and SSH login credentials
- 📖 System image updated to 20260805; [Firmware Installation](/fourier-grx-M4/docs/en/quickstart/firmware_install) / [Firmware Update](/fourier-grx-M4/docs/en/quickstart/firmware_update) pages now include network sharing + SSH login instructions
- 📖 Fixed 6 task documentation descriptions that were inconsistent with the code implementation

**Version Updates**

- 📦 `fourier-grx` updated to `4.4.39` (see the [Fourier-GRX Firmware](/fourier-grx-M4/docs/en/release/fourier-grx) release page for the changes in versions 4.4.21 ~ 4.4.39)
- 📦 `ioboard` updated to `1.0.0.3` (see [IO Board Firmware](/fourier-grx-M4/docs/en/release/ioboard))

---

## June 2026

### v1.1.8 (2026-06-30)

**Changed**

- 🔧 **Stand task warm-up time shortened**: `STAGE_WARM_UP` damping transition duration reduced from `0.5 s` to `0.2 s`

**Version Updates**

- 📦 `fourier-grx` updated to `4.4.20`

---

### v1.1.7 (2026-06-30)

**Added**

- ✨ **`fourier-grx update <version>` installs a specific version directly**: the variant is automatically read from the installed package, no manual specification needed. Example: `fourier-grx update 4.4.14`

**Improved**

- 🔧 **`fourier-grx update` probing range optimized**: patch probing expanded to +20 (miss=5); minor version only probes minor+1; major version only probes major+1.0.y; worst-case request count reduced from ~76 to ~36

**Fixed**

- 🐛 **`fourier-grx install` broken**: fixed an accidentally deleted `if [ $# -eq 0 ]` guard line that caused all subcommands to execute when the script was loaded

**Version Updates**

- 📦 `fourier-grx` updated to `4.4.19`

---

### v1.1.6 (2026-06-30)

**Fixed**

- 🐛 **Stand task enable impact (complete fix)**: `STAGE_INIT`, `STAGE_START`, and `STAGE_WARM_UP` all set `kp=0`, ensuring a complete pure-damping transition regardless of the activation path. `STAGE_INIT` now also assigns `output_joint_position = measured_position`, preventing PD frames from targeting a zero-initialized stale cache; `STAGE_WARM_UP` lasts 0.5 s and, on timeout, interpolates from the current measured position into the motion stage. Log output now carries a stage prefix for easier field debugging

**Version Updates**

- 📦 `fourier-grx` updated to `4.4.14`

---

### ~~v1.1.5 (2026-06-30)~~ *(revoked)*

> `STAGE_WARM_UP` was placed incorrectly (based on a misunderstanding of FSM stage management; `reset()` should not drive stage switching). Corrected in v1.1.6.

---

### ~~v1.1.4 (2026-06-29)~~ *(revoked)*

> `kp=0` lasted only one tick, which was not enough to suppress the impact; and `STAGE_INIT` no longer triggered on the second activation. Fully fixed in v1.1.6.

---

### ~~v1.1.3 (2026-06-29)~~ *(revoked)*

> The change in v1.1.3 that preset actuator target positions in `function_on_activate` was verified to be ineffective: the `SERVO_ON` communication frame only carries the enable command and no position data, so the change was reverted in v1.1.4.

---

## May 2026

### v1.1.2 (2026-05-14)

**New Features**

- 🔍 **Firmware version check flags**: `DynalinkGRX` gained `flag_version_check_error` (`0` = normal / `1` = error) and `version_check_error_info` (list of error details), automatically set when IOBoard / FSA / FSE firmware versions mismatch, do not respond, or fail to query, and synced to the host via Dynalink `read_fields`

**Version Updates**

- 📦 `fourier-grx` updated to `4.4.6`

---

### v1.1.1 (2026-05-11)

**New Features**

- ⚙️ **Configurable assist trigger force interface for Mark Time Assist (DT mode)**: Added `assist_trigger_force_upper` (acceleration trigger force, default `2.0 Nm`) and `assist_trigger_force_lower` (deceleration trigger force, default `1.0 Nm`) as configurable parameters, set via upper-level panel `param_4` and `param_5`. Applicable tasks: TID 4119 (Assisted Marching in Place, adjust DT), TID 4306 (Knee Restriction Assisted Marching in Place, adjust DT). See [Mark Time Assist (DT)](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_dt) and [Knee Restriction Mark Time Assist (DT)](/fourier-grx-M4/docs/en/tasks/knee_restriction_mark_time_assist_adjust_dt)

**Algorithm Fix**

- 🔧 **Assist trigger force threshold changed to absolute torque value**: Formula changed from `G[i] + offset` to `G[i] * 0.0 + offset` (gravity component zeroed). Experimental testing showed that including the gravity term `G[i]` caused system instability; it is now zeroed out and the configured value is used directly as the acceleration/deceleration trigger threshold

**Behavior Clarification**

- 📌 Clarified parameter update timing: all task parameters (step height, walk period, assist ratio, trigger forces, etc.) are read **once when the task is triggered** and do not refresh in real time; the task must be re-triggered for new values to take effect

**Documentation Updates**

- 📖 Updated [Mark Time Assist (DT)](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_dt): renamed parameters from "trigger force upper/lower offset" to "trigger force upper/lower", updated threshold description, added G[i] zeroing rationale
- 📖 Updated [Knee Restriction Mark Time Assist (DT)](/fourier-grx-M4/docs/en/tasks/knee_restriction_mark_time_assist_adjust_dt): same as above
- 📖 Chinese documentation for both tasks updated in sync

---

### v1.1.0

**New Features**

- 🛡️ **M4LT2 Emergency Stop High-Damping Protection**: On M4LT2, when the hardware emergency stop switch (ioboard) is triggered, the robot no longer immediately cuts power. Instead, it automatically switches to the high-damping protection task (`TASK_ROTARY_JOINT_HIGH_DAMPING`, TID=4600). Joints remain powered and are controlled in a pure-damping PD mode (`kp=0`, `kd=80`) that prevents limbs from dropping instantly and gives operators a safer intervention window. See [High-Damping Protection Task](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping) for details.

**Documentation Updates**

- 📖 Added [High-Damping Protection Task page](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping)
- 📖 Updated [Task Description](/fourier-grx-M4/docs/en/tasks) task table with TID=4600
- 📖 Updated [M4L Quickstart](/fourier-grx-M4/docs/en/quickstart/m4l) with hardware emergency stop behavior notes

---

## July 2025

### v1.0.0 (2025-07-08)

**Major Milestone**

- 🎉 First official release of the Fourier-GRX-M4 SDK documentation
- 💡 Support for M4 series robot development
- 📖 Complete API documentation and usage guide
- ✨ Added common operations page
- 📚 Improved documentation structure and navigation
- 🔍 Enhanced search functionality

**Features**

- ✅ Core API interfaces
- ✅ Example code
- ✅ Developer guide
- ✅ Troubleshooting guide

**Notes**

- Currently focused on M4 series robots
- Support for other robot models will be added progressively
