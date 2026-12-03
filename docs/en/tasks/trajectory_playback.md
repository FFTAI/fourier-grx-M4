---
layout: default
title: Joint Trajectory Playback
parent: Task Description
nav_order: 4.36
has_toc: true
nav_exclude: true
---

# Joint Trajectory Playback

* TOC
{:toc}

## Task Info

| Task | Task Value (TID) | Control Mode |
|---|---|---|
| Trajectory playback (PD) | **4700** | PD |
| Trajectory playback (PD + velocity feedforward) | **4701** | PD + velocity feedforward |
| Trajectory playback (assist PD) | **4702** | Assist (PD mode) |
| Trajectory playback (assist DT) | **4703** | Assist (dt mode) |
| Trajectory playback (Planner) | **4704** | Planning preview |

Applicable models: M4L (P1 / T1 / T2). The corresponding Planner is **4704**.

Task description:

- Reads joint trajectory files exported by the gait editor from `~/fourier-grx/resource/m4l/trajectory/` and plays them back with PD position control. A trajectory contains exactly the four rotary joints `[left hip, left knee, right hip, right knee]`, with angles in radians (rad), in URDF frame order (hip flexion is negative).
- Only these four rotary joints are controlled. The prismatic joints (leg-length adjustment) do not take part in playback, receive no new commands and keep the state left by the previous task. Confirm that the prismatic joints are in a safe position before entering the task.
- Files in the directory are sorted by format priority **JSON → NPZ → CSV**, then by file name, forming a switchable playlist. `virtual_panel_command_picker_1` selects the file index (0-based). Changing it while the task is running switches the gait without leaving the task.
- A switch loads the new file in the background and, once ready, transitions smoothly from the current pose into the new trajectory using the `param_2` approach duration. The current gait keeps playing while loading. An invalid selection or load failure keeps the current gait and reports the error; the task never falls back to file 0 automatically.
- 4701 adds velocity feedforward on top of 4700. On P1 / T1 the FSA v2 fast PD frame has no velocity field, so the feedforward is dropped at the protocol layer and does not reach the actuator. T2's FSA v3 PD frame can carry `v_radps`, but the firmware semantics and actual effect remain to be confirmed.
- 4702 / 4703 are assist variants: 4702 interpolates PD gains between the buttery and soft sets using `param_3`; 4703 scales playback speed with `param_3`, and `switch_2` enables hip-effort/gravity-based automatic assist.
- 4704 reuses 4700's directory, playlist, file validation and pause/stop semantics, but only publishes the reference trajectory and envelope through `rehab.reference_joint_*`; it does not enable actuators or write joint targets.
- See [Gait Trajectory Editor](/fourier-grx-M4/docs/en/examples/gait_editor) for exporting and previewing trajectory files, and [Resource Files](/fourier-grx-M4/docs/en/reference/resource_file) for the resource-directory convention.

> ⚠️ **Note**: Playback follows an external file; the task does not guess or correct the intended motion. Before first use, after changing a trajectory, or after changing patients, validate it unloaded at low speed with the patient off the device and the joint space unobstructed. Confirm direction, amplitude and support strategy before using it in training.

Task parameters:

| Panel Parameter | Meaning | Default | Description |
|---|---|---|---|
| `param_1` | Playback speed multiplier | 1.0 | Range 0.1–2.0; further limited by the trajectory safety speed cap, see below |
| `param_2` | Approach duration from the current pose to the trajectory start | 2.0 s | Range 0.5–5.0 s; applied on activation, same-TID restart or gait switch, and changing it during an approach does not affect the current transition |
| `param_3` | Assist ratio | 0 | Range [0.0, 1.0]; only 4702 / 4703 use it (PD gain interpolation / speed scaling); 4700 / 4701 / 4704 ignore it |
| `param_9` | Task-level torque protection threshold | Disabled | Requires `switch_1`; only 4700–4703; the 4704 Planner does not execute it |
| `switch_1` | Task-level torque protection enable | Off | Only 4700–4703 |
| `switch_2` | Assist-DT auto-adjust switch | Off | Only 4703 |
| `picker_1` | Playlist index | 0 | 0-based; changing it at run time switches the gait, see below |

> Playback starts automatically after activation; no separate `start` command is needed. Pause and stop are state flags: while held `True`, the task respectively holds or finishes; releasing pause resumes automatically. Stop is terminal for the current activation: after `virtual_panel_command_stop` is released the robot still holds its current position, and changing the picker will not restart playback. To continue or switch gaits, send the same TID again (re-entering from the current pose) or leave and re-enter the task.

## Trajectory Files

Use the `fourier-grx-gait` v1 JSON exported by the gait trajectory editor. CSV and NPZ are still supported, but only as simplified / internal formats.

| Format | Requirements | Looping |
|---|---|---|
| JSON (recommended) | `format` is `fourier-grx-gait`, `version` is `1`; `model.id` must be `m4l`; `joints` must be exactly the four rotary joints; `samples[].time_s` strictly increasing; `positions` indexed by joint `key`, in radians | Controlled by `loop` |
| CSV | Exactly one `time_s` header column (also accepts `time` / `t` / `timestamp`) plus four rotary-joint columns, with the correct joint names or `q0..q3` order | Plays once |
| NPZ | `time` (N,), `position` (N, 4), optional `velocity` and `joint_names`; `position` in radians | Plays once |

The joint order must be exactly `[left_hip_pitch_joint, left_knee_pitch_joint, right_hip_pitch_joint, right_knee_pitch_joint]` or `[q0, q1, q2, q3]`. Files with any other joint count, name or order are rejected.

A JSON with `model.id` equal to `m4` is rejected by this task; JSON without `model`, CSV and NPZ are accepted but log a missing-model-metadata warning. With `loop: true`, playback returns to the start after the last sample and continues until stopped; with `loop: false` it stops on the last frame. CSV / NPZ have no loop field and play once.

> See [Gait Trajectory Editor](/fourier-grx-M4/docs/en/examples/gait_editor) for the full directory, JSON field and CSV / NPZ examples. The directory ships three M4L reference trajectories (stand, 40% forward, standard forward); on hardware, validate them at low speed in the order `01` → `02` (0.3–0.5×) → `03` (0.2–0.3×).

SFTP is the recommended deployment path: upload as `*.part`, then `rename` to the final file
name in the same directory. The task rescans on the next activation or picker change. See
[Deploying to an M4L Controller over SFTP](/fourier-grx-M4/docs/en/examples/gait_editor#deploying-to-an-m4l-controller-over-sftp)
for the upload, 4704 preview and execution procedure.

## Playlist and Switching

The task rescans the directory on activation and on every picker change, then builds a playlist sorted by JSON → NPZ → CSV and by file name:

- `trajectory_playlist`: the current selectable files; each item's `index` is the value to write to `virtual_panel_command_picker_1`.
- `trajectory_playlist_revision`: directory snapshot revision; changes when files are added, removed, renamed, resized or have their mtime changed, useful for deciding whether to refresh the UI.
- `trajectory_requested_index`: the index most recently requested by the host; it may be loading or may have failed.
- `trajectory_active_index` / `trajectory_active_file`: the gait actually in effect; on load failure the previously active gait remains in effect.
- `trajectory_playback_error`: load or run error; the key is removed after a successful switch, while stopping or cancelling a load does not clear it.

Adding or removing files at run time does not refresh the playlist automatically; leave and re-enter the task or trigger a picker switch. Indices are based on the directory order at scan time, so adding or removing files changes later index mappings — organize the directory before activating the task. The picker only selects the current file; the task never advances through the directory by itself. To switch gaits repeatedly, change the picker from the host each time. Writing the current index again does not restart the current file; send the same TID again or leave and re-enter the task to restart it.

## Assist Modes

- **4702 assist PD**: `param_3=0` uses the buttery gain set (low stiffness), `param_3=1` uses the soft set, and intermediate values interpolate linearly. Gains are applied only on activation, same-TID restart or gait switch; changing `param_3` during playback does not change the gains immediately — send the TID again or switch tasks.
- **4703 assist DT**: playback speed = `param_1 × (0.5 + 0.5 × param_3)`, i.e. half the requested speed at assist ratio 0 and the full requested speed at 1; PD uses the medium gain set. With `switch_2=true`, during playback the task compares measured hip effort with the Pinocchio gravity term and adjusts the assist ratio within 0–1 (time-normalized: +1.0/s when effort is high, -0.5/s when low; equivalent to +0.02 / -0.01 per control cycle at 50 Hz), which changes the next cycle's playback speed. While auto adjustment is active, `param_3` no longer overrides the current ratio; when auto adjustment is off or the gravity model is unavailable, `param_3` becomes the manual ratio again.
- Both assist modes reuse the same trajectory files, picker switching, pause/stop, limit / speed / torque protection and tracking-error abort logic.

## Trajectory Planner (4704)

4704 is the planning-preview version of 4700 and reuses the same trajectory directory, picker playlist, background loading, file validation and pause/stop semantics:

- Activation does not enable actuators or write robot joint targets; actuator state is whatever the previous task left. Disable actuators and keep mechanical support according to the safety procedure before use.
- The model still advances every control cycle, and `function_on_exit` publishes `reference_joint_position` / `reference_joint_velocity`, `reference_joint_position_max` / `reference_joint_position_min` and `motion_ratio` through `dynalink_rehab`. The envelope order remains `[left hip, left knee, right hip, right knee]`.
- `param_1` controls playback speed and `param_2` controls the approach duration from the current pose to the trajectory start; picker switching, `trajectory_playlist` and the other state fields are identical to 4700.
- The Planner does not execute tracking-error abort or task-level torque protection; trajectory position / velocity / file validation still applies, and the position-protection envelope still merges the trajectory range grow-only.
- 4704 does not distinguish PD / PD_FF / assist modes; it only previews the file's own reference trajectory and timing. To preview the speed change of assist DT, compute `param_1 × (0.5 + 0.5 × param_3)` on the host side.

## Safety Behavior

- Files are rejected when the JSON model is not `m4l`, the joint count / names / order do not match the four-rotary layout, a trajectory position is outside the hardware limits, timestamps are not monotonic, or a joint column is missing. The task keeps its latched safe position and records the error; the file is not executed.
- When the trajectory speed exceeds 80% of the joint protection threshold, the task lowers the available playback speed proportionally (`param_1` is clamped); the file is rejected only when the safe speed falls below 0.1×.
- If the trajectory start differs from the current pose, a smooth approach segment connects them — there is no jump. Sending the same TID again re-approaches from the current measured pose instead of jumping back to the old start.
- On 4700–4703, a tracking error above 0.30 rad sustained for 0.5 s during the approach or playback segment aborts the task and holds the latched position; the 4704 Planner does not execute tracking abort and keeps publishing the reference trajectory.
- Missing files, load failures and tracking aborts are reported through `trajectory_playback_error` in `robot_task_state_data`; after a tracking abort, change the picker to reload or send the same TID again to continue from the current pose — the task never retries automatically.
- Joint position / velocity / torque protection remains in the lower-level control loop; a trajectory file cannot bypass it.

## Interface Info

| Parameter | Interface Mapping |
|---|---|
| Playlist index | `grx.virtual_panel_command_picker_1` |
| Playback speed multiplier | `grx.virtual_panel_command_param_1` |
| Approach duration | `grx.virtual_panel_command_param_2` |
| Assist ratio (4702 / 4703) | `grx.virtual_panel_command_param_3` |
| Auto-assist switch (4703) | `grx.virtual_panel_command_switch_2` |
| Pause / stop | `grx.virtual_panel_command_pause` / `stop` |
| Task-level torque protection (4700–4703) | `grx.virtual_panel_command_param_9` / `switch_1` |
| Reference trajectory, progress and state | `rehab.reference_joint_*`, `rehab.motion_ratio`, `task.robot_task_state_data.trajectory_*` |

## Rehabilitation and Clinical Use

- This task replays pre-recorded joint trajectories rather than generating a gait in real time; patient active participation, support ability and fatigue do not change the trajectory itself. The therapist should keep watching for compensation, support-side stability and subjective tolerance.
- For first use, a new trajectory or a new patient, start with low speed and short duration, confirm that the trajectory amplitude matches the patient's joint range, then increase speed or duration gradually.
- For pain, abnormal resistance, support-side instability or a tracking-error abort, stop immediately and check the trajectory file, joint limits, mechanical resistance and patient state. Do not force completion by repeatedly restarting the task.
- Assist modes only change PD gains or playback speed; they do not represent patient active effort. `assist_ratio` in the training record is not a clinical measure of active participation.

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

## Update Log

- `fourier-grx` v4.4.96: adds 4700 (PD), 4701 (PD + velocity feedforward), 4702 (assist PD), 4703 (assist DT) and 4704 (Planner). The playlist supports JSON / CSV / NPZ and switches at run time through `virtual_panel_command_picker_1`; three M4L reference trajectories and a directory README are included.
- `fourier-grx` v4.4.96: assist-DT auto adjustment is time-normalized so the assist-ratio rate is consistent at 50 / 100 / 200 Hz control rates.
