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
- Presets: forward walk (harmonic trajectory), mark time, and stand; forward walk and mark time default to 15 control points per joint, while stand uses 2.
- Export CSV or JSON at 1–1000 Hz (200 Hz by default); all joints are rotary and use `rad`.
- Save/load editor projects (including thigh/shank lengths) and switch between light and dark themes.

## Usage

The page runs entirely in the browser. It does not require the `fourier_grx` SDK or a robot connection. A recent Chrome, Edge, Firefox, or Safari is recommended. The UI is currently in Chinese.

- Online URL: `https://fftai.github.io/fourier-grx-M4/demo/gait-editor/`
- Source: `demo/gait-editor/`
- Local use: open `demo/gait-editor/index.html` directly, or run `python3 -m http.server` from the repository root.

## Compatibility with fourier-grx Trajectory Playback

Exported JSON uses the canonical `fourier-grx-gait` v1 format; CSV is a simplified export containing only time and joint values. Both M4 and M4L export the same four rotary joint keys and SDK names (left/right hip and knee), but their joint limits (`min` / `max`) differ.

> ⚠️ This fourier-grx version only has the M4L trajectory playback tasks TID 4700 (PD) and 4701 (PD + velocity feedforward); there is no M4 playback task. Those tasks only accept JSON with `model.id` set to `m4l` and reject JSON with `model.id` `m4`. M4L files can be copied to `~/fourier-grx/resource/m4l/trajectory/`.

- M4 JSON can be read by the generic loader `fourier_grx.tool.fi_trajectory.load_trajectory` (which allows `model.id` `m4`), but the current M4L playback task does not accept it.
- CSV carries no `model`, `loop`, or `kind` metadata. M4 and M4L CSV files have identical column names, so the task cannot tell them apart and will play M4 CSV as an M4L trajectory using M4L limits. Use JSON when the model or loop setting matters, and do not put M4 CSV files in the M4L trajectory directory.
- Both models export exactly four rotary joints: JSON `units` is `{ "rotary": "rad" }`, and CSV is `time_s + 4 joint columns`. JSON still carries `leg_length_m` / `leg_segments_m` as animation metadata.
- JSON `loop: true` loops until stopped manually; CSV carries no loop metadata and plays once.
- `joints[].kind` is optional for readers; v1 exports include `kind: "rotary"` and `unit: "rad"` for every joint. `joints[].name` is the SDK joint name, while the keys of `samples[].positions` are `joints[].key`.

See the [gait editor README](https://github.com/FFTAI/fourier-grx-M4/blob/main/demo/gait-editor/README.md) for all fields, sampling, and validation rules.

> ℹ️ This is an offline trajectory design tool. It does not send commands to a real robot. Confirm joint order, signs, and limits against the SDK and the actual robot before using exported data in a control flow.
