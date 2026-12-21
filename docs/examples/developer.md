---
layout: default
title: Developer 接口示例
parent: 示例代码
nav_order: 2.2
has_toc: true
---

# Developer 接口示例

* TOC
{:toc}

Fourier-GRX Developer 接口是针对开发者底层开发提供的二次开发接口，
直接调用底层硬件接口，
适用于底层开发。

为确保实时性，这些示例必须在机器人主控电脑上运行。

本页示例使用 M4L 的 Developer 配置：当前 `fourier-grx` 只提供 M4L 机型的实现与配置；旧版 M4 的 `fourier-m4` 已停止维护，资料见 [Fourier-M4 固件](/fourier-grx-M4/docs/release/fourier-m4)。

## 运行方法

> ⚠️ Developer 接口示例本身就是机器人控制程序：它会在自己的进程里初始化硬件并完成控制循环。
> 因此运行前必须先停止机器人上正在运行的 `fourier-grx` 主程序，否则两个进程会同时争用同一批执行器：
>
> ```bash
> # 在机器人主控电脑上停止主程序
> fourier-grx stop
> ```

1. 在机器人主控电脑上启动示例代码，直接进行控制：
    ```bash
    # 激活开发环境（虚拟环境位于 $HOME/fourier-grx/.venv）
    source $HOME/fourier-grx/.venv/bin/activate

    # 克隆示例代码仓库（如尚未克隆）
    git clone https://github.com/FFTAI/fourier-grx-M4.git

    # 进入 demo 目录并运行示例，--config 指定对应机型的配置文件
    cd fourier-grx-M4/demo/developer
    python demo_{示例名称}.py --config=config_M4L_T1_developer.yaml
    ```

   随附的 `config_M4L_T1_developer.yaml` 对应 M4LT1；使用其他机型时需复制并修改其中的 `robot.name`、`fi_fsa`、`fi_ioboard` 等字段。
   启动时先按 `--config` 读取配置并初始化硬件（`control_system.developer_mode(...)`），随后打印 `fourier_core` / `fourier_grx` 的版本信息字典；控制循环运行在示例进程内的后台线程中。示例的算法函数返回后脚本结束；`demo_move_joint.py` 在最终目标下发后显式调用 `os._exit(0)` 退出。若进程未自行退出，可在终端按 `Ctrl+C` 结束。
   注意 `--config` 的相对路径按当前工作目录解析，需要在 `demo/developer` 目录下执行，或者填写绝对路径。

### 注意事项

1. 开发者接口需要更深入的机器人知识
2. 建议先熟悉用户接口再使用开发者接口
3. 请注意备份重要的配置文件
4. 调试时建议在安全环境下进行

## 接口示例

### 系统控制示例

| 示例名称  | 说明          | 代码路径                                      |
|-------|-------------|-------------------------------------------|
| 执行器使能 | 使能机器人执行器    | `demo/developer/demo_servo_on.py`         |
| 执行器失能 | 失能机器人执行器    | `demo/developer/demo_servo_off.py`        |
| 执行器重启 | 重启机器人执行器    | `demo/developer/demo_servo_reboot.py`     |
| 状态监控  | 打印机器人状态信息   | `demo/developer/demo_print_state.py`      |
| 参数配置  | 设置关节 PD 参数（控制模式与 kp / kd） | `demo/developer/demo_set_pid.py`          |
| 零位设置  | 发送 TID 999；M4L 未注册该任务，脚本会警告并忽略，需改用 4103 / 4203（详见脚本内说明） | `demo/developer/demo_set_home.py`         |

### 运动控制示例

| 示例名称 | 说明           | 代码路径                                   |
|------|--------------|----------------------------------------|
| 移动关节 | 以 50 Hz 在约 2 s 内将四个旋转关节移动到预设目标角度（[-0.2, 0.2, -0.2, 0.2] rad），直线关节不动作 | `demo/developer/demo_move_joint.py`    |
