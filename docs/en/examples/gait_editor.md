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

- M4 (four rotary joints) and M4L (four rotary + four prismatic joints).
- Drag control points to edit each joint curve; double-click empty space to add a point and a point to delete it.
- Two 2D side-view animations: floating walk (fixed root height) on the left and grounded walk (root height adapts to the lowest foot) on the right; both legs share one hip pivot.
- Independently adjustable animation thigh and shank lengths (0.5 m each by default, 0.2–1.5 m each); affects animation and JSON metadata only.
- Play/pause, looping, playback speed, and phase scrubbing.
- Presets: forward walk (harmonic trajectory), mark time, and stand; forward walk and mark time default to 15 control points per joint, while stand uses 2.
- Export CSV or JSON at 1–1000 Hz (200 Hz by default); rotary joints use `rad`, prismatic joints use `m`.
- Save/load editor projects (including thigh/shank lengths) and switch between light and dark themes.

## Usage

The page runs entirely in the browser. It does not require the `fourier_grx` SDK or a robot connection. A recent Chrome, Edge, Firefox, or Safari is recommended. The UI is currently in Chinese.

- Online URL: `https://fftai.github.io/fourier-grx-M4/demo/gait-editor/`
- Source: `demo/gait-editor/`
- Local use: open `demo/gait-editor/index.html` directly, or run `python3 -m http.server` from the repository root.

> ℹ️ This is an offline trajectory design tool. It does not send commands to a real robot. Confirm joint order, signs, and limits against the SDK and the actual robot before using exported data in a control flow.
