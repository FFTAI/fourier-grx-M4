---
layout: default
title: IO Board
parent: 硬件系统
nav_order: 5
has_children: true
has_toc: true
---

# IO Board

IO 板（IOBoard）是 M4L 系列机器人上的传感器与电源接口板，基于 ESP32-WROOM-32D。它负责电池电压采集、WS2812B 电量显示、刹车电阻 PWM 控制、急停/电源按键输入，并通过以太网 UDP JSON 接口与上位机通信。

> ℹ️ 本栏目以 IO Board 固件 **v1.0.0.4** 的版本说明/实现为文档基线。继电器和 38V 的实际驱动方式、板卡差异需以硬件原理图和设备规格书确认。固件下载与 USB 烧录见 [IO Board 固件发布](/fourier-grx-M4/docs/release/ioboard)；各版本差异见 [固件版本说明](/fourier-grx-M4/docs/ioboard/changelog)。

## 快速导航

| 页面 | 内容 |
|---|---|
| [硬件与接口](/fourier-grx-M4/docs/ioboard/hardware) | 引脚、以太网、按键、继电器状态、ADC 与电气参数 |
| [通信与 UDP 接口](/fourier-grx-M4/docs/ioboard/communication) | 网络配置、READ/WRITE 指令、返回字段与示例 |
| [Python 上位机接口](/fourier-grx-M4/docs/ioboard/host_api) | `host/ioboard.py` 的函数与调用示例 |
| [电量显示与 LED](/fourier-grx-M4/docs/ioboard/battery_led) | SOC 曲线、17 级电量灯、颜色与滤波 |
| [OTA 升级](/fourier-grx-M4/docs/ioboard/ota) | HTTP OTA 流程、`.bin` 选择与注意事项 |
| [固件版本说明](/fourier-grx-M4/docs/ioboard/changelog) | v1.0.0.4 / v1.0.0.3 / v1.0.0.2 变更 |
| [常见问题](/fourier-grx-M4/docs/ioboard/troubleshooting) | 网络、串口、电压显示与 OTA 排障 |

## 硬件摘要

| 项目 | 规格 |
|---|---|
| MCU | ESP32-WROOM-32D |
| 以太网 | LAN8720（RMII），静态 IP `192.168.137.131` |
| LED 灯条 | 2 × WS2812B，每条 17 颗，GPIO 32 / 33 |
| 电池 ADC | GPIO 14，19.1 kΩ + 1 kΩ 分压，27–37.7 V |
| 电机 ADC | GPIO 2，刹车电阻母线电压 |
| 刹车电阻 | GPIO 5，PWM 5 kHz / 8 bit |
| 急停按键 | GPIO 34，高电平有效 |
| 电源按键 | GPIO 35，低电平有效 |
| 状态 LED | GPIO 15（绿）、GPIO 16（红） |
| OTA | 以太网 HTTP，`http://192.168.137.131` |

## 网络默认配置

| 参数 | 值 |
|---|---|
| 静态 IP | `192.168.137.131` |
| 网关 | `192.168.137.1` |
| 子网掩码 | `255.255.255.0` |
| UDP 端口 | `2335` |
| HTTP（OTA）端口 | `80` |

## 在 M4 系统中的作用

- 从 SDK 与配置视角看，M4L 机器人基类固定初始化 1 个 IOBoard（`192.168.137.131`）；P1/T1 的随包实机配置期望固件 `1.0.0.2`，T2 的实机配置也声明 `fi_ioboard` 并期望 `1.0.0.3`。
- 期望版本只用于启动时的版本检查，不匹配只告警；实际是否装配、装配哪一版以设备规格书和实机为准。机型差异见 [机型与设备参数](/fourier-grx-M4/docs/hardware/models)，供电与急停链路见 [电气与安全链路](/fourier-grx-M4/docs/hardware/electrical_safety)；配置项见 [配置文件参考 · IO 板相关](/fourier-grx-M4/docs/reference/config_file#io-板相关)。
- 急停按钮状态会进入 `fourier-grx` 的急停处理；行为说明见 [急停高阻尼保护](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)。
- `fourier-grx` 4.4.5 起会在启动时打印 IOBoard 节点版本，4.4.6 起提供固件版本检测标志位；版本不匹配时输出告警，详见 [Fourier-GRX 固件发布](/fourier-grx-M4/docs/release/fourier-grx)。

## 版本与兼容性

| 版本 | 版本说明记录的关键差异 |
|---|---|
| v1.0.0.4 | 电池显示改为 SOC 曲线 + 校准 ADC，修复电量无法显示到 100% |
| v1.0.0.3 | 急停按钮改为只读上报；新增电源按键、5V 延时断电、以太网超时 |
| v1.0.0.2 | 初始稳定版本；版本说明记录急停按钮会切断 38V 继电器（实际驱动需原理图确认） |

> ⚠️ 上表来自 IO Board 版本说明，描述的是版本记录的行为；实际继电器驱动电路、板卡版本和逐台装配需以设备规格书、原理图和实机核对为准。
>
> ⚠️ 按版本说明，v1.0.0.3 起急停按钮只上报状态，不再直接切断 38V 继电器。实际继电器驱动和板卡差异仍需原理图或规格书确认；需要断电时优先使用独立于软件链路的物理断电方式，`TURN_OFF_SYSTEM` 或电源按键属于电源控制，不能当作已独立验证的物理断电保证。
