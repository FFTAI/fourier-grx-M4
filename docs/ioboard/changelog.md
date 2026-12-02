---
layout: default
title: 固件版本说明
parent: IO Board
nav_order: 6
has_toc: true
---

# 固件版本说明

* TOC
{:toc}

本页记录 IO Board 固件各版本的行为变化。固件下载与 USB 烧录见 [IO Board 固件发布](/fourier-grx-M4/docs/release/ioboard)。

| 版本 | 发布日期 | 支持状态 |
|---|---|---|
| 1.0.0.4 | 2026-11-19 | ✅ 支持中 |
| 1.0.0.3 | 2026-07-21 | ✅ 支持中 |
| 1.0.0.2 | 2026-05-12 | ✅ 支持中 |

## 1.0.0.4

> 📅 2026-11-19 · 平台：ESP32-WROOM-32D

**电池电压适配（从 v1.0.0.2 现场补丁移植）：**

- **SOC 曲线显示**：用 101 点 5.1 A 放电曲线替代原来的 27–37 V 线性映射；显示归一化到 27.5 V（空）–36.5 V（满），两端连续插值。
- **校准 ADC 读数**：使用 `analogReadMilliVolts()`（eFuse 工厂校准）和修正后的 20.1 分压比，替代原来的 `analogRead() × 3.3 / 4095 × 20.39`。
- **12 bit / 11 dB 配置**：采样前显式调用 `analogReadResolution(12)` 和 `analogSetPinAttenuation(ADC_PIN, ADC_11db)`。
- **滤波改进**：`initFilter()` 用 16 个实时采样初始化窗口，不再使用固定 38 V；LED 数量窗口由最小值滤波改为中值滤波（`FilterMedian`）；去掉上升 +2 级迟滞，17 级全部可达。
- **LED 映射**：百分比均匀映射到 17 颗物理 LED；LED 1 仍作为 0% 状态灯。

v1.0.0.3 的电源按键、5V 延时断电、以太网超时、UDP JSON API 和 OTA 功能全部保留。

## 1.0.0.3

> 📅 2026-07-21 · 平台：ESP32-WROOM-32D

**相对 v1.0.0.2 的设计变更：**

- **急停按键只读**：`BUTTON_EMERGENT`（GPIO 34）通过 UDP `emergency_state` 上报，但不再影响继电器输出；v1.0.0.2 会切断 38V 继电器，v1.0.0.3 起继电器完全由软件控制。
- **新增电源按键**：`BUTTON_GREEN`（GPIO 35）本地开关机，带消抖逻辑。
- **5V 继电器延时断电**：关机时 38V 立即断开，5V 保持 5 秒（`relay_5v_duration_time`），让下游系统有时间关机；期间灯条显示紫色。
- **以太网超时**：`setup()` 不再无限等待 ETH 链路，5 秒后超时继续。
- **更完整的串口日志**：`[1/6]…[6/6]` 初始化日志，包含复位原因、引脚分配、IP 配置；`loop()` 中记录继电器、电压、急停按键和 UDP 指令的状态变化。
- **串口换行**：所有 `Serial.printf()` 使用 `\r\n`，兼容 MobaXterm 等终端。
- **ArduinoJson v7**：从 `DynamicJsonDocument` / `StaticJsonDocument` / `createNestedObject()` 迁移到 `JsonDocument` 和 `doc[key].to<JsonObject>()`。
- **急停按键消抖**：GPIO 34 增加 50 ms 软件消抖，避免机械抖动导致 TRIGGERED/released 反复打印。

## 1.0.0.2

> 📅 2026-05-12 · 平台：ESP32-WROOM-32D

- 初始稳定版本。
- 急停按键（GPIO 34）触发时切断 38V 继电器。
- 电源按键（GPIO 35）本地开关机，带 5V 延时断电。
- WS2812B 灯条电量柱状图。
- UDP JSON API 远程读写控制。
- HTTP OTA 固件升级。

> ⚠️ 从 v1.0.0.3 起，急停按键只上报状态，不再直接断电；依赖“急停即断 38V”行为的系统需要升级上层逻辑或继续使用 v1.0.0.2。
