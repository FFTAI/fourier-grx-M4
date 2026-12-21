---
layout: default
title: 速度保护与位置保护
parent: 参考指南
nav_order: 3.9
has_toc: true
---

# 速度保护与位置保护

* TOC
{:toc}

本页面向集成 `fourier-grx` 的上位机开发者，说明 M4L 运行期间的速度保护、位置保护与执行器通信超时保护：触发条件、位置保护范围的维护方式、保护行为、清错流程与遥测字段。

三类保护相互独立，用于在异常超速、位置越界或通信中断时停止运动，避免对用户造成伤害。触发后都会中止当前任务并切换到保护任务。速度与位置保护锁存对应标志直至清错；执行器超时使用独立的锁存标志与清错字段。

> 兼容性：速度阈值 4.5 rad/s、位置裕量 0.25 rad 与任务目标的硬件限位钳制自 `fourier-grx` v4.4.45 起生效；逐执行器通信超时保护自 v4.4.95 起提供。

---

## 保护类型与触发条件

| 保护类型 | 监测对象 | 触发条件 | 触发后任务 |
|---|---|---|---|
| 速度保护 | 4 个旋转关节（髋 / 膝）的测量角速度 | 任一旋转关节速度连续 **0.1 s** 超过 **4.5 rad/s**（默认值，可在真机标定） | `TASK_SERVO_OFF` |
| 位置保护 | 关节测量位置 | 任一关节位置连续 **0.1 s** 超出任务发布的合理范围 | `TASK_SERVO_OFF` |
| 执行器通信超时 | 每个执行器的通信状态 | 任一执行器连续 **0.2 s** 通信超时 | M4LT2：`TASK_ROTARY_JOINT_HIGH_DAMPING`（TID 4600）；M4LT1 / P1：`TASK_SERVO_OFF` |

- 0.1 s / 0.2 s 为连续判据时长，拍数按控制周期折算；速度与位置保护的连续判据用于抑制测量噪声。
- 速度保护默认只监测 4 个旋转关节，直线关节（腿长调节）不参与。
- 部分执行器掉线（非全部）时锁存 `flag_robot_actuator_timeout`，保护状态持续到清错。
- 全部执行器同时超时 ≥ **1.0 s** 时沿用急停按钮 / 整机断电通道，置位 `flag_emergent_stop`，不锁存 `flag_robot_actuator_timeout`。
- `comm_enable=false` 的执行器不参与超时计数。

**阈值依据**

| 参数 | 取值 | 依据 |
|---|---|---|
| 速度阈值 | 4.5 rad/s（约 258°/s） | 真机实测正常步态关节速度峰值约 3.5 rad/s，治疗师手工拉扯极限约 240–260°/s |
| 位置裕量 | 0.25 rad（约 14.3°） | 需覆盖仿真最差跟踪偏差约 0.21 rad；真机实测位置超出合理范围 15° 即为极限 |

33 组步态参数 × 走行 / 停车（含启动与指令阶跃瞬态）的闭环仿真中，在允许的指令参数范围内，正常原地踏步 / 前向行走的速度峰值最坏约 3.5 rad/s，位置始终处于任务发布的合理范围内，未触发保护。

---

## 位置保护范围

位置保护不使用固定角度窗口。每个接入任务按以下规则发布并维护合理范围：

1. 任务激活时，范围初始化为**当前关节位置 ± 裕量**（默认 0.25 rad）；标定扫掠类任务（`allow_position_target_beyond_limits`，如 4104 / 4204 / 4205）改为**硬件限位与当前测量位置的并集 ± 裕量**作为初始窗口。
2. 运行中每个控制周期，将**参考轨迹极值**与**当前指令目标位置**钳制到硬件限位（`joint_max/min_position`），再并入范围；标定扫掠任务的指令目标不按标称限位裁剪。
3. 并入只扩不缩；步态参数中途变化时，范围随新指令自动扩展，因此原地踏步与前向行走的范围各不相同。
4. 任务退出时，范围复位为 ±inf（禁用）。

位置保护只在测量位置超出该范围时触发。范围覆盖任务激活位置与曾经指令过的所有位置，再加裕量，正常跟踪误差与起步过渡段不会触发；触发意味着关节已大幅偏离任务指令，属于失控跑飞。

- **接入任务**：站立、原地踏步、前向行走及其衍生任务（膝限位系列、高抬腿系列、application 系列、assist_adjust 系列），以及正弦波（4128）与旋转关节测试（4100）。
- **规划器与回放**：规划器预览（4401–4412、4501–4511、4704）与轨迹回放（4700–4703）按只扩不缩的方式把参考轨迹范围并入保护范围；规划器只上报参考、不驱动关节。
- **标定与扫掠**：自动/手动标定、设零点等标定任务不按上述常规参考轨迹规则更新范围；扫掠类任务（4104、4204、4205，`allow_position_target_beyond_limits=True`）使用激活时初始化的**硬件限位与实测位置并集 ± 裕量**窗口，其中 4104 每周期按实际指令目标继续扩展。

---

## 保护行为

任一保护触发后，控制器执行：

1. 打印错误日志，包含关节号、测量值与阈值 / 范围。
2. 置位对应标志：
   - 速度保护：`flag_robot_velocity_protection`
   - 位置保护：`flag_robot_position_protection`
   - 执行器通信超时：`flag_emergent_stop`
3. 切换到触发表中的保护任务。
4. **锁存**：清错前标志保持置位。速度 / 位置保护期间，上位机下发的其他任务命令会被强制覆盖回 `TASK_SERVO_OFF`。

> ⚠️ `TASK_SERVO_OFF` 会使全部执行器失能，机器人瘫软。触发后须确保机械支撑到位。

M4LT2 的执行器超时保护切换高阻尼任务，不执行 `TASK_SERVO_OFF`；该任务的行为与限制见[高阻尼保护](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)。

---

## 清错与恢复

1. 从 `robot/server` 读取保护标志，确认状态为 `SET`。
2. 排除超速、卡阻或执行器通信异常。
3. 向 `robot/client` 写入对应清错字段（写 1，控制器处理后自动清零）：
   - 速度保护：`clear_flag_robot_velocity_protection`
   - 位置保护：`clear_flag_robot_position_protection`
   - 执行器通信超时：`clear_flag_robot_actuator_timeout`，或执行清错任务（TID 34，见[清除错误](/fourier-grx-M4/docs/tasks/clear_fault)）
4. 控制器清除标志并解除锁存。
5. 重新下发任务命令（如 `TASK_SERVO_ON`，TID 35），机器人恢复运行。

仍有执行器处于超时状态时，执行器超时的清错请求会被拒绝，避免短暂打开保护窗口。

速度保护与位置保护的标志相互独立，清错一种不影响另一种。

---

## 相关字段

| 字段 | 方向 | 说明 |
|---|---|---|
| `flag_robot_velocity_protection` | 服务端 → 客户端 | 速度保护锁存标志，`SET` 表示已触发 |
| `flag_robot_position_protection` | 服务端 → 客户端 | 位置保护锁存标志，`SET` 表示已触发 |
| `flag_robot_actuator_timeout` | 服务端 → 客户端 | 部分执行器通信超时锁存标志，`SET` 表示已锁存 |
| `clear_flag_robot_velocity_protection` | 客户端 → 服务端 | 写 1 清除速度保护标志 |
| `clear_flag_robot_position_protection` | 客户端 → 服务端 | 写 1 清除位置保护标志 |
| `clear_flag_robot_actuator_timeout` | 客户端 → 服务端 | 写 1 解除执行器通信超时锁存 |

逐执行器遥测字段（`flag_actuator_timeout`、`actuator_timeout_count`、`flag_actuator_accessible`）以及全部保护字段的类型与取值见 [User 接口](/fourier-grx-M4/docs/reference/user)。

---

## 相关链接

- [User 接口](/fourier-grx-M4/docs/reference/user)：保护标志、清错字段与逐执行器遥测的完整定义。
- [高阻尼保护（急停响应，M4LT2）](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)：M4LT2 执行器超时与急停后的高阻尼任务。
- [执行器与传动](/fourier-grx-M4/docs/hardware/actuation)：过载 / 过力矩保护的阈值与触发策略。
- [规划器](/fourier-grx-M4/docs/tasks/planner)：规划器预览任务的参考范围与 TID。
- [关节轨迹回放](/fourier-grx-M4/docs/tasks/trajectory_playback)：4700–4704 的参数与保护行为。
- [任务生命周期与切换](/fourier-grx-M4/docs/reference/task_lifecycle)：任务切换与安全逻辑覆盖。
