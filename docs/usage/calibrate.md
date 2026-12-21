---
layout: default
title: 关节零位校准
parent: 常用操作
nav_order: 5.1
has_toc: true
---

# 关节零位校准

* TOC
{:toc}

本页面向在调试模式或开发者模式下执行 M4L 关节零位校准的工程师，说明上电校准顺序、任务选择、插销与安全要求、结果验证和故障处理。

## 目的与前提

### 校准对象与上电顺序

M4L 的旋转关节（髋/膝）使用绝对值编码器，零点掉电不丢失；直线关节（腿长）使用增量式编码器，每次上电后必须重新校准。

> ⚠️ **M4L 系列机器人每次上电后必须先执行 4210；需要校准旋转关节时，再按 4210 → 4120 的顺序执行。顺序颠倒会使关节位置数据无效。**

### 前提条件

| 项目 | 要求 |
|------|------|
| 电源 | 机器人电源已接通 |
| 控制端 | 调试模式：手柄已连接；开发者模式：任务接口可用 |
| 网络 | 连接正常 |
| 软件 | SDK 已安装，`fourier-grx start` 可正常运行 |
| 任务状态 | 当前无运动任务运行 |

### 安全与插销

> ⚠️ 校准会驱动关节运动或使关节失能。执行前必须确认患者已下机、机器人处于悬挂或稳定支撑状态、关节活动范围无遮挡，且急停按钮可及。

| 项目 | 要求 |
|------|------|
| 任务互斥 | 先退出运动任务；校准期间不得触发其他运动任务 |
| 插销 | 手动设置零点（TID 4103 / 4203）前，将插销插入关节定位孔并确认对齐；自动校准（TID 4120 / 4210）与手动摆位校准（TID 4121–4123）不要求插销。校准结束后、执行任何运动任务前，必须拔出全部插销 |
| TID 4210 | 腿长机构自动运动；保持安全距离，机器人双腿不得受外力阻挡 |
| TID 4120 | 旋转关节缓慢运动至机械限位后按限速反向回位，随后下电垂落；确保关节全程无遮挡 |
| TID 4103 / 4121–4123 | TID 4103 全程无力矩并重启执行器；TID 4121 下电全部执行器（含直线关节），4122 / 4123 仅下电目标腿的旋转关节。需可靠支撑，防止关节垂落或误碰 |

## 操作步骤

1. 接通机器人电源。
2. 启动程序：

   ```bash
   fourier-grx start
   ```

3. 选择执行方式：调试模式下用手柄选择校准任务；开发者模式下通过任务接口下发对应 TID。
4. 按上电顺序执行：先执行 4210；需要时再执行 4120。
5. 需要手动设零或摆位时，按“校准任务”表选择 4203 / 4103 / 4121–4123，并遵守上节的插销要求。
6. 校准完成后按“验证”检查结果。
7. 按 `Ctrl+C` 结束程序：主程序捕获 `KeyboardInterrupt` 后执行清理并退出（终端打印 `main program KeyboardInterrupt...` 与 `main program stop...`）。
8. 等待终端提示进程结束；退出前确认机器人已停止并处于安全支撑状态。

## 校准任务（TID 与触发方式）

所有校准任务均无可配置参数；调试模式下用手柄选择，开发者模式下通过任务接口下发 TID 触发。任务状态接口与失败判据见[任务描述](/fourier-grx-M4/docs/tasks)及链接的任务页。

| 任务族 | 任务 | TID | 执行时机 | 说明 |
|--------|------|-----|----------|------|
| 上电自动校准 | [自动校准（直线关节）](/fourier-grx-M4/docs/tasks/calibrate_home_prismatic_joint) | 4210 | 每次上电首先执行 | 腿长自动缩至最短后归零；移动阶段最长约 120 s，所有关节满足到位判据后可提前结束 |
| 上电自动校准 | [自动校准（旋转关节）](/fourier-grx-M4/docs/tasks/rotary_joint_auto_calibrate) | 4120 | 4210 之后按需执行 | 边界检测与回位（各自超时上限 60 s）→ 下电垂落 → 约 1 s 采样设零 |
| 手动设零 | 手动设置零点（直线关节） | 4203 | 手动对齐定位孔后 | 将当前实测位置写为软件层零点 |
| 手动设零 | [手动设置零点（旋转关节）](/fourier-grx-M4/docs/tasks/set_home_rotary_joint) | 4103 | 手动对齐定位孔后 | 执行器绝对编码器清零并重启，约需 11 s |
| 手动摆位 | [手动校准（旋转关节）](/fourier-grx-M4/docs/tasks/rotary_joint_manual_calibrate) | 4121 | 需要自定义零位姿态时 | 先摆到目标零位并保持静止，再触发；任务下电后立即约 1 s 采样写入零点（无等待摆位暂停阶段） |
| 手动摆位 | [手动校准 · 左腿（旋转关节）](/fourier-grx-M4/docs/tasks/rotary_joint_manual_calibrate) | 4122 | 单腿摆位时 | 先摆位再触发；仅左腿旋转关节下电，另一条腿保持位置控制，随后约 1 s 采样写入零点 |
| 手动摆位 | [手动校准 · 右腿（旋转关节）](/fourier-grx-M4/docs/tasks/rotary_joint_manual_calibrate) | 4123 | 单腿摆位时 | 先摆位再触发；仅右腿旋转关节下电，另一条腿保持位置控制，随后约 1 s 采样写入零点 |

> 兼容性：TID 4122 / 4123 自 `fourier-grx` v4.4.53 起提供；TID 4203 自 v4.4.97 起在任一执行器仍使能时拒绝写入，需先执行 ServoOff（TID 36）。其他版本差异见 [更新日志](/fourier-grx-M4/docs/changelog)。

## 验证

校准任务会在终端打印关节位置数组（SetHome 类任务输出 `original position`、`averaged position`、`new position ... measured/application`；4103 输出 `TaskM4SetHome get current joint position`，保留两位小数，单位 rad）。按任务检查完成判据：

| 任务 | 完成判据 |
|------|----------|
| 4210 / 4120 | 对应任务的 `flag_task_finish` 置位，`flag_robot_calibration` 置位，日志出现完成提示 |
| 4203 | 写入完成并切回 `TASK_IDLE`，`flag_robot_calibration` 置位，日志打印 `new position of prismatic joints` 与 `finished setting home of prismatic joints`；该任务单独执行时不置位 `flag_task_finish` |
| 4103 | `flag_task_finish` 置位，日志打印重启后的关节位置；该任务不置位 `flag_robot_calibration` |
| 4121–4123 | `flag_task_finish` 置位，`flag_robot_calibration` 置位，日志出现 `calibration complete — home position set.` |

任务回到 IDLE 且未满足上述完成判据时表示失败收尾，不是校准成功。4122 / 4123 仅校准目标腿，另一条腿保持位置控制；当前实现中任一单腿任务写入成功也会置位整机 `flag_robot_calibration`。

校准后各旋转关节应用层位置应接近 0 rad：4103 写入执行器绝对零位，其余任务写入软件层 `home_position`。校准后先空载检查零位姿态与左右对称性，确认正常后再执行运动任务；若发现关节位置明显偏离或左右不对称，重新执行对应校准任务。

## 故障处理

| 现象 | 处理 |
|------|------|
| 自动校准超时 | 检查驱动器是否报警；执行 Clear Fault（TID 34），重新 Servo On（TID 35）后重试 |
| 校准完成但运动异常 | 重新执行对应方向的校准任务 |
| 多次失败 | 保存终端日志，联系技术支持 |

## 相关链接

- [任务描述](/fourier-grx-M4/docs/tasks)
- [自动校准（旋转关节）TID 4120](/fourier-grx-M4/docs/tasks/rotary_joint_auto_calibrate)
- [手动校准（旋转关节）TID 4121–4123](/fourier-grx-M4/docs/tasks/rotary_joint_manual_calibrate)
- [校准零点（直线关节）TID 4210](/fourier-grx-M4/docs/tasks/calibrate_home_prismatic_joint)
- [设置零点（旋转关节）TID 4103](/fourier-grx-M4/docs/tasks/set_home_rotary_joint)
- [执行器使能 TID 35](/fourier-grx-M4/docs/tasks/servo_on)、[执行器失能 TID 36](/fourier-grx-M4/docs/tasks/servo_off)、[清除错误 TID 34](/fourier-grx-M4/docs/tasks/clear_fault)
- [更新日志](/fourier-grx-M4/docs/changelog)
