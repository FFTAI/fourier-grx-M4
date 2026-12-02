---
layout: default
title: 通信与 UDP 接口
parent: IO Board
nav_order: 2
has_toc: true
---

# 通信与 UDP 接口

* TOC
{:toc}

IO Board 通过以太网接收 UDP JSON 指令，默认端口 `2335`。每条 UDP 报文携带一个 JSON 对象；固件处理后在原端口返回 JSON 响应。

## 网络配置

| 参数 | 值 |
|---|---|
| 静态 IP | `192.168.137.131` |
| 网关 | `192.168.137.1` |
| 子网掩码 | `255.255.255.0` |
| UDP 端口 | `2335` |
| OTA HTTP 端口 | `80` |

上位机需要与 IO 板处于同一网段。UDP 为无连接协议，建议应用层自行实现超时与重试。

## 报文格式

请求字段：

| 字段 | 类型 | 说明 |
|---|---|---|
| `method` | string | `READ` 或 `WRITE` |
| `cmdTarget` | string | 指令名，见下方表格 |
| 其他字段 | 任意 | 由具体 `WRITE` 指令定义 |

响应会回显 `method`、`cmdTarget`，并带有 `status`：

- `OK`：指令已执行。
- `NOT_FIND_CMD`：指令名无法识别。

```json
{ "method": "READ", "cmdTarget": "READ_VOLTAGE" }
```

## READ 指令

| `cmdTarget` | 返回字段 | 说明 |
|---|---|---|
| `READ_INFO` | `emergency_state`、`system_state`、`relay_5v_state`、`relay_38v_state`、`voltage_value`、`voltage_value_precent`、`robot_led_level`、`robot_charging_level`、`robot_charging_state` | 汇总状态 |
| `READ_ROOT` | `software_serial_number` | 固件版本号 |
| `READ_VOLTAGE` | `voltage_value` | 电池电压（V） |
| `READ_VOLTAGE_PRECENT` | `voltage_value_precent` | 显示百分比（0.0–1.0） |
| `READ_LED_LEVEL` | `robot_led_level` | 点亮的 LED 数量（1–17） |
| `READ_CHARGING_LEVEL` | `robot_charging_level` | 电量等级：1 低 / 2 中 / 3 高 |
| `READ_ROBOT_CHARGE` | `robot_charging_state` | 电量上升标志：1 上升 / 0 下降或不变 |
| `READ_EMERGENCY_STATE` | `emergency_state` | 急停按键状态 |
| `READ_SYSTEM_STATE` | `system_state` | 系统开关状态 |
| `READ_RELAY_5V_STATE` | `relay_5v_state` | 5V 继电器状态 |
| `READ_RELAY_38V_STATE` | `relay_38v_state` | 38V 继电器状态 |
| `READ_BRAKING_VOLTAGE` | `braking_voltage_value` | 刹车电阻阈值（V） |
| `READ_OTA_STATE` | `ota_runing_state` | OTA 服务器是否已启动 |

> ℹ️ `READ_VOLTAGE_PRECENT`、`voltage_value_precent`、`ota_runing_state` 中的拼写（`PRECENT` / `runing`）是现有协议的一部分，调用时需要保持一致。

## WRITE 指令

| `cmdTarget` | 请求字段 | 返回字段 | 说明 |
|---|---|---|---|
| `TURN_ON_SYSTEM` | 无 | `system_state` | 打开 5V / 38V 继电器 |
| `TURN_OFF_SYSTEM` | 无 | `system_state` | 关闭系统；38V 立即断开，5V 延时 5 秒 |
| `REBOOT` | 无 | `reboot_state` | 约 10 秒倒计时后重启 |
| `START_OTA` | 无 | `ota_runing_state` | 启动 HTTP OTA 服务器 |
| `WRITE_BREAKING_VOLTAGE` | `braking_voltage_value`（V） | `braking_voltage_value`、`voltage_value` | 设置刹车电阻阈值 |
| `WRITE_LED_STRIP` | `led_strip_state` 对象 | `led_strip_state` | 手动控制 LED 灯条 |

> ℹ️ 指令名是 `WRITE_BREAKING_VOLTAGE`（`BREAKING` 为现有拼写），请求字段是 `braking_voltage_value`。

### LED 灯条控制

`led_strip_state` 字段：

| 字段 | 说明 |
|---|---|
| `led_on_number` | 点亮的 LED 数量，0–17 |
| `led_color_type` | `RGB` 或 `HSV` |
| `led_color_param_1` | RGB：红 0–255；HSV：色调 0–255 |
| `led_color_param_2` | RGB：绿 0–255；HSV：饱和度 0–255 |
| `led_color_param_3` | RGB：蓝 0–255；HSV：亮度 0–255 |

```json
{
  "method": "WRITE",
  "cmdTarget": "WRITE_LED_STRIP",
  "led_strip_state": {
    "led_on_number": 10,
    "led_color_type": "RGB",
    "led_color_param_1": 0,
    "led_color_param_2": 50,
    "led_color_param_3": 0
  }
}
```

> ⚠️ 固件每 200 ms 会按电量重绘灯条，因此单次 `WRITE_LED_STRIP` 的效果会在下一次刷新时被覆盖（通常不超过 200 ms）。需要持续灯效时，应由上位机周期性重发，或修改固件暂停自动电量显示。

## 示例

### 读取汇总状态

请求：

```json
{ "method": "READ", "cmdTarget": "READ_INFO" }
```

响应：

```json
{
  "method": "READ",
  "cmdTarget": "READ_INFO",
  "status": "OK",
  "emergency_state": false,
  "system_state": true,
  "relay_5v_state": true,
  "relay_38v_state": true,
  "voltage_value": 36.5,
  "voltage_value_precent": 1.0,
  "robot_led_level": 17,
  "robot_charging_level": 3,
  "robot_charging_state": 0
}
```

### 读取固件版本

```json
{ "method": "READ", "cmdTarget": "READ_ROOT" }
```

响应中的 `software_serial_number` 即固件版本，例如 `"1.0.0.4"`。

### 关闭系统

```json
{ "method": "WRITE", "cmdTarget": "TURN_OFF_SYSTEM" }
```

## 注意事项

- 协议没有认证或加密，请只在受控的机器人内部网络使用。
- `READ_INFO` 不包含固件版本，版本查询使用 `READ_ROOT`。
- `START_OTA` 只启动 HTTP 服务，固件上传流程见 [OTA 升级](/fourier-grx-M4/docs/ioboard/ota)。
- `host/ioboard.py` 中的继电器延时常量接口在 v1.0.0.4 固件中未实现，详见 [Python 上位机接口](/fourier-grx-M4/docs/ioboard/host_api)。
- 电量百分比与 LED 数量的映射不是线性的电池 SOC，而是 v1.0.0.4 的显示归一化结果，详见 [电量显示与 LED](/fourier-grx-M4/docs/ioboard/battery_led)。
