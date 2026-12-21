---
layout: default
title: 初始化问题
parent: 常见问题
nav_order: 6.3
---

# 初始化问题

## 配置文件错误

**现象**：机器人初始化失败，提示配置文件错误。

**解决方案**：

1. 确认机器人型号配置正确，参见 [固件安装](/fourier-grx-M4/docs/quickstart/firmware_install)
2. 重启机器人后重试

## 启动报错速查

### 找不到配置文件：`FourierConfig [Errno 2] No such file or directory`

**现象**：启动时提示 `FourierConfig [Errno 2] No such file or directory` 和 `Please check config file exist`，程序在读取 YAML 阶段退出。

**处理**：

1. 先运行 `fourier-grx list` 查看当前生效的 `config file path`，核对路径中的机型与运行模式
2. 如果路径包含错误机型（例如 M4L 选了不存在的 T3），或 `run_type` 对应的配置文件不存在（例如 M4L 没有随包提供 `teleoperation` 配置），运行 `fourier-grx config` 重新选择实际随包的组合
3. 使用自定义 YAML 时，先确认文件已存在，且位于 `~/fourier-grx/config/<机型小写>/config_<机型>_<版本>_<run_type>.yaml` 对应的位置
4. 路径规则见 [启动配置文件](/fourier-grx-M4/docs/reference/config_file)，命令说明见 [命令行工具](/fourier-grx-M4/docs/reference/command_line_tool)

`fourier-grx start` 会在启动控制程序前检查配置文件是否存在，缺失时直接提示并退出，不会启动控制程序；`fourier-grx config` 会拒绝写入随包不存在的机型/模式组合，并保留原有配置。自 `fourier-grx` v4.4.100 起，安装过程中只有执行 `config.sh` 阶段发生配置失败、脚本退出或收到 INT / TERM / HUP 时，才会自动从 `~/fourier-grx-bak/run.sh` 恢复旧配置；解压或 `setup.sh` 阶段中断不会自动恢复 `run.sh`，旧配置仍保留在 `~/fourier-grx-bak/run.sh`（详见[安装问题](/fourier-grx-M4/docs/faq/install)）。`fourier-grx config` 写入失败时会保留原有 `run.sh`。

不要直接重装 SDK —— 重装只会重新部署随包内容，不能修复错误的机型或 `run_type` 选择。

### `ValueError: Robot not registered`

**现象**：配置文件能正常读取，但启动时报 `ValueError: Robot not registered: ('M4L', 'Real')`。

**原因**：`robot.name` 与 `robot.backend` 必须与程序注册的组合**精确匹配**（区分大小写）。M4L 可用的合法组合为：

- `name: "M4LP1"` + `backend: "Real"`
- `name: "M4LT1"` + `backend: "Real"`
- `name: "M4LT2"` + `backend: "Real"`
- `name: "M4LZenoh"` + `backend: "Zenoh"`

`M4L` 只是系列名，不是合法的 `name`；`backend` 不能留空，也不能写成 `real`、`zenoh` 等大小写不符的值。`robot` 字段说明见 [启动配置文件 · 机器人相关](/fourier-grx-M4/docs/reference/config_file#机器人相关)。

### 资源路径错误：`path ... not exists` / `m4l.urdf does not exist` / `no trajectory files found`

**现象**：启动时提示 `Resource path <路径> not exists! Set to use current dir path.`，或加载模型时报 `m4l.urdf does not exist`，或轨迹回放任务提示 `trajectory load failed: no trajectory files found in <目录>`。

**处理**：

1. 检查配置文件中的 `resource.path`，随包 M4L 配置的值为 `~/fourier-grx/resource/m4l`
2. 确认 `~/fourier-grx/resource/m4l` 下同时存在 `m4l.urdf` 和 `trajectory/` 目录；只复制 trajectory 而漏掉 URDF 会导致模型加载失败
3. 资源目录说明见 [资源文件](/fourier-grx-M4/docs/reference/resource_file)，配置项见 [启动配置文件 · 资源文件相关](/fourier-grx-M4/docs/reference/config_file#资源文件相关)

出现 `path ... not exists!` 警告后，程序会退回当前工作目录下的 `resource/<robot.name 小写>`（例如 M4LT2 对应 `resource/m4lt2`），而不是随包资源目录 `resource/m4l`，因此后续往往以 `m4l.urdf does not exist` 或 `no trajectory files found` 的形式再次报错。

### 启动前退出码与配置校验错误

`fourier-grx start` 会在启动控制程序前检查部署文件和配置，以下错误会在进入控制循环前退出：

| 输出 / 错误信息 | 原因 | 处理 |
|------------------|------|------|
| `fourier-grx is not installed, please install it first`（退出码 2） | `~/fourier-grx/run.bin` 不存在，部署层尚未安装 | 完成 `sudo dpkg -i` 后执行 `fourier-grx install` |
| `fourier-grx is not configured` / `Please run 'fourier-grx config' first`（退出码 3） | `run.sh` 中机器人型号/版本/运行模式未配置 | 执行 `fourier-grx config` 重新选择 |
| `ERROR: config file not found: ...`（退出码 3） | 对应机型/模式配置文件不存在 | 按本节“找不到配置文件”和[固件安装](/fourier-grx-M4/docs/quickstart/firmware_install)处理 |
| `Config is empty. Please provide a valid config YAML file.` | 配置文件为空或无法解析出参数 | 恢复随包配置或用 `fourier-grx config` 选随包组合 |
| `Config missing required field: 'robot.name'`（或 `'robot'` 等其他必填路径） | 自定义 YAML 缺少必填字段 | 对照[启动配置文件](/fourier-grx-M4/docs/reference/config_file)补齐字段 |
| `Config field 'robot.name' must be a non-empty string` / `robot.control_period` 类型或值错误 | 字段类型、格式或数值不合法 | 修正字段后重启；`control_period` 必须为正数 |
| `FourierConfig Error: Invalid file type. Please use .json or .yaml file.` | 传入的 `--config` 不是 `.yaml` 或 `.json` | 使用 `.yaml` 随包配置或改回对应配置文件 |

> 自定义配置中缺少 `robot.backend` 或 `mode` 时，程序可能只打印使用默认值的警告并继续启动。若机型或运行行为与预期不符，先检查这些可选字段是否显式设置；`fourier-grx list` 可确认当前使用的配置文件路径。

## 执行器自检失败

**现象**：`self-check` 失败，提示无法访问指定 IP 的执行器。

![自检错误](/fourier-grx-M4/assets/images/self_check_error.png)

**排查步骤**：

1. 检查执行器电源状态（正常应显示**紫色呼吸灯**）
2. 确认有线网络连接和静态 IP 配置
3. 检查线路连接完整性

启动日志中的具体信息可进一步定位节点：

| 日志 | 对应节点 | 排查方向 |
|------|----------|----------|
| `Sensor USB IMU init failed!` | USB IMU | USB 连接、接口供电、设备是否被系统识别 |
| `Sensor FI FSE init failed!` | FSE 传感器 | 传感器线缆、供电、节点 ID 和通信配置 |
| `Actuator init failed!` | FSA 执行器 | 执行器供电、通信线、静态 IP 网段；确认没有误用 `offline`/`client` 配置 |
| `Robot initialize fail!` + `<id> has no response!` | 关节 PD 参数下载超时 | 用日志中的执行器 ID 定位具体执行器，检查其供电、网线与地址，重启后重试 |
| `Self-check fail! Please check all devices are connected correctly!` | 某个设备连续重试后仍未通过自检 | 结合前一条具体日志定位；不要只重启整机而忽略节点信息 |

> M4L 对单个执行器连续通信超时 **0.2 s** 即会触发通信超时保护（M4LT2 进入高阻尼，M4LT1/P1 切 `TASK_SERVO_OFF`）；如果自检或运行中出现某条腿掉线，先恢复供电/网线，再按[速度保护与位置保护](/fourier-grx-M4/docs/reference/protection)处理锁存标志。

## 固件版本不匹配或节点无响应

**现象**：启动阶段 `Node Version Information:` 后可能出现：

```text
[IOBoard 0] ip=... no response
[FSA Actuator 0] firmware version mismatch: expected=..., actual=...
[FSE Sensor 0] no response
```

对应状态也会写入 `flag_version_check_error` 和 `version_check_error_info`，上位机可通过 `grx/server` 读取。

**处理**：

1. 先确认日志中的节点类型、编号、IP 与当前机型匹配；执行器/IOBoard/FSE 的版本记录与查询方法见[版本记录](/fourier-grx-M4/docs/hardware/actuation/versions)。
2. 出现 `firmware version mismatch` 时，对比配置中的 `expected_firmware_version` 与实机 `actual`：如果期望值属于其他机型基线，不要修改固件来“凑版本”，应换回对应机型配置。P1/T1（基线 A：`0.3.12.25` / `0.2.10.20`）与 T2（基线 B：`3.104.225.222`）的固件不可交叉刷写。
3. 确实需要升级固件时，按对应机型/基线的[执行器固件](/fourier-grx-M4/docs/release/actuator)页面操作并核对版本；升级前记录当前固件、驱动和协议版本。
4. 出现 `no response` 时，优先检查节点上电、线缆和网络地址；执行器不一定响应 ICMP `ping`，应结合 ARP 表和 UDP 2334 查询确认，不要仅凭 `ping` 失败判定离线。
5. 版本告警通常不会阻止程序启动，但训练前应确认告警已消除，并避免在版本不匹配状态下使用速度前馈、高阻尼等依赖固件语义的功能。
