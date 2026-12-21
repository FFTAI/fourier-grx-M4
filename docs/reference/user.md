---
layout: default
title: User 接口
parent: 参考指南
nav_order: 3.1
has_toc: true
---

# User 接口

* TOC
{:toc}

User 接口供上位机开发者做高层应用开发，通过 UDP socket 与机器人主控程序交换状态与指令。

`key` 取 `comm`、`robot`、`task`、`grx`、`rehab`，依次为通信、机器人状态、任务、fourier-grx 库与通用机器人数据（主要面向人形）、康复机器人。UDP socket 后端（`communication.type: "socket"`，随包 Real M4L 的 release/debug/sdk/offline/dev 配置显式设置；`config_M4L_Zenoh_debug.yaml` 省略 `type` 并回退 Zenoh，`*_server.yaml` / `*_client.yaml` 完全不含 `communication` 段，通信循环不启动）的报文为 msgpack `{"key": "<key>", "data": {...}}`；状态数据由机器人主控程序发布（服务端），指令数据由主控程序接收（客户端）。`communication.type: "zenoh"` 后端使用 `fourier-grx/dynalink_interface/{key}/server`（状态）和 `fourier-grx/dynalink_interface/{key}/client`（指令）键表达式。链路与数据包格式见[通信接口](/fourier-grx-M4/docs/reference/communication)。

**前提**：`fourier-grx` 配置为开发者模式，见[运行模式](/fourier-grx-M4/docs/reference/run_type)。UDP 链路、自动发现与心跳机制见[通信接口](/fourier-grx-M4/docs/reference/communication)。

---

## 状态信息

### comm/server 接口协议 (状态信息)

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `flag_heart_beat` | 心跳标志 | bool | 1: 机器人已启动 |
| `flag_ethernet_connect_status` | 主机与机器人以太网连接状态 | bool | 0: 未连接，1: 已连接 |
| `host_heartbeat_timeout` | 上位机心跳超时阈值 | float | 单位秒，默认 6.0 s |
| `host_heartbeat_connection_lost` | 上位机断连标志 | bool | 0: 连接正常，1: 已超时断连（同时触发急停） |

`host_heartbeat_counter` 的超时计时从首次收到该字段开始；从未收到心跳时不会触发断连保护。

### robot/server 接口协议 (状态信息)

以下为 `DynalinkRobot` 的完整协议字段；标注“保留字段”的字段当前代码仅初始化、不更新，服务端返回空数组或 0。

#### 传感器信息

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `sensor_imus_quat_value` | IMU 四元数 | array(float) | 各 IMU 四元数 [x, y, z, w] 拼接 |
| `sensor_imus_euler_angle_value` | IMU 欧拉角 | array(float) | 各 IMU 欧拉角 [roll, pitch, yaw]，单位为弧度 |
| `sensor_imus_angular_velocity_value` | IMU 角速度 | array(float) | 各 IMU 角速度 [x, y, z]，单位为弧度/秒 |
| `sensor_imus_linear_acceleration_value` | IMU 线性加速度 | array(float) | 各 IMU 线性加速度 [x, y, z]，单位为米/秒² |

M4L 系列当前没有 IMU（`number_of_sensor_imu=0`），上述数组为空数组。

#### 执行器标志

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `flag_actuator_installed` | 执行器安装状态 | array(bool) | 各执行器是否已安装；当前实现按配置执行器数量初始化为 1，不随运行状态更新 |
| `flag_actuator_accessible` | 执行器可访问状态 | array(bool) | 各执行器是否可通信访问；执行器离线或 `comm_enable=false` 时为 false |
| `flag_actuator_enables` | 执行器使能状态 | array(bool) | 各执行器是否已使能 |
| `flag_actuator_error` | 执行器错误状态 | array(bool) | 各执行器是否存在错误 |
| `flag_actuator_timeout` | 执行器通信超时状态 | array(bool) | 各执行器当前是否通信超时 |
| `actuator_timeout_count` | 执行器连续超时拍数 | array(int) | 各执行器连续通信超时的控制拍数 |

#### 执行器测量信息

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `actuator_measured_control_mode` | 执行器控制模式 | array(int) | 保留字段，当前版本未填充（空数组） |
| `actuator_measured_position` | 执行器测量位置 | array(float) | 执行器测量位置，单位为弧度或米 |
| `actuator_measured_velocity` | 执行器测量速度 | array(float) | 执行器测量速度，单位为弧度/秒或米/秒 |
| `actuator_measured_acceleration` | 执行器测量加速度 | array(float) | 保留字段，当前版本未填充（空数组） |
| `actuator_measured_effort` | 执行器测量力矩 | array(float) | 执行器测量力矩，单位为牛顿米 |
| `actuator_measured_current` | 执行器测量电流 | array(float) | 执行器测量电流，单位为安培 |

#### 执行器指令信息

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `actuator_output_control_mode` | 执行器指令控制模式 | array(int) | 保留字段，当前版本未填充（空数组） |
| `actuator_output_position` | 执行器指令位置 | array(float) | 执行器指令位置，单位为弧度或米 |
| `actuator_output_velocity` | 执行器指令速度 | array(float) | 执行器指令速度，单位为弧度/秒或米/秒 |
| `actuator_output_acceleration` | 执行器指令加速度 | array(float) | 保留字段，当前版本未填充（空数组） |
| `actuator_output_effort` | 执行器指令力矩 | array(float) | 执行器指令力矩，单位为牛顿米 |
| `actuator_output_current` | 执行器指令电流 | array(float) | 执行器指令电流，单位为安培 |

#### 关节状态字

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `joint_mode_of_operation` | 关节操作模式 | array(int) | 各关节当前操作模式 |
| `joint_control_word` | 关节控制字 | array(int) | 各关节控制字 |
| `joint_status_word` | 关节状态字 | array(int) | 各关节状态字 |

该组字段为预留字段，当前版本未填充（始终为空数组）。

#### 关节应用层信息

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `joint_application_position` | 关节应用层目标位置 | array(float) | 应用层写入的关节目标位置，单位为弧度或米 |
| `joint_application_velocity` | 关节应用层目标速度 | array(float) | 应用层写入的关节目标速度，单位为弧度/秒或米/秒 |
| `joint_application_effort` | 关节应用层目标力矩 | array(float) | 应用层写入的关节目标力矩，单位为牛顿米 |

#### 关节测量信息

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `joint_measured_control_mode` | 关节测量控制模式 | array(int) | 保留字段，当前版本未填充（空数组） |
| `joint_measured_position` | 关节测量位置 | array(float) | 关节测量位置，单位为弧度 |
| `joint_measured_velocity` | 关节测量速度 | array(float) | 关节测量速度，单位为弧度/秒 |
| `joint_measured_acceleration` | 关节测量加速度 | array(float) | 保留字段，当前版本未填充（空数组） |
| `joint_measured_effort` | 关节测量力矩 | array(float) | 关节测量力矩，单位为牛顿米 |
| `joint_measured_current` | 关节测量电流 | array(float) | 关节测量电流，单位为安培 |

#### 关节指令信息

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `joint_output_control_mode` | 关节指令控制模式 | array(int) | 保留字段，当前版本未填充（空数组） |
| `joint_output_position` | 关节指令位置 | array(float) | 关节指令位置，单位为弧度 |
| `joint_output_velocity` | 关节指令速度 | array(float) | 关节指令速度，单位为弧度/秒 |
| `joint_output_acceleration` | 关节指令加速度 | array(float) | 保留字段，当前版本未填充（空数组） |
| `joint_output_effort` | 关节指令力矩 | array(float) | 关节指令力矩，单位为牛顿米 |
| `joint_output_current` | 关节指令电流 | array(float) | 关节指令电流，单位为安培 |

#### 末端执行器测量信息

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `end_effector_measured_position` | 末端执行器测量位置 | array(float) | 末端执行器测量位置，单位为米 |
| `end_effector_measured_velocity` | 末端执行器测量速度 | array(float) | 末端执行器测量速度，单位为米/秒 |
| `end_effector_measured_acceleration` | 末端执行器测量加速度 | array(float) | 末端执行器测量加速度，单位为米/秒² |
| `end_effector_measured_effort` | 末端执行器测量力矩 | array(float) | 末端执行器测量力矩，单位为牛顿米 |

M4L 当前无末端执行器，通信循环也未写入该组字段，返回空数组（保留字段）。

#### 机器人状态标志

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `flag_robot_self_check` | 机器人自检成功标志 | bool | 0: 自检失败，1: 自检成功 |
| `flag_robot_calibration` | 机器人完成校准标志 | bool | 0: 校准失败，1: 校准成功 |
| `flag_robot_servo_on` | 机器人伺服使能标志 | bool | 0: 伺服未使能，1: 伺服已使能 |
| `flag_robot_emergent_stop` | 机器人急停标志 | bool | 0: 未急停，1: 急停 |
| `flag_robot_fault` | 机器人故障标志 | bool | 0: 无故障，1: 有故障（保留字段；当前实现未置位，始终为 0） |
| `flag_robot_error` | 机器人错误标志 | bool | 0: 无错误，1: 有错误（M4L 检测到执行器错误时置 1） |
| `flag_robot_pinched` | 机器人夹持标志 | bool | 0: 未夹持，1: 夹持（保留字段；当前实现未置位，始终为 0） |
| `flag_robot_over_load` | 机器人过载标志 | bool | 0: 未过载，1: 过载（锁存；M4L 实测关节力矩超过 `joint_protect_effort` 连续 0.1 s 触发） |
| `flag_robot_torque_protection` | 机器人力矩保护标志 | bool | 0: 未触发，1: 触发（锁存；任务级力矩保护连续超过任务限值 0.1 s 触发） |
| `flag_robot_velocity_protection` | 机器人速度保护标志 | bool | 0: 未触发，1: 触发（锁存） |
| `flag_robot_position_protection` | 机器人位置保护标志 | bool | 0: 未触发，1: 触发（锁存） |
| `flag_robot_actuator_timeout` | 执行器通信超时保护标志 | bool | 0: 未触发，1: 已锁存 |

保护类标志的清除字段与清除前提见[标志锁存与清除](#标志锁存与清除)。

#### 机器人基本信息

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `robot_name` | 机器人名称 | string | 当前机器人型号名称 |
| `robot_serial_number` | 机器人序列号 | int | 当前机器人序列号 |
| `robot_work_space` | 机器人工作空间 | int | 保留字段；当前实现未写入（保持 0） |
| `robot_control_period` | 控制周期 | float | 机器人控制周期，单位为秒 |

### task/server 接口协议 (状态信息)

#### 任务状态信息

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `flag_task_start` | 任务启动标志 | bool | 0: 任务未启动，1: 任务已启动 |
| `flag_task_running` | 任务运行中标志 | bool | 0: 任务未运行，1: 任务运行中 |
| `flag_task_finish` | 任务完成标志 | bool | 0: 任务未完成，1: 任务已完成 |
| `flag_task_pause` | 任务暂停标志 | bool | 0: 任务未暂停，1: 任务已暂停 |
| `robot_task_state` | 机器人任务状态 | int | 当前执行任务状态（TID）；由控制循环在算法执行后写入 `task_state`（无执行任务时为 `TASK_IDLE`=1）；`task/client` 的写入只是请求切换，校验任务可用后才会更新 |
| `robot_task_state_data` | 机器人任务状态数据 | dict | 当前任务的附加状态数据，内容因任务而异 |

轨迹回放任务（4700–4704）在 `robot_task_state_data` 中额外发布 `trajectory_playlist`、`trajectory_playlist_count`、`trajectory_playlist_revision`、`trajectory_requested_index`、`trajectory_active_index`、`trajectory_active_file`、`trajectory_playback_error`，含义见[关节轨迹回放](/fourier-grx-M4/docs/tasks/trajectory_playback)；其他任务该字段为 `{}`（任务退出时会清空）。

`flag_task_start`、`flag_task_finish`、`flag_task_pause` 由各任务实现写入（M4L 多数任务在 `function_on_exit` 中按算法 stage 设置，`flag_task_pause` 仅部分步态 / 回放任务发布）；未发布的任务保持 0。

#### 模块状态信息

模块 / 组件状态字段（`flag_component_*`、`robot_component_state`、`robot_component_state_data`）为预留字段，当前代码未向 Dynalink 写入，始终为 0 / 空字典；模块命令仍可通过 `task/client` 下发。

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `flag_component_start` | 模块启动标志 | bool | 0: 模块未启动，1: 模块已启动 |
| `flag_component_in_process` | 模块运行中标志 | bool | 0: 模块未运行，1: 模块运行中 |
| `flag_component_finish` | 模块完成标志 | bool | 0: 模块未完成，1: 模块已完成 |
| `robot_component_state` | 机器人模块状态 | int | 当前模块状态（MID） |
| `robot_component_state_data` | 机器人模块状态数据 | dict | 当前模块的附加状态数据，内容因模块而异 |

### grx/server 接口协议 (状态信息)

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `fourier_core_version` | 核心库版本 | string | 核心库版本号 |
| `fourier_grx_version` | GRX 库版本 | string | GRX 库版本号 |
| `robot_error_codes` | 机器人错误码 | array(int) | 保留字段；当前版本未写入，始终为空列表（执行器错误见 `robot/server` 的 `flag_actuator_error`） |
| `robot_battery_percentage` | 电池电量百分比 | float | 电池当前电量，范围 [0.0, 1.0]，1.0 为满电 |
| `robot_charging_level` | 电池电量等级 | int | 电量等级，范围 1-3，3 为最高 |
| `robot_charging_state` | 电池充电状态 | float | 0.0: 未充电，1.0: 充电中 |
| `flag_version_check_error` | 固件版本检测标志位 | int | 0: 所有节点版本正常；1: 存在版本异常（不匹配、无响应或查询失败） |
| `version_check_error_info` | 固件版本检测异常详情 | array(string) | 异常节点描述列表，每条含节点类型、ID 及实际/预期版本；正常时为空列表 |

版本检测覆盖 IOBoard、FSA 执行器与 FSE 传感器。实机执行器固件/驱动版本与查询方法见[版本记录](/fourier-grx-M4/docs/hardware/actuation/versions)。

### rehab/server 接口协议 (状态信息)

步态任务（前向行走 / 原地踏步及其助力、膝关节受限、规划器变体）的 `reference_joint_position` 数组长度为 4，顺序为 [左髋, 左膝, 右髋, 右膝]，URDF 帧（髋前屈为负）；`reference_joint_velocity`、`reference_joint_position_max`、`reference_joint_position_min` 同此顺序。

`gait_name`、`gait_amplitude_level`、`gait_knee_restriction_deg`、`gait_speed_level`、`gait_stride_time_s` 为步态回显字段，对应任务族如下；任务均未激活时，`gait_name` 为空字符串，其余四个字段为 0。

| 任务族 | TID |
|---|---|
| 被动前向行走 谐波拟合 | 4131 |
| 前馈变体 | 4113 / 4127 |
| 助力变体 | 4132 / 4133 |
| 步态规划器 | 4407–4409 |

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `reference_joint_position` | 关节参考位置 | array(float) | 当前控制周期规划的关节目标位置，单位弧度；每周期更新，可用于可视化或录制运动轨迹 |
| `reference_joint_velocity` | 关节参考速度 | array(float) | 当前控制周期规划的关节目标速度，单位弧度/秒；与 `reference_joint_position` 同步更新 |
| `reference_joint_position_max` | 关节参考最大位置 | array(float) | 当前步态循环段（不含起步/结束过渡段）内各关节的最大目标位置，单位弧度；左右腿相位相反、包络可能不同，取两腿并集才是该关节总范围 |
| `reference_joint_position_min` | 关节参考最小位置 | array(float) | 循环段内各关节的最小目标位置，单位弧度 |
| `motion_ratio` | 运动进度比例 | float | 当前任务的运动完成比例，范围 [0, 1]；可用于进度显示或多设备协同同步 |
| `assist_ratio` | 当前助力系数 | float | 当前实际生效的助力系数，范围 [0, 1]。手动模式为下发值限幅后的结果，DT 自动助力模式为底层按实测力矩调整后的当前值；PD 任务用于增益插值，DT 任务映射到 50%～100% 轨迹播放速度；不是患者主动用力占比；非助力任务为 0 |
| `active_ratio` | 主动用力占比 | float | **预留字段，计算方案待定，当前固定为 0，不可用于患者主动参与度评估**。规划口径为主动用力累计时间与有效训练累计时间之比，范围 [0, 1]；并非主动力矩或主动机械功贡献率 |
| `step_frequency` | 步频 | float | 当前步态任务的步频，单位步/分钟（= 60 / 单步周期 T_step）；由当前步态轨迹自动生成，随步长 / 速度指令变化实时更新；前向行走、原地踏步系列任务及轨迹规划（Planner）任务发布；任务退出时自动清零，无步态任务运行时恒为 0 |
| `gait_name` | 当前步态键名 | string | 系数表键名，格式 `m4_<后缀>_land_<N>`，可直接反查原始 `ys_gait_land_<N>` 来源表；不建议直接显示给使用者 |
| `gait_amplitude_level` | 髋摆动幅度等级 | int | 幅度档 1..4（对应 `param_1`）；0° 伸膝限制时髋摆幅 30.1°→45.1°；4.4.97–4.4.98 为重映射档 |
| `gait_knee_restriction_deg` | 伸膝限制等级 | float | 膝关节伸直底线，单位度，取值 0 / 5 / 10 / 15（对应 `param_2` 的 1..4 档） |
| `gait_speed_level` | 步频等级 | int | 速度档 1..6（对应 `param_3`）；大步时间 5.25→3.0 s |
| `gait_stride_time_s` | 实际大步时间 | float | 当前轨迹一个左右周期（大步 = 左一步 + 右一步）的实际时长，单位秒，已量化到控制周期整帧（50 Hz 下 20 ms 一档，M4LT2 的 200 Hz 下 5 ms 一档；1 档标称 5.25 s 在 50 Hz 下为 5.24 s）；可用于核对执行节奏与档位是否一致 |

---

## 指令信息

### comm/client 接口协议 (指令信息)

上位机通过该通道写入心跳，工作机制见[通信接口 - 心跳与断连保护](/fourier-grx-M4/docs/reference/communication#心跳与断连保护)。

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `host_heartbeat_counter` | 上位机心跳计数器 | int | 持续写入即可维持连接；写固定值或递增计数器均可 |

计时从首次写入 `host_heartbeat_counter` 开始；未收到过心跳时不触发超时。

### robot/client 接口协议 (指令信息)

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `clear_flag_robot_over_load` | 清除过载标志 | bool | 0: 不清除，1: 清除 |
| `clear_flag_robot_torque_protection` | 清除力矩保护标志 | bool | 0: 不清除，1: 清除 |
| `clear_flag_robot_velocity_protection` | 清除速度保护标志 | bool | 0: 不清除，1: 清除 |
| `clear_flag_robot_position_protection` | 清除位置保护标志 | bool | 0: 不清除，1: 清除 |
| `clear_flag_robot_actuator_timeout` | 清除执行器通信超时标志 | bool | 0: 不清除，1: 清除 |
| `clear_flag_robot_calibration` | 清除机器人校准标志（仅调试） | bool | 0: 不清除，1: 清除；仅在 `debug.allow_clear_flag_calibration=true` 时生效，默认忽略 |

> ⚠️ `clear_flag_robot_calibration` 仅用于调试未校准状态，**只清除 `flag_robot_calibration`，不修改 `Joint.home_position`，也不清除左右腿单独校准标志**。它不会重新校准或恢复零点，不能作为正常清错流程使用。

### task/client 接口协议 (指令信息)

任务与模块指令均分两步发送，先写命令值，再写更新标志：

- 任务指令：
    1. 发送 `robot_task_command`，指定任务 TID
    2. 发送 `flag_task_command_update`，确认更新任务指令
- 模块指令：
    1. 发送 `robot_component_command`，指定模块 MID
    2. 发送 `flag_component_command_update`，确认更新模块指令

`robot_task_command_data` 与 `robot_component_command_data` 为预留字段，接收后不传给任务或模块；任务参数通过虚拟面板、虚拟用户等接口下发，见各任务页。

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `flag_task_command_update` | 任务指令请求更新标志 | bool | 0: 不更新，1: 更新 |
| `robot_task_command` | 任务指令 | int | 机器人任务指令（TID） |
| `robot_task_command_data` | 预留任务指令数据 | dict | 接收后不消费 |
| `flag_component_command_update` | 模块指令请求更新标志 | bool | 0: 不更新，1: 更新 |
| `robot_component_command` | 模块指令 | int | 机器人模块指令（MID） |
| `robot_component_command_data` | 预留模块指令数据 | dict | 接收后不消费 |

### grx/client 接口协议 (指令信息)

高层控制输入封装为虚拟外设。在主程序启动所用的 `config_xxx.yaml` 中将对应配置项设为 `True` 即可启用：

| 虚拟外设 | 配置项 | 用途 |
|---|---|---|
| 虚拟摇杆 | `peripheral/use_virtual_joystick` | 摇杆方向与按钮输入 |
| 虚拟键盘 | `peripheral/use_virtual_keyboard` | 按键输入 |
| 虚拟鼠标 | `peripheral/use_virtual_mouse` | 协议字段保留；当前 `fourier_core` 配置解析未保留该键，无法通过启动配置启用 |
| 虚拟遥操作手柄 | `peripheral/use_virtual_teleoperation` | 头部姿态、双手柄位姿与按钮输入（当前 M4L 任务未读取该虚拟外设） |
| 虚拟用户 | `peripheral/use_virtual_user` | 用户肢体长度与膝关节限制 |
| 虚拟面板 | `peripheral/use_virtual_panel` | 通用参数、开关与选择器输入 |

一个任务可同时启用多个虚拟外设；输入数据只有一份，外设之间会互相覆盖，高优先级外设覆盖低优先级，优先级见各任务页。虚拟外设字段在服务端保持锁存：只更新本次写入的键，省略字段或切换任务不会自动清零。

#### 虚拟摇杆

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `virtual_joystick_button_up` | 虚拟手柄上按钮状态 | int | 0: 未按下，1: 按下 |
| `virtual_joystick_button_down` | 虚拟手柄下按钮状态 | int | 0: 未按下，1: 按下 |
| `virtual_joystick_button_left` | 虚拟手柄左按钮状态 | int | 0: 未按下，1: 按下 |
| `virtual_joystick_button_right` | 虚拟手柄右按钮状态 | int | 0: 未按下，1: 按下 |
| `virtual_joystick_button_l1` | 虚拟手柄 L1 按钮状态 | int | 0: 未按下，1: 按下 |
| `virtual_joystick_button_l2` | 虚拟手柄 L2 按钮状态 | int | 0: 未按下，1: 按下 |
| `virtual_joystick_button_r1` | 虚拟手柄 R1 按钮状态 | int | 0: 未按下，1: 按下 |
| `virtual_joystick_button_r2` | 虚拟手柄 R2 按钮状态 | int | 0: 未按下，1: 按下 |
| `virtual_joystick_axis_left` | 虚拟手柄左摇杆状态 | array(float, float) | 摇杆状态值范围为 [-1, 1] |
| `virtual_joystick_axis_right` | 虚拟手柄右摇杆状态 | array(float, float) | 摇杆状态值范围为 [-1, 1] |

#### 虚拟键盘

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `virtual_keyboard_key_up` | 虚拟键盘上键状态 | int | 0: 未按下，1: 按下 |
| `virtual_keyboard_key_down` | 虚拟键盘下键状态 | int | 0: 未按下，1: 按下 |
| `virtual_keyboard_key_left` | 虚拟键盘左键状态 | int | 0: 未按下，1: 按下 |
| `virtual_keyboard_key_right` | 虚拟键盘右键状态 | int | 0: 未按下，1: 按下 |
| `virtual_keyboard_key_enter` | 虚拟键盘回车键状态 | int | 0: 未按下，1: 按下 |
| `virtual_keyboard_key_esc` | 虚拟键盘 ESC 键状态 | int | 0: 未按下，1: 按下 |
| `virtual_keyboard_key_f1` | 虚拟键盘 F1 键状态 | int | 0: 未按下，1: 按下 |
| `virtual_keyboard_key_f2` | 虚拟键盘 F2 键状态 | int | 0: 未按下，1: 按下 |
| `virtual_keyboard_key_f3` | 虚拟键盘 F3 键状态 | int | 0: 未按下，1: 按下 |
| `virtual_keyboard_key_f4` | 虚拟键盘 F4 键状态 | int | 0: 未按下，1: 按下 |
| `virtual_keyboard_key_q` | 虚拟键盘 Q 键状态 | int | 0: 未按下，1: 按下 |
| `virtual_keyboard_key_w` | 虚拟键盘 W 键状态 | int | 0: 未按下，1: 按下 |
| `virtual_keyboard_key_e` | 虚拟键盘 E 键状态 | int | 0: 未按下，1: 按下 |
| `virtual_keyboard_key_a` | 虚拟键盘 A 键状态 | int | 0: 未按下，1: 按下 |
| `virtual_keyboard_key_s` | 虚拟键盘 S 键状态 | int | 0: 未按下，1: 按下 |
| `virtual_keyboard_key_d` | 虚拟键盘 D 键状态 | int | 0: 未按下，1: 按下 |

#### 虚拟鼠标

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `virtual_mouse_button_left` | 虚拟鼠标左键状态 | int | 0: 未按下，1: 按下 |
| `virtual_mouse_button_right` | 虚拟鼠标右键状态 | int | 0: 未按下，1: 按下 |
| `virtual_mouse_button_middle` | 虚拟鼠标中键状态 | int | 0: 未按下，1: 按下 |
| `virtual_mouse_axis` | 虚拟鼠标坐标状态 | array(float, float) | 鼠标坐标值，格式为 [x, y] |

> ⚠️ 当前配置解析不保留 `peripheral/use_virtual_mouse`，当前版本无法通过启动配置启用该外设；上述字段仍保留在协议中。

#### 虚拟遥操作手柄

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `virtual_teleoperation_head_pose` | 虚拟遥操作头部姿态 | array(float, float, float) | 头部姿态 [roll, pitch, yaw]，单位为弧度 |
| `virtual_teleoperation_left_handle_pose` | 虚拟遥操作左手柄姿态 | array(float, float, float, float, float, float, float) | 左手柄位姿 [x, y, z, qw, qx, qy, qz] |
| `virtual_teleoperation_right_handle_pose` | 虚拟遥操作右手柄姿态 | array(float, float, float, float, float, float, float) | 右手柄位姿 [x, y, z, qw, qx, qy, qz] |
| `virtual_teleoperation_button_left` | 虚拟遥操作左手柄按钮状态 | int | 0: 未按下，1: 按下 |
| `virtual_teleoperation_button_right` | 虚拟遥操作右手柄按钮状态 | int | 0: 未按下，1: 按下 |

> ℹ️ 当前 M4L 任务未读取虚拟遥操作外设；遥操作子进程（`teleoperation.enable`）可写入这些字段。

#### 虚拟用户

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `virtual_user_upper_leg_length_left` | 左大腿长度 | float | 单位为米，默认值为 0.5 |
| `virtual_user_upper_leg_length_right` | 右大腿长度 | float | 单位为米，默认值为 0.5 |
| `virtual_user_lower_leg_length_left` | 左小腿长度 | float | 单位为米，默认值为 0.5 |
| `virtual_user_lower_leg_length_right` | 右小腿长度 | float | 单位为米，默认值为 0.5 |
| `virtual_user_upper_arm_length_left` | 左上臂长度 | float | 单位为米，默认值为 0.5 |
| `virtual_user_upper_arm_length_right` | 右上臂长度 | float | 单位为米，默认值为 0.5 |
| `virtual_user_lower_arm_length_left` | 左下臂长度 | float | 单位为米，默认值为 0.5 |
| `virtual_user_lower_arm_length_right` | 右下臂长度 | float | 单位为米，默认值为 0.5 |
| `virtual_user_knee_restriction_left` | 左膝关节限制 | float | 单位为弧度，默认值为 0.0 |
| `virtual_user_knee_restriction_right` | 右膝关节限制 | float | 单位为弧度，默认值为 0.0 |

#### 虚拟面板

| key | 说明 | 数据类型 | 具体描述 |
|---|---|---|---|
| `virtual_panel_command_param_1` | 面板命令参数 1 | float | 面板命令参数 1，具体含义由任务决定 |
| `virtual_panel_command_param_2` | 面板命令参数 2 | float | 面板命令参数 2，具体含义由任务决定 |
| `virtual_panel_command_param_3` | 面板命令参数 3 | float | 面板命令参数 3，具体含义由任务决定 |
| `virtual_panel_command_param_4` | 面板命令参数 4 | float | 面板命令参数 4，具体含义由任务决定 |
| `virtual_panel_command_param_5` | 面板命令参数 5 | float | 面板命令参数 5，具体含义由任务决定 |
| `virtual_panel_command_param_6` | 面板命令参数 6 | float | 面板命令参数 6，具体含义由任务决定 |
| `virtual_panel_command_param_7` | 面板命令参数 7 | float | 面板命令参数 7，具体含义由任务决定 |
| `virtual_panel_command_param_8` | 面板命令参数 8 | float | 面板命令参数 8，具体含义由任务决定 |
| `virtual_panel_command_param_9` | 面板命令参数 9 | float | 面板命令参数 9，具体含义由任务决定 |
| `virtual_panel_command_switch_1` | 面板命令开关 1 | bool | 0: 不开，1: 开，具体含义由任务决定 |
| `virtual_panel_command_switch_2` | 面板命令开关 2 | bool | 0: 不开，1: 开，具体含义由任务决定 |
| `virtual_panel_command_switch_3` | 面板命令开关 3 | bool | 0: 不开，1: 开，具体含义由任务决定 |
| `virtual_panel_command_switch_4` | 面板命令开关 4 | bool | 0: 不开，1: 开，具体含义由任务决定 |
| `virtual_panel_command_switch_5` | 面板命令开关 5 | bool | 0: 不开，1: 开，具体含义由任务决定 |
| `virtual_panel_command_picker_1` | 面板命令选择器 1 | int | 面板选择器 1，具体含义由任务决定 |
| `virtual_panel_command_picker_2` | 面板命令选择器 2 | int | 面板选择器 2，具体含义由任务决定 |
| `virtual_panel_command_picker_3` | 面板命令选择器 3 | int | 面板选择器 3，具体含义由任务决定 |
| `virtual_panel_command_start` | 面板命令开始标志 | bool | 0: 不开始，1: 开始，具体含义由任务决定 |
| `virtual_panel_command_stop` | 面板命令停止标志 | bool | 0: 不停止，1: 停止，具体含义由任务决定 |
| `virtual_panel_command_pause` | 面板命令暂停标志 | bool | 0: 不暂停，1: 暂停，具体含义由任务决定 |

> ℹ️ 数值字段初始为 0.0，`virtual_panel_command_param_8` 初始为 -1.0（未发送哨兵）；面板字段同样锁存，省略字段不会清零。

### rehab/client 接口协议 (指令信息)

> ℹ️ **该接口暂未开放。** 当前版本未实现 `rehab/client` 指令通道，请勿向该 topic 发送指令。

---

## 标志锁存与清除

保护标志为锁存标志：触发后保持置位，任务退出不清除。解除方式是在 `robot/client` 写入对应的 `clear_flag_*`，写 1 请求清除，服务端处理后将请求位复位为 0。速度、位置与执行器通信超时的阈值和保护动作见[速度保护与位置保护](/fourier-grx-M4/docs/reference/protection)；任务级力矩保护的限值见各任务页。

| 标志 | 置位条件 | 清除字段 | 清除前提 |
|---|---|---|---|
| `flag_robot_over_load` | 过载保护触发 | `clear_flag_robot_over_load` | — |
| `flag_robot_torque_protection` | 任务级力矩保护：连续超过任务限值 0.1 s | `clear_flag_robot_torque_protection` | — |
| `flag_robot_velocity_protection` | 速度保护触发 | `clear_flag_robot_velocity_protection` | — |
| `flag_robot_position_protection` | 位置保护触发 | `clear_flag_robot_position_protection` | — |
| `flag_robot_actuator_timeout` | 任一执行器连续 0.2 s 通信超时即触发与急停相同的保护任务（M4LT2 切高阻尼，M4LT1/P1 切 `TASK_SERVO_OFF`）；仅部分执行器超时时锁存该位，全部执行器同时超时 ≥ 1.0 s 按急停 / 整机断电处理，不锁存 | `clear_flag_robot_actuator_timeout` 或清错任务（TID 34） | 执行器已恢复；仍有执行器超时时清除请求被拒绝 |

兼容性：`flag_robot_torque_protection` 自 `fourier-grx` v4.4.74 起不再随任务退出自动清除，与其他保护标志一致。

---

## 相关接口

- [通信接口](/fourier-grx-M4/docs/reference/communication)：UDP 链路、自动发现、心跳与断连保护
- [速度保护与位置保护](/fourier-grx-M4/docs/reference/protection)：保护阈值、触发行为与清错流程
- [任务列表](/fourier-grx-M4/docs/tasks)：任务 TID 与模块 MID 对照
- [关节轨迹回放](/fourier-grx-M4/docs/tasks/trajectory_playback)：`robot_task_state_data` 中的轨迹回放字段
- [运行模式](/fourier-grx-M4/docs/reference/run_type)：开发者模式配置
