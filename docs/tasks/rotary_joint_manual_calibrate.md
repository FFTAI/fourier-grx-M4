---
layout: default
title: 手动校准（旋转关节）
parent: 任务描述
nav_order: 4.08
has_toc: true
---

# 手动校准（旋转关节）

* TOC
{:toc}

本页说明旋转关节手动校准任务（TID 4121 / 4122 / 4123）的执行流程、接口、失败判定与回滚行为，面向通过开发者模式调用任务接口的工程师。

## 任务信息

| 任务 | 任务值 (TID) | 控制方式 |
|---|---|---|
| 手动校准（旋转关节）<br>`TASK_ROTARY_JOINT_MANUAL_CALIBRATE` | **4121** | 校准 |
| 手动校准（旋转关节，左腿）<br>`TASK_ROTARY_JOINT_MANUAL_CALIBRATE_LEFT_LEG` | **4122** | 校准 |
| 手动校准（旋转关节，右腿）<br>`TASK_ROTARY_JOINT_MANUAL_CALIBRATE_RIGHT_LEG` | **4123** | 校准 |

用于在人工摆位后将采样均值写入应用层 `home_position`，作为 0 rad 参考位置；适用于需要自定义零位姿态的现场校准。

与自动校准（TID 4120）的区别：

| | 手动校准（TID 4121） | 自动校准（TID 4120） |
|---|---|---|
| 零位确定方式 | 操作人员手动摆放关节 | 机器自动驱动至机械限位后回退 |
| 适用场景 | 快速现场校准、已知零位姿态 | 标准上电校准、初次使用 |
| 需要悬挂 | 否（取决于目标零位姿态） | 是（需双脚离地） |

### 执行前提

1. 任务激活时控制程序会先把全部执行器切到 `SERVO_ON`，随后按流程执行 ServoOff（4121 对全部 8 个执行器，4122 / 4123 仅目标腿旋转执行器）；无需预先手动执行 TID 35。
2. 已确认旋转关节的目标零位姿态。

> ⚠️ 下电后对应执行器不再输出力矩，须在患者下机、机器人悬挂或可靠支撑、活动空间无遮挡的状态下操作，防止关节在重力下坠落。4121 的 ServoOff 不传索引，会向全部 8 个执行器（含直线执行器）发送 `SERVO_OFF`；4122 / 4123 只向目标腿旋转执行器 [0,1] / [2,3] 发送 `SERVO_OFF`。任务激活时 `TaskM4LBase.function_on_activate` 会先向全部执行器发送 `SERVO_ON`，因此单腿任务中另一条腿并未保持进入前的控制状态（其目标控制模式被改为 `SERVO_ON`），且仍可能输出力矩；摆位时不得触碰。

## 任务参数

该任务无可配置参数；无独立模块指令，不支持通过模块接口进行分关节控制。

## 接口信息

### 状态接口

| 接口参数 | 接口映射关系 |
|---|---|
| 任务启动标志 | `task.flag_task_start` |
| 任务结束标志 | `task.flag_task_finish` |

`flag_task_start` 在 ServoOff 组件处于 `STAGE_START` 的那一个控制周期置位（下电流程开始的脉冲），随后保持 CLEAR；`flag_task_finish` 仅在 SetHome 已 commit 且无失败时置位。采样或写入失败时保持 CLEAR，不置位校准标志，任务回 TASK_IDLE（此时已 ServoOff）。

### 指令接口

该任务无需指令参数，发送对应 TID 即可触发。

## 当前行为与限制

### 执行流程

| 步骤 | TID | 行为 |
|---|---|---|
| 1 | — | 执行 ServoOff：4121 向全部 8 个执行器（含直线执行器）发送 `SERVO_OFF`，4122 / 4123 仅向目标腿旋转执行器 [0,1] / [2,3] 发送 `SERVO_OFF`；操作人员将目标旋转关节手动摆放至目标零位并保持静止 |
| 2 | 4105 | 设置零点：强制从 INIT 启动，连续采样约 1 秒（50/100/200 Hz 下分别 50/100/200 拍），逐拍校验实测值有限、写入前校验均值有限，调用 `set_home_position()` 将均值写入应用层 `home_position` 并恢复原方向与应用偏置 |

成功后关节目标位置重置为新坐标系下的实测位置，避免下一任务使能时目标跳变；`flag_task_finish` 与对应校准标志置位后，任务回 IDLE。

### 单腿变体（4122 / 4123）

| TID | 作用范围 | 另一条腿 |
|---|---|---|
| 4122 | 左腿旋转关节（索引 0-1） | 未下发 `SERVO_OFF`；激活时仍被下发 `SERVO_ON`（可能输出力矩） |
| 4123 | 右腿旋转关节（索引 2-3） | 未下发 `SERVO_OFF`；激活时仍被下发 `SERVO_ON`（可能输出力矩） |

单腿任务分别记录 `flag_calibration_left_leg` / `flag_calibration_right_leg`；两腿都完成后整机 `flag_calibration` 才置位。直接执行 4121 时左右腿标志与整机标志同时置位，因此「先 4122 再 4123」与「执行一次 4121」的标志结果等价。

### 重复下发与重入

同一任务重复下发时，任务状态机不重置组件阶段；ManualCalibrate 在 ServoOff→SetHome 前强制 SetHome 从 INIT 启动，SetHome 在 STAGE_START 完整复位采样与 failure，因此不会复用上一轮样本。

### 使用限制

- 直线关节零点每次上电必须重新校准（TID=4210），不受本任务影响。
- 不可在运动任务执行过程中触发；先退出当前任务再执行校准。

## 失败与异常处理

以下任一条件判定为校准失败；失败不写零点、不 commit、不置位 `flag_task_finish` 与校准标志。

| 失败阶段 | 判据 | 结果 | 恢复 |
|---|---|---|---|
| SetHome 采样（4105） | 采样周期（PROCESS_02）实测位置为 NaN/inf；写入前均值非有限；未 commit 即进入 FINISH | 不累加非有限样本、不写零点、不 commit；ManualCalibrate 检测到 `STAGE_ERROR` / `flag_failure` / FINISH 未 commit 后不打印成功日志，记录 `calibration aborted - SetHome failed: ...`，回 TASK_IDLE（此时已 ServoOff） | 检查执行器状态后重新下发 |
| SetHome 写入（4105） | `set_home_position()` 返回失败或抛异常 | 立即进入失败状态，不 commit；保持 `STAGE_ERROR` / `flag_failure`，日志为 `home calibration failed: ...`；未提交的临时 home 在 deactivation 时回滚 | 退出后重新下发 |

失败时 deactivation 回滚未提交的临时 home，并恢复写入前的零点与方向配置。回滚按关节逐项执行，单个关节持续失败不阻止其他关节恢复。

### 结果判定

- 成功：`flag_task_finish` 置位、SetHome 已 commit、对应校准标志置位；应用层位置以新写入的零点为参考。任务本身不校验最终姿态误差，完成后仍需空载检查零位姿态与左右对称性。
- 失败：`flag_task_finish` 保持 CLEAR。机器人可能已回 IDLE，**IDLE 且 `flag_task_finish` 未置位表示失败收尾，不是校准成功**。

## 原理解释

### 算法运行原理

手动校准把零位姿态的选择交给操作人员，把坐标写入交给状态机：

1. **作用范围**：4121 校准四个旋转关节，但 ServoOff 不传索引，全部 8 个执行器（含直线执行器）都会收到 `SERVO_OFF`；单腿变体（4122 / 4123）只向目标腿旋转执行器 [0,1] / [2,3] 发送 `SERVO_OFF` 并只校准该侧旋转关节，另一侧不进入校准流程。
2. **均值估计**：对约 1 秒的编码器位置按 `q̄ = (1/N) Σ q_i` 求均值，降低量化与抖动对单次采样的影响；均值通过有限性校验后写入应用层 `home_position`，成为新的 0 rad 参考，方向与应用偏置沿用原配置。若上一轮未 commit 且存在备份，保留原始回滚备份，不以临时 home=0/均值覆盖；已 commit 或无备份时重新备份当前有效值。
3. **提交与防跳变**：commit 后以新坐标系重建目标位置，使下一任务的位置指令从当前姿态连续起步，避免旧目标造成跳变；失败不 commit、不置位 `flag_task_finish`，未提交的临时 home 在 deactivation 时回滚。

校准质量取决于人工零位摆放与采样期间的静止程度；算法不检测姿态是否正确，也不会把患者舒适位转换为标准机械零位。

### 康复临床使用建议

- 由熟悉标准零位的受训人员在患者下机后执行；单腿校准的另一侧仍可能保持力矩，须可靠支撑并防止误碰。
- 不得用患者肢体确定设备零点，也不要把患者当前舒适位当作标准零位；采样期间保持设备静止，完成后空载核查站立与步态参考姿态。
- 患者适配通过规定的膝限等参数实现，不得改动设备零点，否则会破坏任务间的坐标一致性。

康复流程与安全边界见[治疗师使用指南](/fourier-grx-M4/docs/rehab/therapist_guide)。

## 相关任务

- [设置零点（旋转关节）TID=4103](/fourier-grx-M4/docs/tasks/set_home_rotary_joint)：写执行器绝对编码器零点并重启执行器。
- [自动校准（旋转关节）TID=4120](/fourier-grx-M4/docs/tasks/rotary_joint_auto_calibrate)：自动驱动至机械限位后下电设零。
- [校准零点（直线关节）TID=4210](/fourier-grx-M4/docs/tasks/calibrate_home_prismatic_joint)：直线关节每次上电必须执行。
- [关节零位校准](/fourier-grx-M4/docs/usage/calibrate)：上电校准顺序与操作入口。
- [执行器使能 TID=35](/fourier-grx-M4/docs/tasks/servo_on)、[执行器失能 TID=36](/fourier-grx-M4/docs/tasks/servo_off)、[清除错误 TID=34](/fourier-grx-M4/docs/tasks/clear_fault)。

> 兼容性：本页描述 `fourier-grx` v4.4.91 及以后版本的行为（v4.4.22 引入，v4.4.53 增加 4122 / 4123）；v4.4.22–v4.4.90 不校验采样与均值有限性，SetHome 失败也不保证 `flag_task_finish` 保持 CLEAR；版本历史见[更新日志](/fourier-grx-M4/docs/changelog)。
