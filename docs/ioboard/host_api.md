---
layout: default
title: Python 上位机接口
parent: IO Board
nav_order: 3
has_toc: true
---

# Python 上位机接口

* TOC
{:toc}

固件仓库 `fsn-sensor-ioboard` 的 `host/ioboard.py` 提供了一个基于标准库的 UDP 参考客户端，可直接在 PC 或机器人主控上调用。它不是 M4 SDK 的安装包，使用时需要把 `host/` 目录加入 `sys.path`，或直接在 `host/` 目录运行脚本。

> ℹ️ 该脚本在导入时创建 UDP socket，接收超时为 2 秒；大多数函数会打印发送/接收的原始 JSON，并在超时时返回 `None`。

## 函数一览

| 函数 | 参数 | 返回 | 说明 |
|---|---|---|---|
| `getInfo(server_ip)` | IO 板 IP | `(address, json_str)` 或 `None` | 读取 `READ_INFO` 汇总状态 |
| `getRoot(server_ip)` | IO 板 IP | `(address, json_str)` 或 `None` | 读取 `READ_ROOT`，含固件版本 |
| `getVoltage(server_ip)` | IO 板 IP | `float` 或 `None` | 电池电压（V） |
| `getBrakingVoltage(server_ip)` | IO 板 IP | `float` 或 `None` | 刹车电阻阈值（V） |
| `getEmergencyState(server_ip)` | IO 板 IP | `bool` 或 `None` | 急停按键状态 |
| `getSystemState(server_ip)` | IO 板 IP | `bool` 或 `None` | 系统开关状态 |
| `getRelay5VState(server_ip)` | IO 板 IP | `bool` 或 `None` | 5V 继电器状态 |
| `getRelay38VState(server_ip)` | IO 板 IP | `bool` 或 `None` | 38V 继电器状态 |
| `getOTAState(server_ip)` | IO 板 IP | `bool` 或 `None` | OTA 服务器是否运行 |
| `OTAupdate(server_ip)` | IO 板 IP | `bool` 或 `None` | 发送 `START_OTA` |
| `setBrakingVoltage(server_ip, braking_voltage=48.0)` | IP、阈值（V） | `float` 或 `None` | 设定值会限制在 26–56 V |
| `setLEDStrip(server_ip, on_number=17, color_type='RGB', param_1=50, param_2=50, param_3=50)` | IP、LED 数量、颜色模式与参数 | `dict` 或 `None` | 手动控制 LED 灯条 |
| `reboot(server_ip)` | IO 板 IP | `bool` 或 `None` | 约 10 秒后重启 |

## 调用示例

```python
import sys

# 指向 fsn-sensor-ioboard/host 目录
sys.path.insert(0, "/opt/fsn-sensor-ioboard/host")

from ioboard import getInfo, getVoltage, reboot, setBrakingVoltage, setLEDStrip

IP = "192.168.137.131"

print("voltage:", getVoltage(IP))
setBrakingVoltage(IP, 50.0)
setLEDStrip(IP, on_number=17, color_type="RGB", param_1=0, param_2=50, param_3=0)
print(getInfo(IP))

# reboot(IP)
```

LED 颜色参数含义：

- `color_type="RGB"`：`param_1/2/3` 分别为红、绿、蓝，0–255。
- `color_type="HSV"`：`param_1/2/3` 分别为色调、饱和度、亮度，0–255。

> ⚠️ 固件每 200 ms 会按电量重绘灯条，单次 `setLEDStrip()` 的效果通常只能维持不到 200 ms。需要持续灯效时请周期性调用，或修改固件暂停自动电量显示。

## 未支持的辅助函数

`host/ioboard.py` 还包含 `getRelay5VDuration()` 与 `setRelay5VDuration()`，它们发送 `READ_RELAY_5V_DURATION` / `WRITE_RELAY_5V_DURATION`。v1.0.0.4 固件没有实现这两个命令，调用会得到 `NOT_FIND_CMD` 或超时，请勿依赖。

5V 延时断电时间目前固定为 5000 ms（`relay_5v_duration_time`），需要修改时只能改固件并重新烧录。

## 直接使用 UDP

如果不使用 Python 封装，也可以直接按 [通信与 UDP 接口](/fourier-grx-M4/docs/ioboard/communication) 的报文格式发送 UDP 数据包。固件对每条报文返回一个 JSON 响应，字段与 `host/ioboard.py` 中使用的字段一致。
