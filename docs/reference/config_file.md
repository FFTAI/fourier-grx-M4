---
layout: default
title: 启动配置文件
parent: 参考指南
nav_order: 3.5
has_toc: true
---

# 启动配置文件

* TOC
{:toc}

启动配置文件是 Fourier-GRX SDK 中用于配置机器人的启动参数的文件。用户可以通过修改该文件来实现对机器人的个性化配置。

## 启动配置文件的路径

启动 `fourier-grx` 时，需要通过 `--config` 参数指定启动配置文件的路径。
在使用 `fourier-grx start` 启动机器人时，具体使用的配置文件信息可以在 `~/fourier-grx/run.sh` 文件中找到。

启动时使用哪个配置文件，取决于 `run.sh` 文件中的 `robot_type`, `robot_version` 和 `run_type` 字段。
这些字段的值既可以通过 `fourier-grx config` 命令行工具进行修改，也可以直接在 `run.sh` 文件中修改。

比如，如果用户希望启动自定义的机器人配置文件 `config_M4L_T1_custom.yaml`，可以在 `run.sh` 文件中将 `run_type` 字段修改为 `custom`：

```bash
robot_type="M4L"
robot_version="T1"

run_type="custom"

# 此时，用 fourier-grx start 命令启动机器人时，将会使用 ~/fourier-grx/config/m4l/config_M4L_T1_custom.yaml 作为配置文件。
```

## 启动配置文件的内容

启动配置文件是一个 YAML 格式的文件，包含了机器人的各种配置参数。以下是一些常见的配置项。

> ℹ️ 表中的“默认值”以随包 release / sdk 配置为基线。字段完全缺省时，代码有自己的回退值：`log_config` 为 `false`，`log_level` 为 `"error"`，`log_file` 为 `null`，`device_connected` 为 `false`，`mode` 为 `"debug"`，`hardware_type` 为 `"X64"`，`hardware_layer` 为 `"fourier-core"`，`system` 为 `"Linux"`；`peripheral.joystick_type` 为 `"XBOX"`，其余 `peripheral.use_*` 为 `false`；`communication.enable` 为 `false`，`communication.period` 与 `record.period` 为 `1.0 s`（`communication.type` 缺失时按 Zenoh 选择）。自定义配置应显式写入所需值，不要依赖代码回退。

### 日志相关

| 配置项        | 说明                             | 数据类型    | 默认值    | 可选项                                          | 用户可修改 |
|------------|--------------------------------|---------|--------|----------------------------------------------|-------|
| log_config | 是否打印启动配置信息                     | boolean | false  | true, false                                  | 是     |
| log_level  | 日志级别                           | string  | "none" | "none", "trace", "debug", "warning", "error" | 是     |
| log_file   | 日志文件名前缀；实际文件名追加 `_YYYYMMDD_HHMMSS.log`，为 null 时关闭文件日志 | string  | null   | "filename", null                             | 是     |

### 控制系统相关

| 配置项              | 说明     | 数据类型    | 默认值     | 可选项                | 用户可修改 |
|------------------|--------|---------|---------|--------------------|-------|
| device_connected | 是否连接设备 | boolean | true    | true, false        | 是     |
| hardware_type    | 硬件类型   | string  | "X64"   |                    | 否     |
| hardware_layer   | 硬件层实现 | string  | "fourier-core" | "fourier-core", "Zenoh" | 否     |
| system           | 系统类型   | string  | "Linux" |                    | 否     |
| mode             | 运行模式（随包 M4L 配置均为 "debug"） | string  | "debug" | "debug", "release" | 否     |

### 调试相关

| 配置项                                           | 说明                         | 数据类型    | 默认值   | 可选项         | 用户可修改 |
|-----------------------------------------------|----------------------------|---------|-------|-------------|-------|
| debug: print_imu_state                        | 是否打印 IMU 原始状态信息            | boolean | false | true, false | 是     |
| debug: print_joint_position_state             | 是否打印 关节 原始位置状态信息           | boolean | false | true, false | 是     |
| debug: print_joint_velocity_state             | 是否打印 关节 原始速度状态信息           | boolean | false | true, false | 是     |
| debug: print_joint_effort_state               | 是否打印 关节 原始力矩状态信息           | boolean | false | true, false | 是     |
| debug: print_joint_current_state              | 是否打印 关节 原始电流状态信息           | boolean | false | true, false | 是     |
| debug: print_joint_urdf_position_state        | 是否打印 关节 对应 URDF 文件位姿位置状态信息 | boolean | false | true, false | 是     |
| debug: print_peripheral_virtual_joystick      | 是否打印 外设 虚拟摇杆状态信息           | boolean | false | true, false | 是     |
| debug: print_peripheral_virtual_teleoperation | 是否打印 外设 虚拟遥操作状态信息          | boolean | false | true, false | 是     |
| debug: allow_clear_flag_calibration           | 是否允许 `clear_flag_robot_calibration` 清除机器人校准标志 | boolean | false | true, false | 仅调试 |
| debug: prismatic_joint_move_offset_max        | MoveOffset 单次相对调节限幅（m），最大 0.098 | float | 0.02 | (0, 0.098] | 仅调试 |

代码还读取以下 `debug` 开关（均为 boolean，默认 false）：`print_joint_urdf_velocity_state`、`print_joint_urdf_effort_state`、`print_peripheral_virtual_keyboard`、`print_peripheral_virtual_mouse`、`print_peripheral_virtual_panel`、`print_joint_application_position_state`、`print_joint_application_velocity_state`、`print_joint_application_effort_state`。

### 子功能模块相关

| 配置项                   | 说明                                           | 数据类型    | 默认值   | 可选项         | 用户可修改           |
|-----------------------|----------------------------------------------|---------|-------|-------------|-----------------|
| dynalink: enable      | 是否启用动态连接数据传输功能                              | boolean | true | true, false | 是               |
| sync: enable          | 是否启用内部同步子进程（SyncClient；也是旧版 `comm` 线程的唯一启动入口；需要 dynalink:enable=true 才能读取机器人数据） | boolean | false | true, false | 否（随包配置未启用） |
| rerun: enable         | 是否启用 rerun 绘图功能（需要 dynalink:enable=true）     | boolean | false | true, false | 是               |
| dds: enable           | 是否启用 DDS 子进程（需要 dynalink:enable=true）        | boolean | false | true, false | 是（随包配置均为 false） |
| comm: enable          | 是否启用旧版通信适配线程；仅当 `sync.enable=true` 时在同步子进程中启动，并需配置 `comm.use_*` 协议开关 | boolean | false | true, false | 否（随包未提供 `comm` 段） |
| teleoperation: enable | 是否启用遥操作子进程（读取 `teleoperation.hardware_type` 等键；当前 M4L 任务未读取虚拟遥操作字段） | boolean | false | true, false | 是（随包未提供配置） |
| pubsub: enable        | 是否启用 Zenoh PubSub 状态发布 | boolean | false | true, false | 是（server 配置为 true） |

### 资源文件相关

| 配置项            | 说明                                                        | 数据类型    | 默认值                            | 可选项                   | 用户可修改      |
|----------------|-----------------------------------------------------------|---------|--------------------------------|-----------------------|------------|
| resource: path | 资源文件路径                                                    | string  | "~/fourier-grx/resource/m4l"   | "path/to/resource"    | 是          |
| record: enable | 是否启用数据日志记录功能（记录关节位置、速度等信息，方便调试，需要 dynalink:enable=true） | boolean | false                          | true, false           | 是          |
| record: path   | 数据日志记录文件路径                                                | string  | "~/fourier-grx/record/m4l"     | "path/to/record_file" | 是          |
| record: period | 数据日志记录周期                                                    | float   | 0.02（随包 release / debug；缺省回退 1.0 s） | 秒（s） | 是          |

### 外设相关

| 配置项                                   | 说明          | 数据类型    | 默认值      | 可选项                  | 用户可修改 |
|---------------------------------------|-------------|---------|----------|----------------------|-------|
| peripheral: use_joystick              | 是否使用手柄控制    | boolean | false    | true, false          | 是     |
| peripheral: joystick_type             | 手柄类型        | string  | "LUBANCAT" | "XBOX", "PS4", "PS5", "GAMESIR", "LUBANCAT" | 是 |
| peripheral: use_keyboard              | 是否使用键盘控制    | boolean | false    | true, false          | 是     |
| peripheral: keyboard_type             | 键盘类型        | string  | "STANDARD" | "STANDARD"           | 是     |
| peripheral: use_virtual_panel         | 是否启用虚拟面板（web 上位机 / 掌机下发面板参数） | boolean | true     | true, false          | 是     |
| peripheral: use_virtual_user          | 是否启用虚拟用户参数（web 上位机 / 掌机下发腿长等） | boolean | true     | true, false          | 是     |
| peripheral: use_virtual_joystick      | 是否使用虚拟手柄控制（旧配置键）  | boolean | false    | true, false          | 是     |
| peripheral: use_virtual_keyboard      | 是否启用虚拟键盘输入（`grx/client` 虚拟键盘字段） | boolean | false | true, false | 是 |
| peripheral: use_virtual_mouse         | 虚拟鼠标输入；当前 `fourier_core` 配置解析不保留该键，YAML 中设置无效 | boolean | false    | true, false          | 否（当前解析未传递） |
| peripheral: use_virtual_teleoperation | 是否使用虚拟遥操作控制（当前 M4L 任务未读取该虚拟外设） | boolean | false    | true, false          | 是     |

### 机器人相关

| 配置项                         | 说明        | 数据类型   | 默认值      | 可选项                                   | 用户可修改 |
|-----------------------------|-----------|--------|----------|-----------------------------------------|-------|
| robot: name                 | 机器人名称     | string | 按机型      | "M4LP1", "M4LT1", "M4LT2", "M4LZenoh" | 否     |
| robot: backend              | 机器人通信后端类型 | string | 必填       | "Real", "Zenoh"                         | 否     |
| robot: control_period       | 控制周期      | float  | 按机型：P1/Zenoh 0.02，T1 0.01，T2 0.005；server 配置均为 0.0025；缺省回退 0.02 | 单位为秒（s） | 否     |
| communication: enable       | 是否启动通信服务端（`SyncServer` 与通信循环） | boolean | true（随包 Real M4L 的 release/debug/sdk/offline/dev；server/client 未设置，回退 false，通信循环不启动） | true, false | 否     |
| communication: type         | 通信后端类型 | string | 随包 Real M4L 的 release/debug/sdk/offline/dev 配置为 "socket"；字段缺省时按 Zenoh 选择（`config_M4L_Zenoh_debug.yaml` 省略此键；`*_server.yaml` / `*_client.yaml` 无 `communication` 段） | "socket", "zenoh" | 否     |
| communication: period       | 通信周期      | float  | 0.02（缺省回退 1.0 s）     | 单位为秒（顶层 `communication` 段）              | 否     |

> ⚠️ `robot.backend` 不会自动补默认值。`M4LP1` / `M4LT1` / `M4LT2` 使用 `"Real"`；`M4LZenoh` 必须使用 `"Zenoh"`。名称与后端组合未注册时，程序会在启动时报错（配置校验对缺省的 `backend` 只打印告警，但 `RobotFactory` 会用 `(name, None)` 查找并抛出未注册错误）。

> ℹ️ **机器人型号说明**
>
> 机器人型号必须按实机选择。执行器型号、协议、控制周期和保护行为见 [机型与设备参数](/fourier-grx-M4/docs/hardware/models)。

### 传感器相关

> ℹ️ M4L 系列机器人当前版本暂未集成 IMU 等外置传感器配置项。传感器数据（如电池状态）通过 IO 板获取，相关配置请参见 [IO 板相关](#io-板相关)。

### 执行器相关

| 配置项                   | 说明        | 数据类型           | 默认值         | 可选项         | 用户可修改   |
|-----------------------|-----------|----------------|-------------|-------------|---------|
| actuator: comm_enable | 是否启用执行器通信 | array(boolean) | [true, ...] | true, false | 是（谨慎修改） |

| 配置项             | 说明       | 数据类型   | 默认值        | 可选项 | 用户可修改 |
|-----------------|----------|--------|------------|-----|-------|
| fi_fsa: version | FSA 库版本号 | string | 按机型：P1 / T1 "v2_async"，T2 "v3_async" | "v2_async", "v3_async" | 否     |
| fi_fsa: expected_firmware_version | 期望的 FSA 固件版本；与实际不一致时打印警告并置 `flag_version_check_error` | string | T2 为 "3.104.225.222"；P1 / T1 未设置 | 版本字符串 | 是 |
| fi_fsa: data_upload_frequency | FSA 数据上传频率（仅 v2_async，P1/T1） | int | P1 200，T1 500（缺省回退 500）；T2 使用 v3_async，固定 500 Hz，不读取此键 | Hz | 否 |

> ℹ️ `fi_fsa.version` 必须与实机执行器协议匹配，切换机型时不要沿用其他机型的值。机型与协议的对应关系见 [机型与设备参数](/fourier-grx-M4/docs/hardware/models)。

### IO 板相关

IO 板（IOBoard）用于读取机器人电池状态和急停按钮信号。SDK 通过启动配置中的 `fi_ioboard` 段加载对应驱动，当前 P1、T1、T2 的实机运行配置均声明了该段（离线与纯客户端配置除外）；实际装配、接口与急停链路以对应机型的规格书和实机为准，机型差异见 [机型与设备参数](/fourier-grx-M4/docs/hardware/models)。硬件接口、UDP 指令和 Python 调用见 [IO Board 文档](/fourier-grx-M4/docs/ioboard)；本节只列出 M4 SDK 侧的 `fi_ioboard` 配置项。

| 配置项                                | 说明              | 数据类型   | 默认值        | 可选项 | 用户可修改 |
|------------------------------------|-----------------|--------|------------|-----|-------|
| fi_ioboard: version                | IOBoard 库版本号    | string | "v1_async" |     | 否     |
| fi_ioboard: expected_firmware_version | IOBoard 期望固件版本；与实际不一致时打印警告并置 `flag_version_check_error` | string | P1 / T1 为 "1.0.0.2"，T2 为 "1.0.0.3" | 版本字符串 | 是 |
| fi_ioboard: data_upload_frequency  | IOBoard 数据上传频率  | int    | 1          | Hz  | 否     |

| 调试配置项                      | 说明                | 数据类型    | 默认值   | 可选项         | 用户可修改 |
|----------------------------|--------------------|---------|-------|-------------|-------|
| debug: print_ioboard_state | 是否打印 IOBoard 原始状态 | boolean | false | true, false | 是     |

### Zenoh 相关

| 配置项                    | 说明                                                     | 数据类型 | 默认值                          | 可选项                  | 用户可修改 |
|------------------------|--------------------------------------------------------|------|------------------------------|----------------------|-------|
| zenoh: authentication  | 是否启用 Zenoh 认证                                         | boolean | false（代码回退 false）           | true, false          | 是     |
| zenoh: path            | Zenoh 配置目录（放置 `user.yaml` 与 `credentials.txt`）           | string  | "~/fourier-grx/resource/zenoh" | "path/to/zenoh"      | 是     |

