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

This page describes the parameters, interfaces, and runtime behavior of joint trajectory playback (TIDs 4700–4704) for developers who issue task commands from a host or the panel. The task reads trajectory files exported by the gait editor from a local controller directory; 4700–4703 play back four rotary joints with PD position control, and 4704 reports the reference trajectory only without driving the joints.

## Task Info

| Task | Task Value (TID) | Control Mode |
|---|---|---|
| Trajectory playback (PD) | **4700** | PD |
| Trajectory playback (PD + velocity feedforward) | **4701** | PD + velocity feedforward |
| Trajectory playback (assist PD) | **4702** | Assist (PD mode) |
| Trajectory playback (assist DT) | **4703** | Assist (dt mode) |
| Trajectory playback (Planner) | **4704** | Planning preview |

Applicable models: M4L (P1 / T1 / T2).

- The trajectory directory is `~/fourier-grx/resource/m4l/trajectory/`; see [Trajectory Files](#trajectory-files).
- A trajectory contains exactly the four rotary joints `[left hip, left knee, right hip, right knee]`, with angles in radians (rad), in URDF frame order (hip flexion is negative).
- The prismatic joints (leg-length adjustment) do not take part in playback, receive no new control commands, and keep the state left by the previous task. Confirm that they are in a safe position before entering the task.
- 4701–4703 reuse 4700's trajectory files and playlist and differ only in the execution stage; 4704 is a planning preview, with differences described under “Planner Preview (4704)” below.
- See [Gait Trajectory Editor](/fourier-grx-M4/docs/en/examples/gait_editor) for exporting and previewing trajectory files, and [Resource Files](/fourier-grx-M4/docs/en/reference/resource_file) for the resource-directory convention.

> ⚠️ **Note**: Playback follows an external file; the task does not guess or correct the intended motion. Before first use, after changing a trajectory, or after changing patients, validate it unloaded at low speed with the patient off the device and the joint space unobstructed. Confirm direction, amplitude and support strategy before using it in training.

## Task Parameters

| Parameter | Type | Default | Range | Description |
|---|---|---|---|---|
| `param_1` | `float` | 1.0 | 0.1–2.0 | Playback speed multiplier. Also limited by the trajectory safety speed cap; see [Safety Behavior](#safety-behavior). |
| `param_2` | `float` | 2.0 s | 0.5–5.0 s | Approach duration from the current pose to the trajectory start. Applied on activation, same-TID restart or gait switch; changing it during an approach does not affect the current transition. The effective approach duration may be lengthened when the distance from the start pose to the first trajectory frame is large, keeping the peak quintic speed at or below 80% of the joint protection velocity. |
| `param_3` | `float` | 0 | [0.0, 1.0] | Assist ratio. Only 4702 / 4703 use it (PD gain interpolation / speed scaling); 4700 / 4701 / 4704 ignore it. |
| `param_9` | `float` | Disabled | — | Task-level torque protection threshold; requires `switch_1`. Only 4700–4703; the 4704 Planner does not execute it. The threshold must be finite and > 0; 0, negative, or non-finite values disable protection even if `switch_1` is on. |
| `switch_1` | `bool` | Off | true / false | Task-level torque protection enable; only 4700–4703. |
| `switch_2` | `bool` | Off | true / false | Assist-DT auto-adjust switch; only 4703. See [Assist Modes](#assist-modes). |
| `picker_1` | `int` | 0 | 0-based | Playlist index; changing it at run time switches the gait; see [Playlist and Switching](#playlist-and-switching). |

### Trajectory Files

Use the `fourier-grx-gait` v1 JSON exported by the gait trajectory editor. CSV and NPZ are still supported, but only as simplified / internal formats.

| Format | Requirements | Looping |
|---|---|---|
| JSON (recommended) | `format` is `fourier-grx-gait`, `version` is `1`; `model.id` is `m4l` (accepted with a warning when `model` is missing); `joints` must be exactly the four rotary joints; `samples[].time_s` strictly increasing; `positions` indexed by joint `key`, in radians | Controlled by `loop` |
| CSV | Exactly one `time_s` header column (also accepts `time` / `t` / `timestamp`) plus four rotary-joint columns, with the correct joint names or `q0..q3` order; a headerless file is parsed as time plus four joint columns with the M4L joint names | Plays once |
| NPZ | `time` (N,), `position` (N, 4), optional `velocity` and `joint_names`; `position` in radians | Plays once |

The joint order must be exactly `[left_hip_pitch_joint, left_knee_pitch_joint, right_hip_pitch_joint, right_knee_pitch_joint]` or `[q0, q1, q2, q3]`. Files with any other joint count, name or order are rejected.

A JSON with `model.id` equal to `m4` is rejected by this task; JSON without `model`, CSV and NPZ are accepted but log a missing-model-metadata warning. With `loop: true`, playback returns to the start after the last sample and continues until stopped; with `loop: false` it stops on the last frame. CSV / NPZ have no loop field and play once.

> See [Gait Trajectory Editor](/fourier-grx-M4/docs/en/examples/gait_editor) for the full directory, JSON field and CSV / NPZ examples. The directory ships three M4L reference trajectories (stand, 40% forward, standard forward); on hardware, validate them at low speed in the order `01` → `02` (0.3–0.5×) → `03` (0.2–0.3×).

SFTP is the recommended deployment path: upload as `*.part`, then `rename` to the final file name in the same directory; `.part` files are excluded from the playlist. The task rescans on the next activation or when the picker index changes while the task is running. See [Deploying to an M4L Controller over SFTP](/fourier-grx-M4/docs/en/examples/gait_editor#deploying-to-an-m4l-controller-over-sftp) for the upload, 4704 preview and execution procedure.

### Playlist and Switching

The task rescans the directory on activation and when the picker index changes while the task is running, then builds a playlist sorted by JSON → NPZ → CSV and by file name.

- `virtual_panel_command_picker_1` selects the list index (0-based); changing it at run time switches the gait without leaving the task.
- Adding or removing files at run time does not refresh the playlist immediately; leave and re-enter the task, or switch to another different index to trigger a rescan (an out-of-range index also rescans and reports an error; switching back to the currently active index only cancels a pending load and does not trigger loading). Changing the picker after stop does not trigger a rescan.
- Indices are based on the directory order at scan time; adding or removing files changes later index mappings, so organize the directory before activating the task.
- The picker only selects the current file; the task never advances through the directory by itself. To switch gaits repeatedly, change the index from the host each time.
- Writing the current index again does not restart the current file; re-send the same TID or leave and re-enter the task to restart it.

## Interface Info

### Command Interface

| Function | Interface |
|---|---|
| Playlist index | `grx.virtual_panel_command_picker_1` |
| Playback speed multiplier | `grx.virtual_panel_command_param_1` |
| Approach duration | `grx.virtual_panel_command_param_2` |
| Assist ratio (4702 / 4703) | `grx.virtual_panel_command_param_3` |
| Auto-assist switch (4703) | `grx.virtual_panel_command_switch_2` |
| Pause / stop | `grx.virtual_panel_command_pause` / `grx.virtual_panel_command_stop` |
| Task-level torque protection (4700–4703) | `grx.virtual_panel_command_param_9` / `grx.virtual_panel_command_switch_1` |

### State Interface

| Interface Field | Description |
|---|---|
| `task.robot_task_state_data.trajectory_playlist` | Current selectable files; each entry has `index` / `file` / `suffix`, and `index` is the value written to `picker_1`. |
| `task.robot_task_state_data.trajectory_playlist_revision` | Directory snapshot revision; computed on each rescan from file name, suffix, size and mtime, and changes when any of them changes, useful for deciding whether to refresh the UI. |
| `task.robot_task_state_data.trajectory_requested_index` | The index most recently requested by the host; it may be loading or may have failed. |
| `task.robot_task_state_data.trajectory_active_index` / `trajectory_active_file` | The gait actually in effect; on load failure the previously active gait remains in effect. |
| `task.robot_task_state_data.trajectory_playback_error` | Load or run error; the key is removed after a successful switch, while stopping or cancelling a load does not clear it. |
| `rehab.reference_joint_position` / `rehab.reference_joint_velocity` | Reference trajectory position and velocity. |
| `rehab.reference_joint_position_max` / `rehab.reference_joint_position_min` | Reference trajectory envelope, in the order `[left hip, left knee, right hip, right knee]`. |
| `rehab.motion_ratio` | Playback progress. |

## Current Behavior and Limits

### Playback

Playback starts automatically after activation; no separate `start` command is needed. Before the first trajectory is installed, or when loading fails with no active trajectory, the task holds the measured position latched after entry as its safe hold target (non-finite measurements keep the previous finite target).

- On activation, same-TID restart or gait switch, the task transitions smoothly from the current measured pose to the trajectory start over `param_2`; there is no jump when the trajectory start differs from the current pose. Sending the same TID again re-approaches from the current measured pose instead of jumping back to the old start.
- Changing the picker at run time loads the new file in the background while the current gait keeps playing. Once ready, the task transitions from the current pose to the new trajectory over `param_2`.
- An invalid selection or load failure keeps the current active gait playing and reports the error if one exists; with no active gait it holds the latched safe position; the task never falls back to file 0 automatically.
- 4701 adds reference velocity feedforward on top of 4700. On P1 / T1, the FSA v2 fast PD frame has no velocity field, so the feedforward is dropped at the protocol layer and does not reach the actuator. T2's FSA v3 PD frame can carry `v_radps`, but the firmware semantics and actual effect remain to be confirmed.

### Pause and Stop

Pause and stop are state flags held through `grx.virtual_panel_command_pause` / `grx.virtual_panel_command_stop`.

- While pause is `True`, the task holds; releasing it resumes automatically.
- While stop is `True`, the task finishes. Stop is terminal for the current activation: after stop is released the robot still holds its current position, and changing the picker does not restart playback.
- To continue or switch gaits, send the same TID again (re-entering from the current pose) or leave and re-enter the task.

### Assist Modes

4702 / 4703 reuse 4700's trajectory files, picker switching, pause / stop and protection logic; they differ only in the PD gain or playback speed applied during execution.

- **4702 assist PD**: `param_3=0` uses the buttery gain set (low stiffness), `param_3=1` uses the soft set, and intermediate values interpolate linearly. Gains are applied only on activation, same-TID restart or gait switch; changing `param_3` during playback does not change the gains immediately — send the TID again or switch tasks.
- **4703 assist DT**: playback speed = `param_1 × (0.5 + 0.5 × param_3)`, i.e. half the requested speed at assist ratio 0 and the full requested speed at 1; PD uses the medium gain set. With `switch_2=true`, during playback, when the corresponding hip reference velocity is negative and the Pinocchio gravity term is > 0, the task compares measured hip effort with the gravity term and adjusts the assist ratio within 0–1 (effort above gravity + 2.0 Nm increases at +1.0/s, effort below gravity decreases at -0.5/s; time-normalized, equivalent to +0.02 / -0.01 per control cycle at 50 Hz), which changes the next cycle's playback speed. While auto adjustment is active, `param_3` no longer overrides the current ratio; when auto adjustment is off or the gravity model is unavailable, `param_3` becomes the manual ratio again.

### Planner Preview (4704)

4704 reuses this page's trajectory directory, playlist, background loading, file validation and pause / stop semantics. Differences:

- Activation does not enable actuators or write robot joint targets; actuator state is whatever the previous task left. Disable actuators and keep mechanical support according to the safety procedure before use; see [Planner](/fourier-grx-M4/docs/en/tasks/planner) for the activation / deactivation flow.
- The model still advances every control cycle, and `function_on_exit` publishes `reference_joint_position` / `reference_joint_velocity`, `reference_joint_position_max` / `reference_joint_position_min` and `motion_ratio` through `dynalink_rehab`. The envelope order is `[left hip, left knee, right hip, right knee]`.
- `param_1` controls playback speed and `param_2` controls the approach duration from the current pose to the trajectory start; picker switching and the `trajectory_*` state fields are identical to 4700.
- It does not execute tracking-error abort or task-level torque protection; trajectory position / velocity / file validation still applies, and the position-protection envelope still merges the trajectory range grow-only.
- It does not distinguish PD / PD_FF / assist modes; it only previews the file's own reference trajectory and timing. To preview the speed change of assist DT, compute `param_1 × (0.5 + 0.5 × param_3)` on the host side.

### Safety Behavior

- File validation: a JSON whose `model.id` is present but not `m4l`, a joint count / name / order that does not match the four-rotary layout, a trajectory position outside the hardware limits, non-monotonic timestamps or a missing joint column causes the file to be rejected and not executed.
- Speed limiting: when the trajectory speed exceeds 80% of the joint protection threshold, the task lowers the available playback speed proportionally (`param_1` is clamped); the file is rejected only when the safe speed falls below 0.1×.
- Tracking-error abort: on 4700–4703, a tracking error above 0.30 rad sustained for 0.5 s during the approach or playback segment aborts the task and holds the latched position; 4704 does not execute tracking abort and keeps publishing the reference trajectory.
- Task-level torque protection: 4700–4703 can enable it with `switch_1` and set the threshold with `param_9`; 4704 does not execute it.
- Lower-level protection: joint position / velocity / torque protection remains in the lower-level control loop; a trajectory file cannot bypass it.

### Rehabilitation Guidance

- This task replays pre-recorded joint trajectories rather than generating a gait in real time; patient active participation, support ability and fatigue do not change the trajectory itself. The therapist should keep watching for compensation, support-side stability and subjective tolerance.
- For first use, a new trajectory or a new patient, start with low speed and short duration, confirm that the trajectory amplitude matches the patient's joint range, then increase speed or duration gradually.
- For pain, abnormal resistance, support-side instability or a tracking-error abort, stop immediately and check the trajectory file, joint limits, mechanical resistance and patient state. Do not force completion by repeatedly restarting the task.
- Assist modes only change PD gains or playback speed; they do not represent patient active effort. `assist_ratio` in the training record is not a clinical measure of active participation.

See the [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide) for the training workflow, supervision and stop criteria.

## Failure and Exception Handling

| Condition | System Behavior | Recovery |
|---|---|---|
| File validation failure | Keeps the current active gait playing if one exists, or holds the latched safe position if none exists; records `trajectory_playback_error`; the file is not executed and is not retried automatically | Fix the file, then change the picker index to reload or leave and re-enter the task (re-activate); re-sending the same TID does not reload the file |
| Missing file or load failure | Keeps the current active gait playing if one exists, or holds the latched safe position if none exists; reports `trajectory_playback_error`; never falls back to file 0 | Fix the file, then change the picker index to reload or leave and re-enter the task (re-activate); re-sending the same TID does not reload the file |
| Tracking-error abort (4700–4703) | Aborts and holds the latched position, reports `trajectory_playback_error`; no automatic retry | Investigate, then change the picker to reload or send the same TID to continue from the current pose |

## Related Tasks

- [Task Description](/fourier-grx-M4/docs/en/tasks): all task IDs and categories.
- [Planner](/fourier-grx-M4/docs/en/tasks/planner): 4704's planning preview and the Planner task table.
- [Gait Trajectory Editor](/fourier-grx-M4/docs/en/examples/gait_editor): trajectory export, preview, JSON fields and SFTP deployment.
- [Resource Files](/fourier-grx-M4/docs/en/reference/resource_file): the `trajectory/` directory convention.
- [Velocity and Position Protection](/fourier-grx-M4/docs/en/reference/protection): protection thresholds, latching and clearing.
- [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide): training workflow, supervision and stop criteria.
- [User API](/fourier-grx-M4/docs/en/reference/user#task-state-information): `robot_task_state_data` and `rehab` fields.

> Compatibility: 4700–4704 are available from `fourier-grx` v4.4.96; see the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
