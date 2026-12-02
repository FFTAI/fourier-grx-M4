---
layout: default
title: 步态轨迹编辑器
parent: 示例代码
nav_order: 2.4
has_toc: false
---

# 步态轨迹编辑器

一个纯前端的离线步态轨迹编辑工具，用于手动拖动关节曲线、预览外骨骼步态动画，并按指定频率导出关节角度数据。

[打开步态轨迹编辑器](/fourier-grx-M4/demo/gait-editor/){: .btn .btn-purple}

## 功能

- 支持 M4 和 M4L，两者都导出四个旋转关节（左/右髋、左/右膝）。
- 拖动控制点编辑各关节轨迹，双击空白处添加点，双击控制点删除。
- 双窗口二维侧视动画：左侧腾空行走（根节点高度固定），右侧落地行走（根节点随最低脚自适应）；左右髋关节共用同一个髋部连接点。
- 可分别设置动画大腿/小腿长度（默认各 0.5 m，范围各 0.2–1.5 m），只影响动画和 JSON 元数据。
- 播放 / 暂停、循环、速度调节和相位拖动。
- 预设包括前向行走（Harmonic 轨迹）、原地踏步和站立；前向行走和原地踏步默认每个关节 15 个控制点，站立为 2 个。
- 按 1–1000 Hz 导出 CSV 或 JSON，默认 200 Hz；所有关节均为旋转关节，单位为 `rad`。
- 支持保存 / 载入编辑器工程文件（含大腿/小腿长度），以及亮色 / 暗色主题切换。

## 使用说明

页面直接在浏览器中运行，不需要安装 `fourier_grx` SDK，也不需要连接机器人。建议使用较新的 Chrome、Edge、Firefox 或 Safari。

- 在线地址：`https://fftai.github.io/fourier-grx-M4/demo/gait-editor/`
- 本地源码：`demo/gait-editor/`
- 本地打开方式：直接打开 `demo/gait-editor/index.html`，或在本仓库根目录执行 `python3 -m http.server` 后访问对应路径。

## 与 fourier-grx 轨迹回放任务兼容

导出的 JSON 使用 `fourier-grx-gait` v1 规范格式，CSV 是只含时间和关节值的简化导出。M4 与 M4L 都导出相同的四个旋转关节 key 和 SDK 关节名（左/右髋、左/右膝），但两者的关节限位（`min` / `max`）不同。

> ⚠️ 当前 fourier-grx 版本的轨迹回放任务只有 M4L 的 TID 4700（PD）和 4701（PD + 速度前馈），没有 M4 回放任务。该任务只接受 `model.id` 为 `m4l` 的 JSON，`model.id` 为 `m4` 的 JSON 会被拒绝。M4L 文件可复制到 `~/fourier-grx/resource/m4l/trajectory/`。

- M4 JSON 可以被通用加载器 `fourier_grx.tool.fi_trajectory.load_trajectory` 读取（加载器允许 `model.id` 为 `m4`），但不能用于当前 M4L 回放任务。
- CSV 不携带 `model`、`loop`、`kind` 等元数据。M4 与 M4L CSV 的列名完全相同，任务无法区分，会把 M4 CSV 当作 M4L 轨迹按 M4L 限位回放。需要型号或循环信息时请使用 JSON，不要把 M4 CSV 放进 M4L 轨迹目录。
- 两个型号都只导出四个旋转关节：JSON 的 `units` 为 `{ "rotary": "rad" }`，CSV 为 `time_s + 4 个关节列`。JSON 保留 `leg_length_m` / `leg_segments_m` 作为动画元数据。
- JSON 的 `loop: true` 会循环播放到手动停止；CSV 不携带循环信息，按单次播放。
- `joints[].kind` 对读取方是可选的；v1 导出中每个关节都带 `kind: "rotary"` 和 `unit: "rad"`。`joints[].name` 是 SDK 关节名，`samples[].positions` 的键是 `joints[].key`。

完整字段、采样与校验说明见[步态编辑器 README](https://github.com/FFTAI/fourier-grx-M4/blob/main/demo/gait-editor/README.md)。

> ℹ️ 当前工具是离线轨迹设计工具，不会向真机下发指令。导出数据用于后续分析或导入流程，真正控制机器人前仍需按 SDK、机型配置和实机标定确认关节顺序、符号与限位。
