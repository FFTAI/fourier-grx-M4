---
layout: default
title: M4L 机器人
parent: 快速开始
nav_order: 1.5
has_toc: true
---

# M4L 机器人

本页面向首次使用 M4L 系列机器人（M4LT1 / M4LT2 / M4LP1）的开发者，说明开机、登录、启动控制程序、手柄操作、网页调试和运行示例程序的流程。

* TOC
{:toc}

## 前提条件

| 项目 | 要求 |
|------|------|
| 机型 | M4LT1 / M4LT2 / M4LP1。执行器型号、控制周期和急停保护行为见[机型与设备参数](/fourier-grx-M4/docs/hardware/models)。 |
| 网络 | 主控电脑有线网口使用静态 IP `192.168.137.220/24`。20260805 及以后镜像烧录后自动配置；旧镜像由 `fourier-grx install` 在首次安装时配置。现场没有路由器时，按[网络连接与远程登录](/fourier-grx-M4/docs/usage/network_connection)通过笔记本或平板共享 WiFi 到有线网口。 |
| 手柄 | USB 手柄连接到主控电脑。 |
| 急停 | 位置：背包上的红色硬件急停按钮。 |

## 开机与登录

### 开机

1. 确认硬件急停按钮已松开。
2. 按下背包上的电源按钮（电池图标）。
3. 确认所有关节执行器指示灯为**紫色慢闪**，表示执行器处于正常工作状态。

### 本地登录

连接主控电脑的 HDMI 显示器和 USB 键盘鼠标，开机后进入系统桌面。

| 项目 | 值 |
|------|-----|
| 用户名 | `cat` |
| 密码 | `temppwd` |

### 远程登录

将电脑配置到同一网段后，通过 SSH 登录：

```bash
ssh cat@192.168.137.220
```

用户名和密码与本地登录相同。

## 启动控制程序

机器人出厂时预装 `fourier-grx` 软件包，但预装不等于已完成首次安装：`dpkg` 只安装 `fourier-grx` 命令本身，`~/fourier-grx` 运行内容、有线网络静态 IP、机型与运行模式由 `fourier-grx install` 配置。见[固件安装](/fourier-grx-M4/docs/quickstart/firmware_install)。

已安装的设备仅升级版本时，使用[固件更新](/fourier-grx-M4/docs/quickstart/firmware_update)。

确认 USB 手柄（或键盘）已连接到主控电脑，然后在主控电脑上启动控制程序：

```bash
fourier-grx start
```

启动后终端显示当前任务。进程立即退出或报错时，按[失败处理](#失败处理)排查。

## 手柄操作

随包 M4L debug 配置默认启用键盘（`use_keyboard: true`）、关闭手柄（`use_joystick: false`）；如需使用手柄，请在生效配置中设置 `use_joystick: true` 并关闭 `use_keyboard`，详见[运行模式](/fourier-grx-M4/docs/reference/run_type)。按键标签取决于 `peripheral.joystick_type`：随包配置默认为 `LUBANCAT`；XBOX 布局下 `square` 对应 A、`triangle` 对应 X、`logo` 对应 Logo。其他手柄的按键名称可能不同，操作前在 `fourier-grx start` 终端确认当前任务。

### 正常操作

1. 启用 `use_joystick: true` 后，按行走快捷键（`triangle`；XBOX 布局为 `X`）进入**行走状态**。
2. 腿部关节解锁，机器人进入可行走状态。

### 异常与急停

| 触发 | 软件响应 | 恢复 |
|------|----------|------|
| 手柄 `logo` 键 | 立即停止所有动作，全部关节失能 | 排除异常后重新使能并切换任务 |
| 硬件急停（M4LT2） | 自动切换到高阻尼保护 `TASK_ROTARY_JOINT_HIGH_DAMPING`（TID 4600） | 排除触发原因后，手动切换到其他任务，如 `TASK_STAND_CONTROL` |
| 硬件急停（M4LT1 / M4LP1） | 保护路径切换到 `TASK_SERVO_OFF`（TID 36）；命令可达时关节不再输出力矩 | 排除触发原因后重新使能 |

`logo` 失能后机器人会瘫软，按下 `logo` 键前必须做好承托，防止机器人磕碰。

M4LT2 进入高阻尼后，仅在 38V 母线仍供电且命令可达时，旋转关节保持使能并输出阻尼力矩；肢体仍可能缓慢移动或下垂，需要外部承托。非旋转关节的实际状态取决于先前任务。该模式持续到手动切换任务。

高阻尼与 `logo` 键的失能流程不同；失能和高阻尼都不等于独立物理断电。详见[高阻尼保护任务说明](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)和[电气与安全链路](/fourier-grx-M4/docs/hardware/electrical_safety)。

高阻尼保护自 `fourier-grx` v4.4.3 起提供，仅适用于 M4LT2；版本差异见[更新日志](/fourier-grx-M4/docs/changelog)。

## 局域网网页调试

控制程序启动后，可在主控电脑运行网页调试服务：

```bash
fourier-grx web
```

`fourier-grx web` 通过 UDP 广播自动发现机器人，无需填写 IP。跨网段等原因导致发现失败时，指定机器人 IP：

```bash
fourier-grx web --host 192.168.137.220
```

在同一局域网内任意电脑的浏览器打开 `http://192.168.137.220:8000`。

| 功能 | 说明 |
|------|------|
| 实时状态 | 连接状态、当前任务、错误码、电池、IMU 姿态、关节位置 / 速度 / 力矩，约 10 Hz 刷新 |
| 任务下发 | 按分组列出全部任务按钮；失能、重启、设零点等危险命令需二次确认；右下角常驻急停按钮 |
| 虚拟面板 | 滑条、开关与 start / stop / pause / resume，可替代手柄调参与启停任务 |
| 运行日志 | 每次下发的任务命令、摇杆与面板数据打印在 `fourier-grx web` 所在终端 |

> ⚠️ **注意**
>
> - 面板改动不会自动下发，需点击卡片上的「下发」按钮。
> - PAUSE 置位后跨任务保持，RESUME 解除暂停信号，可能立即恢复轨迹回放。行走或踏步任务锁存暂停后，解除信号还需重新进入任务。
> - Web 急停请求成功只表示本地 UDP 已发送，需核对机器人状态确认执行结果。
> - 摇杆与面板的值在机器人侧锁存：最后一次下发的值持续生效，直到被新值覆盖；切换任务不会重置锁存值。「复位」只将指针归零，不会让机器人停止。

参数与端口说明见[命令行工具 · `fourier-grx web`](/fourier-grx-M4/docs/reference/command_line_tool#fourier-grx-web-详细说明)。

> ℹ️ 患者管理、训练设置、训练报告和脑电接入由现场 M4 上位机提供；`fourier-grx web` 用于工程调试和快速排查。

## 二次开发

开发环境通过 `fourier-grx setup_uv`（Python 3.11）或 `fourier-grx setup_uv_py310`（Python 3.10）搭建（需联网）；完整命令与验证方式见[示例代码 · 二次开发环境配置](/fourier-grx-M4/docs/examples#二次开发环境配置)。以下步骤假设环境已搭建。

### 同步示例代码

```bash
git clone https://github.com/FFTAI/Wiki-GRx-Deploy.git --branch=FourierM4L
cd $HOME/Wiki-GRx-Deploy
```

### 启动 SDK 控制程序

按机型选择配置文件：

| 机型 | 配置文件 |
|------|----------|
| M4LT1 | `$HOME/fourier-grx/config/m4l/config_M4L_T1_sdk.yaml` |
| M4LT2 | `$HOME/fourier-grx/config/m4l/config_M4L_T2_sdk.yaml` |
| M4LP1 | `$HOME/fourier-grx/config/m4l/config_M4L_P1_sdk.yaml` |

```bash
source $HOME/fourier-grx/.venv/bin/activate

# M4LT1
$HOME/fourier-grx/run.bin --config=$HOME/fourier-grx/config/m4l/config_M4L_T1_sdk.yaml

# M4LT2
$HOME/fourier-grx/run.bin --config=$HOME/fourier-grx/config/m4l/config_M4L_T2_sdk.yaml

# M4LP1
$HOME/fourier-grx/run.bin --config=$HOME/fourier-grx/config/m4l/config_M4L_P1_sdk.yaml
```

终端出现 `You can start playing with the robot right now.` 时，表示程序启动成功。

### 运行示例程序

```bash
python $HOME/Wiki-GRx-Deploy/user/demo_walk.py
```

该示例进入行走状态，可在主控电脑或已安装同一 SDK 环境的同局域网电脑上运行。

## 验证

完成上述步骤后，逐项确认：

| 检查项 | 通过标准 |
|--------|----------|
| 远程登录 | `ssh cat@192.168.137.220` 进入主控电脑命令行 |
| 控制程序 | `fourier-grx start` 终端显示当前任务，进程不退出 |
| 网页调试 | 浏览器打开 `http://192.168.137.220:8000`，实时状态正常刷新 |
| 示例程序 | `python $HOME/Wiki-GRx-Deploy/user/demo_walk.py` 启动后，机器人进入行走状态 |

## 失败处理

| 现象 | 检查与处理 | 参考 |
|------|------------|------|
| `fourier-grx: command not found` | 软件包未安装；完成 `dpkg` 安装和 `fourier-grx install`，并选择机型与运行模式 | [固件安装](/fourier-grx-M4/docs/quickstart/firmware_install) |
| 启动提示配置文件不存在或机型未注册 | 运行 `fourier-grx list` 查看当前配置，运行 `fourier-grx config` 重新选择机型与运行模式 | [初始化问题](/fourier-grx-M4/docs/faq/initialize)、[固件安装](/fourier-grx-M4/docs/quickstart/firmware_install) |
| 无法 `ping` 或 SSH 连接 `192.168.137.220` | 检查网线和网段；旧镜像可能仍为 DHCP；无路由器时使用网络共享 | [网络连接与远程登录](/fourier-grx-M4/docs/usage/network_connection) |
| 执行器自检失败 | 确认硬件急停已松开、执行器已供电、指示灯为紫色慢闪 | [初始化问题 · 执行器自检失败](/fourier-grx-M4/docs/faq/initialize#执行器自检失败) |
| 手柄无响应或按键不符 | 检查 USB 连接；以 `fourier-grx start` 终端显示的任务为准，并确认所用手柄的按键映射 | [手柄行为](/fourier-grx-M4/docs/reference/task_lifecycle#9-手柄行为) |
| 网页无法打开 | 确认电脑与机器人同网段、端口 `8000` 未被占用（可改用 `--port 8080`）、`--host` 指向机器人；`--bind` 不应为 `127.0.0.1` | [命令行工具 · `fourier-grx web`](/fourier-grx-M4/docs/reference/command_line_tool#fourier-grx-web-详细说明) |
| 急停后机器人不运动 | M4LT2 高阻尼需手动切换任务；`logo` 失能或 `TASK_SERVO_OFF` 后需重新使能 | [高阻尼保护](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)、[电气与安全链路](/fourier-grx-M4/docs/hardware/electrical_safety) |

## 相关链接

- [固件安装](/fourier-grx-M4/docs/quickstart/firmware_install)：首次安装、网络配置与机型选择
- [固件更新](/fourier-grx-M4/docs/quickstart/firmware_update)：已安装设备的版本升级
- [网络连接与远程登录](/fourier-grx-M4/docs/usage/network_connection)：无路由器时的网络共享与 SSH 登录
- [命令行工具](/fourier-grx-M4/docs/reference/command_line_tool)：`fourier-grx start`、`web`、`config` 等命令
- [示例代码](/fourier-grx-M4/docs/examples)：开发环境、User API 与 Developer API 示例
- [机型与设备参数](/fourier-grx-M4/docs/hardware/models)：M4L 各机型的执行器、控制周期与保护行为
