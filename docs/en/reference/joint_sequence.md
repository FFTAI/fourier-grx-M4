---
layout: default
title: Joint Sequence
parent: Reference Guide
nav_order: 3.3
has_toc: true
nav_exclude: true
---

# Joint Sequence

* TOC
{:toc}

When retrieving joint information or sending control commands, all joint data must be sent together. Therefore, operations must follow the robot's Joint Sequence.

The current `fourier-grx` provides robot definitions and configurations only for the M4L series (`M4LP1` / `M4LT1` / `M4LT2` / `M4LZenoh`, under `config/m4l/`); it does not include an M4 robot implementation. The SDK uses the joint order below, matching the array order in `RobotM4L._init_actuator()` and `RobotM4LParam`. Pay attention to the joint order when using the API.

## M4L

- Total: 2 + 2 + 2 + 2 = 8
- Left leg: 4
    - Rotary joints: 2
    - Prismatic joints: 2
- Right leg: 4
    - Rotary joints: 2
    - Prismatic joints: 2

| Index | Joint Name               | Description                 | IP Address      |
|-------|--------------------------|-----------------------------|-----------------|
| 0     | left_hip_pitch_joint     | Left hip pitch joint        | 192.168.137.70  |
| 1     | left_knee_pitch_joint    | Left knee pitch joint       | 192.168.137.71  |
| 2     | right_hip_pitch_joint    | Right hip pitch joint       | 192.168.137.50  |
| 3     | right_knee_pitch_joint   | Right knee pitch joint      | 192.168.137.51  |
| 4     | left_thigh_length_joint  | Left thigh length joint     | 192.168.137.72  |
| 5     | left_shank_length_joint  | Left shank length joint     | 192.168.137.73  |
| 6     | right_thigh_length_joint | Right thigh length joint    | 192.168.137.52  |
| 7     | right_shank_length_joint | Right shank length joint    | 192.168.137.53  |
