---
layout: default
title: Gait Trajectory Editor
parent: Examples
nav_order: 2.4
has_toc: false
nav_exclude: true
---

# Gait Trajectory Editor

This page describes how to edit and preview trajectories, export data, and deploy exported files with the offline gait trajectory editor. It is intended for developers who design or verify gait trajectories.

[Open the Gait Trajectory Editor](/fourier-grx-M4/demo/gait-editor/){: .btn .btn-purple}

## Purpose and Access

The editor runs offline in the browser. It is used to drag joint curves, preview an exoskeleton gait animation, and export CSV or JSON at a selected frequency; it does not require the `fourier_grx` SDK.

- Online URL: `https://fftai.github.io/fourier-grx-M4/demo/gait-editor/`
- Source: `demo/gait-editor/`
- Local use: open `demo/gait-editor/index.html` directly, or run `python3 -m http.server` from the repository root.
- Browser: a recent Chrome, Edge, Firefox, or Safari; the UI is currently in Chinese.

## Editing and Preview

| Item | Description |
|---|---|
| Model and joints | M4 or M4L; both edit and export four rotary joints: left/right hip and left/right knee. |
| Trajectory editing | Drag control points to change joint value and phase; double-click empty space to add a point, double-click a point to delete it; each curve keeps at least 2 points and uses monotone cubic (PCHIP) interpolation. |
| Animation windows | Two 2D side views: floating walk on the left (fixed root height) and grounded walk on the right (root follows the lowest foot); both hips share one pivot. |
| Animation leg lengths | Thigh and shank 0.2–1.5 m each (0.5 m default), independently adjustable; affects the animation and JSON metadata (`leg_length_m` / `leg_segments_m`) only, not joint angles. |
| Playback and time | Play/pause, looping, 0.25× / 0.5× / 1× / 2× speed, and phase scrubbing; cycle duration 0.1–60 s. |
| Presets | Forward walk, harmonic gait (M4 harmonic trajectory), DSP-HL gait (DSP high lift), mark time and stand; stand uses 2 control points per joint, and all other presets start with 15 control points per joint. |
| Units | Current values, control-point tooltips and limit hints use degrees (°); internal curves and exports use radians (`rad`). |
| Reference band | Each lane shows a light-purple normal-gait mean ± 1 SD band behind the curve; the card-header button shows or hides it. |
| Vertical axis | Auto-fits the reference band and curve by default, so the band fills most of the lane; switch to the full joint travel to see limit lines. Lanes are 190 px tall on desktop and 150 px on mobile. |
| Projects and theme | Save/load editor projects (including thigh/shank lengths); light/dark theme switch. |

## Export

Validation runs before export: red errors block export; amber warnings (loop seam mismatch) do not.

| Item | Description |
|---|---|
| Format | JSON (`fourier-grx-gait` v1, canonical) or CSV (simplified time and joint values). |
| Frequency | 1–1000 Hz, 200 Hz default; affects the sample count and file only, not curves or animation refresh. |
| Joints and units | Exactly four rotary joints in the order left hip, left knee, right hip, right knee; JSON `units` is `{ "rotary": "rad" }` and CSV is `time_s` + 4 joint columns. |
| File name | `gait-<model>-<freq>hz.json` / `.csv`, for example `gait-m4l-200hz.json`. |
| `model.id` | `m4` for M4 and `m4l` for M4L. The M4L playback task accepts JSON with `model.id` `m4l` and rejects `m4`; JSON, NPZ, and CSV without `model` are accepted but log a missing-model warning. |
| Limits | `joints[]` records each joint's `min` / `max`: all four M4 joints are ±1.57 rad; M4L hips are −1.57–0.698 rad and knees 0–1.919 rad. Curves outside the limits fail validation. |
| Looping | JSON `loop` follows the loop switch; CSV carries no loop metadata and plays once. |
| Model ambiguity | CSV has no `model` or `loop` metadata, and M4 and M4L CSV files share column names; the M4L playback task plays an M4 CSV with M4L limits. Do not put M4 CSV files in the M4L trajectory directory; use JSON when the model or loop setting matters. |

M4 JSON can be read by the generic loader `fourier_grx.tool.fi_trajectory.load_trajectory` (which accepts `model.id` `m4` and validates samples against the file's `joints[].min/max`) but cannot be used by the current M4L playback task. The editor's M4 model is for offline editing, export, and generic loader reads only; the current `fourier-grx` provides M4L robot implementation only.

In JSON, `joints[].name` is the SDK joint name and the keys of `samples[].positions` are `joints[].key`; every joint in a v1 export carries `kind: "rotary"` and `unit: "rad"`.

See the [gait editor README](https://github.com/FFTAI/fourier-grx-M4/blob/main/demo/gait-editor/README.md) for all fields, sampling and validation rules.

## Deploying to an M4L Controller

The M4L trajectory playback task (TIDs 4700–4704) is on the fourier-grx `m4-lfs` branch, supports M4L and has no M4 playback task. It reads exported files from a local controller directory; see [Joint Trajectory Playback](/fourier-grx-M4/docs/en/tasks/trajectory_playback) for task parameters, playlist behavior, assist modes and the 4704 planner.

### Deploying to an M4L Controller over SFTP

SFTP is the recommended way to pre-stage exported files; the control process does not need an upload API. The target directory is `~/fourier-grx/resource/m4l/trajectory/`. SSH/SFTP must be enabled, with write permission for the uploading account and read permission for the control process:

```text
sftp <user>@<controller>
cd fourier-grx/resource/m4l/trajectory
put gait-m4l-200hz.json 04-new-gait.json.part
rename 04-new-gait.json.part 04-new-gait.json
```

Uploading as `.part` first prevents the task from reading a partially written file: `.part` files are excluded from the playlist, and `rename` atomically replaces the directory entry. Use unique ASCII names; a numeric prefix is recommended to control ordering.

1. Rescan: if the task is inactive, the next activation of the trajectory task rescans the directory; while it is running, switching to another valid picker index triggers a rescan. Leave the trajectory task before replacing a file, and do not overwrite the file reported as `trajectory_active_file`.
2. 4704 preview: disable actuators, keep mechanical support, and activate 4704; read `trajectory_playlist` to find the new index and set the picker; confirm that `trajectory_active_file` is correct and `trajectory_playback_error` is absent, then check `rehab.reference_joint_position_max/min`.

After the preview passes, run 4700 (or 4701–4703); start at low speed with no patient load. Use `stop` for abnormal behavior and `TASK_SERVO_OFF` for an emergency stop.

Adding or removing files changes later indices; treat the file name as the stable trajectory ID and re-read the playlist after every rescan. See [Joint Trajectory Playback](/fourier-grx-M4/docs/en/tasks/trajectory_playback) for the full directory and task rules.

## Normal gait reference curves

The two plots below show sagittal-plane hip and knee joint angles during normal adult free walking (mean ± 1 SD) as a reference for shaping control points and checking trajectory shape. The horizontal axis is 0–100% of the gait cycle; stance is approximately 0–62% and swing 62–100%. Positive values indicate flexion. The thin vertical lines mark Perry's gait-phase boundaries (2%, 12%, 31%, 50%, 62%, 75%, and 87%).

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

The `DSP-HL 步态` preset is generated with `AlgorithmGaitGeneratorDSPHighLift` using the production forward-walk defaults: step 0.5 m, velocity 0.5 m/s, `step_height` 0.10 m, DSP ratio 0.2, hip ratio `(1.0, 0.62)`, and a 0.10 m actual lift peak, with 0.5 m thigh and shank. One full left-right cycle is used; it applies URDF joint signs (hip positive is extension, knee positive is flexion) and the same curves for M4 and M4L.

> **Source**: Redrawn from the normal-gait data in Perry, J., & Burnfield, J. M. (2010). *Gait Analysis: Normal and Pathological Function* (2nd ed.). Slack Incorporated: Figure 5-2 for the knee, and the “Sagittal plane hip motion (thigh relative to pelvis)” figure in Chapter 6 for the hip. Mean ± 1 SD; data digitized from Appendix Figures 3–4 (pp. 272–273) of Fernando, M. E. (2017). *The gait features & plantar pressures of people with diabetic peripheral neuropathy & plantar foot ulcers* (PhD thesis, James Cook University), DOI: [10.4225/28/5afa67f2b90fa](https://doi.org/10.4225/28/5afa67f2b90fa). These are redrawn reference plots, not scans of the original figures.
>
> These two reference figures and the reference-band data come from third-party publications and are excluded from the repository's CC BY-NC-SA 4.0 grant; see [NOTICE.md](https://github.com/FFTAI/fourier-grx-M4/blob/main/NOTICE.md) for attribution and redistribution constraints.

## Limitations

- The editor is an offline, front-end-only tool. It does not connect to a robot, call the SDK, or access a backend API; exported data can be used for offline analysis, review, or import.
- The animation is a 2D sagittal-plane kinematic illustration; it has no dynamics, contact force, balance, collision or real-controller behavior and cannot replace hardware testing.
- Reference curves and exported data are not M4/M4L joint limits or a recommended gait. Verify joint order, signs, model limits and robot calibration before actual control.
- Undo/redo is not supported; switching the model or preset or loading a project overwrites the current curves, so save the project first.
