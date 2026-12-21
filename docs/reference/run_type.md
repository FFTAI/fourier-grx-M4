---
layout: default
title: 运行模式
parent: 参考指南
nav_order: 3.6
has_toc: true
---

# 运行模式

* TOC
{:toc}

在安装 `fourier-grx` 或是重新配置 `fourier-grx` 时，可以选择不同的运行模式。下面是一些相关指令：

- `fourier-grx list`：列出当前的配置参数，其中包括运行模式
- `fourier-grx install`：安装程序软件，安装过程中会提示选择运行模式
- `fourier-grx config`：重新配置启动参数

运行模式清单如下：

- ✅ 表示可用
- ❌ 表示不可用
- ⚠️ 表示尚未发布，功能不完整

| 编号 | 运行模式   | 配置值           | 说明                                     | 终端用户 | 开发用户 |
|----|--------|---------------|----------------------------------------|------|------|
| 1  | 发布模式   | release       | 适用于机器人出厂使用，默认使用 **上位机** 进行机器人控制         | ✅    | ❌    |
| 2  | 调试模式   | debug         | 适用于开发者调试使用，Real 后端 M4L 随包配置默认使用 **键盘** 进行机器人控制 | ❌    | ✅    |
| 3  | 遥操作调试模式 | teleoperation | `config.sh` 菜单描述为“默认使用手柄 + Pico”；当前 `fourier-grx` 随包未提供 teleoperation 配置文件，选择该模式会因缺少 `config_<型号>_<版本>_teleoperation.yaml` 被拒绝 | ❌    | ❌    |
| A  | 开发者模式  | sdk           | 适用于开发者使用 **SDK** 开发库调试使用               | ❌    | ✅    |
| B  | 服务器模式  | server        | 适用于 SDK PubSub 接口，通过 Zenoh 与服务端收发数据        | ❌    | ✅    |
| C  | 离线调试模式 | offline       | 适用于 **离线** 调试使用，仅供内部测试使用               | ❌    | ❌    |

## 调试模式

Real 后端 M4L 随包 debug 配置为 `use_keyboard: true`、`use_joystick: false`，默认通过键盘调用内部算法。任务当前选中和确认的状态会在终端打印出来，如需查看，需通过终端窗口启动程序。键盘默认启用时，方向键切换任务、回车确认，`ESC` 直接触发 `TASK_SERVO_OFF`（36）。
如需改用手柄，请在生效配置中设置 `use_joystick: true` 并关闭键盘；此时任务切换使用手柄的 `L1`、`L2`、`R1`、`R2` 组合实现。

- `L1` 用于任务切换选择，`L2` 在 0.3 秒内**双击**确认执行任务
- `R1` 用于模块切换选择，`R2` 在 0.3 秒内**双击**确认执行模块

> ℹ️ **说明**：
>
> 关于任务和模块的具体描述，以及更多任务功能信息，请参阅 [参考指南 User 接口](/fourier-grx-M4/docs/reference/user) 的 `task/client 接口协议 (指令信息)` 章节的内容。

M4L 实机（M4LT1 / M4LT2 / M4LP1）的 `task_shortcuts` 为 `logo` → 36（`TASK_SERVO_OFF`）、`square` → 4020（`TASK_STAND_CONTROL`）、`triangle` → 4129（`TASK_ROTARY_JOINT_FORWARD_WALK`）；`cross` 与 `circle` 均设为 `None`，当前没有清除故障（34）的手柄快捷映射。键盘快捷键 `esc` 也映射到 36。

按键标签取决于 `peripheral.joystick_type`：

- XBOX：`logo` → Logo 键；`square` → A 键；`triangle` → X 键（`cross` → Y、`circle` → B 未绑定）。
- LUBANCAT（随包 M4L 配置默认）：`logo` → `BTN_MODE`；`square` → `BTN_TL`；`triangle` → `BTN_NORTH`（见 `GamePadControllerLubancat` 与 `PeripheralJoystick.upload`）。

| 功能名称       | 任务编号 | 是否包含模块 | 说明           | 快捷逻辑键与键位 |
|------------|------|----------|----------------|--------------------|
| 执行器失能（软急停） | 36   | 否        | 机器人全身执行器失能任务   | `logo`（XBOX：Logo；LUBANCAT：`BTN_MODE`） |
| 站立姿态控制     | 4020 | 否        | 机器人缓慢移动各关节恢复到站立姿态 | `square`（XBOX：A；LUBANCAT：`BTN_TL`） |
| 被动前向行走     | 4129 | 否        | 被动前向行走任务（v4.4.69 前为 4111） | `triangle`（XBOX：X；LUBANCAT：`BTN_NORTH`） |

## 开发者模式

开发者模式下，用户可以参考开源开发接口进行二次开发，
具体的开发接口和示例程序可以参考：

- 开发接口：[参考指南](/fourier-grx-M4/docs/reference)
- 示例程序：[Wiki-GRx-Deploy](https://github.com/FFTAI/Wiki-GRx-Deploy)
