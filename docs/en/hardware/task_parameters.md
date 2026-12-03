---
layout: default
title: Training Parameter Differences by Model
parent: Hardware System
nav_order: 3
has_toc: true
nav_exclude: true
---

# Training Parameter Differences by Model

* TOC
{:toc}

This page lists only the P1 / T1 / T2 differences in training tasks and in the calibration tasks that share their parameters. It does not restate task semantics. For the task list, TIDs, panel parameters, and execution flow, see [Task Description](/fourier-grx-M4/docs/en/tasks) and the individual task pages. The implementation baseline is `fourier-grx` **4.4.97** (`pyproject.toml`), with configuration taken from `config/m4l/config_M4L_*_release.yaml`.

> **Version baseline**: The values on this page come from the 4.4.97 source and configuration. `docs/changelog.md` and the update logs at the bottom of task pages describe the version at the time (for example, the hard set had other tunings in earlier versions); they are not the current parameter truth. Use this page and the 4.4.97 source.

> **Scope of the numbers**: The Hz, s, J, and torque/force values on this page come from code or configuration. `joint_protect_effort` (140 Nm for rotary joints; 18.0 for prismatic joints, whose source unit comment is `Nm or N`; this is a pass-through actuator-torque quantity, not converted to thrust and not an 18 N thrust limit) and the calibration contact threshold are software limits, not rated or peak torque. URDF values are not used to infer robot mass, inertia, or transmission type. For mechanical specifications, see [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models) and [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation).

The complete semantics, panel parameters, and TIDs for the main task families are on [Passive Forward Walking](/fourier-grx-M4/docs/en/tasks/forward_walk_passive), [Passive Marching in Place](/fourier-grx-M4/docs/en/tasks/mark_time_passive), [Passive Forward Walking – Harmonic Fitting](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic), and [Passive Forward Walking – High-Lift](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift). Assisted, knee-restricted, and calibration tasks are covered by their respective pages.

## Differences at a Glance

| Item | P1 | T1 | T2 |
|---|---|---|---|
| Default control period | 0.02 s / 50 Hz | 0.01 s / 100 Hz | 0.005 s / 200 Hz |
| FSA protocol / data upload | `v2_async` / 200 Hz | `v2_async` / 500 Hz | `v3_async` / 500 Hz |
| Rotary PD startup base (kp / kd) | 250 / 25 | 350 / 35·25 | Same as T1 |
| Rotary PD hard set (kp / kd) | 500 / 45·30 | 1000 / 60 | Same as T1 |
| POSITION-loop PID (p_kp / v_kp / v_ki) | 6.00 / 0.06 / 0.03 | 10.0 / 0.10 / 0.05 | Same as T1 |
| Forward / harmonic / high-lift (non-assist) load threshold | 50 J | 30 J | 30 J |
| Marching-in-place (non-assist) load threshold | 70 J | 70 J | 70 J |
| Prismatic upper-limit contact threshold | 5.5 Nm | 6.0 Nm | 6.0 Nm |
| Emergency-stop / heartbeat-timeout response | `TASK_SERVO_OFF` (36) | `TASK_SERVO_OFF` (36) | High damping 4600 |
| PD-mode velocity feedforward | Dropped by the protocol | Dropped by the protocol | v3 PD frame can carry it |
| `algo_gait_ff_replica_time` | 0.10 s | 0.10 s | 0 |

`35·25` and `45·30` denote the [hip, knee] pair for one leg. Arrays are ordered [left hip, left knee, right hip, right knee], with left and right identical. The rock set is described below.

> **T2 inheritance**: `RobotM4LT2Param` inherits `RobotM4LT1Param`, and its class note states that mechanical parameters and algorithm tuning are identical to M4LT1. However, T2 still overrides the feedback unit conversion (`joint_kinematic_reduction_ratio`) and `algo_gait_ff_replica_time`. This page follows the actual code. The T2 differences covered here are mainly FSA v3, 200 Hz, the PD feedforward field being deliverable, and high-damping emergency stop, which is why many rows say “Same as T1”.

> **Configuration exception**: `config/m4l/config_M4L_*_server.yaml` sets the control period to 0.0025 s (400 Hz) for all three models. This page uses the 50 / 100 / 200 Hz values from `*_release.yaml` as the normal training defaults and does not apply the server configuration to regular training.

> **Terminology**: “Harmonic” on this page means harmonic gait (Fourier-coefficient trajectory playback, such as 4131 / 4132 / 4133 / 4127), not a harmonic drive reducer. A task name does not prove the transmission type; see [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation) for the transmission classification, which remains pending hardware confirmation.

## Control Period and Time-Based Parameters

All three models pass `robot.control_period` directly to the task algorithm as `dt` (`Algorithm...ControlModel(dt=self.fsm_manager.control_period)`). A time-based parameter therefore maps to a different number of ticks on each model. The code integrates or converts using `dt`; it does not hard-code the 50 Hz tick count. Values in the tables below are equivalent ticks (`τ / dt`); 9.5 means the time constant spans 9.5 ticks, not an integer tick timer.

### Training and standing

| Parameter | Seconds | P1 (50 Hz) | T1 (100 Hz) | T2 (200 Hz) |
|---|---:|---:|---:|---:|
| Load-power low-pass time constant | 0.19 | 9.5 | 19 | 38 |
| Load PD ramp time constant | 2.0 | 100 | 200 | 400 |
| Stand interpolation `motion_to_stand_period` | 5.0 | 250 | 500 | 1000 |
| Stand warm-up | 0.2 | 10 | 20 | 40 |
| Stand settle confirmation `settle_period` | 0.2 | 10 | 20 | 40 |
| Stand settle timeout | 2.5 | 125 | 250 | 500 |
| Stand PD medium → rock | 1.0 | 50 | 100 | 200 |

The harmonic gait's start/stop transition defaults to 1.0 s (50 / 100 / 200 cycles at 50 / 100 / 200 Hz). DSP forward walking and high-lift do not use a fixed 1.0 s: `transition_time = step_length_compensated / walk_velocity`, about 1.23 s with the default 0.5 m / 0.5 m/s, and the cycle count changes with step length and walking speed. Marching in place uses `generate_mark_gait`, whose start/stop transition is 0; its 2.5 s transition is from the current pose to the gait start position, not a gait start/stop transition, so 1.0 s does not apply.

### Prismatic-joint calibration

| Parameter | Seconds | P1 (50 Hz) | T1 (100 Hz) | T2 (200 Hz) |
|---|---:|---:|---:|---:|
| Maximum sweep duration | 120 | 6000 | 12000 | 24000 |
| Contact-arrival accumulation | 0.2 | 10 | 20 | 40 |
| Velocity-only fallback criterion | 25 | 1250 | 2500 | 5000 |

`0.19 s` and `2.0 s` are not fixed tick counts. The code converts them with `alpha = 1 - exp(-dt / tau)` and `ramp_ratio = 1 - exp(-dt / tau)`. At 50 Hz the filter `alpha` is about 0.100, at 100 Hz about 0.051, and at 200 Hz about 0.026. The code comments record that the old implementation used 0.1 per tick and 1% per tick at 50 Hz, which changed the physical time when moved to T1 / T2; the current implementation is time-based.

The load PD ramp also rounds gain increments to 0.1 and targets a minimum step of 0.1, capped by the remaining gap. Near the target the step is dominated by this rounding rather than by a continuous exponential.

Gait speed levels are also time-based. Level 1 of 4131 is nominally 5.25 s per stride, and the generator quantizes it with `round(stride_time / dt)`. At 50 Hz the actual value is 5.24 s; at 100 / 200 Hz it is 5.25 s. Levels 2–6 fall on integer frames at all three rates.

> **Note**: The FSA data upload rate (200 Hz on P1, 500 Hz on T1 / T2) is not the control frequency and does not mean the task computes at that rate. The control loop still runs at 50 / 100 / 200 Hz; the upload rate only affects how often state feedback is refreshed.

## Six Rotary-Joint PD Gain Sets

The source defines six application-layer PD gain sets for the rotary joints: startup `algo_rotary_pd_kp/kd`, buttery, soft, medium, hard, and rock. Arrays are ordered [left hip, left knee, right hip, right knee]. In the table, `45 / 30` means the hip / knee values for one leg; left and right are identical.

| Set | P1 kp | P1 kd | T1 / T2 kp | T1 / T2 kd | Where it is used |
|---|---:|---:|---:|---:|---|
| Startup base | 250 | 25 | 350 | 35 / 25 | Default after task activation; normal gait, marching, calibration, and tests start here |
| buttery | 100 | 10 | 100 | 10 | Lower end of PD assist (`assist_ratio = 0`) |
| soft | 200 | 20 | 200 | 20 | Upper end of PD assist (`assist_ratio = 1`) |
| medium | 350 | 25 | 500 | 30 | Stand interpolation start; fixed for DT assist throughout |
| hard | 500 | 45 / 30 | 1000 | 60 | Ramp target after load detection |
| rock | 5000 / 2500 | 120 / 60 | 5000 / 2500 | 120 / 60 | Final set after the stand settles |

The default activation path in `TaskM4LBase.function_on_activate()` calls `configure_from_robot_param()` on every task activation and copies `algo_rotary_pd_*` into the algorithm's `pd_control_*_real_robot`. This happens after task registration, so same-named assignments in the task class or algorithm `__init__` are overwritten; the robot parameter class is authoritative. The stand task then fixes the starting point to medium, and the DT assist task also fixes it to medium.

Selection rules:

- Normal gait, marching, calibration sweeps, and tests start from the base set. Tasks with load detection ramp toward hard after a load is detected.
- The stand task interpolates with medium up to the stand pose; `kp = 0` during warm-up. After settling, it ramps linearly from medium to rock over 1.0 s. All three models use the same final rock values.
- PD assist (4116 / 4117 / 4132 / 4136 / 4303 / 4304 / 4308 / 4310) interpolates linearly with `assist_ratio`: 0 maps to buttery and 1 maps to soft. Numerically buttery (100 / 10) is lower than soft (200 / 20); the set names do not imply a stiffness ordering, so use the table values.
- DT assist (4118 / 4119 / 4133 / 4137 / 4305 / 4306 / 4309 / 4311) always uses medium and disables load detection and automatic PD ramping.
- The rock set is identical on all three models; the differences are concentrated in the startup, medium, and hard sets and in the POSITION loop. The source does not explain this combination.

> **Pending hardware confirmation**: The source does not give a conversion between these sets and reflected inertia, reduction ratio, actuator bandwidth, or control period. Explaining the differences as “inertia or gearbox compensation” is only a design hypothesis; it must not be written as selection rationale or a confirmed conclusion.

> **Units**: The source does not annotate units for `kp` / `kd`. This page restates the numbers only and does not use them to convert torque, stiffness, or load capacity.

## POSITION-Mode PID

The POSITION + velocity-feedforward tasks (4124–4127) write `algo_rotary_position_control_kp`, `algo_rotary_velocity_control_kp`, and `algo_rotary_velocity_control_ki` from the robot parameters into the actuator position loop of the four rotary joints on activation, and restore the previous values on deactivation.

| Parameter | P1 | T1 / T2 | Notes |
|---|---:|---:|---|
| `position_control_kp` | 6.00 | 10.0 | Same for all four rotary joints |
| `velocity_control_kp` | 0.06 | 0.10 | Same for all four rotary joints |
| `velocity_control_ki` | 0.03 | 0.05 | Same for all four rotary joints |

Values are written in the order [left hip, left knee, right hip, right knee]. All four values are identical on both model groups, so there is no hip / knee difference here; this differs from the `45 / 30` entries in the PD table.

These PID values are used only by POSITION FF tasks, not by ordinary PD tasks. The T1 parameter class explicitly notes that it inherits the base values and that M4LT2 is the same; `RobotM4LT2Param` does not override these three items.

> **Unused fields in the algorithm class**: `AlgorithmM4LRotaryJointControlModel` also defines `position_control_kp_real_robot = 1.1667` and `velocity_control_kp_real_robot = 0.0394 / 0.0359` (hip / knee), but the current code does not read these fields. POSITION FF writes the robot-parameter values in the table above to the actuator.

> **Do not confuse these with the power-on default PID**: At power-on, `RobotM4L._create_component_joint()` converts the rotary-joint `joint_pd_control_kp/kd` (200 / 20) through `calculate_position_pseudo_pd_kp_kd()` into position / velocity loop gains. A POSITION FF task then overwrites them with the values above and restores them on exit. The two paths have different sources and purposes.

## Velocity Feedforward: POSITION vs PD

`TaskM4LRotaryJointVelocityFeedforwardMixin` computes a first difference of the actual position target: `v_ff = (target[k] - target[k-1]) / control_period`, with zero on the first tick. It then clips the result by `joint_protect_velocity` (4.5 rad/s for the rotary joints). Feedforward tasks control only the four rotary joints, so the effective clip is 4.5 rad/s.

| Dimension | POSITION + velocity feedforward | PD + velocity feedforward |
|---|---|---|
| Representative TIDs | 4124–4127 | 4110–4113, 4135, 4701 |
| Frame | Position frame carries `velocity_ff`; both FSA v2 and v3 have this field | v2 PD frame packs position only; v3 PD frame packs position and velocity |
| Protocol-level delivery | P1 / T1 / T2 | T2 v3 PD frame only |
| Controller gains | Actuator position-loop PID (P1 6.00 / 0.06 / 0.03; T1 / T2 10.0 / 0.10 / 0.05) | Application-layer PD startup base; tasks with load detection can ramp to hard |
| Load detection | Not involved | Forward / marching / harmonic / high-lift inherit it from the parent task; sine and trajectory playback do not involve it |
| Actual `algo_gait_ff_replica_time` extra | Not applicable | Gait-based PD FF (4111–4113, 4135): 0.10 s on P1 / T1, 0 on T2; sine / playback (4110, 4701) have no reference-trajectory buffer, so it does not apply |

> **Protocol level vs firmware semantics**: “Protocol-level delivery” only means the frame format can carry the velocity field. It does not mean the actuator firmware uses it as feedforward or target velocity, nor that it has been measured to help. The semantics and benefit of v3 PD `v_radps` remain to be confirmed.

PD + feedforward tasks still run on P1 / T1, but the v2 fast PD frame packs only `position`; the `velocity` argument is ignored at the protocol layer, so the effect is the same as no velocity feedforward. POSITION-mode position frames carry `velocity_ff` on both v2 and v3, so all three models send it. The actual tracking benefit still depends on actuator firmware and on-robot tuning. T2's v3 PD frame can carry `v_radps`, but its firmware semantics and actual effect also remain to be confirmed.

### `algo_gait_ff_replica_time` and the T2 v3 velocity field

`algo_gait_ff_replica_time` is neither a feedforward magnitude nor a control parameter. It applies only when the PD FF mixin sets `flag_gait_ff_replica = True` and the task algorithm contains `gait_trajectory_total_delay_compensation_time`. It is added to that compensation time to shift the reference trajectory reported to the host application earlier; it does not modify the actual joint target. Currently only the gait-based PD FF tasks (4111–4113, 4135) meet this condition. The sine trajectory (4110) and trajectory playback (4701) do not have this reference-trajectory buffer, so it does not apply.

- The base reference-display compensation is 0.06 s; converted with `round(t / dt)`, it is 3 / 6 / 12 ticks at 50 / 100 / 200 Hz.
- Gait-based PD FF tasks add another 0.10 s on P1 / T1, for 0.16 s total; T2 adds 0, so it remains 0.06 s.
- Normal gait, POSITION FF, and the Planner do not add this 0.10 s; they use only the base compensation.

The reason recorded in the code comments is that the P1 / T1 v2 fast PD frame has no velocity field, so the PD feedforward is actually dropped; the displayed reference curve is shifted earlier to improve timing alignment. The T2 v3 PD frame carries a velocity field, and the code comments therefore add no extra display compensation. This causal explanation is a design note in the code, not an on-robot measurement. Do not read it as T2 disabling velocity feedforward, and do not treat the 0.10 s as control-loop delay compensation.

## Load-Detection Thresholds

Load detection defines power as `P_i = τ_i · ω_i`. After a first-order low-pass filter (time constant 0.19 s), only positive power is summed and integrated over `dt` to the end of a step. If `E > threshold` at the end of the step, `flag_load_detected` is set and the PD gains ramp toward hard with a 2.0 s time constant. The energy includes the combined mechanical work of the device and the patient; it is not the patient's active work and does not estimate body weight.

| Task | Representative TID | P1 | T1 | T2 | Load detection |
|---|---|---:|---:|---:|---|
| Forward walking (DSP) | 4129 | 50 J | 30 J | 30 J | On |
| Harmonic gait | 4131 | 50 J | 30 J | 30 J | On |
| High-lift | 4134 | 50 J | 30 J | 30 J | On |
| Knee-restricted forward / high-lift | 4301 / 4307 | 50 J | 30 J | 30 J | On (inherited) |
| Marching in place (including knee-restricted) | 4130 / 4302 | 70 J | 70 J | 70 J | On |
| PD + feedforward (forward / marching / harmonic / high-lift) | 4111–4113, 4135 | Inherits parent-task threshold | Inherits parent-task threshold | Inherits parent-task threshold | On (inherited) |
| POSITION + feedforward (forward / marching / harmonic) | 4125–4127 | Inherits parent-task threshold | Inherits parent-task threshold | Inherits parent-task threshold | Off; threshold has no effect |
| PD assist, DT assist, sine, trajectory playback | 4110, 4124, 4116–4119, 4132 / 4133, 4136 / 4137, 4303–4306, 4308–4311, 4701, etc. | No effect | No effect | No effect | Off |

“Parent-task threshold” above follows the table: the forward / harmonic / high-lift family is P1 50 J and T1 / T2 30 J; marching is 70 J.

The code comments record no-load in-step energy of roughly 35–45 J on P1 forward, 15–25 J on T1 / T2 forward, and 55–65 J for marching; the thresholds are 50 / 30 / 70 J respectively. The comments do not give test conditions, sample size, or patient state, so these are not clinical thresholds or hardware specifications.

Tasks with `flag_load_detection = False` do not integrate energy or ramp even if a threshold is still written. POSITION FF, PD assist, and DT assist are in this group. Sine trajectory and trajectory playback do not involve load detection.

## Prismatic-Joint Upper-Limit Criterion

4204 (MoveMax), 4205 (MoveMin), and the first step of 4210 (auto calibration) use `joint_reach_required_effort` to decide that a prismatic joint has reached its mechanical limit. The first step of 4210 uses the model-specific MoveMax subclass, so the 5.5 / 6.0 Nm values below also apply during auto calibration.

| Item | P1 | T1 / T2 |
|---|---:|---:|
| Contact effort threshold `joint_reach_required_effort` | 5.5 Nm | 6.0 Nm |
| Velocity threshold `joint_reach_required_velocity` | 0.001 m/s | 0.001 m/s |
| Effort + low-speed accumulation time | 0.2 s | 0.2 s |
| Velocity-only fallback | `r ≥ 0.20` and `abs(v) ≤ 0.001 m/s` for 25 s | Same as P1 |

The primary criterion is `abs(τ) ≥ threshold` and `abs(v) ≤ 0.001 m/s`, accumulated over 0.2 s. The effort timer is not reset when the condition is interrupted (it accumulates rather than requiring continuity); the velocity-only timer resets. The fallback covers contact cases where effort builds up poorly.

5.5 / 6.0 Nm is the contact-detection threshold for reaching a mechanical limit, not rated or peak torque. It must not be used to infer actuator, lead-screw, or robot capacity.

## Emergency Stop and Servo Off

`RobotBase.control_loop_update_command()` on P1 / T1 switches to `TASK_SERVO_OFF` (36) when `flag_emergent_stop` is set or when the host heartbeat times out. T2 overrides `control_loop_update_command()` and switches to `TASK_ROTARY_JOINT_HIGH_DAMPING` (4600).

| Trigger | P1 | T1 | T2 |
|---|---|---|---|
| IOBoard emergency stop | 36 | 36 | 4600 |
| All-actuator timeout (default 1.0 s) | 36 | 36 | 4600 |
| Partial actuator timeout for 0.2 s | 36; timeout latched | 36; timeout latched | 4600; timeout latched |
| Host heartbeat timeout (default 6 s) | 36 | 36 | 4600 |

> **Code-path exceptions**: the `flag_emergent_stop` path does not switch while the current task is `TASK_CLEAR_FAULT`; other tasks switch to 36 / 4600. The host-heartbeat timeout path still switches. The 6 s heartbeat timer starts only after the first heartbeat; if the host never sends one, the timeout protection never starts.

T2 high damping keeps only the four rotary joints in PD: `kp = 0.001` (the source comment says it cannot be exactly 0 in fourier-grx), `kd = 20.0`, and the target position follows the measured position every tick. Non-rotary joints do not enter high-damping PD; in the standalone path their control mode is `NONE`. `kd = 20` is a control gain, not a maximum damping torque or load capacity, and cannot replace mechanical support.

4600 is registered only in the M4LT2 task table; P1 / T1 do not register 4600. For the electrical differences in the emergency-stop chain, IOBoard firmware dependencies, and on-site handling, see [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety) and [High-Damping Protection](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping).

> **Protection-command reachability**: A TID existing in the task enum does not mean it is registered for the current model; an unregistered TID normally does not switch tasks and may only log an error (see [Runtime Architecture](/fourier-grx-M4/docs/en/reference/runtime_architecture)). Therefore, manually sending 4600 is not a P1 / T1 protection path. The automatic paths match [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models) and [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety): P1 / T1 use 36 ServoOff, T2 uses 4600.
>
> ⚠️ Switching tasks in this table is only an FSM action; it does not prove that the actuator received the command. `SERVO_OFF` and high-damping commands still travel over the same actuator UDP link. A timed-out or unreachable actuator may miss the command and retain its last mode and targets. The actuator's own communication-loss watchdog behavior is not confirmed here. If all actuators are unreachable, do not assume that any of them received a protection command.

## TID Availability

According to the current `TaskRegistry` registration results, within `task/m4l`, only 4600 among the task IDs covered here has a model-specific registration difference; the other task IDs are registered on P1 / T1 / T2. Registration does not guarantee that the function takes effect:

| Task family | TID | Registered models | Actual difference |
|---|---|---|---|
| High-damping protection | 4600 | T2 only | P1 / T1 use 36 ServoOff |
| PD + velocity feedforward | 4110–4113, 4135, 4701 | P1 / T1 / T2 | Only the T2 v3 PD frame carries a velocity field; P1 / T1 frames have no such field, and the firmware semantics/actual effect remain to be confirmed |
| POSITION + velocity feedforward | 4124–4127 | P1 / T1 / T2 | All three models carry `velocity_ff` in the position frame |
| Other tasks on this page | 4129, 4130, 4131, 4134, 4204, 4205, 4210, etc. | P1 / T1 / T2 | No model-specific registration difference |

## Pending Confirmation and Sources

Pending hardware or on-robot confirmation:

- The relationship between the PD sets and reflected inertia, reduction ratio, or actuator bandwidth. The source provides numbers only, with no derivation; this page does not turn the differences into selection rationale.
- The actual tracking benefit of POSITION-mode `v_ff`. All three models carry the field at the protocol layer, but whether the actuator firmware uses it in the same way, and how much it helps, requires on-robot validation per model.
- The relationship between 5.5 / 6.0 Nm and the actual mechanical limit, contact stiffness, and lead-screw condition. The value is a software contact criterion, not a mechanical limit.
- Emergency-stop behavior depends on the IOBoard firmware version. From v1.0.0.3 onward, the emergency-stop button no longer directly cuts 38 V; verify against the firmware on the actual robot.
- The 4.4.97 internal build notes do not claim on-robot motion or calibration-write validation; the values on this page are a code baseline, not hardware measurements.

| Fact | Source |
|---|---|
| Control period, FSA version, upload rate | `config/m4l/config_M4L_P1_release.yaml`, `config_M4L_T1_release.yaml`, `config_M4L_T2_release.yaml` |
| Six PD sets, POSITION PID, `algo_gait_ff_replica_time` | `src/fourier_grx/robot/m4l/fi_robot_m4l_param.py` |
| PD override on activation, stand medium → rock, load detection and ramp | `src/fourier_grx/task/m4l/fi_task_m4l_base.py`, `src/fourier_grx/algorithm/m4l/fi_algorithm_m4l_base.py`, `fi_algorithm_m4l_rotary_joint_stand.py`, `fi_algorithm_m4l_rotary_joint_forward_walk.py`, `fi_algorithm_m4l_rotary_joint_mark_time.py` |
| Forward / harmonic / high-lift / marching load thresholds | `src/fourier_grx/task/m4l/fi_task_m4l_rotary_joint_forward_walk.py`, `fi_task_m4l_rotary_joint_mark_time.py`, `fi_task_m4l_rotary_joint_forward_walk_harmonic.py`, `fi_task_m4l_rotary_joint_forward_walk_high_lift.py` |
| Prismatic upper-limit thresholds | `src/fourier_grx/task/m4l/fi_task_m4l_prismatic_joint_move_max.py`, `fi_task_m4l_prismatic_joint_move_min.py`, `fi_task_m4l_prismatic_joint_auto_calibrate.py` |
| Emergency-stop / heartbeat response and high-damping kp / kd | `src/fourier_grx/robot/robot_base/fi_robot_base.py`, `src/fourier_grx/robot/m4l/fi_robot_m4l.py`, `fi_robot_m4l_t2.py`, `src/fourier_grx/task/m4l/fi_task_m4l_rotary_joint_high_damping.py`, `src/fourier_grx/algorithm/m4l/fi_algorithm_m4l_rotary_joint_high_damping.py` |
| v2 / v3 feedforward frame fields | `fourier-core/src/fourier_core/hardware/fi/fsa/fi_fsa_protocol_fast.py`, `fi_fsa_v3_0.py` |
| Velocity-feedforward injection and reference-trajectory compensation | `src/fourier_grx/task/m4l/fi_task_m4l_rotary_joint_velocity_feedforward.py`, `fi_task_m4l_rotary_joint_pd_ff.py`, `fi_task_m4l_rotary_joint_position_ff.py` |
| TID registration differences | `TaskRegistry.register(...)` under `src/fourier_grx/task/m4l/` and `src/fourier_grx/task/menu/fi_task_menu_m4l.py` |
