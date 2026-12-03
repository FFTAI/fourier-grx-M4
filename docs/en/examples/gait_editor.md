---
layout: default
title: Gait Trajectory Editor
parent: Examples
nav_order: 2.4
has_toc: false
nav_exclude: true
---

# Gait Trajectory Editor

A standalone offline tool for dragging joint trajectories, previewing an exoskeleton gait animation, and exporting joint-angle data at a chosen frequency.

[Open the Gait Trajectory Editor](/fourier-grx-M4/demo/gait-editor/){: .btn .btn-purple}

## Features

- M4 and M4L, each exporting exactly four rotary joints (left/right hip and knee).
- Drag control points to edit each joint curve; double-click empty space to add a point and a point to delete it.
- Two 2D side-view animations: floating walk (fixed root height) on the left and grounded walk (root height adapts to the lowest foot) on the right; both legs share one hip pivot.
- Independently adjustable animation thigh and shank lengths (0.5 m each by default, 0.2–1.5 m each); affects animation and JSON metadata only.
- Play/pause, looping, playback speed, and phase scrubbing.
- Presets: forward walk (normal-gait mean curve), harmonic gait (M4 harmonic trajectory), DSP-HL gait (DSP high lift), mark time, and stand; all except stand default to 15 control points per joint.
- Joint values, control-point tooltips, and limit hints in the editor use degrees (°); curves and CSV / JSON exports still use radians (`rad`).
- Each joint lane shows a light-purple normal-gait mean ± 1 SD reference band behind the curve; the chip in the card header toggles it.
- The vertical axis auto-fits the reference band and current curve by default, so the band fills most of the lane; switch it back to the full joint travel to see the limit lines. Lanes are 190 px tall on desktop and 150 px on mobile.
- Export CSV or JSON at 1–1000 Hz (200 Hz by default); all joints are rotary and export in `rad`.
- Save/load editor projects (including thigh/shank lengths) and switch between light and dark themes.

## Usage

The page runs entirely in the browser. It does not require the `fourier_grx` SDK or a robot connection. A recent Chrome, Edge, Firefox, or Safari is recommended. The UI is currently in Chinese.

- Online URL: `https://fftai.github.io/fourier-grx-M4/demo/gait-editor/`
- Source: `demo/gait-editor/`
- Local use: open `demo/gait-editor/index.html` directly, or run `python3 -m http.server` from the repository root.

## Normal gait reference curves

The gait editor controls four rotary joints: left/right hip and left/right knee. The two plots below show sagittal-plane joint angles during normal adult free walking (mean ± 1 SD) as a reference for shaping control points and checking trajectory shape. The horizontal axis is 0–100% of the gait cycle; stance is approximately 0–62% and swing 62–100%. Positive values indicate flexion. The thin vertical lines mark Perry's gait-phase boundaries (2%, 12%, 31%, 50%, 62%, 75%, and 87%).

<div class="grx-gait-ref-grid">
  <figure class="grx-gait-ref">
    <img src="/fourier-grx-M4/assets/images/gait-editor/normal-hip-sagittal.png" alt="Normal hip sagittal-plane motion (mean ± 1 SD)" loading="lazy" decoding="async">
    <figcaption><em>Figure 1: Sagittal-plane hip motion (thigh relative to pelvis). The hip is flexed about 30° at initial contact, near neutral at terminal stance, and reaches about 31° of flexion in mid-to-late swing.</em></figcaption>
  </figure>
  <figure class="grx-gait-ref">
    <img src="/fourier-grx-M4/assets/images/gait-editor/normal-knee-sagittal.png" alt="Normal knee sagittal-plane motion (mean ± 1 SD)" loading="lazy" decoding="async">
    <figcaption><em>Figure 2: Sagittal-plane knee motion. The knee is flexed about 5° at initial contact, shows a ~17° loading-response flexion wave, returns to ~10° in midstance, reaches ~60° in initial swing, and returns to ~5° at terminal swing.</em></figcaption>
  </figure>
</div>

The editor also draws these two bands as a light-purple fill behind each joint curve: the left side uses the current phase and the right side is offset by half a cycle, so one reference band covers the alternating gait. The band is sampled every 2.5% of the gait cycle. In the export frame hip flexion is negative and knee flexion is positive, so the hip band is flipped below the zero line and the knee band keeps its sign. The default forward preset is generated from these two mean curves (the dark purple lines) at 15 phases, with phase 0 at initial contact as in the reference plots, so the mean curve sits in the middle of its band. The band is a shape reference only: it does not change curves or exported data, and the `参考带 ±1 SD` chip in the card header only shows or hides it.

The `DSP-HL 步态` preset is generated with `AlgorithmGaitGeneratorDSPHighLift` using the production forward-walk defaults: step 0.5 m, velocity 0.5 m/s, `step_height` 0.10 m, DSP ratio 0.2, hip ratio `(1.0, 0.62)`, and a 0.10 m actual lift peak, with 0.5 m thigh and shank. One full left-right cycle is sampled into 15 control points. It uses the URDF joint signs (hip positive is extension, knee positive is flexion) and the same curves for M4 and M4L.

> **Source**: Redrawn from the normal-gait data in Perry, J., & Burnfield, J. M. (2010). *Gait Analysis: Normal and Pathological Function* (2nd ed.). Slack Incorporated: Figure 5-2 for the knee, and the “Sagittal plane hip motion (thigh relative to pelvis)” figure in Chapter 6 for the hip. Mean ± 1 SD; data digitized from Appendix Figures 3–4 (pp. 272–273) of Fernando, M. E. (2017). *The gait features & plantar pressures of people with diabetic peripheral neuropathy & plantar foot ulcers* (PhD thesis, James Cook University), DOI: [10.4225/28/5afa67f2b90fa](https://doi.org/10.4225/28/5afa67f2b90fa). These are redrawn reference plots, not scans of the original figures.
>
> ⚠️ These curves describe normal human walking. They are not M4/M4L joint limits or a recommended robot gait. Verify joint order, signs, and model limits before exporting.

## Compatibility with fourier-grx Trajectory Playback

Exported JSON uses the canonical `fourier-grx-gait` v1 format; CSV is a simplified export containing only time and joint values. Both M4 and M4L export the same four rotary joint keys and SDK names (left/right hip and knee), but their joint limits (`min` / `max`) differ.

> ⚠️ The trajectory playback tasks live on the fourier-grx `m4-lfs` branch: M4L TIDs 4700 (PD), 4701 (PD + velocity feedforward), 4702 (assist PD), 4703 (assist DT) and 4704 (planner; reports the reference trajectory without driving the joints); there is no M4 playback task. Prefer JSON with `model.id` set to `m4l` (`model.id` `m4` is rejected; JSON without `model`, CSV, and NPZ are accepted but log a missing-model warning). M4L files can be copied to `~/fourier-grx/resource/m4l/trajectory/`. Multiple files may live in that directory; they are sorted first by format priority (JSON → NPZ → CSV) and then by file name. Changing `virtual_panel_command_picker_1` (0-based) while the task is running switches the active gait without leaving the task. The host can read `trajectory_playlist` (each entry has `index` / `file` / `suffix`), `trajectory_playlist_count`, `trajectory_playlist_revision`, `trajectory_requested_index`, `trajectory_active_index`, `trajectory_active_file`, and `trajectory_playback_error` from `robot_task_state_data` on `task/server`. See [Joint Trajectory Playback](/fourier-grx-M4/docs/en/tasks/trajectory_playback) for the full task documentation.

### Deploying to an M4L Controller over SFTP

SFTP is the recommended way to pre-stage exported files; the controller does not need an
upload API. The target directory is `~/fourier-grx/resource/m4l/trajectory/`. SSH/SFTP must
be enabled on the controller, with write permission for the uploading account and read
permission for the control process:

```text
sftp <user>@<controller>
cd fourier-grx/resource/m4l/trajectory
put gait-m4l-200hz.json 04-new-gait.json.part
rename 04-new-gait.json.part 04-new-gait.json
```

Uploading as `.part` first prevents the task from reading a partially written file: `.part`
files are excluded from the playlist, and `rename` atomically replaces the directory entry.
Use unique ASCII file names; a numeric prefix is recommended to control playlist ordering.

After uploading:

1. If the task is inactive, the next activation of 4700–4704 rescans the directory. While the
   task is active, changing to another valid picker index triggers the rescan. Rewriting the
   same index, re-sending the same TID, or changing the picker after stop does not rescan.
2. To replace an existing file, leave the trajectory task (for example, switch to IDLE),
   replace it, and re-enter. Do not overwrite the file reported as `trajectory_active_file`.
3. Preview with planner 4704 first, with actuators disabled and the device supported. Read
   `trajectory_playlist` to find the new index and set the picker; confirm that
   `trajectory_active_file` is correct, `trajectory_playback_error` is absent, and
   `rehab.reference_joint_position_max/min` match the intended range.
4. Only then switch to 4700 (or 4701–4703), starting at low speed with no patient load. Use
   `stop` for abnormal behavior and `TASK_SERVO_OFF` for an emergency stop.

Adding or removing files changes later indices. Treat the file name as the stable trajectory
ID and re-read the playlist after every rescan. See
[Joint Trajectory Playback](/fourier-grx-M4/docs/en/tasks/trajectory_playback) for the full
directory rules.

- M4 JSON can be read by the generic loader `fourier_grx.tool.fi_trajectory.load_trajectory` (which allows `model.id` `m4`), but the current M4L playback task does not accept it.
- CSV carries no `model`, `loop`, or `kind` metadata. M4 and M4L CSV files have identical column names, so the task cannot tell them apart and will play M4 CSV as an M4L trajectory using M4L limits. Use JSON when the model or loop setting matters, and do not put M4 CSV files in the M4L trajectory directory.
- Assist modes: 4702 interpolates the PD gain set from `virtual_panel_command_param_3` (0 = buttery, 1 = soft) on activation, same-TID restart, and gait switch. 4703 scales playback speed to 0.5–1.0× with the same parameter; `virtual_panel_command_switch_2` enables automatic assistance based on hip effort versus the Pinocchio gravity term (while enabled, `param_3` no longer overrides the automatic ratio). 4703 uses the medium PD gain set.
- 4701 velocity feedforward is dropped at the protocol layer on P1 / T1 because the FSA v2 fast PD frame has no velocity field. T2's FSA v3 PD frame can carry `v_radps`, but its firmware semantics and actual effect remain to be confirmed.
- None of the four tasks drives the M4L prismatic joints (leg-length adjustment); those joints keep the state left by the previous task, so verify they are in a safe position before switching. Stop is terminal for the current activation: after releasing `virtual_panel_command_stop` the robot keeps holding its position, and changing the picker does not restart playback; resume or switch gaits by re-sending the same TID or leaving and re-entering the task.
- Planner 4704 uses the same trajectory directory and picker. `param_1` controls playback speed, `param_2` controls the transition into the trajectory, and the reference is reported only through `dynalink_rehab.reference_joint_position/velocity`, `reference_joint_position_max/min`, and `motion_ratio`. It does not enable actuators, write joint targets, run tracking-error aborts, or apply task-level torque protection.
- Both models export exactly four rotary joints: JSON `units` is `{ "rotary": "rad" }`, and CSV is `time_s + 4 joint columns`. JSON still carries `leg_length_m` / `leg_segments_m` as animation metadata.
- JSON `loop: true` loops until stopped manually; CSV carries no loop metadata and plays once.
- `joints[].kind` is optional for readers; v1 exports include `kind: "rotary"` and `unit: "rad"` for every joint. `joints[].name` is the SDK joint name, while the keys of `samples[].positions` are `joints[].key`.

See the [gait editor README](https://github.com/FFTAI/fourier-grx-M4/blob/main/demo/gait-editor/README.md) for all fields, sampling, and validation rules.

> ℹ️ This is an offline trajectory design tool. It does not send commands to a real robot. Confirm joint order, signs, and limits against the SDK and the actual robot before using exported data in a control flow.
