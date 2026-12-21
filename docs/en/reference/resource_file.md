---
layout: default
title: Resource Files
parent: Reference Guide
nav_order: 3.4
has_toc: true
nav_exclude: true
---

# Resource Files

* TOC
{:toc}

Resource Files in the Fourier-GRX SDK are used to store and manage robot resource data, typically including model files (robot models, neural network models), reference data, and credential information.

## Resource File Path

Resource Files are typically stored in the `~/fourier-grx/resource/` directory. Each robot type has its own subdirectory.

For example, the Resource Files for the M4L series (M4LP1 / M4LT1 / M4LT2 / M4LZenoh) are stored in `~/fourier-grx/resource/m4l/`.

## Trajectory Resources

The M4L joint trajectory playback tasks (4700–4704) read trajectory files from `~/fourier-grx/resource/m4l/trajectory/`:

- The directory may contain multiple JSON / CSV / NPZ files; the task sorts them by JSON → NPZ → CSV and then by file name to build the playlist, and `virtual_panel_command_picker_1` selects the index.
- JSON should be the `fourier-grx-gait` v1 export from the gait editor; CSV / NPZ are simplified / internal formats.
- A trajectory contains exactly the four rotary joints `[left hip, left knee, right hip, right knee]`, with angles in radians.
- Three M4L reference trajectories (stand, 40% forward, standard forward) and a README are included.

See [Joint Trajectory Playback](/fourier-grx-M4/docs/en/tasks/trajectory_playback) for format fields, control mapping and safety behavior, and [Gait Trajectory Editor](/fourier-grx-M4/docs/en/examples/gait_editor) for exporting files.
