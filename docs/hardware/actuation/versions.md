---
layout: default
title: 版本记录
parent: 执行器与传动
nav_order: 4
has_toc: true
---

# 版本记录

* TOC
{:toc}

本页记录 M4L 三型执行器的实测固件版本、驱动版本与机型基线，并给出查询方法。实现基线为 `fourier-grx` **4.4.98**；版本数据来自实机查询，查询日期和证据写在表中。

> ⚠️ 本页记录“实机当前是什么版本”，不是“配置期望什么版本”，也不是执行器规格书。配置期望值见[机型与设备参数](/fourier-grx-M4/docs/hardware/models)，协议与传动背景见[执行器与传动](/fourier-grx-M4/docs/hardware/actuation)。

## 版本基线

| 基线组 | 适用机型 | 固件版本 | 驱动版本 | `fi_fsa.version` | 验证状态 |
|---|---|---|---|---|---|
| A | M4LP1 / M4LT1 | `0.3.12.25` | `0.2.10.20` | `v2_async` | P1：8/8 实测（2026-12-05）；T1：待抽检 |
| B | M4LT2 | `3.104.225.222` | `3.104.225.222` | `v3_async` | 左腿 4/4 实测（2026-12-05）；右腿拆修未装，版本同左腿 |

P1 与 T1 按同一版本基线供货，但两者的执行器型号常量不同：P1 为旋转 `FSA_TYPE_60_20_120B` × 4、直线 `FSA_TYPE_36_11_50` × 4；T1 为旋转 `FSA_TYPE_8029E` × 4、直线 `FSA_TYPE_36_14_80Z` × 4。型号映射见[类型与型号](/fourier-grx-M4/docs/hardware/actuation/types)。T2 使用另一组基线，固件与 P1/T1 不可交叉刷写。

T2 实测固件/驱动均为 `3.104.225.222`，响应中的 `protocol_version` 为 3，与 `v3_async` 配置一致。本次查询时右腿拆修未装配，右腿按同左腿版本记录；复装后可补一次 8/8 实测。固件对象、文件大小和 SHA256 见[执行器固件](/fourier-grx-M4/docs/release/actuator)。

## 版本历史

| 记录日期 | 基线组 | 机型 | 固件版本 | 驱动版本 | 证据 | 备注 |
|---|---|---|---|---|---|---|
| 2026-12-05 | A | M4LP1 | `0.3.12.25` | `0.2.10.20` | UDP 2334 `GET /`，8/8 响应 | 8 台执行器版本完全一致 |
| 待补 | A | M4LT1 | 待实测 | 待实测 | — | 按同基线供货，需抽检确认 |
| 2026-12-05 | B | M4LT2 | `3.104.225.222` | `3.104.225.222` | UDP 2334 `GET /`，左腿 4/4 响应 | 右腿拆修未装，按同左腿版本记录 |

> ℹ️ 新记录只追加，不覆盖。多台同型号机器在同一天查询时，在“备注”中写清数量和是否一致；序列号保留在内部资产记录，不写入本页。

## 查询方法

### 启动日志

`fourier-grx` 启动时会在机器人初始化阶段打印节点版本，格式为：

```text
Node Version Information:
  [FSA Actuator 0] ip=192.168.137.161  info={'version': '0.3.12.25'}
```

该日志只打印固件版本；驱动版本需要用下面的直接查询。

### 直接查询执行器

执行器在 UDP 2334 端口提供 JSON 接口。下面的只读脚本查询单台执行器的根信息：

```python
import json
import socket

ip = "192.168.137.161"
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(1.0)
request = {"method": "GET", "reqTarget": "/", "reply_enable": True}
sock.sendto(json.dumps(request).encode(), (ip, 2334))
data, _ = sock.recvfrom(4096)
info = json.loads(data.decode())
print(info["firmware_version"], info["driver_version"])
```

响应中的关键字段：

| 字段 | 含义 |
|---|---|
| `firmware_version` | 执行器固件版本 |
| `driver_version` | 执行器驱动版本 |
| `serial_number` | 执行器序列号（逐台不同） |
| `ip_address` | 执行器当前 IP |

> ℹ️ 执行器不响应 ICMP，`ping` 失败不代表离线；应先看 ARP 表，再用 UDP 查询确认。查询前确认本机与执行器在同一网段（M4L 默认为 `192.168.137.0/24`）。

### 运行期版本检测

`fourier-grx` 在启动时会比对 IOBoard、FSA 执行器和 FSE 传感器的版本，并把结果写入 Dynalink：

- `flag_version_check_error`：`0` 表示所有节点版本正常，`1` 表示存在异常。
- `version_check_error_info`：异常详情列表。

字段说明见[状态信息接口](/fourier-grx-M4/docs/reference/user)。P1/T1 的 release 配置没有声明 `fi_fsa.expected_firmware_version`，因此不会因 FSA 固件版本不匹配而告警；T2 配置声明了期望值 `3.104.225.222`。

## 判读边界

- `fi_fsa.version` 是 SDK 的协议/库版本，不是执行器固件版本；两者不要混写。
- 配置中的 `expected_firmware_version` 是期望值，不是实机值。
- T2 本次实测值 `3.104.225.222` 与配置期望值一致；一致性只说明本次查询结果匹配，不代表所有机器或后续批次都相同。
- 执行器类型常量只说明软件下发的类型和协议版本，不构成减速机形式、额定扭矩或机械代际的证据。
- 基线 A（P1/T1）与基线 B（T2）的固件不可交叉刷写；升级前先确认机型与发布包说明。

## 相关页面

- [执行器与传动](/fourier-grx-M4/docs/hardware/actuation)
- [类型与型号](/fourier-grx-M4/docs/hardware/actuation/types)
- [传动与换算](/fourier-grx-M4/docs/hardware/actuation/transmission)
- [协议与速度前馈](/fourier-grx-M4/docs/hardware/actuation/protocol)
- [执行器固件（下载与校验）](/fourier-grx-M4/docs/release/actuator)
- [机型与设备参数](/fourier-grx-M4/docs/hardware/models)
- [状态信息接口](/fourier-grx-M4/docs/reference/user)
