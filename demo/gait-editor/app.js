(function () {
  "use strict";

  const DEFAULT_FREQUENCY = 200;
  const DEFAULT_THIGH_LENGTH = 0.5;
  const DEFAULT_SHANK_LENGTH = 0.5;
  const MIN_LEG_SEGMENT = 0.2;
  const MAX_LEG_SEGMENT = 1.5;
  const MIN_DURATION = 0.1;
  const MAX_DURATION = 60;
  const MIN_FREQUENCY = 1;
  const MAX_FREQUENCY = 1000;
  const TOAST_DURATION = 2600;
  const THEME_KEY = "grx-theme";
  const STATUS_COLORS = {
    dark: {
      ok: "#34d399",
      warn: "#fbbf24",
      error: "#f87171"
    },
    light: {
      ok: "#047857",
      warn: "#b45309",
      error: "#b91c1c"
    }
  };
  const ELEMENT_IDS = [
    "theme-toggle",
    "model-select",
    "preset-select",
    "thigh-length-input",
    "shank-length-input",
    "model-note",
    "play-btn",
    "reset-btn",
    "speed-select",
    "duration-input",
    "loop-toggle",
    "frequency-input",
    "sample-count",
    "export-csv-btn",
    "export-json-btn",
    "project-save-btn",
    "project-load-btn",
    "project-file",
    "status",
    "current-time",
    "gait-canvas",
    "editor",
    "toast"
  ];

  function clamp(value, min, max) {
    return Math.min(max, Math.max(min, value));
  }

  function formatNumber(value) {
    const number = Number(value);
    if (!Number.isFinite(number)) {
      return "0";
    }
    return String(Number(number.toFixed(6)));
  }

  function normalizeLegSegment(value) {
    const number = Number(value);
    return Number.isFinite(number)
      ? clamp(number, MIN_LEG_SEGMENT, MAX_LEG_SEGMENT)
      : DEFAULT_THIGH_LENGTH;
  }

  const GaitApp = {
    initialized: false,
    state: null,
    model: null,
    editor: null,
    animation: null,
    phase: 0,
    playing: false,
    speed: 1,
    frequency: DEFAULT_FREQUENCY,
    selection: null,
    theme: "dark",
    els: {},

    init() {
      if (this.initialized) {
        return this;
      }

      const Core = window.GaitCore;
      const EditorClass = window.GaitEditor;
      const AnimationClass = window.GaitAnimation;

      this.els = {};
      ELEMENT_IDS.forEach((id) => {
        this.els[id] = document.getElementById(id);
      });

      this._initTheme();

      if (!Core || !EditorClass || !AnimationClass) {
        this._writeStatus("依赖脚本未加载：请确认 core.js、editor.js、animation.js 位于 app.js 之前。", "error");
        return this;
      }

      this.Core = Core;
      this.EditorClass = EditorClass;
      this.AnimationClass = AnimationClass;
      this._tickBound = (timestamp) => this._tick(timestamp);

      this._populateSelects();

      const defaultModel = Core.getModel("m4") || Core.MODELS[Object.keys(Core.MODELS)[0]];
      if (!defaultModel) {
        this._writeStatus("未找到可用的模型定义。", "error");
        return this;
      }

      this.model = defaultModel;
      this.state = Core.createState(defaultModel.id, "forward");
      this.phase = 0;
      this.playing = false;
      this.speed = 1;
      this.frequency = this._readInitialFrequency();

      this._syncControls();
      this._buildEditor();
      this._buildAnimation();
      this._bindEvents();

      if (this.els.toast) {
        this.els.toast.hidden = true;
        this.els.toast.style.opacity = "0";
      }

      this._updatePlayButton();
      this._refreshView();
      this._updateStatus();
      this.initialized = true;
      return this;
    },

    getTheme() {
      return this.theme;
    },

    _normalizeLegSegment(value) {
      return normalizeLegSegment(value);
    },

    _normalizeLegState(state) {
      if (!state) {
        return state;
      }
      const hasThigh = state.thighLength !== undefined && state.thighLength !== null;
      const hasShank = state.shankLength !== undefined && state.shankLength !== null;

      if (hasThigh && hasShank) {
        state.thighLength = this._normalizeLegSegment(state.thighLength);
        state.shankLength = this._normalizeLegSegment(state.shankLength);
      } else if (state.legLength !== undefined && state.legLength !== null) {
        const model = (this.Core && this.Core.getModel(state.model)) || this.model;
        const legacy = this.Core && typeof this.Core.getLegGeometry === "function"
          ? this.Core.getLegGeometry(model, state.legLength)
          : null;
        state.thighLength = this._normalizeLegSegment(legacy ? legacy.thigh : DEFAULT_THIGH_LENGTH);
        state.shankLength = this._normalizeLegSegment(legacy ? legacy.shank : DEFAULT_SHANK_LENGTH);
      } else {
        state.thighLength = hasThigh
          ? this._normalizeLegSegment(state.thighLength)
          : DEFAULT_THIGH_LENGTH;
        state.shankLength = hasShank
          ? this._normalizeLegSegment(state.shankLength)
          : DEFAULT_SHANK_LENGTH;
      }

      delete state.legLength;
      return state;
    },

    _initTheme() {
      const root = document.documentElement;
      let theme = root.getAttribute("data-theme");
      if (theme !== "dark" && theme !== "light") {
        try {
          theme = window.localStorage.getItem(THEME_KEY);
        } catch (error) {
          theme = null;
        }
      }
      if (theme !== "dark" && theme !== "light") {
        theme = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches
          ? "dark"
          : "light";
      }
      this.setTheme(theme, { persist: false });
      const button = this.els["theme-toggle"];
      if (button) {
        button.addEventListener("click", () => this.toggleTheme());
      }
    },

    setTheme(theme, options) {
      const next = theme === "light" ? "light" : "dark";
      this.theme = next;
      document.documentElement.setAttribute("data-theme", next);
      if (!options || options.persist !== false) {
        try {
          window.localStorage.setItem(THEME_KEY, next);
        } catch (error) {
          /* localStorage may be unavailable */
        }
      }
      const meta = document.querySelector('meta[name="theme-color"]');
      if (meta) {
        meta.setAttribute("content", next === "light" ? "#f3f6fb" : "#0b0f1a");
      }
      const button = this.els["theme-toggle"];
      if (button) {
        const action = next === "dark" ? "亮色" : "暗色";
        const label = next === "dark" ? "切换到亮色模式" : "切换到暗色模式";
        button.setAttribute("aria-label", label);
        button.setAttribute("title", label);
        const labelElement = button.querySelector("#theme-label");
        if (labelElement) {
          labelElement.textContent = action;
        }
      }
      if (this.editor && typeof this.editor.setTheme === "function") {
        this.editor.setTheme(next);
      }
      if (this.animation && typeof this.animation.setTheme === "function") {
        this.animation.setTheme(next);
      }
      if (this.state && this.animation && typeof this.animation.render === "function") {
        this.animation.render(this.state, this.phase);
      }
      this._updateStatus();
      return this;
    },

    toggleTheme() {
      return this.setTheme(this.theme === "dark" ? "light" : "dark");
    },

    getState() {
      return this.state;
    },

    setState(state) {
      if (!this.initialized) {
        this.init();
      }
      if (!this.Core) {
        throw new Error("GaitCore 未加载");
      }
      if (!state || typeof state !== "object" || Array.isArray(state)) {
        throw new Error("无效的编辑状态");
      }

      const model = this.Core.getModel(state.model);
      if (!model) {
        throw new Error(state.model ? `未知模型：${state.model}` : "状态缺少模型");
      }
      if (!state.curves || typeof state.curves !== "object" || Array.isArray(state.curves)) {
        throw new Error("状态缺少曲线数据");
      }

      this.pause();
      state.model = model.id;
      this.model = model;
      this._normalizeLegState(state);
      this.state = state;
      this.phase = 0;
      this.selection = null;

      this._syncControls();
      this._buildEditor();
      this._syncAnimationModel();
      this._refreshView();
      this._updateStatus();
      return this;
    },

    setPhase(phase) {
      const number = Number(phase);
      this.phase = Number.isFinite(number) ? clamp(number, 0, 1) : 0;

      if (this.editor && typeof this.editor.setPhase === "function") {
        this.editor.setPhase(this.phase);
      }
      if (this.animation && typeof this.animation.render === "function" && this.state) {
        this.animation.render(this.state, this.phase);
      }
      this._updateCurrentTime();
      return this;
    },

    play() {
      if (!this.initialized || this.playing || !this.state) {
        return this;
      }
      if (!this.state.loop && this.phase >= 1) {
        this.setPhase(0);
      }

      this.playing = true;
      this._lastTimestamp = null;
      this._updatePlayButton();
      this._rafId = window.requestAnimationFrame(this._tickBound);
      return this;
    },

    pause() {
      this.playing = false;
      if (this._rafId) {
        window.cancelAnimationFrame(this._rafId);
        this._rafId = 0;
      }
      this._lastTimestamp = null;
      this._updatePlayButton();
      return this;
    },

    togglePlay() {
      if (this.playing) {
        this.pause();
      } else {
        this.play();
      }
      return this;
    },

    resetPlayback() {
      this.pause();
      this.setPhase(0);
      return this;
    },

    getSample(frequency) {
      if (!this.Core || !this.state) {
        return null;
      }

      let freq = frequency === undefined || frequency === null || frequency === "" ? this.frequency : Number(frequency);
      if (!Number.isFinite(freq)) {
        freq = this.frequency;
      }
      freq = clamp(freq, MIN_FREQUENCY, MAX_FREQUENCY);
      return this.Core.resample(this.state, this.model, freq);
    },

    exportCSV() {
      return this._export("csv");
    },

    exportJSON() {
      return this._export("json");
    },

    saveProject() {
      if (!this.state) {
        return false;
      }
      const modelId = this.state.model || (this.model && this.model.id) || "gait";
      const payload = {
        format: "fourier-grx-gait-project",
        version: 1,
        state: this.state
      };
      try {
        this._download(
          `gait-project-${modelId}.json`,
          JSON.stringify(payload, null, 2),
          "application/json;charset=utf-8"
        );
        this._showToast("项目已保存", "ok");
        return true;
      } catch (error) {
        this._showToast(`保存失败：${error && error.message ? error.message : error}`, "error");
        return false;
      }
    },

    _tick(timestamp) {
      if (!this.playing || !this.state) {
        return;
      }

      if (this._lastTimestamp === null || this._lastTimestamp === undefined) {
        this._lastTimestamp = timestamp;
      }
      const delta = Math.max(0, (timestamp - this._lastTimestamp) / 1000);
      this._lastTimestamp = timestamp;

      const duration = Number(this.state.duration);
      const safeDuration = Number.isFinite(duration) && duration > 0 ? duration : 1;
      const speed = Number(this.speed);
      const safeSpeed = Number.isFinite(speed) && speed > 0 ? speed : 1;
      let next = this.phase + (delta / safeDuration) * safeSpeed;

      if (this.state.loop) {
        next = ((next % 1) + 1) % 1;
        this.setPhase(next);
      } else if (next >= 1) {
        this.setPhase(1);
        this.pause();
      } else {
        this.setPhase(next);
      }

      if (this.playing) {
        this._rafId = window.requestAnimationFrame(this._tickBound);
      }
    },

    _populateSelects() {
      const modelSelect = this.els["model-select"];
      if (modelSelect) {
        modelSelect.innerHTML = "";
        this.Core.modelList().forEach((item) => {
          const option = document.createElement("option");
          option.value = item.id;
          option.textContent = item.name;
          modelSelect.appendChild(option);
        });
      }

      const presetSelect = this.els["preset-select"];
      if (presetSelect) {
        presetSelect.innerHTML = "";
        this.Core.presetList().forEach((item) => {
          const option = document.createElement("option");
          option.value = item.id;
          option.textContent = item.name;
          presetSelect.appendChild(option);
        });
      }
    },

    _syncControls() {
      const state = this.state;
      if (!state) {
        return;
      }

      const modelSelect = this.els["model-select"];
      if (modelSelect) {
        modelSelect.value = state.model;
      }

      const presetSelect = this.els["preset-select"];
      if (presetSelect) {
        const validPreset = this.Core.presetList().some((item) => item.id === state.preset);
        if (!validPreset) {
          state.preset = "forward";
        }
        presetSelect.value = state.preset;
      }

      this._normalizeLegState(state);
      const thighInput = this.els["thigh-length-input"];
      if (thighInput) {
        thighInput.value = formatNumber(state.thighLength);
      }
      const shankInput = this.els["shank-length-input"];
      if (shankInput) {
        shankInput.value = formatNumber(state.shankLength);
      }

      const durationInput = this.els["duration-input"];
      if (durationInput) {
        durationInput.value = formatNumber(state.duration);
      }

      const loopToggle = this.els["loop-toggle"];
      if (loopToggle) {
        loopToggle.checked = Boolean(state.loop);
      }

      const frequencyInput = this.els["frequency-input"];
      if (frequencyInput) {
        frequencyInput.value = formatNumber(this.frequency);
      }

      const speedSelect = this.els["speed-select"];
      if (speedSelect) {
        const speed = Number(this.speed);
        speedSelect.value = String(Number.isFinite(speed) && speed > 0 ? speed : 1);
      }

      this._updateModelNote();
    },

    _updateModelNote() {
      const note = this.els["model-note"];
      if (!note || !this.model) {
        return;
      }

      const geometry = this.model.geometry;
      const thighLength = this._normalizeLegSegment(this.state && this.state.thighLength);
      const shankLength = this._normalizeLegSegment(this.state && this.state.shankLength);
      const leg = this.Core && typeof this.Core.getLegGeometry === "function"
        ? this.Core.getLegGeometry(this.model, thighLength, shankLength)
        : {
          total: thighLength + shankLength,
          thigh: thighLength,
          shank: shankLength
        };
      const joints = this.model.joints || [];
      const rotaryCount = joints.filter((joint) => joint.kind === "rotary").length;
      const prismaticCount = joints.filter((joint) => joint.kind === "prismatic").length;
      const jointText = prismaticCount > 0
        ? `${joints.length} 个关节（${rotaryCount} 旋转 + ${prismaticCount} 直线）`
        : `${joints.length} 个关节（旋转）`;
      const unitText = prismaticCount > 0 ? "rad / m" : "rad";

      note.textContent = `${this.model.name} · ${jointText} · 动画腿长 ${leg.total.toFixed(3)} m` +
        `（大腿 ${leg.thigh.toFixed(3)} / 小腿 ${leg.shank.toFixed(3)}）· 单位 ${unitText}`;
    },

    _readInitialFrequency() {
      const input = this.els["frequency-input"];
      const raw = input ? input.value.trim() : "";
      const value = raw === "" ? NaN : Number(raw);
      const frequency = Number.isFinite(value) ? clamp(value, MIN_FREQUENCY, MAX_FREQUENCY) : DEFAULT_FREQUENCY;
      if (input) {
        input.value = formatNumber(frequency);
      }
      return frequency;
    },

    _activeFrequency() {
      const value = Number(this.frequency);
      return Number.isFinite(value) ? clamp(value, MIN_FREQUENCY, MAX_FREQUENCY) : DEFAULT_FREQUENCY;
    },

    _buildEditor() {
      const container = this.els.editor;
      if (!container || !this.EditorClass) {
        return;
      }

      if (this.editor && typeof this.editor.destroy === "function") {
        this.editor.destroy();
      }
      this.editor = null;
      container.innerHTML = "";

      this.editor = new this.EditorClass({
        container,
        model: this.model,
        state: this.state,
        theme: this.theme,
        onChange: (state) => this._handleEditorChange(state),
        onSelect: (selection) => this._handleSelect(selection)
      });

      if (this.editor && typeof this.editor.setPhase === "function") {
        this.editor.setPhase(this.phase);
      }
    },

    _buildAnimation() {
      if (!this.AnimationClass) {
        return;
      }
      this.animation = new this.AnimationClass({
        canvas: this.els["gait-canvas"],
        model: this.model,
        theme: this.theme
      });
      if (typeof this.animation.resize === "function") {
        this.animation.resize();
      }
      if (typeof this.animation.render === "function" && this.state) {
        this.animation.render(this.state, this.phase);
      }
    },

    _syncAnimationModel() {
      if (!this.animation) {
        this._buildAnimation();
        return;
      }
      if (typeof this.animation.setModel === "function") {
        this.animation.setModel(this.model);
      } else {
        this._buildAnimation();
        return;
      }
      if (typeof this.animation.resize === "function") {
        this.animation.resize();
      }
    },

    _refreshView() {
      if (this.editor && typeof this.editor.setPhase === "function") {
        this.editor.setPhase(this.phase);
      }
      if (this.animation && typeof this.animation.render === "function" && this.state) {
        this.animation.render(this.state, this.phase);
      }
      this._updateCurrentTime();
    },

    _bindEvents() {
      const on = (id, eventName, handler) => {
        const element = this.els[id];
        if (element) {
          element.addEventListener(eventName, handler);
        }
      };

      on("model-select", "change", () => this._handleModelChange());
      on("preset-select", "change", () => this._handlePresetChange());
      on("thigh-length-input", "input", () => this._handleLegSegmentInput("thigh"));
      on("thigh-length-input", "change", () => this._handleLegSegmentChange("thigh"));
      on("shank-length-input", "input", () => this._handleLegSegmentInput("shank"));
      on("shank-length-input", "change", () => this._handleLegSegmentChange("shank"));
      on("play-btn", "click", () => this.togglePlay());
      on("reset-btn", "click", () => this.resetPlayback());
      on("speed-select", "change", () => this._handleSpeedChange());
      on("duration-input", "input", () => this._handleDurationInput());
      on("duration-input", "change", () => this._handleDurationChange());
      on("loop-toggle", "change", () => this._handleLoopToggle());
      on("frequency-input", "input", () => this._handleFrequencyInput());
      on("frequency-input", "change", () => this._handleFrequencyChange());
      on("export-csv-btn", "click", () => this.exportCSV());
      on("export-json-btn", "click", () => this.exportJSON());
      on("project-save-btn", "click", () => this.saveProject());
      on("project-load-btn", "click", () => {
        const fileInput = this.els["project-file"];
        if (fileInput) {
          fileInput.click();
        }
      });
      on("project-file", "change", (event) => this._handleProjectFile(event));

      this._keydownHandler = (event) => this._handleKeydown(event);
      this._resizeHandler = () => this._handleResize();
      window.addEventListener("keydown", this._keydownHandler);
      window.addEventListener("resize", this._resizeHandler);
    },

    _handleModelChange() {
      const modelSelect = this.els["model-select"];
      const presetSelect = this.els["preset-select"];
      const modelId = modelSelect ? modelSelect.value : "m4";
      const presetId = presetSelect ? presetSelect.value : "forward";
      const model = this.Core.getModel(modelId);

      if (!model) {
        this._showToast(`未知模型：${modelId}`, "error");
        return;
      }

      this._normalizeLegState(this.state);
      const thighLength = this.state ? this.state.thighLength : DEFAULT_THIGH_LENGTH;
      const shankLength = this.state ? this.state.shankLength : DEFAULT_SHANK_LENGTH;
      this.pause();
      this.model = model;
      this.state = this.Core.createState(model.id, presetId);
      this.state.thighLength = thighLength;
      this.state.shankLength = shankLength;
      this.phase = 0;
      this.selection = null;

      this._syncControls();
      this._buildEditor();
      this._syncAnimationModel();
      this._refreshView();
      this._updateStatus();
    },

    _handlePresetChange() {
      const presetSelect = this.els["preset-select"];
      const presetId = presetSelect ? presetSelect.value : "forward";
      const current = this.state || this.Core.createState(this.model.id, presetId);
      const rawDuration = Number(current.duration);
      const duration = Number.isFinite(rawDuration)
        ? clamp(rawDuration, MIN_DURATION, MAX_DURATION)
        : 4.0;
      const loop = typeof current.loop === "boolean" ? current.loop : true;
      this._normalizeLegState(current);
      const thighLength = current.thighLength;
      const shankLength = current.shankLength;
      const fresh = this.Core.createState(this.model.id, presetId);

      this.pause();
      this.state = {
        model: fresh.model,
        preset: fresh.preset,
        duration,
        loop,
        thighLength,
        shankLength,
        curves: fresh.curves
      };
      this.phase = 0;
      this.selection = null;

      this._syncControls();
      if (this.editor) {
        if (typeof this.editor.setState === "function") {
          this.editor.setState(this.state);
        }
        if (typeof this.editor.render === "function") {
          this.editor.render();
        }
        if (typeof this.editor.setPhase === "function") {
          this.editor.setPhase(0);
        }
      }
      this._refreshView();
      this._updateStatus();
    },

    _handleEditorChange(state) {
      if (!state || typeof state !== "object") {
        return;
      }

      this.state = state;
      this._normalizeLegState(state);
      const model = this.Core.getModel(state.model);
      if (model) {
        this.model = model;
      }
      this._updateStatus();
      if (this.animation && typeof this.animation.render === "function") {
        this.animation.render(this.state, this.phase);
      }
      this._updateCurrentTime();
    },

    _handleSelect(selection) {
      this.selection = selection || null;
    },

    _handleSpeedChange() {
      const select = this.els["speed-select"];
      const value = select ? Number(select.value) : 1;
      this.speed = Number.isFinite(value) && value > 0 ? value : 1;
    },

    _handleDurationInput() {
      const input = this.els["duration-input"];
      if (!input || !this.state) {
        return;
      }
      const raw = input.value.trim();
      if (raw === "") {
        return;
      }
      const value = Number(raw);
      if (!Number.isFinite(value)) {
        return;
      }
      this._setDuration(clamp(value, MIN_DURATION, MAX_DURATION));
    },

    _handleDurationChange() {
      const input = this.els["duration-input"];
      if (!this.state) {
        return;
      }
      const raw = input ? input.value.trim() : "";
      const current = Number(this.state.duration);
      const fallback = Number.isFinite(current) ? clamp(current, MIN_DURATION, MAX_DURATION) : 4.0;
      const parsed = raw === "" ? NaN : Number(raw);
      const next = Number.isFinite(parsed) ? clamp(parsed, MIN_DURATION, MAX_DURATION) : fallback;
      if (input) {
        input.value = formatNumber(next);
      }
      this._setDuration(next);
    },

    _setDuration(value) {
      if (!this.state) {
        return;
      }
      const number = Number(value);
      if (!Number.isFinite(number)) {
        return;
      }
      this.state.duration = clamp(number, MIN_DURATION, MAX_DURATION);
      this._updateStatus();
      if (this.animation && typeof this.animation.render === "function") {
        this.animation.render(this.state, this.phase);
      }
      this._updateCurrentTime();
    },

    _handleLoopToggle() {
      if (!this.state) {
        return;
      }
      const toggle = this.els["loop-toggle"];
      this.state.loop = Boolean(toggle && toggle.checked);

      if (this.editor) {
        if (typeof this.editor.setState === "function") {
          this.editor.setState(this.state);
        }
        if (typeof this.editor.render === "function") {
          this.editor.render();
        }
        if (typeof this.editor.setPhase === "function") {
          this.editor.setPhase(this.phase);
        }
      }
      if (this.animation && typeof this.animation.render === "function") {
        this.animation.render(this.state, this.phase);
      }
      this._updateStatus();
      this._updateCurrentTime();
    },

    _handleFrequencyInput() {
      const input = this.els["frequency-input"];
      if (!input) {
        return;
      }
      const raw = input.value.trim();
      if (raw === "") {
        return;
      }
      const value = Number(raw);
      if (!Number.isFinite(value)) {
        return;
      }
      this.frequency = clamp(value, MIN_FREQUENCY, MAX_FREQUENCY);
      this._updateStatus();
    },

    _handleFrequencyChange() {
      const input = this.els["frequency-input"];
      const raw = input ? input.value.trim() : "";
      const parsed = raw === "" ? NaN : Number(raw);
      this.frequency = Number.isFinite(parsed)
        ? clamp(parsed, MIN_FREQUENCY, MAX_FREQUENCY)
        : this._activeFrequency();
      if (input) {
        input.value = formatNumber(this.frequency);
      }
      this._updateStatus();
    },

    _handleLegSegmentInput(kind) {
      const input = this.els[kind === "thigh" ? "thigh-length-input" : "shank-length-input"];
      if (!input || !this.state) {
        return;
      }
      const raw = input.value.trim();
      if (raw === "") {
        return;
      }
      const value = Number(raw);
      if (!Number.isFinite(value)) {
        return;
      }
      const thigh = kind === "thigh" ? value : this.state.thighLength;
      const shank = kind === "shank" ? value : this.state.shankLength;
      this._setLegSegments(thigh, shank);
    },

    _handleLegSegmentChange(kind) {
      const input = this.els[kind === "thigh" ? "thigh-length-input" : "shank-length-input"];
      if (!this.state) {
        return;
      }
      const raw = input ? input.value.trim() : "";
      const parsed = raw === "" ? NaN : Number(raw);
      const current = kind === "thigh" ? this.state.thighLength : this.state.shankLength;
      const value = Number.isFinite(parsed) ? parsed : current;
      const thigh = kind === "thigh" ? value : this.state.thighLength;
      const shank = kind === "shank" ? value : this.state.shankLength;
      this._setLegSegments(thigh, shank);
      const thighInput = this.els["thigh-length-input"];
      const shankInput = this.els["shank-length-input"];
      if (thighInput) {
        thighInput.value = formatNumber(this.state.thighLength);
      }
      if (shankInput) {
        shankInput.value = formatNumber(this.state.shankLength);
      }
    },

    _setLegSegments(thigh, shank) {
      if (!this.state) {
        return;
      }
      this.state.thighLength = this._normalizeLegSegment(thigh);
      this.state.shankLength = this._normalizeLegSegment(shank);
      delete this.state.legLength;
      this._updateModelNote();
      if (this.animation && typeof this.animation.render === "function") {
        this.animation.render(this.state, this.phase);
      }
      this._updateStatus();
    },

    _statusColor(tone) {
      const palette = STATUS_COLORS[this.theme] || STATUS_COLORS.dark;
      return palette[tone] || palette.error;
    },

    _updateStatus() {
      if (!this.Core || !this.state) {
        return { errors: [], warnings: [], sampleCount: 0 };
      }
      let result;
      try {
        result = this.Core.validateState(this.state, this.model, this.frequency);
      } catch (error) {
        result = {
          errors: [`校验异常：${error && error.message ? error.message : error}`],
          warnings: [],
          sampleCount: 0
        };
      }

      this._lastValidation = result;
      const errors = Array.isArray(result.errors) ? result.errors : [];
      const warnings = Array.isArray(result.warnings) ? result.warnings : [];
      const sampleCount = Number.isFinite(result.sampleCount) ? result.sampleCount : 0;

      const sampleElement = this.els["sample-count"];
      if (sampleElement) {
        sampleElement.textContent = `${sampleCount} 帧`;
      }

      const statusElement = this.els.status;
      if (statusElement) {
        let tone = "ok";
        let message = "校验通过";

        if (errors.length > 0) {
          tone = "error";
          message = `校验失败：${errors[0]}`;
          if (errors.length > 1) {
            message += `（共 ${errors.length} 项错误）`;
          }
        } else if (warnings.length > 0) {
          tone = "warn";
          message = `校验通过，警告：${warnings[0]}`;
          if (warnings.length > 1) {
            message += `（共 ${warnings.length} 项警告）`;
          }
        }

        const toneName = tone === "warn" ? "warning" : tone === "error" ? "error" : "ok";
        const toneClasses = tone === "warn"
          ? ["warning", "status-warning"]
          : tone === "error"
            ? ["error", "status-error"]
            : ["ok", "success", "status-ok"];

        message += ` · 采样 ${sampleCount} 帧`;
        statusElement.textContent = message;
        statusElement.title = errors.concat(warnings).join("\n");
        statusElement.dataset.tone = tone;
        statusElement.dataset.state = toneName;
        statusElement.dataset.level = toneName;
        statusElement.style.color = this._statusColor(tone);
        statusElement.classList.remove(
          "status-ok",
          "status-warn",
          "status-warning",
          "status-error",
          "ok",
          "warn",
          "warning",
          "error",
          "success"
        );
        toneClasses.forEach((className) => statusElement.classList.add(className));
      }

      return result;
    },

    _updateCurrentTime() {
      const element = this.els["current-time"];
      if (!element) {
        return;
      }
      if (!this.state) {
        element.textContent = "0.00 s / 0.00 s · 相位 0%";
        return;
      }

      const rawDuration = Number(this.state.duration);
      const duration = Number.isFinite(rawDuration) && rawDuration > 0 ? rawDuration : 0;
      const phase = clamp(this.phase, 0, 1);
      const current = duration * phase;
      element.textContent = `${current.toFixed(2)} s / ${duration.toFixed(2)} s · 相位 ${Math.round(phase * 100)}%`;
    },

    _updatePlayButton() {
      const button = this.els["play-btn"];
      if (!button) {
        return;
      }
      const label = this.playing ? "暂停" : "播放";
      button.textContent = label;
      button.setAttribute("aria-label", label);
      button.setAttribute("aria-pressed", this.playing ? "true" : "false");
    },

    _handleKeydown(event) {
      if (!event || event.defaultPrevented || event.ctrlKey || event.metaKey || event.altKey) {
        return;
      }
      const target = event.target;
      const tagName = target && target.tagName ? target.tagName.toLowerCase() : "";
      if (
        tagName === "input" ||
        tagName === "select" ||
        tagName === "textarea" ||
        tagName === "button" ||
        (target && target.isContentEditable)
      ) {
        return;
      }

      if (event.code === "Space" || event.key === " " || event.key === "Spacebar") {
        event.preventDefault();
        if (!event.repeat) {
          this.togglePlay();
        }
      } else if (event.key === "r" || event.key === "R" || event.code === "KeyR") {
        event.preventDefault();
        if (!event.repeat) {
          this.resetPlayback();
        }
      }
    },

    _handleResize() {
      if (this.animation && typeof this.animation.resize === "function") {
        this.animation.resize();
      }
      if (this.animation && typeof this.animation.render === "function" && this.state) {
        this.animation.render(this.state, this.phase);
      }
      if (this._resizeTimer) {
        clearTimeout(this._resizeTimer);
      }
      this._resizeTimer = setTimeout(() => {
        if (this.editor && typeof this.editor.render === "function") {
          this.editor.render();
        }
      }, 150);
    },

    _export(format) {
      if (!this.Core || !this.state) {
        return false;
      }

      const validation = this._updateStatus();
      if (validation.errors && validation.errors.length > 0) {
        this._showToast(`导出失败：${validation.errors[0]}`, "error");
        return false;
      }

      const frequency = this._activeFrequency();
      const modelId = this.state.model || (this.model && this.model.id) || "gait";
      const extension = format === "csv" ? "csv" : "json";
      const mime = format === "csv" ? "text/csv;charset=utf-8" : "application/json;charset=utf-8";

      try {
        const content = format === "csv"
          ? this.Core.buildCSV(this.state, this.model, frequency)
          : this.Core.buildJSON(this.state, this.model, frequency);
        const sampleCount = Number.isFinite(validation.sampleCount) ? validation.sampleCount : 0;
        this._download(
          `gait-${modelId}-${formatNumber(frequency)}hz.${extension}`,
          content,
          mime
        );
        this._showToast(`已导出 ${extension.toUpperCase()}：${sampleCount} 帧`, "ok");
        return true;
      } catch (error) {
        this._showToast(`导出失败：${error && error.message ? error.message : error}`, "error");
        return false;
      }
    },

    _handleProjectFile(event) {
      const fileInput = this.els["project-file"];
      const file = event && event.target && event.target.files ? event.target.files[0] : null;
      if (fileInput) {
        fileInput.value = "";
      }
      if (!file) {
        return;
      }

      this._readFile(file)
        .then((text) => {
          let data;
          try {
            data = JSON.parse(text);
          } catch (error) {
            throw new Error("JSON 格式无效");
          }
          this._loadProject(data);
        })
        .catch((error) => {
          this._showToast(`加载失败：${error && error.message ? error.message : error}`, "error");
        });
    },

    _readFile(file) {
      if (file && typeof file.text === "function") {
        return file.text();
      }
      return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(String(reader.result || ""));
        reader.onerror = () => reject(reader.error || new Error("读取文件失败"));
        reader.readAsText(file);
      });
    },

    _loadProject(data) {
      if (!data || typeof data !== "object" || Array.isArray(data)) {
        throw new Error("项目文件格式无效");
      }
      if (data.format !== "fourier-grx-gait-project") {
        throw new Error("不是步态编辑器项目文件");
      }
      if (data.version !== 1) {
        throw new Error(`不支持的项目版本：${data.version}`);
      }

      const state = this._normalizeProjectState(data.state);
      this.setState(state);

      const preset = this.Core.presetList().find((item) => item.id === state.preset);
      const presetName = preset ? preset.name : state.preset;
      this._showToast(`已加载项目：${this.model.name} / ${presetName}`, "ok");
    },

    _normalizeProjectState(raw) {
      if (!raw || typeof raw !== "object" || Array.isArray(raw)) {
        throw new Error("项目缺少编辑状态");
      }

      const model = this.Core.getModel(raw.model);
      if (!model) {
        throw new Error(raw.model ? `未知模型：${raw.model}` : "项目缺少模型");
      }

      const presetIds = this.Core.presetList().map((item) => item.id);
      const requestedPreset = raw.preset === "walk" ? "forward" : raw.preset;
      const preset = presetIds.indexOf(requestedPreset) >= 0 ? requestedPreset : "forward";
      const rawDuration = Number(raw.duration);
      const duration = Number.isFinite(rawDuration)
        ? clamp(rawDuration, MIN_DURATION, MAX_DURATION)
        : 4.0;
      const loop = typeof raw.loop === "boolean" ? raw.loop : true;
      const hasThigh = raw.thighLength !== undefined && raw.thighLength !== null;
      const hasShank = raw.shankLength !== undefined && raw.shankLength !== null;
      let thighLength;
      let shankLength;
      if (hasThigh || hasShank) {
        thighLength = this._normalizeLegSegment(hasThigh ? raw.thighLength : DEFAULT_THIGH_LENGTH);
        shankLength = this._normalizeLegSegment(hasShank ? raw.shankLength : DEFAULT_SHANK_LENGTH);
      } else if (raw.legLength !== undefined && raw.legLength !== null) {
        const legacy = this.Core.getLegGeometry(model, raw.legLength);
        thighLength = this._normalizeLegSegment(legacy.thigh);
        shankLength = this._normalizeLegSegment(legacy.shank);
      } else {
        thighLength = DEFAULT_THIGH_LENGTH;
        shankLength = DEFAULT_SHANK_LENGTH;
      }

      if (!raw.curves || typeof raw.curves !== "object" || Array.isArray(raw.curves)) {
        throw new Error("项目缺少曲线数据");
      }

      const curves = {};
      model.joints.forEach((joint) => {
        const points = raw.curves[joint.key];
        if (!Array.isArray(points) || points.length < 2) {
          throw new Error(`曲线 ${joint.label} 至少需要 2 个控制点`);
        }

        const cleaned = [];
        for (let i = 0; i < points.length; i += 1) {
          const point = points[i];
          if (
            !point ||
            typeof point !== "object" ||
            typeof point.p !== "number" ||
            typeof point.v !== "number" ||
            !Number.isFinite(point.p) ||
            !Number.isFinite(point.v)
          ) {
            throw new Error(`曲线 ${joint.label} 第 ${i + 1} 个控制点无效`);
          }
          cleaned.push({
            p: clamp(point.p, 0, 1),
            v: clamp(point.v, joint.min, joint.max)
          });
        }

        cleaned.sort((a, b) => a.p - b.p);
        const unique = [];
        cleaned.forEach((point) => {
          const previous = unique[unique.length - 1];
          if (previous && Math.abs(point.p - previous.p) < 1e-9) {
            unique[unique.length - 1] = point;
          } else {
            unique.push(point);
          }
        });
        if (unique.length < 2) {
          throw new Error(`曲线 ${joint.label} 有效控制点不足 2 个`);
        }
        curves[joint.key] = unique;
      });

      return {
        model: model.id,
        preset,
        duration,
        loop,
        thighLength,
        shankLength,
        curves
      };
    },

    _download(filename, content, mime) {
      const blob = new Blob([content], { type: mime });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = filename;
      link.style.display = "none";
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    },

    _showToast(message, tone) {
      const toast = this.els.toast;
      if (!toast) {
        return;
      }
      const toneName = tone === "error" || tone === "warn" ? tone : "ok";
      toast.textContent = message;
      toast.hidden = false;
      toast.style.opacity = "1";
      toast.dataset.tone = toneName;
      toast.classList.remove(
        "show",
        "visible",
        "active",
        "is-visible",
        "toast-ok",
        "toast-warn",
        "toast-error",
        "ok",
        "warn",
        "warning",
        "error",
        "success"
      );
      toast.classList.add("show", "visible", "active", "is-visible", `toast-${toneName}`);
      if (toneName === "warn") {
        toast.classList.add("warning");
      } else if (toneName === "error") {
        toast.classList.add("error");
      } else {
        toast.classList.add("success");
      }

      if (this._toastTimer) {
        clearTimeout(this._toastTimer);
      }
      this._toastTimer = window.setTimeout(() => {
        toast.classList.remove("show", "visible", "active", "is-visible");
        toast.style.opacity = "0";
        toast.hidden = true;
        this._toastTimer = 0;
      }, TOAST_DURATION);
    },

    _writeStatus(message, tone) {
      const status = this.els.status || document.getElementById("status");
      if (!status) {
        return;
      }
      status.textContent = message;
      status.title = message;
      status.dataset.tone = tone || "error";
      status.style.color = this._statusColor(tone || "error");
    }
  };

  window.GaitApp = GaitApp;

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => GaitApp.init(), { once: true });
  } else {
    GaitApp.init();
  }
})();
