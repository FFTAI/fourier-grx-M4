---
layout: default
title: 设置零点
parent: 任务描述
nav_order: 4.05
has_toc: true
---

# 设置零点（全部关节）

本页说明 TID 999 在 M4L 上的可用性，并按关节类型给出替代校准任务，供通过任务接口或手柄配置校准流程的开发与调试人员使用。

## 未实现说明

| 任务 | 任务值 (TID) | 控制方式 |
|---|---|---|
| 设置零点 | **999** | 零点设置 |

> ⚠️ **该任务在 M4L 上未实现。** TID 999 定义在通用机器人任务表 `TaskMenuGRX.TASK_SET_HOME` 中，`TaskMenuM4L`（4000–4999 段）没有对应实现。下发 999 不会执行关节校准，也不会建立零点。
>
> 另有通用 `TaskMenuRobotReal.TASK_SET_HOME`（TID 32）注册在 `RobotName.Base`，但 FSA 执行器的控制模式映射不含 `SET_HOME`，不能作为 M4L 校准入口；请使用下表的校准任务。

## 替代任务

| 替代任务 | TID | 适用场景 | 行为与约束 |
|---|---|---|---|
| [校准零点（直线关节）](/fourier-grx-M4/docs/tasks/calibrate_home_prismatic_joint) | 4210 | 每次上电首先执行 | 扫掠顶向机械限位并写软件零点；移动阶段最长约 120 s，超时也会继续下电并写入当前实测零点（见任务页） |
| 手动设置零点（直线关节） | 4203 | 手动对齐定位孔后 | 将当前实测位置写为软件零点；任一执行器使能时拒绝写入（v4.4.97 起），需先执行 TID 36 |
| [自动校准（旋转关节）](/fourier-grx-M4/docs/tasks/rotary_joint_auto_calibrate) | 4120 | 4210 完成后的标准旋转关节校准，或零点丢失时 | 边界检测 → 下电垂落 → 写入应用层零点；须双脚离地 |
| [设置零点（旋转关节）](/fourier-grx-M4/docs/tasks/set_home_rotary_joint) | 4103 | 手动对齐定位孔后，建立执行器级绝对零点 | 下电 → 绝对编码器清零 → 重启执行器，约 11 s |
| [手动校准（旋转关节）](/fourier-grx-M4/docs/tasks/rotary_joint_manual_calibrate) | 4121 | 双腿需要自定义零位姿态、人工摆位 | 全部 8 个执行器下电，摆位后对四个旋转关节采样约 1 s 写入应用层零点 |
| [手动校准 · 左腿（旋转关节）](/fourier-grx-M4/docs/tasks/rotary_joint_manual_calibrate) | 4122 | 仅左腿摆位，右腿保持支撑 | 仅左腿旋转关节下电并写零点 |
| [手动校准 · 右腿（旋转关节）](/fourier-grx-M4/docs/tasks/rotary_joint_manual_calibrate) | 4123 | 仅右腿摆位，左腿保持支撑 | 仅右腿旋转关节下电并写零点 |

## 迁移指引

1. 将上位机代码或操作流程中发送的 999 替换为上表中与关节类型和场景对应的 TID；不要继续以 999 作为校准入口。
2. 需要执行 4120 时，先 4210、后 4120 的顺序不可颠倒；顺序颠倒会使关节位置数据无效。
3. 手动设零（4103 / 4203）前插入并确认定位销对齐；手动摆位（4121–4123）不要求插销。校准结束后、运行任何运动任务前拔出全部插销。
4. 先退出运动任务再触发校准。替代任务包含下电或顶向机械限位的动作，安全要求见[关节零位校准](/fourier-grx-M4/docs/usage/calibrate)。
5. 按[关节零位校准](/fourier-grx-M4/docs/usage/calibrate)的验证与故障处理检查结果。4103、4120、4121–4123、4210 回到 IDLE 且 `task.flag_task_finish` 未置位表示失败收尾，不是校准成功；单独执行 4203 完成时会置位机器人校准标志 `robot.flag_calibration`（对外上报为 `robot.flag_robot_calibration`），但该任务不写入 `flag_task_finish`（保持 CLEAR），不能只凭完成标志判定其失败。

## 相关任务

- [关节零位校准](/fourier-grx-M4/docs/usage/calibrate)：上电顺序、插销要求、结果验证与故障处理。
- [任务描述](/fourier-grx-M4/docs/tasks)：M4L 任务表、TID 版本差异与未展开任务。
- [执行器使能 TID=35](/fourier-grx-M4/docs/tasks/servo_on)、[执行器失能 TID=36](/fourier-grx-M4/docs/tasks/servo_off)、[清除错误 TID=34](/fourier-grx-M4/docs/tasks/clear_fault)：校准前后的使能与恢复操作。

兼容性：TID 999 自 `fourier-grx` v2.2.14 起为通用任务表中的接口占位；版本历史见 [更新日志](/fourier-grx-M4/docs/changelog)。
