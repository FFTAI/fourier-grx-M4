---
layout: default
title: User 接口示例
parent: 示例代码
nav_order: 2.1
has_toc: true
---

# User 接口示例

* TOC
{:toc}

Fourier-GRX User 接口适用于高层应用开发，通过网络与机器人通信。

您可以在机器人主控电脑或任何与机器人同一局域网的计算机上运行这些示例。

本页示例面向 M4L 系列机器人：当前 `fourier-grx` 只提供 M4L 的配置与实现；旧版 M4 的 `fourier-m4` 已停止维护，资料见 [Fourier-M4 固件](/fourier-grx-M4/docs/release/fourier-m4)。

## 运行方法

1. 在机器人主控电脑上配置 `fourier-grx` 运行模式：
   ```bash
   # 修改 fourier-grx 配置
   fourier-grx config

   # 运行模式选择「开发者模式」(sdk)
   ```

   User 接口示例依赖机器人的 UDP 通信通道，因此启动后使用的配置文件中必须包含：

   ```yaml
   dynalink:
     enable: true

   communication:
     enable: true
     period: 0.02  # 50Hz
     type: "socket"
   ```

   Real 后端 M4L（P1 / T1 / T2）的 `release`、`debug` 与 `sdk` 配置文件均已默认带有以上字段，无需手动补充 `communication` 段。`sdk` 配置也已默认开启 `peripheral.use_virtual_panel` 和 `peripheral.use_virtual_user`，可直接运行虚拟面板示例。
   可用 `fourier-grx list` 查看当前生效的配置文件路径。

2. 在机器人主控电脑上启动 Fourier-GRX 主程序：
    ```bash
    # 运行 `fourier-grx` 主程序
    fourier-grx start
    ```

3. 运行示例程序（可在远程电脑上执行）：
    ```bash
    # 激活开发环境（虚拟环境位于 $HOME/fourier-grx/.venv）
    source $HOME/fourier-grx/.venv/bin/activate

    # 克隆示例代码仓库（如尚未克隆）
    git clone https://github.com/FFTAI/fourier-grx-M4.git

    # 进入 demo 目录并运行示例
    cd fourier-grx-M4/demo/user
    python demo_{示例名称}.py
    ```

   运行成功后终端会先打印 `等待连接到机器人...`，随后打印 `已连接到机器人 <机器人IP>:<端口>`（默认 `5566`）；任务指令类示例会打印所发送的消息内容并在约 1 s 后自动退出，`demo_virtual_panel.py` 行走约 5 s 后停止，`demo_get_state.py` 与 `demo_heartbeat.py` 持续运行，按 `Ctrl+C` 退出。
   若长时间停在“等待连接到机器人...”，请检查机器人是否已 `start`、`communication.enable` 与 `dynalink.enable` 是否为 `true`，以及两台机器是否在同一局域网。

### 最佳实践

- 建议使用多个终端窗口同时运行和监控程序
- 远程控制时请确保网络连接稳定
- 运行示例前请仔细阅读相关安全说明

![终端示例](/fourier-grx-M4/assets/images/example_user_terminal.png)

## 接口示例

### 基础控制示例

| 示例名称  | 说明        | 代码路径                               |
|-------|-----------|------------------------------------|
| 执行器使能 | 使能机器人执行器  | `demo/user/demo_servo_on.py`       |
| 执行器失能 | 失能机器人执行器  | `demo/user/demo_servo_off.py`      |
| 执行器重启 | 重启机器人执行器  | `demo/user/demo_servo_reboot.py`   |
| 清除故障  | 清除机器人报警状态 | `demo/user/demo_clear_fault.py`    |
| 设置零位  | 发送 TID 999；M4L 未注册该任务，需改用 4103 / 4203（详见脚本内说明） | `demo/user/demo_set_home.py`       |
| 清除保护标志 | 清除过载 / 力矩保护标志（robot topic） | `demo/user/demo_clear_protection.py` |
| 状态读取  | 读取任务状态、关节位置、IMU、电量等（task / robot / grx topic） | `demo/user/demo_get_state.py` |
| 上位机心跳 | 持续写入心跳字段（comm topic），配合断连保护机制使用 | `demo/user/demo_heartbeat.py` |

### 运动控制示例

| 示例名称 | 说明          | 代码路径                            |
|------|-------------|-----------------------------------|
| 关节测试 | 发送 TID 902；M4L 未注册该任务，需改用 4100 / 4200（详见脚本内说明） | `demo/user/demo_test_joint.py`    |
| 行走控制 | 发送 TID 965 启动行走任务；开始行走仍需手柄、虚拟摇杆或虚拟面板给出开始指令 | `demo/user/demo_walk.py`          |
| 虚拟面板控制 | 通过虚拟面板设置步长/速度并控制行走（grx topic，需开启 `peripheral.use_virtual_panel`） | `demo/user/demo_virtual_panel.py` |

### UDP 纯 socket 示例（无 SDK 依赖）

以下示例仅使用 Python 标准库（`socket` + `struct`）实现，无需安装 `fourier_grx` SDK 或任何第三方包，详见 `demo/udp/README.md`：

| 示例名称   | 说明                              | 代码路径                        |
|--------|---------------------------------|-----------------------------|
| 执行器使能  | 通过 UDP 使能机器人执行器                 | `demo/udp/demo_servo_on.py` |
| 执行器失能  | 通过 UDP 失能机器人执行器                 | `demo/udp/demo_servo_off.py` |
| 执行器重启  | 通过 UDP 重启机器人执行器                 | `demo/udp/demo_servo_reboot.py` |
| 清除故障   | 通过 UDP 清除机器人报警状态                | `demo/udp/demo_clear_fault.py` |
| 行走控制   | 启动被动前向行走任务（4129；v4.4.69 前为 4111），通过虚拟面板开始行走，5 秒后发送 5 次停止指令，最多等待 3 秒核对任务结束标志 | `demo/udp/demo_walk.py`     |
| 状态读取   | 接收并打印机器人状态（task / comm topic）   | `demo/udp/demo_get_state.py` |
| 清除保护标志 | 清除过载 / 力矩保护标志（robot topic）      | `demo/udp/demo_clear_protection.py` |
| 虚拟面板控制 | 通过虚拟面板设置步长/速度并控制行走（grx topic）   | `demo/udp/demo_virtual_panel.py` |
| 虚拟摇杆输入 | 写入虚拟摇杆轴状态（grx topic）             | `demo/udp/demo_virtual_joystick.py` |
| 上位机心跳  | 持续写入心跳字段，演示断连保护机制               | `demo/udp/demo_heartbeat.py` |
