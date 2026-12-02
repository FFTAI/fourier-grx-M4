(function (global) {
  "use strict";

  const VERSION = 1;
  const DEFAULT_THIGH_LENGTH = 0.5;
  const DEFAULT_SHANK_LENGTH = 0.5;
  const LEG_SEGMENT_MIN = 0.2;
  const LEG_SEGMENT_MAX = 1.5;

  const MODELS = {
    m4: {
      id: "m4",
      name: "M4",
      geometry: {
        thigh: 0.30504,
        shank: 0.30147,
        foot: 0.12,
        legOffset: 0.075
      },
      joints: [
        {
          key: "left_hip",
          name: "left_hip_pitch_joint",
          label: "左髋",
          group: "left",
          kind: "rotary",
          unit: "rad",
          min: -1.57,
          max: 1.57,
          color: "#5b8cff",
          defaultValue: 0
        },
        {
          key: "left_knee",
          name: "left_knee_pitch_joint",
          label: "左膝",
          group: "left",
          kind: "rotary",
          unit: "rad",
          min: -1.57,
          max: 1.57,
          color: "#22d3ee",
          defaultValue: 0
        },
        {
          key: "right_hip",
          name: "right_hip_pitch_joint",
          label: "右髋",
          group: "right",
          kind: "rotary",
          unit: "rad",
          min: -1.57,
          max: 1.57,
          color: "#f59e0b",
          defaultValue: 0
        },
        {
          key: "right_knee",
          name: "right_knee_pitch_joint",
          label: "右膝",
          group: "right",
          kind: "rotary",
          unit: "rad",
          min: -1.57,
          max: 1.57,
          color: "#fb7185",
          defaultValue: 0
        }
      ]
    },
    m4l: {
      id: "m4l",
      name: "M4L",
      geometry: {
        thigh: 0.42911,
        shank: 0.54,
        foot: 0.14,
        legOffset: 0.08
      },
      joints: [
        {
          key: "left_hip",
          name: "left_hip_pitch_joint",
          label: "左髋",
          group: "left",
          kind: "rotary",
          unit: "rad",
          min: -1.57,
          max: 0.698,
          color: "#5b8cff",
          defaultValue: 0
        },
        {
          key: "left_knee",
          name: "left_knee_pitch_joint",
          label: "左膝",
          group: "left",
          kind: "rotary",
          unit: "rad",
          min: 0,
          max: 1.919,
          color: "#22d3ee",
          defaultValue: 0
        },
        {
          key: "right_hip",
          name: "right_hip_pitch_joint",
          label: "右髋",
          group: "right",
          kind: "rotary",
          unit: "rad",
          min: -1.57,
          max: 0.698,
          color: "#f59e0b",
          defaultValue: 0
        },
        {
          key: "right_knee",
          name: "right_knee_pitch_joint",
          label: "右膝",
          group: "right",
          kind: "rotary",
          unit: "rad",
          min: 0,
          max: 1.919,
          color: "#fb7185",
          defaultValue: 0
        }
      ]
    }
  };

  const GAIT_PRESET_POINTS = 15;

  // M4_GAIT_X4_HARMONIC['m4_x4_land_2'] (default harmonic gait),
  // sampled at 15 phases. Left and right curves are independent in the source table.
  const FORWARD_LEFT_HIP = [
    -0.349394, -0.242783, -0.111162, 0.024250, 0.140905,
    0.214693, 0.218950, 0.127591, -0.016010, -0.166889,
    -0.286562, -0.362676, -0.397698, -0.397935, -0.349394
  ];

  const FORWARD_LEFT_KNEE = [
    0.226818, 0.257164, 0.123480, 0.024427, 0.017662,
    0.017281, 0.092305, 0.378106, 0.752773, 0.957938,
    0.813397, 0.430043, 0.076523, 0.030588, 0.226818
  ];

  const FORWARD_RIGHT_HIP = [
    0.127438, -0.016200, -0.167058, -0.286681, -0.362742,
    -0.397717, -0.397917, -0.349289, -0.242635, -0.110996,
    0.024409, 0.141026, 0.214746, 0.218895, 0.127438
  ];

  const FORWARD_RIGHT_KNEE = [
    0.378552, 0.753179, 0.957986, 0.813030, 0.429534,
    0.076230, 0.030771, 0.227001, 0.257066, 0.123299,
    0.024383, 0.017664, 0.017288, 0.092524, 0.378552
  ];

  // AlgorithmGaitGeneratorVHIP.generate_mark_gait(): step_height 0.1 m,
  // walk_period 1.0 s, one full left-right cycle. M4 uses its own leg lengths.
  const MARK_TIME_M4_LEFT_HIP = [
    -0.000000, -0.341735, -0.628668, -0.801106, -0.801106,
    -0.628668, -0.341735, -0.000000, -0.000000, -0.000000,
    -0.000000, -0.000000, -0.000000, -0.000000, -0.000000
  ];

  const MARK_TIME_M4_LEFT_KNEE = [
    0.000000, 0.398459, 0.712443, 0.885231, 0.885231,
    0.712443, 0.398459, 0.000000, 0.000000, 0.000000,
    0.000000, 0.000000, 0.000000, 0.000000, 0.000000
  ];

  const MARK_TIME_M4_RIGHT_HIP = [
    -0.000000, -0.000000, -0.000000, -0.000000, -0.000000,
    -0.000000, -0.000000, -0.000000, -0.341735, -0.628668,
    -0.801106, -0.801106, -0.628668, -0.341735, -0.000000
  ];

  const MARK_TIME_M4_RIGHT_KNEE = [
    0.000000, 0.000000, 0.000000, 0.000000, 0.000000,
    0.000000, 0.000000, 0.000000, 0.398459, 0.712443,
    0.885231, 0.885231, 0.712443, 0.398459, 0.000000
  ];

  // M4L nominal leg lengths: thigh 0.42911 m, shank 0.54 m.
  const MARK_TIME_M4L_LEFT_HIP = [
    -0.016930, -0.283441, -0.518014, -0.657815, -0.657815,
    -0.518014, -0.283441, -0.016930, -0.016930, -0.016930,
    -0.016930, -0.016930, -0.016930, -0.016930, -0.016930
  ];

  const MARK_TIME_M4L_LEFT_KNEE = [
    0.030369, 0.347844, 0.626399, 0.785224, 0.785224,
    0.626399, 0.347844, 0.030369, 0.030369, 0.030369,
    0.030369, 0.030369, 0.030369, 0.030369, 0.030369
  ];

  const MARK_TIME_M4L_RIGHT_HIP = [
    -0.016930, -0.016930, -0.016930, -0.016930, -0.016930,
    -0.016930, -0.016930, -0.016930, -0.283441, -0.518014,
    -0.657815, -0.657815, -0.518014, -0.283441, -0.016930
  ];

  const MARK_TIME_M4L_RIGHT_KNEE = [
    0.030369, 0.030369, 0.030369, 0.030369, 0.030369,
    0.030369, 0.030369, 0.030369, 0.347844, 0.626399,
    0.785224, 0.785224, 0.626399, 0.347844, 0.030369
  ];

  // AlgorithmGaitGeneratorDSPHighLift with the production forward-walk defaults:
  // step 0.5 m, velocity 0.5 m/s, step_height 0.10 m, hip ratio (1.0, 0.62),
  // dsp_ratio 0.2, dsp_com_ratio 0.8, swing_blend 0.3, lift 0.10 m actual,
  // lift_peak_phase 0.42, lift_shape 4.0, L_thigh/L_shank 0.5 m. One full
  // left-right cycle (123 frames at 20 ms) sampled at 15 phases. URDF frame,
  // so hip positive is extension and knee positive is flexion.
  const DSP_HL_LEFT_HIP = [
    -0.336530, -0.224751, -0.127088, -0.053146, 0.002446,
    0.054035, 0.112503, 0.128736, -0.003903, -0.165150,
    -0.299494, -0.389611, -0.407446, -0.380593, -0.336530
  ];

  const DSP_HL_LEFT_KNEE = [
    0.073577, 0.030675, 0.010961, 0.003874, 0.001368,
    0.000489, 0.003337, 0.097206, 0.465503, 0.789158,
    0.810820, 0.578626, 0.268275, 0.097202, 0.073577
  ];

  const DSP_HL_RIGHT_HIP = [
    0.124663, -0.012561, -0.170089, -0.305372, -0.392945,
    -0.408395, -0.379722, -0.308686, -0.213891, -0.124370,
    -0.053034, 0.001758, 0.052852, 0.111301, 0.124663
  ];

  const DSP_HL_RIGHT_KNEE = [
    0.108372, 0.484608, 0.795927, 0.813009, 0.574509,
    0.263663, 0.095533, 0.033784, 0.011937, 0.004215,
    0.001491, 0.000527, 0.000190, 0.002489, 0.108372
  ];

  // Normal adult free walking, sagittal plane, mean +/- 1 SD, in degrees with
  // flexion positive. Sampled every 2.5% of the gait cycle; 0% is initial contact.
  // Redrawn from Perry & Burnfield (2010), digitized from Fernando (2017) appendix
  // figures (see docs/examples/gait_editor.md). The export frame uses the opposite
  // hip sign (flexion negative) and the same knee sign, applied when building
  // the forward preset and the guide band.
  const NORMAL_GAIT_REFERENCE = {
    hip: {
      mean: [
        29.2, 28.0, 26.0, 23.9, 22.0, 20.0, 18.0, 16.0, 13.9, 12.2,
        10.4, 8.7, 6.9, 5.1, 3.3, 1.8, 0.4, -1.0, -2.1, -2.9,
        -3.3, -3.3, -3.1, -2.2, -0.6, 1.0, 3.0, 5.8, 9.0, 12.9,
        17.2, 21.3, 25.0, 28.0, 30.0, 31.0, 31.5, 31.1, 30.4, 29.6,
        29.2
      ],
      sd: [
        6.4, 6.2, 6.1, 6.0, 6.0, 5.9, 5.9, 5.9, 5.9, 5.9,
        6.0, 6.1, 6.2, 6.4, 6.5, 6.8, 6.9, 7.2, 7.4, 7.6,
        7.8, 7.9, 7.8, 7.5, 7.2, 6.8, 6.4, 6.1, 5.9, 5.7,
        5.5, 5.5, 5.4, 5.4, 5.4, 5.4, 5.5, 5.7, 5.9, 6.1,
        6.4
      ]
    },
    knee: {
      mean: [
        4.6, 6.5, 8.4, 10.6, 12.9, 15.4, 16.9, 16.5, 15.9, 14.9,
        13.8, 12.9, 11.9, 11.0, 10.4, 10.0, 9.8, 10.0, 10.4, 11.3,
        13.2, 15.8, 19.9, 25.0, 31.0, 38.5, 46.2, 52.4, 57.0, 59.9,
        57.8, 53.6, 47.8, 40.4, 31.8, 21.8, 13.7, 8.6, 5.9, 4.7,
        4.6
      ],
      sd: [
        3.4, 3.8, 4.4, 4.9, 5.4, 6.0, 6.7, 6.9, 6.7, 6.4,
        5.9, 5.7, 5.4, 5.3, 5.2, 5.0, 5.0, 4.9, 4.9, 5.0,
        4.9, 5.3, 5.5, 5.7, 5.8, 6.0, 6.1, 6.2, 6.3, 6.4,
        5.8, 6.0, 5.6, 5.2, 4.8, 4.5, 4.2, 4.0, 3.8, 3.6,
        3.4
      ]
    }
  };

  function modelList() {
    return Object.keys(MODELS).map((id) => ({
      id,
      name: MODELS[id].name
    }));
  }

  function getModel(id) {
    if (id && typeof id === "object") {
      id = id.id;
    }
    if (typeof id !== "string") {
      return null;
    }
    return MODELS[id.toLowerCase()] || null;
  }

  function presetList() {
    return [
      { id: "forward", name: "前向行走" },
      { id: "harmonic", name: "谐波步态" },
      { id: "dsp_hl", name: "DSP-HL 步态" },
      { id: "mark_time", name: "原地踏步" },
      { id: "stand", name: "站立" }
    ];
  }

  function normalizePreset(presetId) {
    if (presetId === "stand") {
      return "stand";
    }
    if (presetId === "mark_time") {
      return "mark_time";
    }
    if (presetId === "harmonic") {
      return "harmonic";
    }
    if (presetId === "dsp_hl") {
      return "dsp_hl";
    }
    return "forward";
  }

  function resolveModel(model) {
    if (!model) {
      return null;
    }
    if (typeof model === "string") {
      return getModel(model);
    }
    if (Array.isArray(model.joints) && model.geometry) {
      return model;
    }
    if (typeof model.id === "string") {
      return getModel(model.id);
    }
    return null;
  }

  function effectiveModel(state, model) {
    return resolveModel(model) || getModel(state && state.model) || MODELS.m4;
  }

  function clampLegSegment(value) {
    const number = Number(value);
    return Number.isFinite(number)
      ? Math.min(LEG_SEGMENT_MAX, Math.max(LEG_SEGMENT_MIN, number))
      : null;
  }

  function getLegGeometry(model, thighLength, shankLength) {
    const resolved = resolveModel(model) || MODELS.m4;
    const geometry = resolved.geometry || MODELS.m4.geometry;
    const requestedThigh = clampLegSegment(thighLength);
    const requestedShank = clampLegSegment(shankLength);
    const thigh = requestedThigh === null ? DEFAULT_THIGH_LENGTH : requestedThigh;
    const shank = requestedShank === null ? DEFAULT_SHANK_LENGTH : requestedShank;

    return {
      thigh: thigh,
      shank: shank,
      foot: geometry.foot,
      total: thigh + shank,
      nominalThigh: geometry.thigh,
      nominalShank: geometry.shank,
      nominalTotal: geometry.thigh + geometry.shank
    };
  }

  function getJoint(model, key) {
    const resolved = resolveModel(model);
    if (!resolved) {
      return null;
    }
    return resolved.joints.find((joint) => joint.key === key) || null;
  }

  function flatCurve(value, count) {
    const total = Number.isInteger(count) && count >= 2 ? count : 2;
    const points = [];
    for (let i = 0; i < total; i += 1) {
      points.push({ p: i / (total - 1), v: value });
    }
    return points;
  }

  function curveFromValues(values) {
    const total = values.length;
    return values.map((value, index) => ({
      p: total > 1 ? index / (total - 1) : 0,
      v: value
    }));
  }

  function gaitCurves(model, valuesByKey) {
    const curves = {};
    model.joints.forEach((joint) => {
      const values = valuesByKey[joint.key];
      curves[joint.key] = values
        ? curveFromValues(values)
        : flatCurve(joint.defaultValue, GAIT_PRESET_POINTS);
    });
    return curves;
  }

  function harmonicCurves(model) {
    return gaitCurves(model, {
      left_hip: FORWARD_LEFT_HIP,
      left_knee: FORWARD_LEFT_KNEE,
      right_hip: FORWARD_RIGHT_HIP,
      right_knee: FORWARD_RIGHT_KNEE
    });
  }

  function dspHighLiftCurves(model) {
    return gaitCurves(model, {
      left_hip: DSP_HL_LEFT_HIP,
      left_knee: DSP_HL_LEFT_KNEE,
      right_hip: DSP_HL_RIGHT_HIP,
      right_knee: DSP_HL_RIGHT_KNEE
    });
  }

  // Default forward walk: the mean curve from the normal-gait reference, sampled
  // at the same 15 phases as the other presets and converted to export signs.
  function referenceCurves(model) {
    const curves = {};
    const count = GAIT_PRESET_POINTS;
    const toRad = Math.PI / 180;

    model.joints.forEach((joint) => {
      const kind = referenceKind(joint.key);
      if (!kind) {
        curves[joint.key] = flatCurve(joint.defaultValue, count);
        return;
      }

      const sign = kind === "hip" ? -1 : 1;
      const sideShift = joint.key.indexOf("right") === 0 ? 0.5 : 0;
      const points = [];
      for (let i = 0; i < count; i += 1) {
        const p = i / (count - 1);
        const reference = sampleReference(kind, p + sideShift);
        points.push({ p, v: sign * reference.mean * toRad });
      }
      curves[joint.key] = points;
    });

    return curves;
  }

  function markTimeCurves(model) {
    const values = model.id === "m4"
      ? {
        left_hip: MARK_TIME_M4_LEFT_HIP,
        left_knee: MARK_TIME_M4_LEFT_KNEE,
        right_hip: MARK_TIME_M4_RIGHT_HIP,
        right_knee: MARK_TIME_M4_RIGHT_KNEE
      }
      : {
        left_hip: MARK_TIME_M4L_LEFT_HIP,
        left_knee: MARK_TIME_M4L_LEFT_KNEE,
        right_hip: MARK_TIME_M4L_RIGHT_HIP,
        right_knee: MARK_TIME_M4L_RIGHT_KNEE
      };
    return gaitCurves(model, values);
  }

  function standCurves(model) {
    const curves = {};

    model.joints.forEach((joint) => {
      const value = joint.key.endsWith("knee") ? 0.05 : joint.defaultValue;
      curves[joint.key] = flatCurve(value, 2);
    });

    return curves;
  }

  function referenceKind(jointKey) {
    if (typeof jointKey !== "string") {
      return null;
    }
    if (jointKey.endsWith("_hip")) {
      return "hip";
    }
    if (jointKey.endsWith("_knee")) {
      return "knee";
    }
    return null;
  }

  function sampleReference(kind, phase) {
    const series = NORMAL_GAIT_REFERENCE[kind];
    const count = series.mean.length;
    const wrapped = ((phase % 1) + 1) % 1;
    const position = wrapped * (count - 1);
    const index = Math.floor(position);
    const next = Math.min(count - 1, index + 1);
    const ratio = position - index;
    return {
      mean: series.mean[index] + (series.mean[next] - series.mean[index]) * ratio,
      sd: series.sd[index] + (series.sd[next] - series.sd[index]) * ratio
    };
  }

  // Reference band (mean +/- 1 SD) for one joint, in export radians. Hips are
  // negated because the export frame treats hip flexion as negative; knees keep
  // the flexion-positive reference sign. Right-side joints are shifted half a
  // cycle, matching the alternating left/right curves.
  function referenceBand(jointKey, points) {
    const kind = referenceKind(jointKey);
    if (!kind) {
      return null;
    }
    const sign = kind === "hip" ? -1 : 1;
    const sideShift = jointKey.indexOf("right") === 0 ? 0.5 : 0;
    const count = Number.isInteger(points) && points >= 2 ? points : 41;
    const band = [];
    const toRad = Math.PI / 180;

    for (let i = 0; i < count; i += 1) {
      const p = i / (count - 1);
      const reference = sampleReference(kind, p + sideShift);
      const mean = sign * reference.mean * toRad;
      const deviation = reference.sd * toRad;
      band.push({
        p,
        lo: mean - deviation,
        hi: mean + deviation
      });
    }

    return band;
  }

  function createState(modelId, presetId) {
    const model = getModel(modelId) || MODELS.m4;
    const preset = normalizePreset(presetId);
    const curveSets = {
      forward: referenceCurves,
      harmonic: harmonicCurves,
      dsp_hl: dspHighLiftCurves,
      mark_time: markTimeCurves,
      stand: standCurves
    };

    return {
      model: model.id,
      preset,
      duration: 4.0,
      loop: true,
      thighLength: DEFAULT_THIGH_LENGTH,
      shankLength: DEFAULT_SHANK_LENGTH,
      curves: (curveSets[preset] || referenceCurves)(model)
    };
  }

  function cloneState(state) {
    if (Array.isArray(state)) {
      return state.map(cloneState);
    }
    if (state && typeof state === "object") {
      const copy = {};
      Object.keys(state).forEach((key) => {
        copy[key] = cloneState(state[key]);
      });
      return copy;
    }
    return state;
  }

  function prepareCurve(points) {
    if (!Array.isArray(points) || points.length === 0) {
      return null;
    }

    const valid = [];
    let sorted = true;
    let previous = -Infinity;

    for (let i = 0; i < points.length; i += 1) {
      const point = points[i];
      if (!point || !Number.isFinite(point.p) || !Number.isFinite(point.v)) {
        continue;
      }
      if (point.p < previous) {
        sorted = false;
      }
      previous = point.p;
      valid.push(point);
    }

    if (valid.length === 0) {
      return null;
    }
    if (!sorted) {
      valid.sort((a, b) => a.p - b.p);
    }

    const xs = [];
    const ys = [];
    for (let i = 0; i < valid.length; i += 1) {
      if (xs.length > 0 && valid[i].p <= xs[xs.length - 1]) {
        continue;
      }
      xs.push(valid[i].p);
      ys.push(valid[i].v);
    }

    return { xs, ys };
  }

  function endpointSlope(h0, h1, delta0, delta1) {
    let slope = ((2 * h0 + h1) * delta0 - h0 * delta1) / (h0 + h1);
    if (slope * delta0 <= 0) {
      slope = 0;
    } else if (delta0 * delta1 < 0 && Math.abs(slope) > 3 * Math.abs(delta0)) {
      slope = 3 * delta0;
    }
    return slope;
  }

  function pchipSlopes(xs, ys) {
    const n = xs.length;
    const slopes = new Array(n);
    if (n < 2) {
      return slopes;
    }

    const h = new Array(n - 1);
    const delta = new Array(n - 1);
    for (let i = 0; i < n - 1; i += 1) {
      h[i] = xs[i + 1] - xs[i];
      delta[i] = (ys[i + 1] - ys[i]) / h[i];
    }

    if (n === 2) {
      slopes[0] = delta[0];
      slopes[1] = delta[0];
      return slopes;
    }

    for (let i = 1; i < n - 1; i += 1) {
      const left = delta[i - 1];
      const right = delta[i];
      if (left * right <= 0) {
        slopes[i] = 0;
      } else {
        const w1 = 2 * h[i] + h[i - 1];
        const w2 = h[i] + 2 * h[i - 1];
        slopes[i] = (w1 + w2) / (w1 / left + w2 / right);
      }
    }

    slopes[0] = endpointSlope(h[0], h[1], delta[0], delta[1]);
    slopes[n - 1] = endpointSlope(h[n - 2], h[n - 3], delta[n - 2], delta[n - 3]);
    return slopes;
  }

  function evaluateCurve(points, p) {
    const prepared = prepareCurve(points);
    if (!prepared) {
      return 0;
    }

    const xs = prepared.xs;
    const ys = prepared.ys;
    if (xs.length === 1) {
      return ys[0];
    }

    const phase = Number.isFinite(p) ? p : 0;
    if (phase <= xs[0]) {
      return ys[0];
    }
    if (phase >= xs[xs.length - 1]) {
      return ys[ys.length - 1];
    }

    let lo = 0;
    let hi = xs.length - 1;
    while (hi - lo > 1) {
      const mid = (lo + hi) >> 1;
      if (xs[mid] <= phase) {
        lo = mid;
      } else {
        hi = mid;
      }
    }

    if (Math.abs(phase - xs[lo]) < 1e-12) {
      return ys[lo];
    }
    if (Math.abs(phase - xs[hi]) < 1e-12) {
      return ys[hi];
    }

    const h = xs[hi] - xs[lo];
    const t = (phase - xs[lo]) / h;
    const t2 = t * t;
    const t3 = t2 * t;
    const slopes = pchipSlopes(xs, ys);
    const value =
      (2 * t3 - 3 * t2 + 1) * ys[lo] +
      (t3 - 2 * t2 + t) * h * slopes[lo] +
      (-2 * t3 + 3 * t2) * ys[hi] +
      (t3 - t2) * h * slopes[hi];
    const low = Math.min(ys[lo], ys[hi]);
    const high = Math.max(ys[lo], ys[hi]);

    if (value < low) {
      return low;
    }
    if (value > high) {
      return high;
    }
    return value;
  }

  function evaluateState(state, model, phase) {
    const resolved = effectiveModel(state, model);
    const curves = state && state.curves && typeof state.curves === "object" ? state.curves : {};
    const p = Number.isFinite(phase) ? Math.min(1, Math.max(0, phase)) : 0;
    const values = {};

    resolved.joints.forEach((joint) => {
      values[joint.key] = Array.isArray(curves[joint.key])
        ? evaluateCurve(curves[joint.key], p)
        : joint.defaultValue;
    });

    return values;
  }

  function shiftCurve(points, offset) {
    if (!Array.isArray(points)) {
      return [];
    }

    const shift = Number.isFinite(offset) ? offset : 0;

    return points.map((point) => {
      const shiftedPhase = (((point.p + shift) % 1) + 1) % 1;
      return {
        p: point.p,
        v: evaluateCurve(points, shiftedPhase)
      };
    });
  }

  function resample(state, model, frequency, options) {
    const resolved = effectiveModel(state, model);
    const opts = options && typeof options === "object" ? options : {};
    const rawFrequency = Number(frequency);
    const freq = Number.isFinite(rawFrequency) && rawFrequency > 0 ? rawFrequency : 1;
    const rawDuration = opts.duration !== undefined ? Number(opts.duration) : Number(state && state.duration);
    const duration = Number.isFinite(rawDuration) && rawDuration > 0 ? rawDuration : 0;
    const loop = typeof opts.loop === "boolean" ? opts.loop : Boolean(state && state.loop);
    const phases = [];
    const times = [];
    let sampleCount;

    if (loop) {
      sampleCount = Math.max(2, Math.round(duration * freq));
      for (let k = 0; k < sampleCount; k += 1) {
        phases.push(k / sampleCount);
        times.push(k / freq);
      }
    } else {
      sampleCount = Math.max(2, Math.round(duration * freq) + 1);
      for (let k = 0; k < sampleCount; k += 1) {
        phases.push(k / (sampleCount - 1));
        times.push((duration * k) / (sampleCount - 1));
      }
    }

    const rows = new Array(sampleCount);
    for (let k = 0; k < sampleCount; k += 1) {
      const values = evaluateState(state, resolved, phases[k]);
      rows[k] = resolved.joints.map((joint) => values[joint.key]);
    }

    return {
      frequency: freq,
      duration,
      actualDuration: loop ? sampleCount / freq : duration,
      loop,
      sampleCount,
      times,
      phases,
      rows
    };
  }

  function formatFixed(value) {
    const number = Number(value);
    if (!Number.isFinite(number)) {
      return "NaN";
    }
    const normalized = Math.abs(number) < 5e-7 ? 0 : number;
    return normalized.toFixed(6);
  }

  function buildCSV(state, model, frequency, options) {
    const resolved = effectiveModel(state, model);
    const data = resample(state, resolved, frequency, options);
    const header = ["time_s"].concat(resolved.joints.map((joint) => joint.name)).join(",");
    const lines = [header];

    for (let i = 0; i < data.sampleCount; i += 1) {
      const row = [formatFixed(data.times[i])];
      for (let j = 0; j < resolved.joints.length; j += 1) {
        row.push(formatFixed(data.rows[i][j]));
      }
      lines.push(row.join(","));
    }

    return lines.join("\n");
  }

  function buildJSON(state, model, frequency, options) {
    const resolved = effectiveModel(state, model);
    const legGeometry = getLegGeometry(resolved, state && state.thighLength, state && state.shankLength);
    const data = resample(state, resolved, frequency, options);
    const payload = {
      format: "fourier-grx-gait",
      version: VERSION,
      model: {
        id: resolved.id,
        name: resolved.name
      },
      frequency_hz: data.frequency,
      duration_s: data.duration,
      actual_duration_s: data.actualDuration,
      loop: data.loop,
      sample_count: data.sampleCount,
      leg_length_m: legGeometry.total,
      leg_segments_m: {
        thigh: legGeometry.thigh,
        shank: legGeometry.shank,
        foot: legGeometry.foot
      },
      units: {
        rotary: "rad"
      },
      joints: resolved.joints.map((joint) => ({
        key: joint.key,
        name: joint.name,
        label: joint.label,
        kind: joint.kind,
        unit: joint.unit,
        min: joint.min,
        max: joint.max
      })),
      samples: data.rows.map((row, index) => {
        const positions = {};
        resolved.joints.forEach((joint, jointIndex) => {
          positions[joint.key] = row[jointIndex];
        });
        return {
          time_s: data.times[index],
          phase: data.phases[index],
          positions
        };
      })
    };

    return JSON.stringify(payload, null, 2);
  }

  function validateState(state, model, frequency) {
    const errors = [];
    const warnings = [];
    let sampleCount = 0;

    if (!state || typeof state !== "object" || Array.isArray(state)) {
      errors.push("状态数据缺失");
      return { errors, warnings, sampleCount };
    }

    const stateModel = getModel(state.model);
    if (!stateModel) {
      errors.push(state.model ? `未知模型: ${state.model}` : "缺少模型");
    }

    let resolved = resolveModel(model);
    if (!resolved) {
      resolved = stateModel;
      if (model !== undefined && model !== null) {
        errors.push("模型参数无效");
      }
    }

    const duration = Number(state.duration);
    const durationValid = Number.isFinite(duration) && duration > 0;
    if (!durationValid) {
      errors.push("时长无效");
    }

    const freq = Number(frequency);
    const frequencyValid = Number.isFinite(freq) && freq > 0;
    if (!frequencyValid) {
      errors.push("频率无效");
    }

    const hasThigh = state.thighLength !== undefined && state.thighLength !== null;
    const hasShank = state.shankLength !== undefined && state.shankLength !== null;
    if (!hasThigh || !hasShank) {
      errors.push("缺少大腿/小腿长度");
    } else {
      const thigh = Number(state.thighLength);
      const shank = Number(state.shankLength);
      if (
        !Number.isFinite(thigh) ||
        !Number.isFinite(shank) ||
        thigh < LEG_SEGMENT_MIN || thigh > LEG_SEGMENT_MAX ||
        shank < LEG_SEGMENT_MIN || shank > LEG_SEGMENT_MAX
      ) {
        errors.push(`大腿/小腿长度无效: ${LEG_SEGMENT_MIN}–${LEG_SEGMENT_MAX} m`);
      }
    }

    if (durationValid && frequencyValid) {
      const loop = Boolean(state.loop);
      const frames = Math.round(duration * freq);
      sampleCount = loop ? Math.max(2, frames) : Math.max(2, frames + 1);
      if (sampleCount > 200000) {
        errors.push(`采样点数超过 200000: ${sampleCount}`);
      }
    }

    if (!resolved) {
      return { errors, warnings, sampleCount };
    }

    const curves = state.curves && typeof state.curves === "object" ? state.curves : {};

    resolved.joints.forEach((joint) => {
      const points = curves[joint.key];
      if (!Array.isArray(points)) {
        errors.push(`缺少曲线: ${joint.key}`);
        return;
      }
      if (points.length < 2) {
        errors.push(`曲线 ${joint.key} 的控制点少于 2 个`);
        return;
      }

      let previous = -Infinity;
      for (let i = 0; i < points.length; i += 1) {
        const point = points[i];
        const phase = point && typeof point === "object" ? point.p : undefined;
        const value = point && typeof point === "object" ? point.v : undefined;

        if (!Number.isFinite(phase) || !Number.isFinite(value)) {
          errors.push(`曲线 ${joint.key} 第 ${i + 1} 个控制点数值无效`);
          continue;
        }
        if (phase < 0 || phase > 1) {
          errors.push(`曲线 ${joint.key} 第 ${i + 1} 个控制点相位超出 [0, 1]`);
        }
        if (phase <= previous) {
          errors.push(`曲线 ${joint.key} 的控制点未按相位排序 (第 ${i + 1} 个)`);
        }
        previous = phase;
        if (value < joint.min || value > joint.max) {
          errors.push(
            `曲线 ${joint.key} 第 ${i + 1} 个控制点数值 ${value} 超出范围 [${joint.min}, ${joint.max}]`
          );
        }
      }

      if (state.loop) {
        const first = points[0];
        const last = points[points.length - 1];
        if (
          first &&
          last &&
          Number.isFinite(first.v) &&
          Number.isFinite(last.v) &&
          Math.abs(first.v - last.v) > 1e-6
        ) {
          warnings.push(
            `曲线 ${joint.key} 首尾值相差 ${Math.abs(first.v - last.v).toFixed(6)}，循环接缝不连续`
          );
        }
      }
    });

    return { errors, warnings, sampleCount };
  }

  function computePose(model, values, thighLength, shankLength) {
    const resolved = resolveModel(model) || MODELS.m4;
    const legGeometry = getLegGeometry(resolved, thighLength, shankLength);
    const input = values && typeof values === "object" ? values : {};

    function readValue(key) {
      const value = Number(input[key]);
      return Number.isFinite(value) ? value : 0;
    }

    function leg(side) {
      const hipValue = readValue(`${side}_hip`);
      const kneeValue = readValue(`${side}_knee`);
      // Positive SDK hip moves the leg backward, positive knee bends the shank backward.
      const thighAngle = -hipValue;
      const shankAngle = -(hipValue + kneeValue);
      // Both legs share one side-view hip pivot, matching the exoskeleton linkage.
      const hip = { x: 0, z: 0 };
      const knee = {
        x: hip.x + legGeometry.thigh * Math.sin(thighAngle),
        z: hip.z - legGeometry.thigh * Math.cos(thighAngle)
      };
      const ankle = {
        x: knee.x + legGeometry.shank * Math.sin(shankAngle),
        z: knee.z - legGeometry.shank * Math.cos(shankAngle)
      };
      const foot = {
        x: ankle.x + legGeometry.foot,
        z: ankle.z
      };

      return { hip, knee, ankle, foot };
    }

    return {
      left: leg("left"),
      right: leg("right"),
      groundZ: -legGeometry.total,
      totalLegLength: legGeometry.total,
      thighLength: legGeometry.thigh,
      shankLength: legGeometry.shank,
      footLength: legGeometry.foot
    };
  }

  global.GaitCore = {
    VERSION,
    DEFAULT_THIGH_LENGTH,
    DEFAULT_SHANK_LENGTH,
    LEG_SEGMENT_MIN,
    LEG_SEGMENT_MAX,
    MODELS,
    modelList,
    getModel,
    getLegGeometry,
    presetList,
    createState,
    cloneState,
    getJoint,
    evaluateCurve,
    evaluateState,
    shiftCurve,
    resample,
    buildCSV,
    buildJSON,
    validateState,
    computePose,
    referenceBand
  };
})(typeof window !== "undefined" ? window : globalThis);
