---
layout: default
title: 机器人数据记录
parent: 常用操作
nav_order: 5.4
has_toc: true
---

# 机器人数据记录

* TOC
{:toc}

机器人数据记录（关节位置/速度/力矩、IMU 等）默认**关闭**，启用步骤如下：

## 第一步：创建记录专用配置文件

复制当前配置文件（例如 `config_M4L_T1_sdk.yaml`）并命名为 `config_M4L_T1_record.yaml`。随包 M4L 配置已包含 `record` 段（默认 `enable: false`、`path: "~/fourier-grx/record/m4l"`）；将其改为启用，并按需设置类型与周期：

```yaml
record:
  enable: true
  path: "~/fourier-grx/record/m4l"
  # type: "zenoh"   # "socket" 或 "zenoh"；缺省为 "zenoh"
  # period: 0.02    # 采样周期（秒）；缺省 1.0
```

`record` 依赖 `dynalink.enable: true`（随包配置已开启）。

## 第二步：切换启动模式

打开 `~/fourier-grx/run.sh`（路径由 `$FOURIER_GRX_HOME` 决定，默认 `~/fourier-grx`），将 `run_type` 改为 `record`：

```bash
run_type="record"
```

> ℹ️ 这里的 `record` 不是内置运行模式，只是借用配置文件命名规则 `config_<型号>_<版本>_<run_type>.yaml` 指向上一步新建的文件。`fourier-grx config` 的模式列表中没有 `record`，如需再次进入记录模式，只能直接编辑 `run.sh`。

## 第三步：启动

```bash
fourier-grx start
```

> ℹ️ 恢复正常模式：将 `run_type` 改回原值，或通过 `fourier-grx config` 切换配置文件。

## 数据格式说明

记录进程启动时先在 `record.path` 下创建 `record_<YYYY_MM_DD_HH_MM_SS>.log`，随后检查目录内文件数：超过 5 个时按文件名排序删除最旧的一个。正常连续运行时目录内最多保留 5 个文件（含新建文件；启动前已有 5 个时，新建后即触发删除）。记录文件为逗号分隔的 `.log` 文件（UTF-8 编码），可用 Excel 或其他工具分析。

| 字段 | 含义 |
|------|------|
| `Timestamp` | 时间戳 |
| `imu_quat_{i}` | IMU 四元数分量 i |
| `imu_euler_{i}` | IMU 欧拉角分量 i |
| `imu_ang_vel_{i}` | IMU 角速度分量 i |
| `imu_lin_acc_{i}` | IMU 线加速度分量 i |
| `jm_pos_{i}` | 关节 i 测量位置 |
| `jm_vel_{i}` | 关节 i 测量速度 |
| `jm_tor_{i}` | 关节 i 测量力矩 |
| `jm_cur_{i}` | 关节 i 测量电流 |
| `jt_pos_{i}` | 关节 i 目标位置 |
| `jt_vel_{i}` | 关节 i 目标速度 |
| `jt_tor_{i}` | 关节 i 目标力矩 |

关节索引说明参见 [关节序列](/fourier-grx-M4/docs/reference/joint_sequence) 文档。

## 实现说明与限制

- 记录进程由主程序按 `record.enable` 启动；`record.period` 只决定写入采样周期（缺省 1.0 s），随包 Real 后端 release / debug 配置为 0.02 s，sdk 配置未设置该项。
- 记录客户端由 `record.type` 选择：`"zenoh"`（未设置时的缺省值）使用 `RecordClientZenoh`，订阅 Zenoh 的 `fourier-grx/dynalink_interface/<topic>/server`；`"socket"` 使用 `RecordClientSocket`。服务端同样按 `communication.type` 选择：`"zenoh"`（未设置时的缺省值）为 `SyncServerZenoh`，`"socket"` 为 `SyncServerSocket`。
- **当前限制**：随包 Real M4L 配置的 `communication.type` 为 `"socket"`，且都没有设置 `record.type`，缺省记录客户端为 `RecordClientZenoh`；此时服务端是 `SyncServerSocket`，只通过 UDP socket 推送，从不在 Zenoh 上发布，因此记录进程收不到状态数据。即使手动设置 `record.type: "socket"` 改用 `RecordClientSocket`，该客户端也不向服务端发送注册数据包，而 `SyncServerSocket` 只向发送过数据包的客户端推送状态，同样收不到状态数据。两种路径下新建的 `.log` 文件都不会出现数据行。需要现场记录时，请先确认目标版本是否已修复该限制。M4LZenoh 配置未设置 `communication.type`（缺省走 Zenoh），与缺省的 `record.type` 一致，两者都使用 Zenoh。
