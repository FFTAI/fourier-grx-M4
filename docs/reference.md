---
layout: default
title: 参考指南
nav_order: 3
has_children: true
has_toc: true
---

# 参考指南

本章节汇总 Fourier-GRX-M4 SDK 的核心参考文档，建议根据开发层级和排障场景按需查阅。

## 接口参考

- [通信接口](/fourier-grx-M4/docs/reference/communication)：User 接口底层通信机制说明（UDP socket、自动发现、主题与数据方向）。
- [User 接口](/fourier-grx-M4/docs/reference/user)：面向高层应用开发，通过网络与机器人通信。
- [Developer 接口](/fourier-grx-M4/docs/reference/developer)：面向底层控制开发，直接调用 Python 开发库。

## 运行时与任务

- [运行时架构](/fourier-grx-M4/docs/reference/runtime_architecture)：进程、线程、控制循环、通信链路和数据通路。
- [任务生命周期与切换](/fourier-grx-M4/docs/reference/task_lifecycle)：任务注册、激活、切换、模块和安全覆盖。

## 机器人与配置

- [机器人关节序列](/fourier-grx-M4/docs/reference/joint_sequence)：关节顺序、索引和数据字段说明。
- [资源文件](/fourier-grx-M4/docs/reference/resource_file)：资源目录与相关文件说明。
- [启动配置文件](/fourier-grx-M4/docs/reference/config_file)：`run.sh`、`run_type` 与配置文件字段说明。
- [运行模式](/fourier-grx-M4/docs/reference/run_type)：发布模式、调试模式、开发者模式等运行方式说明。

## 工具与排障

- [命令行工具](/fourier-grx-M4/docs/reference/command_line_tool)：`fourier-grx` 全部子命令说明。
- [执行器错误码](/fourier-grx-M4/docs/reference/actuator_error_code)：常见错误码与处理方式。
- [速度保护与位置保护](/fourier-grx-M4/docs/reference/protection)：关节超速、超范围与执行器通信超时的触发条件、保护行为与清错恢复流程。
