---
layout: default
title: 电气与安全链路
parent: 硬件系统
nav_order: 4
has_toc: true
---

# 电气与安全链路

* TOC
{:toc}

本页说明 M4L 从电池、IOBoard、继电器到主控、执行器与上位机心跳的电气与信号链路，以及急停后的软件响应，供集成、调试与现场操作人员使用。软件行为以 `fourier-grx` **4.4.97** 的代码与 release 配置为基线，IOBoard 行为以 IO Board 版本说明（v1.0.0.4）为依据。

> ⚠️ 本页描述实现行为，不构成安全等级、认证或合规声明；整机安全要求以产品说明书、风险评估和现场操作规程为准。

## 链路总览

下图为逻辑关系，不是接线图；箭头表示控制或信号关系，线束、端子定义与供电路径以硬件原理图为准。

```text
上位机（训练 / 控制应用）
  │ comm topic host_heartbeat_counter；默认 6 s 未更新 → 心跳超时
  ▼
主控电脑 192.168.137.220：fourier-grx 控制循环 / 通信循环
  ├─ UDP 2335 → IOBoard 192.168.137.131
  │             电池 ADC（SOC/显示 27–37.7 V）、急停 GPIO 34、电源键 GPIO 35、5V/38V 继电器状态
  └─ UDP ─────→ FSA 执行器 ×8
                P1: .161–.164、.171–.174；T1/T2: .50–.53、.70–.73

电池组
  ├─ IOBoard 电池 ADC
  ├─ 5V 继电器 ──→ 5V 下游负载
  └─ 38V 继电器 ─→ 执行器 38V 母线
```

| 节点 | 说明 |
|---|---|
| 主控电脑 | 有线网口 `192.168.137.220`，运行 `fourier-grx` 主程序 |
| IOBoard | 静态 IP `192.168.137.131`，UDP 端口 `2335`；负责电池采集、按键输入和两路继电器状态 |
| FSA 执行器 | 共 8 个：4 个旋转关节、4 个直线关节；IP 见 `src/fourier_grx/robot/m4l/fi_robot_m4l.py` 与 `src/fourier_grx/robot/m4l/fi_robot_m4l_p1.py` |
| 电池采集 | IOBoard 电池 ADC 的 SOC/显示范围为 27–37.7 V，空/满参考为 27.5 V / 36.5 V；该范围不是整机电压额定值 |
| 继电器 | 固件按 `5V` / `38V` 命名并上报状态；名称不是电压、电流或安全等级的依据 |
| 上位机 | 通过 `comm` topic 写入 `host_heartbeat_counter`，默认 6 s 超时 |

## 供电与关机时序

按 IO Board 版本说明，v1.0.0.3 / v1.0.0.4 上电后两路继电器默认断开，按电源按键或发送 UDP `TURN_ON_SYSTEM` 开机。关机时 38V 先断、5V 延时断开：

| 时刻 | 动作 | 结果 |
|---|---|---|
| t = 0 | 38V 继电器断开 | 执行器母线失电 |
| t = 0 – 5 s | 5V 继电器保持 | 5V 下游系统完成关机，灯条显示紫色 |
| t ≈ 5 s | 5V 继电器断开 | 5V 下游失电 |

急停按键对 38V 的影响随固件版本变化：

| 固件版本 | 上电时继电器 | 急停按键对 38V 的影响 |
|---|---|---|
| v1.0.0.2 | 默认闭合 | 按下时直接断开 38V 继电器 |
| v1.0.0.3 | 默认断开，需按键或命令开机 | 只上报 `emergency_state`，不直接切 38V |
| v1.0.0.4 | 同 v1.0.0.3 | 同 v1.0.0.3 |

- v1.0.0.4 固件状态机中的 5V 延时固定为 5000 ms；`READ_RELAY_5V_DURATION` / `WRITE_RELAY_5V_DURATION` 未实现，`host/ioboard.py` 的 `setRelay5VDuration()` 不可用。
- 电源按键与 `TURN_OFF_SYSTEM` 都是电源控制，不是安全等级认证的急停功能。
- 刹车电阻由 IOBoard GPIO 5 以 5 kHz / 8 bit PWM 控制，默认阈值 50 V，SDK 将设定值限制在 26–56 V；该阈值用于母线能量耗散，不是整机电压或功率额定值。

## 急停与软件响应

急停按键接 IOBoard GPIO 34，高电平有效；v1.0.0.3 / v1.0.0.4 固件做 50 ms 软件消抖，v1.0.0.2 直接读取 GPIO 34、无消抖。电源按键接 GPIO 35，低电平有效，用于本地开关机。急停按键位于机器人背包。

急停后的软件路径：

1. IOBoard 上报 `emergency_state`。
2. `fourier-grx` 将其映射为 `flag_emergent_stop`。
3. P1 / T1 的任务切换为 `TASK_SERVO_OFF`（TID 36）；M4LT2 的任务切换为 `TASK_ROTARY_JOINT_HIGH_DAMPING`（TID 4600）。

| 机型 | 触发源 | 自动切换的任务 | 任务侧输出（不保证送达） | 直接结果（仅在命令可达时） |
|---|---|---|---|---|
| P1 / T1 | IOBoard 急停、全部/部分执行器通信超时、上位机心跳超时 | `TASK_SERVO_OFF`（36） | 向执行器下发 `SERVO_OFF` 并清零位置/速度/力矩目标；失联执行器不保证收到 | 电机不再输出力矩，肢体可能下垂 |
| M4LT2 | 同上 | `TASK_ROTARY_JOINT_HIGH_DAMPING`（4600） | 仅在 38V 仍供电且命令可达时，向旋转关节下发 PD（`kp≈0.001`、`kd=20`，目标跟随实测位置）；非旋转关节不下发高阻尼指令 | 可被动阻尼；不可达时无此保证，肢体仍可能移动或下沉 |

> ⚠️ 任务切换是 FSM 层动作，不代表执行器已收到命令。`SERVO_OFF` 与高阻尼指令都经执行器 UDP 链路下发；正在超时/失联的执行器可能保留最后一条模式与目标。全部执行器同时失联时，不能假定任一执行器收到 `SERVO_OFF` 或高阻尼指令。
>
> ⚠️ 38V 是否断开取决于固件版本和继电器驱动。v1.0.0.3 起急停只上报状态，主控程序、网络或 IOBoard 失联时 38V 可能仍然存在，现场必须另备一套独立于软件链路的物理断电方式。若实机仍运行 v1.0.0.2，急停会直接切断 38V，此时 M4LT2 即使切到高阻尼任务也已无阻尼力矩。随包配置期望 P1/T1 `1.0.0.2`、T2 `1.0.0.3`，版本不匹配只告警，不阻止启动。

手柄 `logo` 键触发的失能是手动 `TASK_SERVO_OFF`（M4LT2 亦然），与硬件急停自动切换高阻尼任务不是同一条路径。

## 高阻尼与 ServoOff 的差异

| 项目 | `TASK_SERVO_OFF`（36） | `TASK_ROTARY_JOINT_HIGH_DAMPING`（4600） |
|---|---|---|
| 可用机型 | P1 / T1 | 仅 M4LT2 |
| 控制动作 | 下发 `SERVO_OFF`，清空位置/速度/力矩目标 | 旋转关节 PD 改为以实测位置为目标的速度耗散 |
| 位置保持 | 无 | 无；`kp≈0.001`，目标每帧跟随实测位置，不产生复位弹簧力 |
| 阻尼 | 无 | `kd=20`，速度目标清零，输出与运动方向相反的阻尼力矩 |
| 作用范围 | 全部关节 | 仅旋转关节；非旋转关节的状态取决于先前模式和目标 |
| 静止时 | 无主动力矩 | 阻尼力矩接近零，无法维持姿态 |
| 退出 | 手动切换任务 | 急停解除后保持，手动切换任务后退出 |

`kd=20` 是控制增益，不是关节最大阻尼力矩或负载能力；六档 PD 与急停参数的对照见[训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters#旋转关节-pd-六档)。

高阻尼不是机械保持，也不是抱闸，不能替代悬吊、支撑架、人员承托或防跌倒措施；患者仍可能缓慢下沉或移动。

## IOBoard 失联

IOBoard 失联不会让启动自检失败：`ActuatorFIIOBoard.check()` 与底层 `watchdog()` 固定返回成功，`_check_device()` 不因 IOBoard 无响应而退出；启动时的节点版本查询无响应或版本不匹配，只打印告警并置位 `flag_version_check_error`。运行期间数据默认以 1 Hz 异步上传，读取超时置 `flag_timeout`，并继续转发最后一次成功值，M4L 状态更新不检查其新鲜度。

| 数据 | 失联后的表现 | 现场影响 |
|---|---|---|
| 急停状态 | 保持最后一次成功值 | 失联期间按下或释放急停，SDK 可能不知道 |
| 电池电压 / 电量 | 保持最后一次成功值 | 电量显示可能过期，不能作为续航或安全的唯一判断 |
| 系统 / 继电器状态（对象内） | 保持最后一次成功值 | 不能据此判断 38V / 5V 的实际通断 |

首次成功通信前，急停状态为 `False`，电池电压和电量为 `0`。`flag_timeout` 不参与 M4L 的急停或保护任务切换，只在调试打印中输出。IOBoard 失联时，v1.0.0.3 及以上的急停上报链路随之中断：立即支撑设备，改用独立的物理断电方式。

## 上位机心跳

上位机通过 Dynalink 的 `comm` topic 写入 `host_heartbeat_counter`，每次写入刷新时间戳，默认超时 **6.0 s**；计时从收到第一次心跳开始，上位机从未发送过心跳则断连保护不启动。心跳是软件层存活检测，不是物理安全输入：无法区分上位机崩溃、网络中断和操作者意图，网络抖动也可能误触发，因此集成时必须持续发送心跳，并保留独立的急停与断电手段。超时后：

- `flag_host_heartbeat_timeout` 置位；
- P1 / T1 的任务切换为 `TASK_SERVO_OFF`；
- M4LT2 的任务切换为高阻尼任务（若尚未处于该任务）。

## 现场检查清单

| 项目 | 要求 |
|---|---|
| 独立断电 | 现场必须知道并能够触及独立于 `fourier-grx`、IOBoard 和网络的物理断电方式（整机电源开关、电池断开装置等，以实机配置为准） |
| 机械支撑 | 使能、站立、步态和急停后的处置都应配备悬吊、支撑架或人员承托；高阻尼和 ServoOff 都不是机械保持 |
| 急停可达 | 操作前确认急停按键的位置、状态和复位方式；v1.0.0.3 及以上不要假设按下急停就等于切断 38V |
| 固件版本 | 通过 `READ_ROOT` / `software_serial_number` 确认实机 IOBoard 固件，不要把配置中的期望版本当成实际版本 |
| 心跳 | 上位机持续发送心跳；应用从不发送时，6 s 超时保护不生效 |
| 失联处置 | IOBoard 失联时急停和电量可能为旧值；立即支撑设备并考虑物理断电，不要只依赖界面显示 |
| 维护 | 断电后确认 38V 与 5V 两路均已断开，并按现场规程等待母线放电；5V 在关机后仍可能保持约 5 s |

急停触发后，先承托患者和设备，检查疼痛、皮肤、关节位置和机械损伤，再排查触发原因；患者仍穿戴、原因不明或通信异常未排除时，不得恢复步态训练。

## 实现依据

事实来自以下源码、配置与文档（`fourier-grx` 路径相对 `fourier-grx` 仓库，IO Board 固件路径相对 `fsn-sensor-ioboard` 仓库）：

- `config/m4l/config_M4L_P1_release.yaml`、`config_M4L_T1_release.yaml`、`config_M4L_T2_release.yaml`：`fi_ioboard` 期望固件版本与上传频率。
- `fourier-core/src/fourier_core/actuator/fi_actuator_fi_ioboard.py`：`check()` 固定成功、超时保留旧值。
- `fourier-core/src/fourier_core/hardware/fi/ioboard/fi_ioboard_v1_async_server.py`：超时标志与旧值转发。
- `src/fourier_grx/robot/robot_base/fi_robot_base.py`：`flag_emergent_stop` / 心跳超时切换到 `TASK_SERVO_OFF`。
- `src/fourier_grx/robot/m4l/fi_robot_m4l.py`：IOBoard 初始化、急停与电池状态读取。
- `src/fourier_grx/robot/m4l/fi_robot_m4l_t2.py`：M4LT2 覆盖为高阻尼任务。
- `src/fourier_grx/task/m4l/fi_task_m4l_rotary_joint_high_damping.py`、`src/fourier_grx/algorithm/m4l/fi_algorithm_m4l_rotary_joint_high_damping.py`：高阻尼的关节范围、`kp` / `kd` 和目标跟随。
- `src/fourier_grx/comm/fi_dynalink_comm.py`：默认 6.0 s 心跳超时及首次心跳后计时。
- IO Board 固件 v1.0.0.4 `fsn-sensor-ioboard/firmware/ioboard_v1004/ioboard_v1004.ino`：按键、继电器状态和系统开关状态机。

以下内容待确认：执行器自身通信丢失看门狗行为；实际线束、继电器驱动电路与负载、板卡差异、独立断电装置、逐台 IOBoard 装配与固件版本，以及主控供电取自哪一路。依据为设备规格书、硬件原理图与实机核对。

## 相关页面

- [机型与设备参数](/fourier-grx-M4/docs/hardware/models)
- [执行器与传动](/fourier-grx-M4/docs/hardware/actuation)
- [训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)
- [IO Board](/fourier-grx-M4/docs/ioboard)
- [高阻尼保护（急停响应，M4LT2）](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)
- [执行器失能](/fourier-grx-M4/docs/tasks/servo_off)
- [配置文件参考](/fourier-grx-M4/docs/reference/config_file)
- [运行时架构](/fourier-grx-M4/docs/reference/runtime_architecture)
