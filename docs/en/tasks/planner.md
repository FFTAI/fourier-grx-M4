---
layout: default
title: Planner
parent: Task Description
nav_order: 4.33
has_toc: true
nav_exclude: true
---

# Planner

* TOC
{:toc}

The Planner is the preview variant of the trajectory-tracking tasks, intended for developers who tune gait parameters through the task interface and display reference trajectories on the host computer. It reuses the executing task's trajectory-generation model and reports reference trajectories, envelopes, and level echoes for parameter screening and display. Supported model: M4L (P1 / T1 / T2); control mode: Planner preview.

> ⚠️ **Note**: before using the Planner, run Servo Off (TID=36) to make sure the device is de-energized and supported, to avoid accidental injury.

## Task Info

The table lists every Planner TID, its executing counterpart, and the parameter page. Unless a dedicated field is noted, panel and input mappings match the executing task; defaults, ranges, and units are on the linked page.

| Task | TID | Executing TID | Parameter page and dedicated fields |
|---|---|---|---|
| Passive Forward Walking | **4401** | 4129 | [Task parameters](/fourier-grx-M4/docs/en/tasks/forward_walk_passive) |
| Passive Marching in Place | **4402** | 4130 | [Task parameters](/fourier-grx-M4/docs/en/tasks/mark_time_passive) |
| Assisted Forward Walking (PD Mode) | **4403** | 4116 | [Task parameters](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_pd) |
| Assisted Marching in Place (PD Mode) | **4404** | 4117 | [Task parameters](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_pd) |
| Assisted Forward Walking (dt Mode) | **4405** | 4118 | [Task parameters](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_dt) |
| Assisted Marching in Place (dt Mode) | **4406** | 4119 | [Task parameters](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_dt) |
| Passive Forward Walking – Harmonic Fitting | **4407** | 4131 | [Task parameters](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic); `param_1`–`param_3` (mapping identical to 4131); echoes `rehab.gait_*` |
| Assisted Forward Walking – Harmonic Fitting (PD Mode) | **4408** | 4132 | [Task parameters](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_pd); `param_4` assist ratio (PD tier calculation) |
| Assisted Forward Walking – Harmonic Fitting (dt Mode) | **4409** | 4133 | [Task parameters](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_dt); `param_4` assist ratio (playback progress); `switch_1` automatic assist (torque evaluation) |
| Passive Forward Walking – High-Lift | **4410** | 4134 | [Task parameters](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift); `param_3` target ground clearance |
| Assisted Forward Walking – High-Lift (PD Mode) | **4411** | 4136 | [Task parameters](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift_assist); `param_3` lift target; `param_4` assist ratio (PD tier calculation) |
| Assisted Forward Walking – High-Lift (dt Mode) | **4412** | 4137 | [Task parameters](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift_assist_adjust_dt); `param_3` lift target; `param_4` playback speed; `switch_1` automatic assist (torque evaluation) |
| Passive Forward Walking (Knee Restriction) | **4501** | 4301 | [Task parameters](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_passive) |
| Passive Marching in Place (Knee Restriction) | **4502** | 4302 | [Task parameters](/fourier-grx-M4/docs/en/tasks/knee_restriction_mark_time_passive) |
| Assisted Forward Walking (Knee Restriction, PD Mode) | **4503** | 4303 | [Task parameters](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_assist_adjust_pd) |
| Assisted Marching in Place (Knee Restriction, PD Mode) | **4504** | 4304 | [Task parameters](/fourier-grx-M4/docs/en/tasks/knee_restriction_mark_time_assist_adjust_pd) |
| Assisted Forward Walking (Knee Restriction, dt Mode) | **4505** | 4305 | [Task parameters](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_assist_adjust_dt) |
| Assisted Marching in Place (Knee Restriction, dt Mode) | **4506** | 4306 | [Task parameters](/fourier-grx-M4/docs/en/tasks/knee_restriction_mark_time_assist_adjust_dt) |
| Passive Forward Walking – High-Lift (Knee Restriction) | **4507** | 4307 | [Task parameters](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_high_lift); also reads user leg lengths and left/right knee restrictions; the larger value becomes the shared minimum knee angle |
| Assisted Forward Walking – High-Lift (Knee Restriction, PD Mode) | **4508** | 4308 | [Task parameters](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_high_lift_assist_adjust_pd); `param_4` assist ratio (PD tier calculation) |
| Assisted Forward Walking – High-Lift (Knee Restriction, dt Mode) | **4509** | 4309 | [Task parameters](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_high_lift_assist_adjust_dt); `param_4` playback speed; `switch_1` automatic assist (torque evaluation) |
| Assisted Forward Walking – Harmonic Fitting (Knee Restriction, PD Mode) | **4510** | 4310 | [Task parameters](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_harmonic_assist_adjust_pd); `param_4` assist ratio (PD tier calculation); table knee limit + virtual-user extra limit |
| Assisted Forward Walking – Harmonic Fitting (Knee Restriction, dt Mode) | **4511** | 4311 | [Task parameters](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_harmonic_assist_adjust_dt); `param_4` playback speed; `switch_1` automatic assist (torque evaluation); table knee limit + virtual-user extra limit |
| Trajectory Playback (Playlist) | **4704** | 4700 | [Task parameters](/fourier-grx-M4/docs/en/tasks/trajectory_playback); `param_1` 0.1–2.0×; `param_2` transition 0.5–5.0 s; `virtual_panel_command_picker_1` selects the file |

> 4507–4509 all read virtual-user leg lengths and left/right knee restrictions, using the larger value as the shared minimum knee angle.

## Interface

Gait Planners (4401–4412, 4501–4511) are activated by TID through a lightweight activation/deactivation path, not the executing task's full motion activation sequence; 4704 follows the trajectory-playback activation/deactivation flow but does not enable actuators. All Planners avoid enabling actuators or writing joint targets on activation; they only advance the model and report references. `rehab.reference_joint_position` / `rehab.reference_joint_velocity` are model output, not encoder measurements.

Each control cycle still advances the model and reports references, and merges the trajectory into the joint position protection envelope exactly as the executing task does (widening only, never narrowing; restored on deactivation); gait models rebuild the trajectory only when parameters change and reuse the cached trajectory otherwise. For gait Planners, deactivation clears `rehab.step_frequency` and `rehab.gait_*`; send the TID again to resume preview.

### Gait Planner Reported Fields

| Field | Meaning |
|---|---|
| `rehab.reference_joint_position`<br>`rehab.reference_joint_velocity` | Reference position / velocity for the current control cycle (rad, rad/s); the values advance with time. |
| `rehab.reference_joint_position_max`<br>`rehab.reference_joint_position_min` | Per-joint trajectory extremes over the cyclic segment (start/end transitions excluded), in rad, URDF frame (hip flexion negative). **Order: [hip_L, knee_L, hip_R, knee_R]**; the legs are in opposite phase, so the union of both legs is the full hip range. |
| `rehab.step_frequency` | Step frequency (steps/min). |
| `rehab.gait_name` | Current coefficient-table key (e.g. `m4_5x4_land_3`), traceable back to the m4 source table; empty string after deactivation. 4407–4409 and 4510–4511. |
| `rehab.gait_amplitude_level` | `param_1` hip amplitude level (1–4). 4407–4409 and 4510–4511. |
| `rehab.gait_knee_restriction_deg` | `param_2` knee-extension restriction level (0 / 5 / 10 / 15°). 4407–4409 and 4510–4511; 4510–4511 echo the table level only, without the virtual-user extra limit. |
| `rehab.gait_speed_level` | `param_3` cadence level (1–6). 4407–4409 and 4510–4511. |
| `rehab.gait_stride_time_s` | Actual stride time (s), quantized to whole frames. 4407–4409 and 4510–4511. |

### 4704 Reported Fields

| Field | Meaning |
|---|---|
| `rehab.reference_joint_position`<br>`rehab.reference_joint_velocity` | Reference position / velocity for the current control cycle. |
| `rehab.reference_joint_position_max`<br>`rehab.reference_joint_position_min` | Trajectory envelope, order [hip_L, knee_L, hip_R, knee_R]. |
| `rehab.motion_ratio` | Motion progress, range [0, 1]. |
| `robot_task_state_data.trajectory_playlist`<br>`trajectory_playlist_count`<br>`trajectory_playlist_revision`<br>`trajectory_requested_index`<br>`trajectory_active_index`<br>`trajectory_active_file`<br>`trajectory_playback_error` | Playlist and error state; see [Joint Trajectory Playback](/fourier-grx-M4/docs/en/tasks/trajectory_playback). |

## Current Behavior and Limits

The Planner reuses the executing model per task family; the table lists family differences only. Shared behavior is described above.

| Family | TID | Trajectory source | Panel / input differences |
|---|---|---|---|
| Basic gait | 4401–4406 | Same DSP/VHIP generator as the executing task | Same as the executing task |
| Harmonic fitting | 4407–4409 | Coefficient-table replay (4 × 4 curves × 6 cadence levels) | `param_1`–`param_3` (read every cycle); 4408 / 4409 add `param_4` assist ratio; 4409 adds `switch_1` automatic assist |
| High-lift | 4410–4412 | DSP high-lift; `param_3` is the target ground clearance | 4411 adds `param_4` assist ratio; 4412 adds `param_4` playback speed and `switch_1` automatic assist |
| Knee-restricted basic | 4501–4506 | Executing-task model + shared knee restriction | Larger of left/right restrictions; `param_6` inactive (base height is computed from the knee limit and leg lengths) |
| Knee-restricted high-lift | 4507–4509 | High-lift + shared knee restriction | 4507–4509 all also read user leg lengths and left/right restrictions; 4508 `param_4` assist ratio; 4509 `param_4` playback speed and `switch_1` |
| Knee-restricted harmonic | 4510–4511 | Coefficient table + table knee limit + virtual-user extra limit | `param_4` assist ratio (4510) or playback speed (4511); 4511 also uses `switch_1` |

### Harmonic Fitting Levels and Envelopes

The harmonic-fitting Planner selects one of 4 × 4 = 16 curves with `param_1` (hip amplitude) × `param_2` (knee restriction); `param_3` changes timing only. The table lists hip and knee envelopes as the union of both legs (degrees; each cell is "hip forward-swing peak … hip backward-swing peak"; forward swing is negative):

| Knee restriction | Amplitude 1 | Amplitude 2 | Amplitude 3 | Amplitude 4 | Knee swing peak |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 (0°) | −20.1 … +10.0 | −23.0 … +13.1 | −25.0 … +15.1 | −30.0 … +15.1 | 53.0 / 55.0 |
| 2 (5°) | −25.0 … +5.0 | −26.5 … +8.1 | −27.5 … +10.1 | −30.0 … +10.1 | 53.0 / 55.0 |
| 3 (10°) | −30.0 … 0.0 | −30.0 … +3.1 | −30.0 … +5.1 | −30.0 … +5.1 | 53.0 / 55.0 |
| 4 (15°) | −30.0 … −5.0 | −30.0 … −1.9 | −30.0 … +0.1 | −30.0 … +0.1 | 53.0 / 55.0 |

The knee **extension floor** equals the restriction level of that row (0 / 5 / 10 / 15°); the knee swing peak is 53.0° for amplitude level 1 and 55.0° for levels 2–4.

> 📌 The hip forward-swing peak is capped at 30° (−30° in the URDF frame) in the source data tables: the larger the knee restriction, the further forward the whole hip curve sits, and in some series the top of the curve is clipped at the higher amplitude levels, so **the angular range of the amplitude levels converges**. What remains distinguishable is the curve shape (swing timing and peak position). If the host needs the amplitude levels to be visually obvious, pair them with knee restriction levels 1 or 2.

### Trajectory Playback (4704)

4704 reuses 4700's trajectory directory, picker playlist, background loading, trajectory position/velocity and file validation, and pause/stop semantics; the difference from 4700 is that it does not run tracking-error aborts or task-level torque protection. See [Joint Trajectory Playback](/fourier-grx-M4/docs/en/tasks/trajectory_playback) for trajectory files, playlist fields, and switching behavior.

## Principle

The Planner inherits each executing task's algorithm and cuts actuator output out of the task lifecycle: it runs only the control model's computation and reporting paths.

1. **Same model**: each Planner inherits its executing counterpart, so DSP/VHIP COM and foot generation, inverse kinematics, harmonic phase sampling, common knee restriction, PD interpolation, and dt playback clocks share the same code; there is no separate approximate preview formula.
2. **Replacement activation**: gait Planners initialize only input/output buffers, model parameters, and the position protection envelope, not the executing task's full motion activation sequence; 4704 follows the trajectory-playback loading flow but still does not enable actuators or write joint targets. `_function_meta()` still advances the algorithm state machine every control cycle, so references advance with time and automatic dt assist evaluates current feedback.
3. **Kept in the model**: computed `joint_target_position` and Kp/Kd remain in the task model and report buffers.
4. **Preview metrics**: per-joint `max/min` values are computed over the cyclic segment, cadence from the generated period, and harmonic Planners (including 4510 / 4511) additionally report gait keys and levels.

### Usage Boundaries

Before treatment, therapists and engineers can preview joint ranges, cadence, and left/right trajectories to screen obviously unsuitable parameter combinations before unloaded, supervised execution tests.

The Planner validates only what reference a given input and model state produces; it cannot validate actual tracking error, actuator torque, patient tolerance, or external support, and a successful preview does not verify foot clearance, dynamic balance, strap fit, or torque safety. First execution should still start with conservative parameters and external protection; reference extrema, cadence, and assist calculations must not be recorded as measured range of motion, walking ability, or treatment outcome. See the [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide) for training and supervision.

4704 does not distinguish PD / PD_FF / assist modes; it previews only the file's reference trajectory and timing. To preview the assist-DT speed change, apply `param_1 × (0.5 + 0.5 × param_3)` on the host side.

## Failure and Exception Handling

| Situation | System behavior | Recovery |
|---|---|---|
| Invalid or out-of-range panel parameter | Handled by the default, clamp, or hold-current rule on the corresponding parameter page | Correct the parameter and reactivate |
| 4704 trajectory file missing, malformed, or rejected by validation | Reported through `trajectory_playback_error`; the current trajectory is retained if one is active, or the latched safe position is held if none is active; not retried automatically | Fix the file or reselect `picker_1` |
| 4704 stopped, then continue or switch files | Stop is terminal for the current activation | Send the same TID again or re-enter the task |

## Related Tasks

- [Task Description](/fourier-grx-M4/docs/en/tasks): all TIDs, categories, and version compatibility.
- [Joint Trajectory Playback](/fourier-grx-M4/docs/en/tasks/trajectory_playback): executing tasks 4700–4703 and 4704's trajectory files, playlist, and error semantics.
- [Passive Forward Walking – Harmonic Fitting](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic): executing task 4131 and the source of the 4 × 4 envelope data.
- [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection): how the position protection envelope is merged and restored.
- [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide): preview, first execution, and supervision workflow.

> Compatibility: this page describes `fourier-grx` v4.4.96 and later; 4401–4406 available since v4.3.0, 4407 since v4.4.57, 4408 / 4409 since v4.4.81, 4410 / 4507 since v4.4.89, 4411 / 4412 / 4508–4511 since v4.4.90, and 4704 since v4.4.96; deactivation clears `rehab.step_frequency` since v4.4.47 and `rehab.gait_*` since v4.4.57. See the [Changelog](/fourier-grx-M4/docs/en/changelog) for version history.
