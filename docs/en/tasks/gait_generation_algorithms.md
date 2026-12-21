---
layout: default
title: Gait Generation Algorithms
parent: Task Description
nav_order: 4.35
has_toc: true
nav_exclude: true
---

# Gait Generation Algorithms

* TOC
{:toc}

## Purpose and Scope

This page compares the five gait generation schemes currently provided by the M4L (P1 / T1 / T2) SDK — VHIP, FHIP, DSP, high-lift DSP, and harmonic coefficients — for developers and clinical technical staff who select motion tasks, tune gait parameters, build host-side trajectory previews, or read the `fourier-grx` gait source.

This is an algorithm topic page. It has no task ID (TID) and registers no module, so it cannot be issued as a motion task. The generator is fixed before task start by the task type or `gait_generator_type`.

- **Output**: left/right hip and knee reference positions and velocities; COM and foot trajectories (DSP / VHIP / FHIP / high-lift DSP); swing and support flags (geometric generators); step period, frame count, and start/loop/end time boundaries.
- **Reporting**: the task layer reports `rehab.reference_joint_position`, `rehab.reference_joint_velocity`, `rehab.reference_joint_position_max/min`, and `rehab.step_frequency`.
- **Reference scope**: generators do not output actuator current. All values above are reference trajectories; actual joint position, velocity, and torque are measured separately through actuator feedback and must not be conflated.

## Scheme Comparison

| Scheme | Primary trajectory source | COM vertical trajectory | Double support | Foot-height control | Main current use |
|---|---|---|---|---|---|
| VHIP | LIPM + parameterized feet + online IK | Geometric relation from leg length to support distance | No separate DSP segment | Input `step_height` shapes the foot curve directly | In-place stepping; forward configurations explicitly selected by developers |
| FHIP | LIPM horizontally + parameterized vertical motion + online IK | Quadratic parabola | No separate DSP segment | Same as VHIP | Developer-selectable forward/in-place generator |
| DSP | LIPM in SSP + Hermite transfer in DSP + online IK | Geometric height in SSP, continuous Hermite effective distance in DSP | Explicit `T_dsp` allocation | `step_height` plus smoothed swing-foot velocity profile | Forward walking (passive / assisted) and its knee-restricted variants |
| High-lift DSP | Secondary compensation after normal DSP output | Inherited from DSP | Inherited from DSP | FK evaluation followed by second IK for actual clearance | Forward walking requiring more swing-foot clearance |
| Harmonic | Joint curves reconstructed directly from stored Fourier coefficients | No COM calculation | Implicit in the fixed curve; no online ratio adjustment | Fixed into coefficient curves | Repeatable fixed-shape gait with adjustable rhythm |

## Scheme Details

Defaults and ranges are documented on the corresponding task pages; each section lists only inputs used directly by the generator. In the formulas, `S_g` is the internal step length, `v` the walking speed, `h` the base height, `ω=sqrt(g/h)`, `τ=t/T_step` the normalized in-step phase, and `L_thigh` / `L_shank` the thigh and shank lengths.

### VHIP

| Item | Content |
|---|---|
| Input | Forward configuration: step length `S_g`, walking speed `v`, thigh/shank lengths, base height `h` (`param_6`), foot lift `h_lift` (`param_7` / `step_height`). In-place stepping: `param_1` lift height and `param_2` step period; the period is given directly, not derived from step length divided by speed. |
| Trajectory | Horizontal motion follows the LIPM; vertical height comes from the geometric relation between leg length and support-point distance, so the COM is higher mid-step and lower near support transitions. Swing-foot vertical motion is half-cosine and horizontal motion is linear by default; two-link IK produces hip/knee angles. In-place stepping fixes horizontal COM position and base height, removes continuous forward travel, and replaces swing-foot horizontal motion with a sine round trip. |
| Limitation | No independent double-support segment; foot and COM models are simplified geometry, not measured patient COM or foot position. |

```text
# Forward configuration
T_step = S_g / v
ω = sqrt(g / h)
x(t) = −(S_g/2)·cosh(ωt) + (x_dot0/ω)·sinh(ωt)
x_dot0 = (ω·S_g/2)·coth(ω·T_step/2)
z(x) = sqrt((L_thigh + L_shank)² − x²)

# Swing foot
vertical: z = h_lift·(1 − cos(2πτ)) / 2
in-place horizontal: x = L_max·sin(πτ)
```

### FHIP

| Item | Content |
|---|---|
| Input | The same step length, speed, leg lengths, base height, and foot lift inputs as VHIP; vertical motion is parameterized by `h_min` and `h_max`. Selected with `gait_generator_type="fhip"` in forward or in-place control models. |
| Trajectory | Horizontal motion reuses the LIPM. Vertical motion is a quadratic parabola that returns to `h_min` at the endpoints and reaches `h_max` at mid-step. `h_max` defaults to total leg length or uses `param_6` when given; `h_min ≈ sqrt(h_max² − (S_g/2)²) + 5 mm`. |
| Limitation | "Fixed hip" does not mean constant COM height; horizontal motion is still the LIPM, and the only difference from VHIP is how the vertical trajectory is constructed — not two horizontal dynamics models. Clinical or host-side comparisons should not assume its vertical trajectory matches the default VHIP task. |

```text
τ = t / T_step
z(τ) = h_min + 4·(h_max − h_min)·τ·(1 − τ)
```

### DSP

| Item | Content |
|---|---|
| Input | Step length `S_g`, walking speed `v`, leg lengths, base height (`param_6`), foot lift, and double-support ratio `r_dsp` (`param_8`, default 0.2, range 0.0–0.3). `r_com` (internal `dsp_com_ratio`; forward-walking models pass 0.8, while the generator default is 0.5) controls mid-DSP weight-transfer speed, and `swing_blend=0.3` sets swing-foot acceleration/deceleration. |
| Trajectory | On the VHIP-class model, each step is split into single support (SSP) and double support (DSP). In SSP the swing foot completes its step while the COM follows the LIPM from `−a` to `+a`; horizontal foot motion uses a smooth trapezoidal velocity profile with zero velocity at lift-off and touchdown, and vertical motion remains half-cosine. In DSP both feet stay planted while a cubic Hermite spline transfers the COM from `+a` to `+a+d`, with position and velocity matching adjacent SSP segments. Height is computed from leg geometry, and effective distance and slope remain continuous across SSP/DSP boundaries. |
| Limitation | `r_dsp` changes only the reference timing. It neither identifies the patient's actual double-support proportion nor guarantees whole-body balance. |

```text
T_step = S_g / v
T_dsp = r_dsp·T_step
T_ssp = T_step − T_dsp
K = r_com·T_dsp·ω·coth(ω·T_ssp/2)
d = K·S_g / (2 + K)
a = (S_g − d) / 2
```

### High-Lift DSP

| Item | Content |
|---|---|
| Input | All normal DSP inputs; compensation target `param_3` / `H_lift` (default 0.10 m, range 0.05–0.25 m) and pre-compensation foot lift `param_7` / `step_height`; the Beta lift window is controlled by `lift_shape=4.0` and `lift_peak_phase=0.42`, with `lift_shape=0` restoring smootherstep; `lift_height_mode` defaults to `"actual"` (solve back from actual height) and may be `"peak"` (original raw-IK-target semantics); angular acceleration is diagnostic by default, with an optional hard `lift_acc_limit` on the generator API (the task model does not expose this parameter). |
| Trajectory | After normal DSP output, a second geometric pass runs: FK computes ankle position relative to the hip from the current hip/knee angles and uses the lower of the two feet as the ground reference to obtain the original trajectory's actual clearance; a raise-only target window is built; swing-side hip/knee angles are re-solved with horizontal `x` fixed and only height `z` changed; angles are clipped to mechanical travel and smoothed with zero phase shift; velocities are recomputed and actual foot-height diagnostics are calculated, and the raw IK target is solved back so the actual height reaches the target. The second IK pass modifies only the swing interval of the swing leg; the final trajectories of both legs then pass through the same zero-phase smoothing and clipping, so the stance leg is also slightly affected by smoothing around the swing neighbourhood. The knee-restricted variant preserves a shared knee-angle floor on both legs. |
| Limitation | Targets can be unreachable near full extension or joint travel limits, so `H_lift` does not guarantee actual clearance. TID 4135 adds execution-stage velocity feedforward only and leaves generation unchanged. |

```text
clearance = smooth_max(base_clearance, H_raw·w(s))    # w(s): Beta lift window; H_raw solved back from param_3
smoothing: binomial kernel 0.10×T_step → Gaussian sigma = 0.08×T_step
solve-back: bisection, bringing the smoothed steady-state actual peak within ±5 mm of param_3
```

### Harmonic Coefficients

| Item | Content |
|---|---|
| Input | `param_1` hip-amplitude level (1–4), `param_2` knee-extension restriction level (1–4, corresponding to a knee-extension floor of 0 / 5 / 10 / 15°), and `param_3` cadence level (1–6); four hip levels × four restriction levels provide 16 coefficient sets, selected before start. |
| Trajectory | Stored Fourier coefficients reconstruct the four joint angles directly by phase, without COM, foot, or IK computation. Each joint has independent coefficients that already contain the left/right phase relationship, and URDF direction, zero, and radian conversion are completed before runtime. The cadence level sets target stride time `T_stride`, which is quantized to whole frames; per-frame phase produces positions and differentiation produces velocity. Cubic Hermite segments join standing to cycle frame zero, and the cycle window covers a complete left/right cycle so the wraparound phase stays continuous. Joint-travel clipping precedes the common start/loop/end and PD pipeline. |
| Limitation | Step length, speed, leg lengths, base height, foot lift, and double-support ratio do not generate the curve; Fourier coefficients are not modified online from patient performance. Knee-restricted variants only apply a lower knee-angle clip after generation without changing the coefficients. |

```text
q(φ) = a0 + Σ[k=1..K](a_k·cos(2πkφ) + b_k·sin(2πkφ)), K = 10, φ ∈ [0,1)
N = round(T_stride / Δt), actual period = N·Δt
φ = (n mod N) / N
```

## Task Mapping

Panel parameters, defaults, and clipping rules are documented on the corresponding task pages; this section lists entry points and TIDs only.

| Generator | Task or entry point |
|---|---|
| VHIP | [Passive Marching in Place](/fourier-grx-M4/docs/en/tasks/mark_time_passive) (4130), its [assist PD](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_pd) / [dt](/fourier-grx-M4/docs/en/tasks/mark_time_assist_adjust_dt) and [knee-restricted](/fourier-grx-M4/docs/en/tasks/knee_restriction_mark_time_passive) variants; forward control models can also select it explicitly |
| FHIP | `gait_generator_type="fhip"` in developer control models; no independent public TID |
| DSP | [Passive Forward Walking](/fourier-grx-M4/docs/en/tasks/forward_walk_passive) (4129), [Assisted Forward Walking (PD Mode)](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_pd) (4116), [Assisted Forward Walking (dt Mode)](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_dt) (4118), and [knee-restricted tasks](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_passive) 4301 / 4303 / 4305 |
| High-Lift DSP | [Passive Forward Walking – High-Lift](/fourier-grx-M4/docs/en/tasks/forward_walk_high_lift) (4134–4137), [Passive Forward Walking – High-Lift (Knee Restriction)](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_high_lift) (4307–4309) |
| Harmonic | [Passive Forward Walking – Harmonic Fitting](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic) (4131), [Assisted PD](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_pd) (4132), [Assisted dt](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_dt) (4133), knee-restricted [PD](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_harmonic_assist_adjust_pd) (4310) / [dt](/fourier-grx-M4/docs/en/tasks/knee_restriction_forward_walk_harmonic_assist_adjust_dt) (4311) |
| Multi-scheme preview | [Planner](/fourier-grx-M4/docs/en/tasks/planner) (4401–4412, 4501–4511) |

## Limits and Applicability

The generator determines the reference trajectory only. The functions below change how the trajectory is executed but not the selected scheme; comparing two tasks requires more than "VHIP or DSP" — also confirm PD tier, automatic assist, torque protection, and model protocol.

| Function | Where it acts | Effect on reference trajectory | Effect on control output |
|---|---|---|---|
| Passive-task load detection | Positive mechanical-power integration during loops | No change to geometric or harmonic curves | Forward thresholds are 50 J on P1 and 30 J on T1 / T2; the in-place threshold is 70 J on all three models; exceeding them ramps PD toward hard |
| PD assist | Kp/Kd interpolation during startup (assist ratio: `param_3`; high-lift / harmonic variants use `param_4`) | No change to curve shape | `Kp=100+100r`, `Kd=10+10r`; changes error-correction strength and disables automatic load ramping |
| dt assist | Trajectory clock during loops (playback speed: `param_3`; high-lift / harmonic variants use `param_4`) | Same angular envelope; actual period is approximately `T_base/v_play` | `v_play=0.5+0.5r`; medium PD fixed; automatic mode changes subsequent playback only |
| Knee restriction | Common input before generation (user leg lengths, left/right knee limits) and knee clipping after IK | `θ=max(θ_left,θ_right)` applies to both knees and affects the geometric generator's base height; harmonic tasks clip knee angles after generation without recomputing base height | No direct measured-joint clamp or independent mechanical stop |
| Velocity feedforward | Execution | No change to basic curve generation | PD + velocity feedforward: P1/T1 FSA v2 fast PD frames have no velocity field, so the feedforward is dropped at the protocol layer; T2 v3 PD frames can carry `v_radps`. POSITION + velocity feedforward: v2 / v3 position frames both carry `velocity_ff`. Firmware semantics and actual effect remain to be confirmed |

Training-scheme selection is constrained jointly by engineering parameters and training goals, and is confirmed by a physician/therapist based on the patient's range of motion, weight-bearing capacity, fatigue, and pain response; workflow, supervision, and stop criteria are in the [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide). The table is a starting point, not a fixed prescription.

| Training or engineering need | Preferred scheme | Notes |
|---|---|---|
| Explicitly adjustable double support | DSP | Timing is clear; the ratio does not guarantee balance, so external support is still required. |
| In-place stepping or in-place PD / dt assist | VHIP | Intuitive parameters and direct task mapping; PD changes stiffness, dt changes rhythm. |
| Normal forward PD / dt assist | DSP (default) | Another generator can still be selected explicitly; PD changes stiffness, dt changes rhythm. |
| Comparing COM vertical models | FHIP and VHIP | For development evaluation; validate unloaded before use. |
| Insufficient actual clearance with normal DSP | High-lift DSP | Compensates the final joint trajectory; start from a conservative target and observe actual clearance and stance stability. |
| Fixed-shape, repeatable joint curves | Harmonic | Repeatable across sessions, but cannot be personalized online by leg length or performance. |
| Different left/right knee extension limits | Matching knee-restricted task plus generator | The larger input currently applies to both knees, so confirm the other side tolerates it. |

- Review reference envelopes with the [Planner](/fourier-grx-M4/docs/en/tasks/planner) or an unloaded workflow, then start from conservative parameters and full external protection. A successful preview does not establish patient tolerance.
- `reference_joint_*` is not measured patient gait, and cadence, double-support ratio, and assist ratio are not direct measures of independent walking, voluntary strength, or treatment effect.
- No generator recognizes pain, spasticity, or fall risk. Stop and reassess for abnormal torque, pain, resistance, foot contact, left/right instability, or fatigue.
- When changing generator schemes, recheck PD tier, torque protection, velocity-feedforward protocol, and model differences instead of copying only the previous gait parameters.

> These clinical suggestions support professional judgement and do not replace assessment by a physician/therapist, the product instructions, or local safety procedures.

## Failure and Exception Handling

| Situation | System behavior | Recovery |
|---|---|---|
| High-lift target `param_3` unreachable (near full extension or joint travel limits) | The trajectory is generated within reach and the actual peak stays below target. | Lower `param_3` or `param_7`; for knee-restricted tasks, also check the shared knee limit. |
| Out-of-range panel parameter | Handled by the default, clamp, or hold-current rule on the corresponding task page. | Correct the parameter; trajectory parameters take effect at the next start. |
| Generator switch requested at runtime | Not supported; the module interface provides no generator switch. | Stop the task and resend it with the target generator. |

## Related Pages

- [Task Description](/fourier-grx-M4/docs/en/tasks): all TIDs, categories, and version compatibility.
- [Training Parameter Differences by Model](/fourier-grx-M4/docs/en/hardware/task_parameters): load thresholds, actuator protocols, and control periods.
- [Therapist Guide](/fourier-grx-M4/docs/en/rehab/therapist_guide): training workflow, supervision, and stop criteria.

## Implementation

The five schemes split into two routes — geometric generation and harmonic playback — with high-lift DSP adding a second geometric pass after normal DSP output:

```text
Geometric generation (VHIP / FHIP / DSP)
  Parameters → COM and foot trajectories → two-link IK → URDF conversion
  → knee restriction / scaling / smoothing → position differentiation → start/loop/end state machine → PD control

High-lift DSP
  Complete normal DSP output → FK evaluation of actual foot height → second swing-phase IK
  → zero-phase smoothing → velocity recomputation → common execution state machine

Harmonic coefficients
  Stored Fourier coefficients → phase-based joint-curve reconstruction → period quantization and transitions
  → joint clipping → common execution state machine
```

Every geometric generator uses planar two-link inverse kinematics. For foot displacement `dx, dz` relative to the COM:

```text
d = sqrt(dx² + dz²), limited to the leg's reachable range
q_knee = π − acos((L_thigh² + L_shank² − d²) / (2·L_thigh·L_shank))
hip angle from atan2(dz, dx) and the second cosine relation
geometric angles → URDF direction / zero / radians → reference velocity
```

Three execution layers sit outside the generator:

| Layer | Responsibility |
|---|---|
| Playback state machine | Holds measured positions before start; enters the first gait frame, then runs start, loop, and end segments; stop is normally evaluated at a loop boundary. |
| Feedback control | Smoothed and travel-limited position targets enter PD; assist, load, and feedforward act as described in [Limits and Applicability](#limits-and-applicability). |
| Safety and reporting | Torque protection reads measured torque, reference envelopes come from generated trajectories, and tracking error is reference minus measurement; these describe different quantities. |

Each scheme is implemented by the SDK's gait generation module.

> Compatibility: normal forward assist tasks and their knee-restricted versions default to DSP since `fourier-grx` v4.4.86 (VHIP before that); see the [changelog](/fourier-grx-M4/docs/en/changelog) for version history.
