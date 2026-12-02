(function () {
  "use strict";

  const DARK = {
    leftHip: "#5b8cff",
    leftKnee: "#22d3ee",
    rightHip: "#f59e0b",
    rightKnee: "#fb7185",
    bgTop: "#0b1220",
    bgBottom: "#080b13",
    grid: "rgba(148, 163, 184, 0.085)",
    gridStrong: "rgba(148, 163, 184, 0.17)",
    groundLine: "rgba(148, 163, 184, 0.62)",
    groundTop: "#1e293b",
    groundBottom: "#070b12",
    groundAccent: "rgba(139, 92, 246, 0.18)",
    hatch: "rgba(148, 163, 184, 0.07)",
    torsoTop: "#243247",
    torsoBottom: "#121a28",
    outline: "rgba(148, 163, 184, 0.42)",
    pack: "#182234",
    packLine: "rgba(148, 163, 184, 0.32)",
    pelvis: "#334155",
    pelvisLine: "rgba(148, 163, 184, 0.5)",
    hipConnector: "rgba(148, 163, 184, 0.36)",
    hipJoint: "#a78bfa",
    headFill: "#1a2436",
    headStroke: "rgba(196, 181, 253, 0.55)",
    spine: "rgba(148, 163, 184, 0.55)",
    hudBg: "rgba(15, 23, 42, 0.82)",
    hudLine: "rgba(148, 163, 184, 0.2)",
    text: "#e2e8f0",
    textDim: "#94a3b8",
    accent: "rgba(139, 92, 246, 0.55)",
    jointFill: "#0a1020",
    legShadow: "rgba(2, 6, 23, 0.55)",
    contactShadow: "rgba(0, 0, 0, 0.32)"
  };

  const LIGHT = {
    leftHip: "#2563eb",
    leftKnee: "#0891b2",
    rightHip: "#d97706",
    rightKnee: "#e11d48",
    bgTop: "#f8fafc",
    bgBottom: "#eef2f7",
    grid: "rgba(15, 23, 42, 0.07)",
    gridStrong: "rgba(15, 23, 42, 0.13)",
    groundLine: "rgba(15, 23, 42, 0.45)",
    groundTop: "#e2e8f0",
    groundBottom: "#f8fafc",
    groundAccent: "rgba(109, 40, 217, 0.14)",
    hatch: "rgba(15, 23, 42, 0.06)",
    torsoTop: "#ffffff",
    torsoBottom: "#e2e8f0",
    outline: "rgba(15, 23, 42, 0.35)",
    pack: "#f1f5f9",
    packLine: "rgba(15, 23, 42, 0.2)",
    pelvis: "#dbe3ee",
    pelvisLine: "rgba(15, 23, 42, 0.3)",
    hipConnector: "rgba(15, 23, 42, 0.22)",
    hipJoint: "#6d28d9",
    headFill: "#ffffff",
    headStroke: "rgba(109, 40, 217, 0.55)",
    spine: "rgba(15, 23, 42, 0.48)",
    hudBg: "rgba(255, 255, 255, 0.9)",
    hudLine: "rgba(15, 23, 42, 0.14)",
    text: "#182133",
    textDim: "#536178",
    accent: "rgba(109, 40, 217, 0.45)",
    jointFill: "#ffffff",
    legShadow: "rgba(15, 23, 42, 0.1)",
    contactShadow: "rgba(15, 23, 42, 0.12)"
  };

  const PALETTES = {
    dark: DARK,
    light: LIGHT
  };

  const FONT_STACK = "system-ui, -apple-system, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif";
  const MONO_STACK = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace";

  function clamp(value, min, max) {
    return Math.min(max, Math.max(min, value));
  }

  function getDevicePixelRatio() {
    const value = Number(window.devicePixelRatio);
    return Number.isFinite(value) && value > 0 ? value : 1;
  }

  function niceStep(raw) {
    const steps = [0.02, 0.05, 0.1, 0.2, 0.25, 0.5, 1, 2, 5, 10];
    for (let i = 0; i < steps.length; i += 1) {
      if (steps[i] >= raw) {
        return steps[i];
      }
    }
    return 20;
  }

  function roundRectPath(ctx, x, y, width, height, radius) {
    const r = Math.max(0, Math.min(radius, Math.abs(width) / 2, Math.abs(height) / 2));
    const x0 = Math.min(x, x + width);
    const y0 = Math.min(y, y + height);
    const x1 = x0 + Math.abs(width);
    const y1 = y0 + Math.abs(height);
    ctx.beginPath();
    ctx.moveTo(x0 + r, y0);
    ctx.lineTo(x1 - r, y0);
    ctx.quadraticCurveTo(x1, y0, x1, y0 + r);
    ctx.lineTo(x1, y1 - r);
    ctx.quadraticCurveTo(x1, y1, x1 - r, y1);
    ctx.lineTo(x0 + r, y1);
    ctx.quadraticCurveTo(x0, y1, x0, y1 - r);
    ctx.lineTo(x0, y0 + r);
    ctx.quadraticCurveTo(x0, y0, x0 + r, y0);
    ctx.closePath();
  }

  function screenX(view, x) {
    return view.originX + x * view.scale;
  }

  function screenY(view, z) {
    return view.groundY - (z - view.groundZ) * view.scale;
  }

  function drawJointMarker(ctx, x, y, radius, color, palette) {
    ctx.beginPath();
    ctx.arc(x, y, radius, 0, Math.PI * 2);
    ctx.fillStyle = palette.jointFill;
    ctx.fill();
    ctx.lineWidth = 2;
    ctx.strokeStyle = color;
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(x, y, Math.max(1.2, radius * 0.36), 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
  }

  class GaitAnimation {
    constructor(options) {
      const opts = options || {};
      if (!opts.canvas || typeof opts.canvas.getContext !== "function") {
        throw new TypeError("GaitAnimation: canvas is required");
      }
      this.canvas = opts.canvas;
      this.ctx = opts.canvas.getContext("2d");
      this.model = opts.model || null;
      this.mode = opts.mode === "grounded" ? "grounded" : "floating";
      this.theme = opts.theme === "light" ? "light" : "dark";
      this.palette = PALETTES[this.theme];
      this.dpr = 1;
      this.width = 0;
      this.height = 0;
      this.resize();
    }

    setModel(model) {
      this.model = model || null;
    }

    setTheme(theme) {
      const next = theme === "light" ? "light" : "dark";
      if (next === this.theme && this.palette) {
        return;
      }
      this.theme = next;
      this.palette = PALETTES[next];
    }

    resize() {
      const canvas = this.canvas;
      const dpr = getDevicePixelRatio();
      let cssWidth = canvas.clientWidth;
      let cssHeight = canvas.clientHeight;

      if ((!cssWidth || !cssHeight) && typeof canvas.getBoundingClientRect === "function") {
        const rect = canvas.getBoundingClientRect();
        cssWidth = cssWidth || rect.width;
        cssHeight = cssHeight || rect.height;
      }
      if ((!cssWidth || !cssHeight) && canvas.width && canvas.height) {
        const previousDpr = this.dpr || dpr;
        cssWidth = cssWidth || canvas.width / previousDpr;
        cssHeight = cssHeight || canvas.height / previousDpr;
      }

      this.dpr = dpr;
      this.width = Math.max(0, Math.round(cssWidth || 0));
      this.height = Math.max(0, Math.round(cssHeight || 0));
      const pixelWidth = Math.max(1, Math.round(this.width * dpr));
      const pixelHeight = Math.max(1, Math.round(this.height * dpr));
      if (canvas.width !== pixelWidth) {
        canvas.width = pixelWidth;
      }
      if (canvas.height !== pixelHeight) {
        canvas.height = pixelHeight;
      }
      return {
        width: this.width,
        height: this.height,
        pixelWidth: pixelWidth,
        pixelHeight: pixelHeight,
        dpr: dpr
      };
    }

    render(state, phase) {
      const ctx = this.ctx;
      if (!ctx) {
        return;
      }
      this._ensureSize();
      if (!this.width || !this.height) {
        return;
      }

      // Draw in CSS pixels; the DPR transform scales strokes and fonts to device pixels.
      ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
      ctx.clearRect(0, 0, this.width, this.height);
      this._drawBackground(ctx, this.width, this.height);

      const model = this.model;
      const core = window.GaitCore;
      if (!model || !model.geometry || !Array.isArray(model.joints)) {
        this._drawMessage(ctx, this.width, this.height, "模型未加载");
        return;
      }
      if (!core || typeof core.evaluateState !== "function" || typeof core.computePose !== "function") {
        this._drawMessage(ctx, this.width, this.height, "动画引擎未就绪");
        return;
      }
      if (!state || !state.curves) {
        this._drawMessage(ctx, this.width, this.height, "暂无步态数据");
        return;
      }

      const normalizedPhase = clamp(Number(phase) || 0, 0, 1);
      let pose;
      try {
        const values = core.evaluateState(state, model, normalizedPhase);
        pose = core.computePose(model, values, state.thighLength, state.shankLength);
        if (this.mode === "grounded") {
          pose = this._makeGroundedPose(pose);
        }
      } catch (error) {
        if (window.console && typeof window.console.error === "function") {
          window.console.error("GaitAnimation: pose computation failed", error);
        }
        this._drawMessage(ctx, this.width, this.height, "动画渲染失败");
        return;
      }
      if (!this._isFinitePose(pose)) {
        this._drawMessage(ctx, this.width, this.height, "姿态数据无效");
        return;
      }

      const duration = Number(state.duration);
      this._drawScene(ctx, normalizedPhase, pose, Number.isFinite(duration) && duration > 0 ? duration : 0);
    }

    _ensureSize() {
      const dpr = getDevicePixelRatio();
      const width = this.canvas.clientWidth;
      const height = this.canvas.clientHeight;
      if (!width || !height) {
        if (!this.width || !this.height) {
          this.resize();
        }
        return;
      }
      if (width !== this.width || height !== this.height || Math.abs(dpr - this.dpr) > 1e-3) {
        this.resize();
      }
    }

    _isFinitePose(pose) {
      if (!pose || !pose.left || !pose.right) {
        return false;
      }
      const sides = [pose.left, pose.right];
      const points = ["hip", "knee", "ankle", "foot"];
      for (let i = 0; i < sides.length; i += 1) {
        for (let j = 0; j < points.length; j += 1) {
          const point = sides[i][points[j]];
          if (!point || !Number.isFinite(point.x) || !Number.isFinite(point.z)) {
            return false;
          }
        }
      }
      return Number.isFinite(pose.groundZ);
    }

    _makeGroundedPose(pose) {
      const rootHeight = Math.max(0, -Math.min(pose.left.foot.z, pose.right.foot.z));
      const shift = function (leg) {
        return {
          hip: { x: leg.hip.x, z: leg.hip.z + rootHeight },
          knee: { x: leg.knee.x, z: leg.knee.z + rootHeight },
          ankle: { x: leg.ankle.x, z: leg.ankle.z + rootHeight },
          foot: { x: leg.foot.x, z: leg.foot.z + rootHeight }
        };
      };

      return Object.assign({}, pose, {
        left: shift(pose.left),
        right: shift(pose.right),
        groundZ: 0,
        rootHeight: rootHeight,
        hipZ: rootHeight
      });
    }

    _colors() {
      const joints = this.model && Array.isArray(this.model.joints) ? this.model.joints : [];
      const find = function (key, fallback) {
        for (let i = 0; i < joints.length; i += 1) {
          if (joints[i] && joints[i].key === key) {
            return joints[i].color || fallback;
          }
        }
        return fallback;
      };
      return {
        left: {
          hip: find("left_hip", this.palette.leftHip),
          knee: find("left_knee", this.palette.leftKnee)
        },
        right: {
          hip: find("right_hip", this.palette.rightHip),
          knee: find("right_knee", this.palette.rightKnee)
        }
      };
    }

    _layout(pose) {
      const geometry = this.model.geometry;
      const width = this.width;
      const height = this.height;
      const nominalLegLength = geometry.thigh + geometry.shank;
      const totalLegLength = Number.isFinite(pose.totalLegLength) ? pose.totalLegLength : nominalLegLength;
      const footLength = Number.isFinite(pose.footLength)
        ? Math.max(0, pose.footLength)
        : Math.max(0, geometry.foot);
      // Keep the torso/head proportions fixed to the model; changing leg length
      // should change the leg-to-body ratio rather than scaling the whole figure.
      const pelvisWidth = Math.max(0.14, nominalLegLength * 0.2, (geometry.legOffset || 0) * 1.6);
      const pelvisHeight = Math.max(0.1, nominalLegLength * 0.14);
      const torsoHeight = Math.max(0.22, nominalLegLength * 0.42);
      const headRadius = Math.max(0.032, nominalLegLength * 0.052);

      const padX = clamp(width * 0.05, 14, 42);
      const padTop = clamp(height * 0.1, 26, 52);
      const padBottom = clamp(height * 0.1, 20, 42);
      const grounded = this.mode === "grounded";
      const groundZ = grounded ? 0 : (Number.isFinite(pose.groundZ) ? pose.groundZ : -totalLegLength);
      const bodyTop = pelvisHeight + torsoHeight + headRadius * 2;
      const maxRootHeight = grounded ? totalLegLength * 1.05 + 0.02 : 0;
      const worldTop = maxRootHeight + bodyTop;
      const halfWidth = totalLegLength * 1.12 + footLength + 0.08;
      const usableWidth = Math.max(1, width - padX * 2);
      const usableHeight = Math.max(1, height - padTop - padBottom);
      const scale = Math.min(
        usableWidth / Math.max(0.001, halfWidth * 2),
        usableHeight / Math.max(0.001, worldTop - groundZ)
      );

      return {
        width: width,
        height: height,
        padX: padX,
        padTop: padTop,
        padBottom: padBottom,
        scale: scale,
        originX: width / 2,
        groundY: height - padBottom,
        groundZ: groundZ,
        worldTop: worldTop,
        halfWidth: halfWidth,
        totalLegLength: totalLegLength,
        footLength: footLength,
        pelvisWidth: pelvisWidth,
        pelvisHeight: pelvisHeight,
        torsoHeight: torsoHeight,
        headRadius: headRadius
      };
    }

    _drawScene(ctx, phase, pose, duration) {
      const view = this._layout(pose);
      const colors = this._colors();
      this._drawGrid(ctx, view);
      this._drawGround(ctx, view);
      this._drawContactShadow(ctx, view, pose);
      this._drawBody(ctx, view, pose);
      this._drawLeg(ctx, view, pose.left, colors.left, this.theme === "light" ? 0.72 : 0.6);
      this._drawLeg(ctx, view, pose.right, colors.right, 0.95);
      this._drawHipJoint(ctx, view, pose);
      const hudRect = this._drawHud(ctx, view, phase, duration, pose);
      this._drawLegend(ctx, view, hudRect, colors);
    }

    _drawBackground(ctx, width, height) {
      const gradient = ctx.createLinearGradient(0, 0, 0, height);
      gradient.addColorStop(0, this.palette.bgTop);
      gradient.addColorStop(1, this.palette.bgBottom);
      ctx.fillStyle = gradient;
      ctx.fillRect(0, 0, width, height);
    }

    _drawGrid(ctx, view) {
      // Keep roughly 46 CSS px between grid lines.
      const step = niceStep(46 / Math.max(view.scale, 1e-6));
      const spacing = step * view.scale;
      ctx.save();
      ctx.lineWidth = 1;
      ctx.strokeStyle = this.palette.grid;
      ctx.beginPath();

      const firstColumn = Math.ceil((0 - view.originX) / spacing);
      const lastColumn = Math.floor((view.width - view.originX) / spacing);
      for (let i = firstColumn; i <= lastColumn; i += 1) {
        const x = Math.round(view.originX + i * spacing) + 0.5;
        ctx.moveTo(x, 0);
        ctx.lineTo(x, view.height);
      }

      const rows = Math.ceil(view.groundY / spacing);
      for (let i = 1; i <= rows; i += 1) {
        const y = Math.round(view.groundY - i * spacing) + 0.5;
        if (y < 0) {
          break;
        }
        ctx.moveTo(0, y);
        ctx.lineTo(view.width, y);
      }
      ctx.stroke();

      ctx.strokeStyle = this.palette.gridStrong;
      ctx.beginPath();
      const centerX = Math.round(view.originX) + 0.5;
      ctx.moveTo(centerX, 0);
      ctx.lineTo(centerX, view.height);
      ctx.stroke();
      ctx.restore();
    }

    _drawGround(ctx, view) {
      const groundY = Math.round(view.groundY) + 0.5;
      ctx.save();

      const fill = ctx.createLinearGradient(0, groundY, 0, view.height);
      fill.addColorStop(0, this.palette.groundTop);
      fill.addColorStop(1, this.palette.groundBottom);
      ctx.fillStyle = fill;
      ctx.fillRect(0, groundY, view.width, view.height - groundY);

      ctx.strokeStyle = this.palette.hatch;
      ctx.lineWidth = 1;
      ctx.beginPath();
      for (let x = -24; x < view.width + 24; x += 22) {
        ctx.moveTo(x + 10, groundY + 5);
        ctx.lineTo(x - 4, groundY + 19);
      }
      ctx.stroke();

      ctx.strokeStyle = this.palette.groundAccent;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(0, groundY);
      ctx.lineTo(view.width, groundY);
      ctx.stroke();

      ctx.strokeStyle = this.palette.groundLine;
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(0, groundY);
      ctx.lineTo(view.width, groundY);
      ctx.stroke();
      ctx.restore();
    }

    _drawContactShadow(ctx, view, pose) {
      const sides = [pose.left, pose.right];
      ctx.save();
      ctx.fillStyle = this.palette.contactShadow;
      for (let i = 0; i < sides.length; i += 1) {
        const centerWorldX = (sides[i].ankle.x + sides[i].foot.x) / 2;
        const radiusX = Math.max(7, view.footLength * view.scale * 0.55);
        const radiusY = Math.max(2.5, view.scale * 0.01);
        ctx.beginPath();
        ctx.ellipse(screenX(view, centerWorldX), view.groundY + 3, radiusX, radiusY, 0, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }

    _drawBody(ctx, view, pose) {
      const hipZ = Number.isFinite(pose && pose.hipZ) ? pose.hipZ : 0;
      const hipX = screenX(view, 0);
      const hipY = screenY(view, hipZ);
      const pelvisTopZ = hipZ + view.pelvisHeight;
      const pelvisBottomZ = hipZ + view.pelvisHeight * 0.38;
      const headCenterZ = hipZ + view.pelvisHeight + view.torsoHeight + view.headRadius;
      const headBottomZ = headCenterZ - view.headRadius;
      const headRadiusPx = Math.max(4, view.headRadius * view.scale);

      ctx.save();
      ctx.lineJoin = "round";
      ctx.lineCap = "round";

      ctx.strokeStyle = this.palette.spine;
      ctx.lineWidth = clamp(view.scale * 0.018, 3, 6);
      ctx.beginPath();
      ctx.moveTo(hipX, screenY(view, pelvisTopZ));
      ctx.lineTo(hipX, screenY(view, headBottomZ));
      ctx.stroke();

      ctx.beginPath();
      ctx.arc(hipX, screenY(view, headCenterZ), headRadiusPx, 0, Math.PI * 2);
      ctx.fillStyle = this.palette.headFill;
      ctx.fill();
      ctx.strokeStyle = this.palette.headStroke;
      ctx.lineWidth = clamp(view.scale * 0.012, 1.5, 3);
      ctx.stroke();

      const pelvisX = screenX(view, -view.pelvisWidth / 2);
      const pelvisY = screenY(view, pelvisTopZ);
      const pelvisW = view.pelvisWidth * view.scale;
      const pelvisH = (pelvisTopZ - pelvisBottomZ) * view.scale;
      roundRectPath(ctx, pelvisX, pelvisY, pelvisW, pelvisH, Math.min(6, pelvisH / 2));
      ctx.fillStyle = this.palette.pelvis;
      ctx.fill();
      ctx.strokeStyle = this.palette.pelvisLine;
      ctx.lineWidth = 1.3;
      ctx.stroke();

      ctx.strokeStyle = this.palette.hipConnector;
      ctx.lineWidth = clamp(view.scale * 0.02, 3, 7);
      ctx.beginPath();
      ctx.moveTo(hipX, screenY(view, pelvisBottomZ));
      ctx.lineTo(hipX, hipY);
      ctx.stroke();

      const bracketHalf = Math.max(0.02, view.pelvisWidth * 0.16);
      ctx.strokeStyle = this.palette.hipConnector;
      ctx.lineWidth = clamp(view.scale * 0.014, 2.5, 5);
      ctx.beginPath();
      ctx.moveTo(screenX(view, -bracketHalf), hipY);
      ctx.lineTo(screenX(view, bracketHalf), hipY);
      ctx.stroke();

      ctx.restore();
    }

    _drawHipJoint(ctx, view, pose) {
      const hipZ = Number.isFinite(pose && pose.hipZ) ? pose.hipZ : 0;
      const x = screenX(view, 0);
      const y = screenY(view, hipZ);
      const radius = clamp(view.scale * 0.021, 4, 9);
      drawJointMarker(ctx, x, y, radius, this.palette.hipJoint, this.palette);
    }

    _drawLeg(ctx, view, points, colors, alpha) {
      const hip = { x: screenX(view, points.hip.x), y: screenY(view, points.hip.z) };
      const knee = { x: screenX(view, points.knee.x), y: screenY(view, points.knee.z) };
      const ankle = { x: screenX(view, points.ankle.x), y: screenY(view, points.ankle.z) };
      const toe = { x: screenX(view, points.foot.x), y: screenY(view, points.foot.z) };

      const thighWidth = clamp(view.scale * 0.022, 4, 9);
      const shankWidth = clamp(view.scale * 0.018, 3.5, 8);
      const footWidth = clamp(view.scale * 0.016, 3, 7);
      const segments = [
        { from: hip, to: knee, width: thighWidth, color: colors.hip },
        { from: knee, to: ankle, width: shankWidth, color: colors.knee },
        { from: ankle, to: toe, width: footWidth, color: colors.knee }
      ];

      ctx.save();
      ctx.globalAlpha = alpha;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";

      ctx.strokeStyle = this.palette.legShadow;
      for (let i = 0; i < segments.length; i += 1) {
        ctx.lineWidth = segments[i].width + 3;
        ctx.beginPath();
        ctx.moveTo(segments[i].from.x, segments[i].from.y);
        ctx.lineTo(segments[i].to.x, segments[i].to.y);
        ctx.stroke();
      }

      for (let i = 0; i < segments.length; i += 1) {
        ctx.strokeStyle = segments[i].color;
        ctx.lineWidth = segments[i].width;
        ctx.beginPath();
        ctx.moveTo(segments[i].from.x, segments[i].from.y);
        ctx.lineTo(segments[i].to.x, segments[i].to.y);
        ctx.stroke();
      }

      const jointRadius = clamp(view.scale * 0.015, 2.8, 6.5);
      drawJointMarker(ctx, knee.x, knee.y, jointRadius * 0.88, colors.knee, this.palette);
      drawJointMarker(ctx, ankle.x, ankle.y, jointRadius * 0.8, colors.knee, this.palette);

      ctx.restore();
    }

    _drawHud(ctx, view, phase, duration, pose) {
      const percent = Math.round(clamp(phase, 0, 1) * 100);
      const seconds = clamp(phase, 0, 1) * duration;
      const phaseText = "相位 " + percent + "%";
      const timeText = "t = " + seconds.toFixed(2) + " s";
      const grounded = this.mode === "grounded";
      const rootText = grounded
        ? "根高 " + (pose && Number.isFinite(pose.hipZ) ? pose.hipZ.toFixed(3) : "—") + " m"
        : "";
      const x = 12;
      const y = 12;

      ctx.save();
      ctx.textAlign = "left";
      ctx.textBaseline = "top";
      ctx.font = "600 14px " + FONT_STACK;
      const phaseWidth = ctx.measureText(phaseText).width;
      ctx.font = "400 12px " + MONO_STACK;
      const timeWidth = ctx.measureText(timeText).width;
      const rootWidth = rootText ? ctx.measureText(rootText).width : 0;
      const boxWidth = Math.max(phaseWidth, timeWidth, rootWidth) + 22;
      const boxHeight = grounded ? 66 : 48;

      roundRectPath(ctx, x, y, boxWidth, boxHeight, 10);
      ctx.fillStyle = this.palette.hudBg;
      ctx.fill();
      ctx.strokeStyle = this.palette.hudLine;
      ctx.lineWidth = 1;
      ctx.stroke();

      ctx.font = "600 14px " + FONT_STACK;
      ctx.fillStyle = this.palette.text;
      ctx.fillText(phaseText, x + 11, y + 9);
      ctx.font = "400 12px " + MONO_STACK;
      ctx.fillStyle = this.palette.textDim;
      ctx.fillText(timeText, x + 11, y + 29);
      if (rootText) {
        ctx.fillText(rootText, x + 11, y + 46);
      }
      ctx.restore();

      return { x: x, y: y, width: boxWidth, height: boxHeight };
    }

    _drawLegend(ctx, view, hudRect, colors) {
      const items = [
        { label: "左腿", color: colors.left.hip },
        { label: "右腿", color: colors.right.hip }
      ];
      const padding = 12;
      const swatch = 16;
      const swatchGap = 6;
      const gap = 14;
      const boxHeight = 30;

      ctx.save();
      ctx.font = "500 12px " + FONT_STACK;
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      const itemWidths = items.map(function (item) {
        return swatch + swatchGap + ctx.measureText(item.label).width;
      });
      const boxWidth = padding * 2 + itemWidths[0] + itemWidths[1] + gap;
      let x = view.width - 12 - boxWidth;
      let y = 12;
      if (hudRect && x < hudRect.x + hudRect.width + 8) {
        y = hudRect.y + hudRect.height + 8;
      }
      x = Math.max(4, x);

      roundRectPath(ctx, x, y, boxWidth, boxHeight, 9);
      ctx.fillStyle = this.palette.hudBg;
      ctx.fill();
      ctx.strokeStyle = this.palette.hudLine;
      ctx.lineWidth = 1;
      ctx.stroke();

      let cursor = x + padding;
      const centerY = y + boxHeight / 2;
      for (let i = 0; i < items.length; i += 1) {
        const item = items[i];
        ctx.strokeStyle = item.color;
        ctx.lineWidth = 3;
        ctx.lineCap = "round";
        ctx.beginPath();
        ctx.moveTo(cursor, centerY);
        ctx.lineTo(cursor + swatch, centerY);
        ctx.stroke();
        ctx.beginPath();
        ctx.arc(cursor + swatch / 2, centerY, 3, 0, Math.PI * 2);
        ctx.fillStyle = item.color;
        ctx.fill();
        ctx.fillStyle = this.palette.text;
        ctx.fillText(item.label, cursor + swatch + swatchGap, centerY + 0.5);
        cursor += itemWidths[i] + gap;
      }
      ctx.restore();

      return { x: x, y: y, width: boxWidth, height: boxHeight };
    }

    _drawMessage(ctx, width, height, text) {
      ctx.save();
      ctx.font = "500 14px " + FONT_STACK;
      ctx.fillStyle = this.palette.textDim;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(text, width / 2, height / 2);
      ctx.restore();
    }
  }

  window.GaitAnimation = GaitAnimation;
})();
