---
layout: default
title: 常见问题
parent: IO Board
nav_order: 7
has_toc: true
---

# 常见问题

* TOC
{:toc}

## 无法通过 USB 烧录，提示 `No serial ports detected`

电脑没有识别到 USB 转串口芯片。请先安装对应驱动，再重新插拔开发板：

- 参考 [Windows 串口驱动安装](/fourier-grx-M4/docs/faq/serial_driver)。
- 确认使用的是数据线，而不是仅供电线。
- 在设备管理器中确认出现 COM 口。

## 无法 ping 通 `192.168.137.131`

- 确认上位机与 IO 板在同一网段（`192.168.137.0/24`）。
- 确认以太网链路已建立；固件上电后最多等待 5 秒，链路晚建立时仍可继续启动并恢复通信。
- 检查 IP 是否被其他设备占用。
- 检查网线、交换机与 PHY 供电（GPIO 4 控制 PHY 电源使能）。
- 若使用机器人内部网络，确认没有防火墙阻止 UDP `2335`。

## 电压读数与实际电池电压不一致

- 确认固件为 v1.0.0.4；旧版本的线性映射和分压比不同。
- v1.0.0.4 按 20.1 倍分压比和 `analogReadMilliVolts()` 的 eFuse 校准换算。
- 分压电阻存在误差时，需要用万用表测量电池端电压，与 `READ_VOLTAGE` 对比后做逐板修正。
- 不要在上电瞬间立即判断；滤波窗口约 20 秒。

## 电量始终到不了 100%

- v1.0.0.4 修复了旧版本无法显示到 100% 的问题，请先确认版本。
- 显示满参考点是 36.5 V；低于该值时不会点亮第 17 颗灯。
- 检查分压电阻与 ADC 校准；读数偏低会导致百分比偏低。
- 负载较大时电池端电压会下降，显示值随滤波窗口缓慢变化。

## LED 电量变化很慢

这是设计行为：电压使用 100 点滑动平均，LED 数量再经过 100 点中值滤波，按 200 ms 采样计算，窗口约 20 秒。需要快速指示时可使用 `WRITE_LED_STRIP` 手动控制灯条。

## 手动 LED 灯效一闪而过

固件每 200 ms 会按电量重绘灯条，`WRITE_LED_STRIP` 或 `setLEDStrip()` 的单次效果会在下一次刷新时被覆盖。需要持续灯效时，请由上位机周期性重发，或修改固件暂停自动电量显示。

## 按下急停按键后 38V 没有断开

按 IO Board 版本说明，v1.0.0.3 起急停按键为只读上报，固件不再直接切断 38V 继电器；版本说明中的关机方式为发送 `TURN_OFF_SYSTEM` 或按电源按键。

实际继电器驱动、板卡差异和最终断电路径以硬件原理图、设备规格书和实机为准。上述命令只说明固件状态切换，不是已独立验证的物理断电保证。需要“急停即断电”联动的系统必须依据实机设计独立的硬件断电与机械支撑流程，不能只依赖 `fourier-grx` 处理 `emergency_state`，也不应通过降级固件绕过这一问题。详见[电气与安全链路](/fourier-grx-M4/docs/hardware/electrical_safety)。

## 调用 `setRelay5VDuration` 返回 `NOT_FIND_CMD`

v1.0.0.4 固件未实现 `READ_RELAY_5V_DURATION` / `WRITE_RELAY_5V_DURATION`；`host/ioboard.py` 中的这两个辅助函数不可用。5V 延时固定为 5000 ms，需要修改时只能改固件并重新烧录。

## OTA 上传失败或升级后版本不变

- 确认已经先发送 `START_OTA`，并且 `READ_OTA_STATE` 返回 `true`。
- 确认上传的是应用镜像 `ioboard_v1004.ino.bin`，不是 bootloader 或分区表。
- 确认访问的是 `http://192.168.137.131/update`，且网络稳定。
- 升级完成后设备会自动重启；用 `READ_ROOT` 确认 `software_serial_number`。
- 若设备无法启动，使用 USB 烧录恢复，见 [IO Board 固件发布](/fourier-grx-M4/docs/release/ioboard)。

## 返回 `NOT_FIND_CMD`

检查 `cmdTarget` 的拼写。协议中有几个历史拼写需要保持一致：

- `READ_VOLTAGE_PRECENT`（不是 `PERCENT`）
- `WRITE_BREAKING_VOLTAGE`（不是 `BRAKING`）
- 字段 `voltage_value_precent`、`ota_runing_state`

完整指令表见 [通信与 UDP 接口](/fourier-grx-M4/docs/ioboard/communication)。

## UDP 请求超时

- 确认目标 IP 和端口 `2335` 正确。
- 确认上位机防火墙允许 UDP 收发。
- 固件对每条报文只返回一个响应；`host/ioboard.py` 的接收超时为 2 秒。
- 网络丢包时需要在应用层重试。
