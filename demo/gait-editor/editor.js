(function () {
  "use strict";

  const SVG_NS = "http://www.w3.org/2000/svg";
  const VIEW_WIDTH = 1000;
  const VIEW_HEIGHT = 100;
  const SAMPLE_COUNT = 200;
  const MIN_GAP = 0.002;
  const DRAG_THRESHOLD_SQ = 16;
  const POINT_HIT_RADIUS = 10;
  const POINT_RADIUS = 4;
  const SELECTED_POINT_RADIUS = 5;
  const PLAYHEAD_RADIUS = 4.5;
  const EDITOR_PALETTES = {
    dark: {
      grid: "rgba(148, 163, 184, 0.15)",
      limit: "rgba(251, 113, 133, 0.45)",
      zero: "rgba(226, 232, 240, 0.32)",
      playhead: "#f8fafc",
      pointStroke: "rgba(11, 15, 26, 0.92)",
      selectedStroke: "#f8fafc",
      curveFallback: "#8b5cf6",
      referenceFill: "rgba(167, 139, 250, 0.16)"
    },
    light: {
      grid: "rgba(15, 23, 42, 0.1)",
      limit: "rgba(220, 38, 38, 0.35)",
      zero: "rgba(15, 23, 42, 0.35)",
      playhead: "#6d28d9",
      pointStroke: "#ffffff",
      selectedStroke: "#6d28d9",
      curveFallback: "#6d28d9",
      referenceFill: "rgba(109, 40, 217, 0.12)"
    }
  };
  const LIGHT_JOINT_COLORS = {
    left_hip: "#2563eb",
    left_knee: "#0891b2",
    right_hip: "#d97706",
    right_knee: "#e11d48"
  };

  function clamp(value, min, max) {
    return Math.min(max, Math.max(min, value));
  }

  const RAD_TO_DEG = 180 / Math.PI;

  function formatNumber(value, decimals) {
    if (!Number.isFinite(value)) {
      return "—";
    }
    const places = Number.isInteger(decimals) ? decimals : 3;
    const threshold = 0.5 * Math.pow(10, -places);
    const normalized = Math.abs(value) < threshold ? 0 : value;
    return normalized.toFixed(places);
  }

  function isRotaryJoint(joint) {
    return !!joint && joint.kind === "rotary";
  }

  function formatValue(value, joint) {
    if (isRotaryJoint(joint)) {
      const degrees = value * RAD_TO_DEG;
      const normalized = Math.abs(degrees) < 0.05 ? 0 : degrees;
      return `${normalized.toFixed(1)}°`;
    }
    return `${formatNumber(value, 4)} ${joint.unit || ""}`.trim();
  }

  function formatLimit(value, joint) {
    if (isRotaryJoint(joint)) {
      return `${(value * RAD_TO_DEG).toFixed(1)}°`;
    }
    return `${formatNumber(value, 4)} ${joint.unit || ""}`.trim();
  }

  function createSvgElement(name, attributes) {
    const element = document.createElementNS(SVG_NS, name);
    if (attributes) {
      Object.keys(attributes).forEach((key) => {
        element.setAttribute(key, attributes[key]);
      });
    }
    return element;
  }

  function findPointElement(node, boundary) {
    let current = node;
    while (current && current !== boundary) {
      if (
        current.nodeType === 1 &&
        current.classList &&
        current.classList.contains("control-point")
      ) {
        return current;
      }
      current = current.parentNode;
    }
    return null;
  }

  function isPlayheadTarget(node, boundary) {
    let current = node;
    while (current && current !== boundary) {
      if (
        current.nodeType === 1 &&
        current.classList &&
        (current.classList.contains("playhead-hit") ||
          current.classList.contains("playhead-handle"))
      ) {
        return true;
      }
      current = current.parentNode;
    }
    return false;
  }

  class GaitEditor {
    constructor(options) {
      const config = options || {};
      if (!config.container || typeof config.container.appendChild !== "function") {
        throw new Error("GaitEditor: container element is required");
      }
      if (!config.model || !Array.isArray(config.model.joints)) {
        throw new Error("GaitEditor: model with joints is required");
      }

      this.container = config.container;
      this.model = config.model;
      this.state = config.state || {
        model: config.model.id,
        preset: "forward",
        duration: 4.0,
        loop: true,
        curves: {},
      };
      this.onChange = typeof config.onChange === "function" ? config.onChange : function () {};
      this.onSelect = typeof config.onSelect === "function" ? config.onSelect : function () {};
      this.onPhaseChange = typeof config.onPhaseChange === "function" ? config.onPhaseChange : function () {};

      const rootTheme = document.documentElement.getAttribute("data-theme");
      this.theme = config.theme === "light" || config.theme === "dark"
        ? config.theme
        : rootTheme === "light"
          ? "light"
          : "dark";
      this.palette = EDITOR_PALETTES[this.theme];

      this.phase = 0;
      this.selection = null;
      this.showReference = config.showReference !== false;
      this.autoView = config.autoView !== false;
      this.lanes = [];
      this.laneByKey = Object.create(null);
      this._drag = null;
      this._phaseDrag = null;
      this._boundPointerMove = this._handlePointerMove.bind(this);
      this._boundPointerUp = this._handlePointerUp.bind(this);
      this._boundPhasePointerMove = this._handlePhasePointerMove.bind(this);
      this._boundPhasePointerUp = this._handlePhasePointerUp.bind(this);
      this._boundBlur = this._handleBlur.bind(this);

      this.render();
    }

    setModel(model) {
      if (!model || !Array.isArray(model.joints)) {
        return;
      }
      this._endDrag();
      this.model = model;
      this.selection = null;
      this.render();
    }

    setTheme(theme) {
      const next = theme === "light" ? "light" : "dark";
      if (next === this.theme) {
        return;
      }
      this._endDrag();
      this.theme = next;
      this.palette = EDITOR_PALETTES[next];
      this.render();
    }

    setReferenceVisible(visible) {
      const next = visible !== false;
      if (next === this.showReference) {
        return;
      }
      this.showReference = next;
      for (const lane of this.lanes) {
        this._redrawReference(lane);
      }
    }

    setAutoView(visible) {
      const next = visible !== false;
      if (next === this.autoView) {
        return;
      }
      this._endDrag();
      this.autoView = next;
      this.render();
    }

    _jointColor(joint) {
      if (!joint) {
        return this.palette.curveFallback;
      }
      if (this.theme === "light" && LIGHT_JOINT_COLORS[joint.key]) {
        return LIGHT_JOINT_COLORS[joint.key];
      }
      return joint.color || this.palette.curveFallback;
    }

    setState(state) {
      if (!state || typeof state !== "object") {
        return;
      }
      if (state !== this.state) {
        this._endDrag();
        this.selection = null;
      }
      this.state = state;
      if (!this._isSelectionValid()) {
        this.selection = null;
      }
      this.render();
    }

    setPhase(phase) {
      const nextPhase = Number(phase);
      this.phase = Number.isFinite(nextPhase) ? clamp(nextPhase, 0, 1) : 0;
      for (const lane of this.lanes) {
        this._updatePlayhead(lane);
        this._updateCurrent(lane);
      }
    }

    render() {
      for (const lane of this.lanes) {
        if (lane.el.parentNode) {
          lane.el.parentNode.removeChild(lane.el);
        }
      }
      this.lanes = [];
      this.laneByKey = Object.create(null);

      if (!this.model || !Array.isArray(this.model.joints)) {
        return;
      }

      for (const joint of this.model.joints) {
        const record = this._createLane(joint);
        this.lanes.push(record);
        this.laneByKey[record.key] = record;
        this.container.appendChild(record.el);
        record.scale = this._svgScale(record);
        this._redrawLane(record);
      }

      if (
        this.selection &&
        (!this.laneByKey[this.selection.key] || !this._isSelectionValid())
      ) {
        this.selection = null;
      }
      this._syncSelectionClass();
      this.setPhase(this.phase);
    }

    destroy() {
      this._endDrag();
      for (const lane of this.lanes) {
        if (lane.el.parentNode) {
          lane.el.parentNode.removeChild(lane.el);
        }
      }
      this.lanes = [];
      this.laneByKey = Object.create(null);
      this.selection = null;
    }

    _createLane(joint) {
      const el = document.createElement("div");
      el.className = "lane";
      el.setAttribute("data-key", joint.key);

      const head = document.createElement("div");
      head.className = "lane-head";

      const name = document.createElement("span");
      name.className = "lane-name";
      name.textContent = joint.label || joint.key;
      name.title = joint.name || joint.key;

      const meta = document.createElement("span");
      meta.className = "lane-meta";
      meta.textContent = joint.name || joint.key;
      const displayUnit = isRotaryJoint(joint) ? "界面 ° / 导出 rad" : `单位 ${joint.unit || ""}`;
      meta.title = `${joint.name || joint.key} · ${displayUnit} [${formatLimit(
        joint.min,
        joint
      )}, ${formatLimit(joint.max, joint)}]`;

      const current = document.createElement("span");
      current.className = "lane-current";
      current.textContent = "—";

      head.appendChild(name);
      head.appendChild(meta);
      head.appendChild(current);

      const plot = document.createElement("div");
      plot.className = "lane-plot";

      const view = this._viewRange(joint);

      const svg = createSvgElement("svg", {
        viewBox: `0 0 ${VIEW_WIDTH} ${VIEW_HEIGHT}`,
        preserveAspectRatio: "none",
        class: "lane-svg",
        role: "img",
        "aria-label": `${joint.label || joint.key} ${joint.name || ""} 轨迹`,
      });

      const grid = createSvgElement("g", {
        class: "svg-grid",
        "pointer-events": "none",
      });
      const gridFractions = [0.25, 0.5, 0.75];
      for (const fraction of gridFractions) {
        const x = VIEW_WIDTH * fraction;
        const y = this._valueToY(view, view.min + (view.max - view.min) * fraction);
        grid.appendChild(
          createSvgElement("line", {
            class: "grid-line",
            x1: x,
            y1: 0,
            x2: x,
            y2: VIEW_HEIGHT,
            stroke: this.palette.grid,
            "stroke-width": 1,
            "vector-effect": "non-scaling-stroke",
          })
        );
        grid.appendChild(
          createSvgElement("line", {
            class: "grid-line",
            x1: 0,
            y1: y,
            x2: VIEW_WIDTH,
            y2: y,
            stroke: this.palette.grid,
            "stroke-width": 1,
            "vector-effect": "non-scaling-stroke",
          })
        );
      }
      svg.appendChild(grid);

      const referenceEl = createSvgElement("path", {
        class: "reference-band",
        d: "",
        fill: this.palette.referenceFill,
        stroke: "none",
        "pointer-events": "none",
      });
      svg.appendChild(referenceEl);

      const limits = createSvgElement("g", {
        class: "svg-limits",
        "pointer-events": "none",
      });
      const limitStyle = {
        class: "limit-line",
        x1: 0,
        x2: VIEW_WIDTH,
        stroke: this.palette.limit,
        "stroke-width": 1,
        "stroke-dasharray": "4 4",
        "vector-effect": "non-scaling-stroke",
      };
      for (const limit of [joint.min, joint.max]) {
        if (limit < view.min - 1e-9 || limit > view.max + 1e-9) {
          continue;
        }
        const y = clamp(this._valueToY(view, limit), 0.5, VIEW_HEIGHT - 0.5);
        limits.appendChild(
          createSvgElement("line", Object.assign({}, limitStyle, { y1: y, y2: y }))
        );
      }
      svg.appendChild(limits);

      const zero = createSvgElement("g", {
        class: "svg-zero",
        "pointer-events": "none",
      });
      if (joint.min <= 0 && joint.max >= 0 && view.min <= 0 && view.max >= 0) {
        const zeroY = this._valueToY(view, 0);
        zero.appendChild(
          createSvgElement("line", {
            class: "zero-line",
            x1: 0,
            y1: zeroY,
            x2: VIEW_WIDTH,
            y2: zeroY,
            stroke: this.palette.zero,
            "stroke-width": 1,
            "stroke-dasharray": "3 3",
            "vector-effect": "non-scaling-stroke",
          })
        );
      }
      svg.appendChild(zero);

      const curve = createSvgElement("path", {
        class: "curve-path",
        d: "",
        fill: "none",
        stroke: this._jointColor(joint),
        "stroke-width": 2.2,
        "stroke-linecap": "round",
        "stroke-linejoin": "round",
        "vector-effect": "non-scaling-stroke",
        "pointer-events": "none",
      });
      svg.appendChild(curve);

      const playheadHit = createSvgElement("line", {
        class: "playhead-hit",
        x1: 0,
        y1: 0,
        x2: 0,
        y2: VIEW_HEIGHT,
        stroke: "transparent",
        "stroke-width": 14,
        "vector-effect": "non-scaling-stroke",
        "pointer-events": "stroke",
      });
      const playheadHitTitle = createSvgElement("title");
      playheadHitTitle.textContent = "拖动切换播放相位";
      playheadHit.appendChild(playheadHitTitle);
      svg.appendChild(playheadHit);

      const points = createSvgElement("g", { class: "svg-points" });
      svg.appendChild(points);

      const playhead = createSvgElement("line", {
        class: "playhead-line",
        x1: 0,
        y1: 0,
        x2: 0,
        y2: VIEW_HEIGHT,
        stroke: this.palette.playhead,
        "stroke-width": 1.5,
        "stroke-dasharray": "4 4",
        opacity: 0.6,
        "vector-effect": "non-scaling-stroke",
        "pointer-events": "none",
      });
      svg.appendChild(playhead);

      const playheadHandle = createSvgElement("ellipse", {
        class: "playhead-handle",
        cx: 0,
        cy: 3,
        rx: PLAYHEAD_RADIUS,
        ry: PLAYHEAD_RADIUS,
        fill: this.palette.playhead,
        stroke: "none",
        "pointer-events": "all",
      });
      const playheadHandleTitle = createSvgElement("title");
      playheadHandleTitle.textContent = "拖动切换播放相位";
      playheadHandle.appendChild(playheadHandleTitle);
      svg.appendChild(playheadHandle);

      plot.appendChild(svg);
      el.appendChild(head);
      el.appendChild(plot);

      const record = {
        key: joint.key,
        joint,
        el,
        head,
        plot,
        svg,
        nameEl: name,
        metaEl: meta,
        currentEl: current,
        curveEl: curve,
        pointsEl: points,
        playheadEl: playhead,
        playheadHitEl: playheadHit,
        playheadHandleEl: playheadHandle,
        referenceEl,
        view,
      };

      svg.addEventListener("pointerdown", (event) => this._handlePointerDown(event, record));
      svg.addEventListener("dblclick", (event) => this._handleDoubleClick(event, record));

      return record;
    }

    _getPoints(key) {
      if (!this.state || !this.state.curves) {
        return null;
      }
      const points = this.state.curves[key];
      return Array.isArray(points) ? points : null;
    }

    _defaultValue(joint) {
      return Number.isFinite(joint.defaultValue) ? joint.defaultValue : 0;
    }

    _viewRange(joint) {
      if (!this.autoView) {
        return { min: joint.min, max: joint.max };
      }

      const core = window.GaitCore;
      let lo = this._defaultValue(joint);
      let hi = lo;
      if (joint.min <= 0 && joint.max >= 0) {
        lo = Math.min(lo, 0);
        hi = Math.max(hi, 0);
      }

      const band = core && typeof core.referenceBand === "function"
        ? core.referenceBand(joint.key)
        : null;
      if (!band || band.length < 2) {
        return { min: joint.min, max: joint.max };
      }
      for (const point of band) {
        lo = Math.min(lo, point.lo);
        hi = Math.max(hi, point.hi);
      }

      const points = this._getPoints(joint.key);
      if (points) {
        for (const point of points) {
          if (Number.isFinite(point.v)) {
            lo = Math.min(lo, point.v);
            hi = Math.max(hi, point.v);
          }
        }
      }

      let span = hi - lo;
      if (!(span > 0)) {
        span = joint.max - joint.min;
      }
      const padding = span * 0.4;
      const min = Math.max(joint.min, lo - padding);
      const max = Math.min(joint.max, hi + padding);
      if (!(max > min)) {
        return { min: joint.min, max: joint.max };
      }
      return { min, max };
    }

    _valueToY(view, value) {
      const span = view.max - view.min;
      if (!Number.isFinite(span) || span === 0) {
        return VIEW_HEIGHT;
      }
      return VIEW_HEIGHT - ((value - view.min) / span) * VIEW_HEIGHT;
    }

    _pointerData(event, svg, view) {
      const rect = svg.getBoundingClientRect();
      if (!rect.width || !rect.height) {
        return { p: 0, value: (view.min + view.max) / 2 };
      }
      const relativeX = (event.clientX - rect.left) / rect.width;
      const relativeY = (event.clientY - rect.top) / rect.height;
      const p = clamp(relativeX, 0, 1);
      const value = view.max - clamp(relativeY, 0, 1) * (view.max - view.min);
      return { p, value };
    }

    _buildCurvePath(record, points) {
      const core = window.GaitCore;
      if (!points || points.length < 2 || !core || typeof core.evaluateCurve !== "function") {
        return "";
      }

      const commands = [];
      for (let i = 0; i < SAMPLE_COUNT; i += 1) {
        const p = i / (SAMPLE_COUNT - 1);
        const value = core.evaluateCurve(points, p);
        if (!Number.isFinite(value)) {
          continue;
        }
        const x = p * VIEW_WIDTH;
        const y = this._valueToY(record.view, value);
        commands.push(`${commands.length === 0 ? "M" : "L"}${x.toFixed(2)} ${y.toFixed(2)}`);
      }
      return commands.join(" ");
    }

    _buildReferencePath(record) {
      const core = window.GaitCore;
      if (!this.showReference || !core || typeof core.referenceBand !== "function") {
        return "";
      }
      const band = core.referenceBand(record.joint.key);
      if (!band || band.length < 2) {
        return "";
      }

      const top = [];
      const bottom = [];
      for (const point of band) {
        const x = (point.p * VIEW_WIDTH).toFixed(2);
        top.push(
          `${x} ${clamp(this._valueToY(record.view, point.hi), 0, VIEW_HEIGHT).toFixed(2)}`
        );
        bottom.unshift(
          `${x} ${clamp(this._valueToY(record.view, point.lo), 0, VIEW_HEIGHT).toFixed(2)}`
        );
      }

      return `M${top.join(" L")} L${bottom.join(" L")} Z`;
    }

    _redrawReference(record) {
      if (!record.referenceEl) {
        return;
      }
      record.referenceEl.setAttribute("d", this._buildReferencePath(record));
    }

    _redrawLane(record) {
      const points = this._getPoints(record.key);
      this._redrawReference(record);
      record.curveEl.setAttribute("d", this._buildCurvePath(record, points));
      this._renderPoints(record, points);
      this._updatePlayhead(record);
      this._updateCurrent(record);
    }

    _renderPoints(record, points) {
      const group = record.pointsEl;
      while (group.firstChild) {
        group.removeChild(group.firstChild);
      }
      if (!points) {
        return;
      }

      const joint = record.joint;
      const scale = record.scale || { x: 1, y: 1 };
      for (let index = 0; index < points.length; index += 1) {
        const point = points[index];
        if (!point || !Number.isFinite(point.p) || !Number.isFinite(point.v)) {
          continue;
        }
        const selected =
          !!this.selection &&
          this.selection.key === record.key &&
          this.selection.index === index;
        const x = point.p * VIEW_WIDTH;
        const y = this._valueToY(record.view, point.v);
        const pointEl = createSvgElement("g", {
          class: selected ? "control-point is-selected" : "control-point",
          "data-key": record.key,
          "data-index": index,
        });
        const title = createSvgElement("title");
        title.textContent = `相位 ${point.p.toFixed(3)} · ${formatValue(point.v, joint)}`;

        const radius = selected ? SELECTED_POINT_RADIUS : POINT_RADIUS;
        const dot = createSvgElement("ellipse", {
          class: "point-dot",
          cx: x,
          cy: y,
          rx: radius * scale.x,
          ry: radius * scale.y,
          fill: this._jointColor(joint),
          stroke: selected ? this.palette.selectedStroke : this.palette.pointStroke,
          "stroke-width": selected ? 2 : 1.2,
          "vector-effect": "non-scaling-stroke",
          "pointer-events": "none",
        });
        const hit = createSvgElement("ellipse", {
          class: "point-hit",
          cx: x,
          cy: y,
          rx: POINT_HIT_RADIUS * scale.x,
          ry: POINT_HIT_RADIUS * scale.y,
          fill: "transparent",
          stroke: "none",
          "pointer-events": "all",
        });

        pointEl.appendChild(title);
        pointEl.appendChild(dot);
        pointEl.appendChild(hit);
        group.appendChild(pointEl);
      }
    }

    _svgScale(record) {
      const rect = record.svg.getBoundingClientRect();
      return {
        x: rect.width > 0 ? VIEW_WIDTH / rect.width : 1,
        y: rect.height > 0 ? VIEW_HEIGHT / rect.height : 1
      };
    }

    _updatePlayhead(record) {
      const x = (this.phase * VIEW_WIDTH).toFixed(2);
      record.playheadEl.setAttribute("x1", x);
      record.playheadEl.setAttribute("x2", x);
      if (record.playheadHitEl) {
        record.playheadHitEl.setAttribute("x1", x);
        record.playheadHitEl.setAttribute("x2", x);
      }
      if (record.playheadHandleEl) {
        const scale = record.scale || { x: 1, y: 1 };
        record.playheadHandleEl.setAttribute("cx", x);
        record.playheadHandleEl.setAttribute("rx", (PLAYHEAD_RADIUS * scale.x).toFixed(2));
        record.playheadHandleEl.setAttribute("ry", (PLAYHEAD_RADIUS * scale.y).toFixed(2));
      }
    }

    _updateCurrent(record) {
      const points = this._getPoints(record.key);
      const core = window.GaitCore;
      let text = "—";
      if (
        points &&
        points.length >= 2 &&
        core &&
        typeof core.evaluateCurve === "function"
      ) {
        const value = core.evaluateCurve(points, this.phase);
        if (Number.isFinite(value)) {
          text = formatValue(value, record.joint);
        }
      }
      if (record.currentEl.textContent !== text) {
        record.currentEl.textContent = text;
      }
    }

    _isSelectionValid() {
      if (!this.selection) {
        return false;
      }
      const points = this._getPoints(this.selection.key);
      return (
        !!points &&
        this.selection.index >= 0 &&
        this.selection.index < points.length
      );
    }

    _syncSelectionClass() {
      for (const lane of this.lanes) {
        const selected = !!this.selection && this.selection.key === lane.key;
        lane.el.classList.toggle("is-selected", selected);
      }
    }

    _applyPointSelection(record) {
      const groups = record.pointsEl.querySelectorAll(".control-point");
      for (const group of groups) {
        const index = Number(group.getAttribute("data-index"));
        const selected =
          !!this.selection &&
          this.selection.key === record.key &&
          this.selection.index === index;
        group.classList.toggle("is-selected", selected);
        const dot = group.querySelector(".point-dot");
        if (dot) {
          dot.setAttribute("r", selected ? SELECTED_POINT_RADIUS : POINT_RADIUS);
          dot.setAttribute("stroke", selected ? this.palette.selectedStroke : this.palette.pointStroke);
          dot.setAttribute("stroke-width", selected ? 2 : 1.2);
        }
      }
    }

    _selectPoint(key, index, force) {
      if (
        !force &&
        this.selection &&
        this.selection.key === key &&
        this.selection.index === index
      ) {
        return;
      }

      const previous = this.selection;
      this.selection = { key, index };

      if (previous && previous.key !== key) {
        const previousRecord = this.laneByKey[previous.key];
        if (previousRecord) {
          this._applyPointSelection(previousRecord);
        }
      }
      const record = this.laneByKey[key];
      if (record) {
        this._applyPointSelection(record);
      }
      this._syncSelectionClass();
      this.onSelect({ key, index });
    }

    _emitChange() {
      this.onChange(this.state);
    }

    _handlePointerDown(event, record) {
      if (typeof event.button === "number" && event.button !== 0) {
        return;
      }

      if (isPlayheadTarget(event.target, record.svg)) {
        this._beginPhaseDrag(event, record);
        return;
      }

      const pointEl = findPointElement(event.target, record.svg);
      if (!pointEl) {
        return;
      }
      const index = Number(pointEl.getAttribute("data-index"));
      if (!Number.isInteger(index)) {
        return;
      }

      const points = this._getPoints(record.key);
      if (!points || !points[index]) {
        return;
      }

      this._endDrag();
      this._selectPoint(record.key, index);

      // onSelect may rebuild the editor; always work with the current lane.
      const activeRecord = this.laneByKey[record.key] || record;
      const activePoints = this._getPoints(activeRecord.key);
      if (!activePoints || !activePoints[index]) {
        return;
      }

      const pointerId = event.pointerId;
      this._drag = {
        pointerId,
        key: activeRecord.key,
        index,
        startX: event.clientX,
        startY: event.clientY,
        moved: false,
        capturedSvg: null,
      };

      window.addEventListener("pointermove", this._boundPointerMove, { passive: false });
      window.addEventListener("pointerup", this._boundPointerUp);
      window.addEventListener("pointercancel", this._boundPointerUp);
      window.addEventListener("blur", this._boundBlur);
    }

    _beginPhaseDrag(event, record) {
      this._endDrag();
      this._phaseDrag = {
        pointerId: event.pointerId,
        key: record.key,
      };
      window.addEventListener("pointermove", this._boundPhasePointerMove, { passive: false });
      window.addEventListener("pointerup", this._boundPhasePointerUp);
      window.addEventListener("pointercancel", this._boundPhasePointerUp);
      window.addEventListener("blur", this._boundBlur);
      if (event.cancelable) {
        event.preventDefault();
      }
      this._applyPhaseFromPointer(event, record);
    }

    _handlePhasePointerMove(event) {
      const drag = this._phaseDrag;
      if (!drag || event.pointerId !== drag.pointerId) {
        return;
      }
      const record = this.laneByKey[drag.key];
      if (!record) {
        this._endPhaseDrag();
        return;
      }
      if (event.cancelable) {
        event.preventDefault();
      }
      this._applyPhaseFromPointer(event, record);
    }

    _handlePhasePointerUp(event) {
      if (!this._phaseDrag || event.pointerId !== this._phaseDrag.pointerId) {
        return;
      }
      this._endPhaseDrag();
    }

    _applyPhaseFromPointer(event, record) {
      const { p } = this._pointerData(event, record.svg, record.view);
      const next = clamp(p, 0, 1);
      if (Math.abs(next - this.phase) < 1e-6) {
        return;
      }
      this.phase = next;
      for (const lane of this.lanes) {
        this._updatePlayhead(lane);
        this._updateCurrent(lane);
      }
      this.onPhaseChange(next);
    }

    _endPhaseDrag() {
      if (!this._phaseDrag) {
        return;
      }
      this._phaseDrag = null;
      window.removeEventListener("pointermove", this._boundPhasePointerMove);
      window.removeEventListener("pointerup", this._boundPhasePointerUp);
      window.removeEventListener("pointercancel", this._boundPhasePointerUp);
      window.removeEventListener("blur", this._boundBlur);
    }

    _handlePointerMove(event) {
      const drag = this._drag;
      if (!drag || event.pointerId !== drag.pointerId) {
        return;
      }

      const dx = event.clientX - drag.startX;
      const dy = event.clientY - drag.startY;
      if (!drag.moved) {
        if (dx * dx + dy * dy < DRAG_THRESHOLD_SQ) {
          return;
        }
        drag.moved = true;
      }

      const record = this.laneByKey[drag.key];
      const points = this._getPoints(drag.key);
      if (!record || !points || !points[drag.index]) {
        this._endDrag();
        return;
      }

      if (drag.capturedSvg !== record.svg) {
        drag.capturedSvg = record.svg;
        if (typeof record.svg.setPointerCapture === "function") {
          try {
            record.svg.setPointerCapture(drag.pointerId);
          } catch (error) {
            // Pointer capture is optional; window listeners still track the drag.
          }
        }
      }

      if (event.cancelable) {
        event.preventDefault();
      }

      const { p, value } = this._pointerData(event, record.svg, record.view);
      const point = points[drag.index];
      const lower = drag.index > 0 ? points[drag.index - 1].p + MIN_GAP : 0;
      const upper =
        drag.index < points.length - 1 ? points[drag.index + 1].p - MIN_GAP : 1;
      const nextP =
        lower <= upper ? clamp(p, Math.max(0, lower), Math.min(1, upper)) : point.p;
      const nextV = clamp(value, record.joint.min, record.joint.max);

      let changed = false;
      if (Math.abs(nextP - point.p) > 1e-9) {
        point.p = nextP;
        changed = true;
      }
      if (Math.abs(nextV - point.v) > 1e-9) {
        point.v = nextV;
        changed = true;
      }

      // Loop seam: dragging either endpoint mirrors its value to the other endpoint.
      if (
        this.state.loop &&
        points.length >= 2 &&
        (drag.index === 0 || drag.index === points.length - 1)
      ) {
        const first = points[0];
        const last = points[points.length - 1];
        if (drag.index === 0) {
          if (Math.abs(last.v - first.v) > 1e-9) {
            last.v = first.v;
            changed = true;
          }
        } else if (Math.abs(first.v - last.v) > 1e-9) {
          first.v = last.v;
          changed = true;
        }
      }

      if (!changed) {
        return;
      }

      this._redrawLane(record);
      this._emitChange();
    }

    _handlePointerUp(event) {
      if (!this._drag || event.pointerId !== this._drag.pointerId) {
        return;
      }
      this._endDrag();
    }

    _handleBlur() {
      this._endDrag();
    }

    _endDrag() {
      this._endPhaseDrag();
      const drag = this._drag;
      if (!drag) {
        return;
      }
      this._drag = null;
      window.removeEventListener("pointermove", this._boundPointerMove);
      window.removeEventListener("pointerup", this._boundPointerUp);
      window.removeEventListener("pointercancel", this._boundPointerUp);
      window.removeEventListener("blur", this._boundBlur);

      const svg = drag.capturedSvg;
      if (
        svg &&
        typeof svg.hasPointerCapture === "function" &&
        svg.hasPointerCapture(drag.pointerId) &&
        typeof svg.releasePointerCapture === "function"
      ) {
        try {
          svg.releasePointerCapture(drag.pointerId);
        } catch (error) {
          // The browser may have released capture already.
        }
      }
    }

    _handleDoubleClick(event, record) {
      event.preventDefault();
      this._endDrag();

      if (isPlayheadTarget(event.target, record.svg)) {
        return;
      }

      const pointEl = findPointElement(event.target, record.svg);
      if (pointEl) {
        const index = Number(pointEl.getAttribute("data-index"));
        if (Number.isInteger(index)) {
          this._deletePoint(record.key, index);
        }
        return;
      }

      this._addPoint(record.key, event);
    }

    _addPoint(key, event) {
      const record = this.laneByKey[key];
      if (!record) {
        return;
      }
      const joint = record.joint;
      const { p, value } = this._pointerData(event, record.svg, record.view);
      const phase = clamp(p, 0, 1);
      let points = this._getPoints(key);
      const needsFallback = !points;
      if (!points) {
        const defaultValue = this._defaultValue(joint);
        points = [
          { p: 0, v: defaultValue },
          { p: 1, v: defaultValue },
        ];
      }

      let insertAt = points.length;
      for (let i = 0; i < points.length; i += 1) {
        if (points[i].p > phase) {
          insertAt = i;
          break;
        }
      }

      const previous = insertAt > 0 ? points[insertAt - 1] : null;
      const next = insertAt < points.length ? points[insertAt] : null;
      if (previous && phase - previous.p < MIN_GAP) {
        return;
      }
      if (next && next.p - phase < MIN_GAP) {
        return;
      }

      points.splice(insertAt, 0, {
        p: phase,
        v: clamp(value, joint.min, joint.max),
      });
      if (needsFallback) {
        if (!this.state.curves) {
          this.state.curves = {};
        }
        this.state.curves[key] = points;
      }

      this._selectPoint(key, insertAt, true);
      const activeRecord = this.laneByKey[key] || record;
      this._redrawLane(activeRecord);
      this._emitChange();
    }

    _deletePoint(key, index) {
      const record = this.laneByKey[key];
      const points = this._getPoints(key);
      if (
        !record ||
        !points ||
        !Number.isInteger(index) ||
        index < 0 ||
        index >= points.length ||
        points.length <= 2
      ) {
        return;
      }

      points.splice(index, 1);
      if (this.selection && this.selection.key === key) {
        if (this.selection.index === index) {
          this.selection = null;
        } else if (this.selection.index > index) {
          this.selection.index -= 1;
        }
      }

      this._redrawLane(record);
      this._syncSelectionClass();
      this._emitChange();
    }
  }

  window.GaitEditor = GaitEditor;
})();
