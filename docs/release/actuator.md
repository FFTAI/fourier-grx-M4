---
layout: default
title: 执行器固件
parent: 固件发布
nav_order: 4
has_toc: true
---

# 执行器固件

* TOC
{:toc}

本页列出 M4L 执行器当前基线的可下载固件对象、适用机型和 SHA256。版本兼容性、实机版本记录和查询方法见[执行器版本记录](/fourier-grx-M4/docs/hardware/actuation/versions)。

> ⚠️ 本页只记录已确认存在的 COS 对象，不提供未经验证的升级步骤。执行器固件升级涉及设备断电、单机操作和回滚条件，实际操作以执行器厂商或现场流程为准。

## 基线 A（M4LP1 / M4LT1） {#baseline-a}

适用 `fi_fsa.version: v2_async`。实机基线为通信固件 `0.3.12.25`、驱动 `0.2.10.20`；P1 已完成 8/8 实测，T1 待抽检。

| 组件 | 版本 | COS 上传日期 | 文件大小 | SHA256 | 下载 |
|---|---|---|---|---|---|
| 通信固件（ESP32） | `0.3.12.25` | 2025-03-14 | 1,121,632 B | `a18bdfc922632c863144229fe9fe1785dcf485732555c48a1a9c91787ab8f153` | [fsa_comm_ota_v0.3.12.25.bin](https://fsa-1302548221.cos.ap-shanghai.myqcloud.com/fsa_comm_ota_v0.3.12.25.bin) |
| 驱动（ARM Cortex-M） | `0.2.10.20` | 2025-02-06 | 80,772 B | `346dc08fcbba52ec6fa7877ec9123376fcd08646e6124e10d99f21b9f41c09fc` | [fsa_driver_ota_v0.2.10.20.bin](https://fsa-1302548221.cos.ap-shanghai.myqcloud.com/fsa_driver_ota_v0.2.10.20.bin) |

## 基线 B（M4LT2） {#baseline-b}

适用 `fi_fsa.version: v3_async`。实机 `firmware_version` 与 `driver_version` 均为 `3.104.225.222`；T2 左腿 4/4 实测，右腿拆修未装，按同左腿记录。

| 组件 | 版本 | COS 上传日期 | 文件大小 | SHA256 | 下载 |
|---|---|---|---|---|---|
| v3 OTA 镜像 | `3.104.225.222` | 2025-11-07 | 353,056 B | `434ea65342e02fe4f2ffee8d759a3065dadd469ac6ef95871c9cc92340278468` | [fsav3_ota_v3.104.225.222.bin](https://fsa-1302548221.cos.ap-shanghai.myqcloud.com/v3/fsav3_ota_v3.104.225.222.bin) |

## 校验

下载后先核对 SHA256，再进入升级流程：

```bash
sha256sum fsa_comm_ota_v0.3.12.25.bin
sha256sum fsa_driver_ota_v0.2.10.20.bin
sha256sum fsav3_ota_v3.104.225.222.bin
```

输出应与上表一致。`fsa_comm` 与 `fsa_driver` 是两个独立对象，不能只更新其中一个就认为整机版本已一致。

## 访问与升级边界

- 上述对象公网可读，直接下载返回 HTTP 200；桶根和前缀列举在匿名访问下返回 403。本页的版本检索是通过本机已有的 COS 凭据（`coscmd`）确认的。
- 桶内 `ota_config.json` 只定义 `factory` / `test` / `devel` / `other` 的默认版本（如通信固件 `v0.2.15.5`、驱动 `v0.1.10.7`），**不包含**本页的当前版本，不能当作版本索引。
- `fourier-core` 的 `fi_fsa_protocol_ota.py` 定义了 `/ota`、`/ota_cloud`、`/ota_custom`、`/ota_driver*` 等执行器侧请求；本仓库没有面向用户的执行器升级步骤、工具用法或回滚流程，本页不提供这些操作说明。
- 基线 A 与基线 B 的固件不可交叉刷写；升级前确认机型、当前 `firmware_version` / `driver_version` 和目标对象。

## 相关页面

- [执行器版本记录](/fourier-grx-M4/docs/hardware/actuation/versions)
- [执行器与传动](/fourier-grx-M4/docs/hardware/actuation)
- [机型与设备参数](/fourier-grx-M4/docs/hardware/models)
- [固件发布总览](/fourier-grx-M4/docs/release)
