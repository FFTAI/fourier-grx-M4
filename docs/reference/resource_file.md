---
layout: default
title: 资源文件
parent: 参考指南
nav_order: 3.4
has_toc: true
---

# 资源文件

* TOC
{:toc}

资源文件是 Fourier-GRX SDK 中用于存储和管理机器人的资源数据的文件，通常包括模型文件（机器人模型、神经网络模型）、参考数据、用户名密码信息等。

## 资源文件的路径

资源文件通常存储在 `~/fourier-grx/resource/` 目录下。不同机器人的资源文件存储在不同的子目录中。

例如，M4L 系列机器人（M4LP1 / M4LT1 / M4LT2 / M4LZenoh）的资源文件存储在 `~/fourier-grx/resource/m4l/` 目录下。

## 轨迹资源

M4L 的关节轨迹回放任务（4700–4704）从 `~/fourier-grx/resource/m4l/trajectory/` 读取轨迹文件：

- 目录可以放多个 JSON / CSV / NPZ；任务按 JSON → NPZ → CSV、再按文件名排序生成播放列表，用 `virtual_panel_command_picker_1` 选择索引。
- JSON 推荐使用步态编辑器导出的 `fourier-grx-gait` v1；CSV / NPZ 为简化 / 内部格式。
- 轨迹只包含四个旋转关节 `[左髋, 左膝, 右髋, 右膝]`，角度单位是弧度（rad）。
- 目录内自带三条 M4L 参考轨迹（站立、40% 前向、标准前向）和 README。

格式字段、控制映射与安全行为见[关节轨迹回放](/fourier-grx-M4/docs/tasks/trajectory_playback)；导出方式见[步态轨迹编辑器](/fourier-grx-M4/docs/examples/gait_editor)。
