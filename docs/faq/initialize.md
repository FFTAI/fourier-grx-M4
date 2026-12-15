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

`fourier-grx start` 会在启动控制程序前检查配置文件是否存在，缺失时直接提示并退出，不会启动控制程序；`fourier-grx config` 会拒绝写入随包不存在的机型/模式组合，并保留原有配置。若安装或配置过程被中断，脚本会优先恢复 `~/fourier-grx-bak/run.sh` 中保存的旧配置。

不要直接重装 SDK —— 重装只会重新部署随包内容，不能修复错误的机型或 `run_type` 选择。

### `ValueError: Robot not registered`

**现象**：配置文件能正常读取，但启动时报 `ValueError: Robot not registered: ('M4L', 'Real')`。

**原因**：`robot.name` 与 `robot.backend` 必须与程序注册的组合**精确匹配**（区分大小写）。M4L 可用的合法组合为：

- `name: "M4LP1"` + `backend: "Real"`
- `name: "M4LT1"` + `backend: "Real"`
- `name: "M4LT2"` + `backend: "Real"`
- `name: "M4LZenoh"` + `backend: "Zenoh"`

`M4L` 只是系列名，不是合法的 `name`；`backend` 不能留空，也不能写成 `real`、`zenoh` 等大小写不符的值。`robot` 字段说明见 [启动配置文件 · 机器人相关](/fourier-grx-M4/docs/reference/config_file#机器人相关)。

### 资源路径错误：`Resource path ... not exists` / `m4l.urdf does not exist` / `no trajectory files found`

**现象**：启动时提示 `Resource path <路径> not exists`，或加载模型时报 `m4l.urdf does not exist`，或轨迹回放任务提示 `no trajectory files found`。

**处理**：

1. 检查配置文件中的 `resource.path`，随包 M4L 配置的值为 `~/fourier-grx/resource/m4l`
2. 确认 `~/fourier-grx/resource/m4l` 下同时存在 `m4l.urdf` 和 `trajectory/` 目录；只复制 trajectory 而漏掉 URDF 会导致模型加载失败
3. 资源目录说明见 [资源文件](/fourier-grx-M4/docs/reference/resource_file)，配置项见 [启动配置文件 · 资源文件相关](/fourier-grx-M4/docs/reference/config_file#资源文件相关)

出现 `Resource path ... not exists` 后，程序会退回当前工作目录下的 `resource/<robot.name 小写>`（例如 M4LT2 对应 `resource/m4lt2`），而不是随包资源目录 `resource/m4l`，因此后续往往以 `m4l.urdf does not exist` 或 `no trajectory files found` 的形式再次报错。

## 执行器自检失败

**现象**：`self-check` 失败，提示无法访问指定 IP 的执行器。

![自检错误](/fourier-grx-M4/assets/images/self_check_error.png)

**排查步骤**：

1. 检查执行器电源状态（正常应显示**紫色呼吸灯**）
2. 确认有线网络连接和静态 IP 配置
3. 检查线路连接完整性
