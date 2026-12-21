---
layout: default
title: 运行与保护问题
parent: 常见问题
nav_order: 6.8
has_toc: true
---

# 运行与保护问题

* TOC
{:toc}

## 执行器报错并返回 IDLE

**现象**：运行日志出现 `Actuator <i> has error! Error code: <code>`，任务被切回 `TASK_IDLE`，机器人停止当前动作。

**处理**：

1. 先停止训练并确认机械支撑，记录报错中的执行器编号和错误码。
2. 对照[执行器错误码](/fourier-grx-M4/docs/reference/actuator_error_code)判断错误类型；上位机可读取 `robot.flag_actuator_error`（逐执行器错误标志）。当前实现中 `grx.robot_error_codes` 保持为空列表，错误码以日志为准。
3. 可重启恢复的错误，按[清除错误](/fourier-grx-M4/docs/tasks/clear_fault)执行 TID 34；清错后确认日志不再打印该执行器错误，且 `robot.flag_actuator_error` 对应位恢复为 0。
4. 错误码仍存在或反复出现时，不要连续清错强行运行。检查执行器供电、线缆、机械卡阻和节点通信，必要时转工程检修；清错成功也不代表可以立即恢复原强度训练。

## 过力矩、速度或位置保护触发

**现象**：日志出现以下之一：

- `Joint <n> effort too high! ... Entering protection state (servo off).`（关节过载，任务切换到 `TASK_SERVO_OFF`）
- `Joint <n> velocity too high! ... Entering protection state (servo off).`（速度保护，任务切换到 `TASK_SERVO_OFF`）
- `Joint <n> position out of range! ... Entering protection state (servo off).`（位置保护，任务切换到 `TASK_SERVO_OFF`）
- `Torque Protection, over torque ... Exiting to Idle Task.`（任务级力矩保护，任务退出到 `TASK_IDLE`）

**处理**：

1. 机器人侧过载 / 速度 / 位置保护会把任务切到 `TASK_SERVO_OFF`（执行器失能），任务级力矩保护会退出当前任务回到 `TASK_IDLE`；立即做好机械支撑并停止训练。
2. 读取对应标志确认具体类型：关节过载用 `flag_robot_over_load`，速度保护用 `flag_robot_velocity_protection`，位置保护用 `flag_robot_position_protection`，任务级力矩保护用 `flag_robot_torque_protection`；阈值、位置包络和锁存行为见[速度保护与位置保护](/fourier-grx-M4/docs/reference/protection)及[User 接口](/fourier-grx-M4/docs/reference/user)。
3. 结合日志中的关节号、测量值排查卡阻、线缆、患者姿态、任务参数或异常外力；不要在原因未明时直接清除标志。
4. 排除原因后，向 `robot/client` 写入对应清错字段：`clear_flag_robot_over_load`、`clear_flag_robot_torque_protection`、`clear_flag_robot_velocity_protection` 或 `clear_flag_robot_position_protection`，再按安全流程重新使能并低风险验证。清错任务（TID 34）用于清除执行器故障码，不负责清除这四个机器人保护标志。速度 / 位置保护为锁存保护，未清错前其他任务命令会被强制覆盖回 `TASK_SERVO_OFF`；过载和任务级力矩保护也会保持标志锁存，清错前应先确认原因已排除。

## 执行器通信超时保护

**现象**：日志出现 `Actuator communication timeout!`，或 M4LT2 自动切换到高阻尼保护任务；M4LT1/P1 切换到 `TASK_SERVO_OFF`。

**处理**：

1. 任一执行器连续 **0.2 s** 通信超时即触发保护；部分执行器掉线会锁存 `flag_robot_actuator_timeout`，全部执行器同时超时 ≥ 1.0 s 则按急停按钮/整机断电链路处理。
2. 检查掉线执行器的供电、网线和交换机/网口连接，确认执行器指示灯状态和 `flag_actuator_timeout` / `flag_actuator_accessible` 遥测。
3. 执行器恢复后，写入 `clear_flag_robot_actuator_timeout` 或执行清错任务（TID 34）；仍有执行器超时时清错请求会被拒绝，属预期保护行为。
4. M4LT2 处于高阻尼任务时不会自动恢复运动，需按[高阻尼保护](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)确认安全后手动切换任务。完整触发和清错流程见[速度保护与位置保护](/fourier-grx-M4/docs/reference/protection)。

## 程序启动后立即退出或异常崩溃

**现象**：启动控制程序后出现 `main program exception: ...`、Python traceback，或终端闪退、进程立即退出。若退出前是配置文件、自检或资源错误，先按[初始化问题](/fourier-grx-M4/docs/faq/initialize)处理。

**处理**：

1. 保留完整终端输出，并查看 `~/fourier-grx/log/` 下最新日志；日志默认开启，说明见[程序运行日志](/fourier-grx-M4/docs/usage/run_log)。
2. 记录 `fourier-grx version`、`fourier-grx list`、当前配置文件路径，以及发生异常前执行的操作。
3. 确认没有残留进程占用设备，执行 `fourier-grx stop` 后再按原方式启动；后台启动时重点查看日志文件。
4. 若重复出现同一 traceback，不要通过反复重装或清错掩盖；将日志、版本、配置和复现步骤提供给技术支持。

## `fourier-grx web` 无法启动或浏览器无法打开

**现象**：`fourier-grx web` 启动失败，或同一局域网浏览器无法访问页面。

**处理**：

1. 检查默认端口 `8000` 是否被占用；被占用时改用 `fourier-grx web --port 8080`。
2. 确认参数含义：`--host` 是机器人 IP（不是本机 IP），`--bind` 是 web 监听地址；同一局域网访问时不要将 `--bind` 设为 `127.0.0.1`。
3. 自动发现失败时直接指定机器人地址：`fourier-grx web --host 192.168.137.220`；确认电脑与机器人处于同一网段，并放行 UDP `5566` / `9527`。
4. 使用 `fourier-grx web` 前确认控制程序已启动，命令详情见[命令行工具](/fourier-grx-M4/docs/reference/command_line_tool#fourier-grx-web-详细说明)。

## 开机自启动未生效或卸载后仍尝试启动

**现象**：重启后控制程序未启动，或执行 `fourier-grx uninstall` 后系统仍尝试启动旧的 `run.sh`。

**处理**：

1. 以登录用户执行 `fourier-grx enable_service`（不要加 `sudo`），检查 `crontab -l` 是否包含 `@reboot .../fourier-grx/run.sh`；`sudo` 会把条目写入 root 的 crontab。
2. 检查 `~/fourier-grx/run.sh` 中 `auto_start=1`，以及 `fourier-grx list` 的配置是否存在；查看 `~/fourier-grx/log/` 最新日志确认启动失败原因。相关页面见[程序开机自启动](/fourier-grx-M4/docs/usage/auto_start)。
3. 卸载前先执行 `fourier-grx disable_service`。`fourier-grx uninstall` 会删除 `~/fourier-grx` 和压缩包，但不会自动清理已有 crontab 条目；已直接卸载时检查当前用户的 `crontab -l`，删除残留的 `run.sh` 自启动行。

## 相关链接

- [速度保护与位置保护](/fourier-grx-M4/docs/reference/protection)
- [高阻尼保护（急停响应，M4LT2）](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)
- [执行器错误码](/fourier-grx-M4/docs/reference/actuator_error_code)
- [清除错误](/fourier-grx-M4/docs/tasks/clear_fault)
- [程序运行日志](/fourier-grx-M4/docs/usage/run_log)
- [命令行工具 · `fourier-grx web`](/fourier-grx-M4/docs/reference/command_line_tool#fourier-grx-web-详细说明)
