---
layout: default
title: Communication and UDP API
parent: IO Board
nav_order: 2
has_toc: true
nav_exclude: true
---

# Communication and UDP API

* TOC
{:toc}

The IO Board receives UDP JSON commands over Ethernet on port `2335`. Each UDP datagram carries one JSON object; the firmware replies with a JSON response to the same port.

## Network Settings

| Parameter | Value |
|---|---|
| Static IP | `192.168.137.131` |
| Gateway | `192.168.137.1` |
| Subnet mask | `255.255.255.0` |
| UDP port | `2335` |
| OTA HTTP port | `80` |

The host must be on the same subnet as the IO board. UDP is connectionless, so applications should implement timeouts and retries.

## Message Format

Request fields:

| Field | Type | Description |
|---|---|---|
| `method` | string | `READ` or `WRITE` |
| `cmdTarget` | string | Command name, see the tables below |
| Other fields | any | Defined by each `WRITE` command |

Responses echo `method` and `cmdTarget` and include `status`:

- `OK`: command executed.
- `NOT_FIND_CMD`: unknown command.

```json
{ "method": "READ", "cmdTarget": "READ_VOLTAGE" }
```

## READ Commands

| `cmdTarget` | Response fields | Description |
|---|---|---|
| `READ_INFO` | `emergency_state`, `system_state`, `relay_5v_state`, `relay_38v_state`, `voltage_value`, `voltage_value_precent`, `robot_led_level`, `robot_charging_level`, `robot_charging_state` | Aggregated state |
| `READ_ROOT` | `software_serial_number` | Firmware version |
| `READ_VOLTAGE` | `voltage_value` | Battery voltage (V) |
| `READ_VOLTAGE_PRECENT` | `voltage_value_precent` | Display percentage (0.0–1.0) |
| `READ_LED_LEVEL` | `robot_led_level` | Number of lit LEDs (1–17) |
| `READ_CHARGING_LEVEL` | `robot_charging_level` | Battery level: 1 low / 2 mid / 3 high |
| `READ_ROBOT_CHARGE` | `robot_charging_state` | Rising-level flag: 1 rising / 0 falling or unchanged |
| `READ_EMERGENCY_STATE` | `emergency_state` | Emergency button state |
| `READ_SYSTEM_STATE` | `system_state` | System on/off state |
| `READ_RELAY_5V_STATE` | `relay_5v_state` | 5 V relay state |
| `READ_RELAY_38V_STATE` | `relay_38v_state` | 38 V relay state |
| `READ_BRAKING_VOLTAGE` | `braking_voltage_value` | Braking-resistor threshold (V) |
| `READ_OTA_STATE` | `ota_runing_state` | Whether the OTA server is running |

> ℹ️ The spellings `READ_VOLTAGE_PRECENT`, `voltage_value_precent`, and `ota_runing_state` are part of the existing protocol. Keep them exactly as shown.

## WRITE Commands

| `cmdTarget` | Request fields | Response fields | Description |
|---|---|---|---|
| `TURN_ON_SYSTEM` | none | `system_state` | Turn on the 5 V / 38 V relays |
| `TURN_OFF_SYSTEM` | none | `system_state` | Turn off the system; 38 V opens immediately, 5 V after 5 s |
| `REBOOT` | none | `reboot_state` | Reboot after about 10 s |
| `START_OTA` | none | `ota_runing_state` | Start the HTTP OTA server |
| `WRITE_BREAKING_VOLTAGE` | `braking_voltage_value` (V) | `braking_voltage_value`, `voltage_value` | Set the braking-resistor threshold |
| `WRITE_LED_STRIP` | `led_strip_state` object | `led_strip_state` | Control the LED strips manually |

> ℹ️ The command is `WRITE_BREAKING_VOLTAGE` (`BREAKING` is the existing spelling), and the request field is `braking_voltage_value`.

### LED Strip Control

`led_strip_state` fields:

| Field | Description |
|---|---|
| `led_on_number` | Number of lit LEDs, 0–17 |
| `led_color_type` | `RGB` or `HSV` |
| `led_color_param_1` | RGB: red 0–255; HSV: hue 0–255 |
| `led_color_param_2` | RGB: green 0–255; HSV: saturation 0–255 |
| `led_color_param_3` | RGB: blue 0–255; HSV: value 0–255 |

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

> ⚠️ The firmware redraws the battery bar every 200 ms, so a single `WRITE_LED_STRIP` command is overwritten at the next refresh (usually within 200 ms). For a persistent pattern, resend the command periodically or modify the firmware to suspend automatic battery display.

## Examples

### Read Aggregated State

Request:

```json
{ "method": "READ", "cmdTarget": "READ_INFO" }
```

Response:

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

### Read Firmware Version

```json
{ "method": "READ", "cmdTarget": "READ_ROOT" }
```

The `software_serial_number` field in the response is the firmware version, for example `"1.0.0.4"`.

### Turn Off the System

```json
{ "method": "WRITE", "cmdTarget": "TURN_OFF_SYSTEM" }
```

## Notes

- The protocol has no authentication or encryption. Use it only on a controlled robot-internal network.
- `READ_INFO` does not include the firmware version; use `READ_ROOT` for version queries.
- `START_OTA` only starts the HTTP server. See [OTA Update](/fourier-grx-M4/docs/en/ioboard/ota) for the upload workflow.
- The relay-duration helpers in the host-side Python reference client are not implemented by v1.0.0.4 firmware; see [Python Host API](/fourier-grx-M4/docs/en/ioboard/host_api).
- The battery percentage and LED count are v1.0.0.4 display-normalized values, not raw battery SOC. See [Battery Display and LEDs](/fourier-grx-M4/docs/en/ioboard/battery_led).
