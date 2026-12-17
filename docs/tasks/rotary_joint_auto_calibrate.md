---
layout: default
title: 自动校准（旋转关节）
parent: 任务描述
nav_order: 4.07
has_toc: true
---

# 自动校准（旋转关节）

* TOC
{:toc}

本页说明旋转关节（髋、膝）零点自动校准任务（TID 4120）的执行流程、接口与失败判定，面向通过开发者模式调用任务接口的工程师。

## 任务信息

| 任务 | 任务值 (TID) | 控制方式 |
|---|---|---|
| 自动校准（旋转关节） | **4120** | 校准 |

### 执行前提

1. 所有执行器已 Servo On（TID=35）。
2. 直线关节（腿长）已完成校准（TID=4210）。
3. 机器人处于悬挂状态，或确认旋转关节活动空间无遮挡。

> ⚠️ 校准会驱动旋转关节顶向机械限位，并在下电后让关节在重力下垂落。须在患者下机、机器人双脚离地、活动空间无遮挡时执行；不得用于测量或强行改善患者关节活动度。

### 执行流程

| 步骤 | TID | 任务 | 行为 |
|---|---|---|---|
| 1 | 4104 | 边界检测与回位 | 髋关节向 MIN、膝关节向 MAX 扫掠，检测到接触后回退至安全位置 |
| 2 | — | 关节下电 | 关闭所有执行器，关节在重力下自然垂落至静止位置；正常成功与失败中止均执行 |
| 3 | 4105 | 设置零点 | 仅在前两步成功后执行：连续采样约 1 秒取均值（50/100/200 Hz 下分别为 50/100/200 拍），逐拍校验实测值、写入前校验均值后调用 `set_home_position()` 写入应用层 `home_position`（0 rad 参考）；非有限值失败且不 commit |

## 任务参数

该任务无可配置参数，也无独立模块指令，不支持通过模块接口进行分关节控制。

## 接口信息

### 状态接口

| 接口参数 | 接口映射关系 |
|---|---|
| 任务启动标志 | `task.flag_task_start` |
| 任务结束标志 | `task.flag_task_finish` |

`flag_task_start` 在边界检测阶段开始时置位；`flag_task_finish` 仅在步骤 3 成功 commit 后置位。任一步失败时 `flag_task_finish` 保持 CLEAR。

### 指令接口

该任务无需指令参数，发送 TID 4120 即可触发。

## 当前行为与限制

### 成功路径

SetHome 写入应用层 `home_position`，恢复原应用方向与偏置；有限实测位置同步为关节目标，避免下一任务继承扫掠/回位阶段的目标。任务返回 IDLE。

### 重复下发与重入

AutoCalibrate 在 Border→ServoOff（正常/失败）和 ServoOff→SetHome 切换点将对应阶段置为 `INIT`，SetHome 在 STAGE_START 完整复位采样与 failure。重复下发不会跳过下电或复用上一轮采样；这些复位只在切换/START 执行，不逐拍重复。从 IDLE 重新激活会复位失败状态与采样缓存，从 INIT 开始。

### 位置保护

扫掠期间的位置保护窗口取硬件限位与激活时实测位置的并集，再外扩裕量，并每周期并入当前指令目标（不钳制到标称限位），使零点漂移时落在标称限位之外的回程目标也处于保护窗口内；同时保留越过软件限位的过冲指令，使关节能压到机械硬限位。未标定关节的原始编码器读数不会触发保护。

### 使用限制

- 旋转关节零点掉电不丢失，本任务**可选**；建议在每次上电后或零点丢失时执行，再启动其他运动任务。
- 直线关节零点每次上电必须重新校准（TID=4210）。
- 不可在运动任务执行过程中触发；先退出当前任务。

> 兼容性：本页行为对应 `fourier-grx` v4.4.102 及以后版本。v4.4.102 起位置保护窗口每周期并入指令目标且不再钳制到标称限位，覆盖零点漂移时落在标称限位外的回程目标，T1 / T2 分别注册该任务；v4.4.101 起回位目标不再按标称机械限位裁剪，零点漂移时正确回位目标可落在标称限位之外，不可达仍由 Phase 3 超时判失败；v4.4.0–v4.4.90 在边界/回位超时后仍会继续 SetHome 写零点；v4.4.49–v4.4.58 的保护边界为「激活时位置 ± 0.25 rad」，扫掠中途可能误判越界并下电，越界过冲指令也被钳制；v4.4.59–v4.4.93 的未标定关节可能在扫掠第一步误触发位置保护。版本记录见 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx)。

## 失败与异常处理

以下任一条件判定为校准失败；失败不写零点、不 commit、不置位 `flag_task_finish`。

| 失败阶段 | 判据 | 结果 | 恢复方式 |
|---|---|---|---|
| 边界检测/回位（4120） | 边界检测 60 秒内未检测到全部机械限位；回位 60 秒内未到目标或未进入容差；实测位置/速度/力矩或关节指令出现 NaN/inf | 停止写入新 PD 目标，ServoOff 接管；有限实测位置同步为关节目标后回 IDLE，`flag_task_finish` 保持 CLEAR。日志为 `calibration failed: ...` + `calibration aborted - ...` | 按「失败后恢复」 |
| 进入 SetHome 前检查（4120） | ServoOff 完成、进入 SetHome 前，旋转关节实测位置为 NaN/inf | 中止，不进入 SetHome、不写零点，回 IDLE | 按「失败后恢复」 |
| 边界检测/回位（独立 4104） | 任一上述边界/回位失败判据 | 停止写入新 PD 目标，请求 ServoOff（TID=36），完成后回 IDLE；不写零点，`flag_task_finish` 保持 CLEAR。日志为 `calibration failed: ...` + `border/return failed (...)`，不出现 `calibration aborted` | 按「失败后恢复」 |
| SetHome 采样（4120） | 任一采样周期（PROCESS_02）实测位置非有限；写入前平均位置非有限；未 commit 即进入 FINISH | 不累加非有限样本、不写零点、不 commit；日志为 `calibration aborted - SetHome failed: ...`；回 TASK_IDLE（此时已 ServoOff）；未提交的临时 home 在 deactivation 时回滚，写入前的零点与方向配置恢复 | 重新下发 4120 |
| SetHome 独立/组合（4105） | 写入返回失败或抛异常 | 保持 `STAGE_ERROR` / `flag_failure`；不 commit、不置位 `robot.flag_calibration` 和 `flag_task_finish`；deactivation 回滚未提交的临时 home。日志为 `home calibration failed: ...` | 退出后重新下发对应任务 |

### 失败后恢复

1. 读取 `grx.robot_error_codes`，检查执行器报警。
2. 执行 Clear Fault（TID=34）。
3. 重新 Servo On（TID=35），再下发本任务。

失败后机器人可能已回到 IDLE；**IDLE 且 `flag_task_finish` 未置位表示失败收尾，不是校准成功**。

### 结果判定

- 成功：`flag_task_finish` 置位，SetHome 已 commit，`robot.flag_calibration` 置位；各旋转关节位置接近 0 rad（误差 < 0.1 rad）。
- 失败：本任务失败时 `flag_task_finish` 保持 CLEAR，机器人经 ServoOff 回到 IDLE，零点未写入；关节位置仍有较大偏移，或后续运动任务出现明显不对称。日志关键字见上表。

## 原理解释

### 算法运行原理

1. **边界检测与回位**：每个控制周期指令变化不超过 `0.004 rad`，髋向 MIN、膝向 MAX 扫掠；每个关节独立判定 `|τ| ≥ 阈值` 且 `|ω| ≤ 0.01 rad/s` 连续保持 0.2 秒，满足后冻结该关节目标。检测到边界后按固定角位移回退，并以位置容差确认到位，再执行 `SERVO_OFF`。边界只是机械参考，不代表患者活动范围。
2. **均值设零**：每个采样周期检查实测位置有限，非有限立即失败且不累加；约 1 秒后计算 `q̄ = (1/N) Σ q_i`，写入前再次检查，再写入应用层 `home_position` 并恢复原方向与偏置。此后编码器读数经坐标变换对应新的 0 rad。STAGE_START 完整复位采样与 failure；上一轮未 commit 且存在备份时保留原始回滚备份，已 commit 或无备份时重新备份当前 home/direction/offset。
3. **目标同步**：成功及边界/回位失败后的 ServoOff 收尾，将有限实测位置同步为关节目标，避免下一任务继承扫掠目标；SetHome 失败不同步目标，而是回滚未提交的临时 home 并恢复写入前的零点/方向配置，由下一任务重新建立。回滚按关节逐项执行，单个关节回滚失败不阻止其他关节恢复；非有限实测值跳过。

算法只估计设备坐标参考，不识别患者解剖姿态，也不按临床活动限制调整机械边界。

### 康复临床使用建议

- 校准后先空载检查回零姿态与左右对称性，再进行穿戴与站立准备。
- 边界/回位超时、位置偏差过大或出现异常阻力时，按故障流程停止，不要反复扫掠追求到位。
- 患者存在挛缩、骨性阻挡或术后活动限制时，仍须执行标准机械校准；临床适配通过获准的限位与训练参数实现。

> 临床建议仅供专业人员参考，不替代医生/治疗师评估、产品说明书及医疗机构安全规范。

## 相关任务

- [设置零点（旋转关节）TID=4103](/fourier-grx-M4/docs/tasks/set_home_rotary_joint)：直接写执行器绝对编码器零点并重启执行器。
- [手动校准（旋转关节）TID=4121](/fourier-grx-M4/docs/tasks/rotary_joint_manual_calibrate)：手动摆放关节后写入应用层零点。
- [校准零点（直线关节）TID=4210](/fourier-grx-M4/docs/tasks/calibrate_home_prismatic_joint)：腿长关节每次上电必须执行。
- [关节零位校准](/fourier-grx-M4/docs/usage/calibrate)：上电校准顺序与操作入口。
- [执行器使能 TID=35](/fourier-grx-M4/docs/tasks/servo_on)、[执行器失能 TID=36](/fourier-grx-M4/docs/tasks/servo_off)、[清除错误 TID=34](/fourier-grx-M4/docs/tasks/clear_fault)。
