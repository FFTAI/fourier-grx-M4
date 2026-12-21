---
layout: default
title: 机器人关节序列
parent: 参考指南
nav_order: 3.3
has_toc: true
---

# 机器人关节序列

* TOC
{:toc}

在获取关节信息或是发送控制指令时，需要整体发送所有关节的信息。因此需要按照机器人的关节序列进行操作。

当前 `fourier-grx` 仅提供 M4L 系列（`M4LP1` / `M4LT1` / `M4LT2` / `M4LZenoh`）的机器人定义与配置（`config/m4l/`），不包含 M4 机器人实现。SDK 实际使用的关节顺序如下，与 `RobotM4L._init_actuator()` 和 `RobotM4LParam` 中的数组顺序一致；用户在使用时需要注意关节序列的顺序。

## M4L

- 总数：2 + 2 + 2 + 2 = 8
- 左腿：4
    - 旋转关节: 2
    - 直线关节: 2
- 右腿：4
    - 旋转关节: 2
    - 直线关节: 2

| 序号 | 关节名称                     | 具体描述        | IP 地址          |
|----|--------------------------|-------------|----------------|
| 0  | left_hip_pitch_joint     | 左髋 pitch 关节 | 192.168.137.70 |
| 1  | left_knee_pitch_joint    | 左膝 pitch 关节 | 192.168.137.71 |
| 2  | right_hip_pitch_joint    | 右髋 pitch 关节 | 192.168.137.50 |
| 3  | right_knee_pitch_joint   | 右膝 pitch 关节 | 192.168.137.51 |
| 4  | left_thigh_length_joint  | 左大腿长度关节     | 192.168.137.72 |
| 5  | left_shank_length_joint  | 左小腿长度关节     | 192.168.137.73 |
| 6  | right_thigh_length_joint | 右大腿长度关节     | 192.168.137.52 |
| 7  | right_shank_length_joint | 右小腿长度关节     | 192.168.137.53 |
