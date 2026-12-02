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

- 支持 M4（4 个旋转关节）和 M4L（4 个旋转关节 + 4 个直线关节）。
- 拖动控制点编辑各关节轨迹，双击空白处添加点，双击控制点删除。
- 二维侧视步态动画；左右髋关节共用同一个髋部连接点。
- 播放 / 暂停、循环、速度调节和相位拖动。
- 预设包括前向行走（Harmonic 轨迹）、原地踏步和站立；前向行走和原地踏步默认每个关节 15 个控制点，站立为 2 个。
- 按 1–1000 Hz 导出 CSV 或 JSON，默认 200 Hz；旋转关节单位为 `rad`，直线关节单位为 `m`。
- 支持保存 / 载入编辑器工程文件，以及亮色 / 暗色主题切换。

## 使用说明

页面直接在浏览器中运行，不需要安装 `fourier_grx` SDK，也不需要连接机器人。建议使用较新的 Chrome、Edge、Firefox 或 Safari。

- 在线地址：`https://fftai.github.io/fourier-grx-M4/demo/gait-editor/`
- 本地源码：`demo/gait-editor/`
- 本地打开方式：直接打开 `demo/gait-editor/index.html`，或在本仓库根目录执行 `python3 -m http.server` 后访问对应路径。

> ℹ️ 当前工具是离线轨迹设计工具，不会向真机下发指令。导出数据用于后续分析或导入流程，真正控制机器人前仍需按 SDK、机型配置和实机标定确认关节顺序、符号与限位。
