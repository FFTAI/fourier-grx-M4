---
layout: default
title: IO Board
nav_order: 5.8
has_children: true
has_toc: true
nav_exclude: true
---

# IO Board

The IO board (IOBoard) is the sensor and power interface board on M4L-series robots, based on the ESP32-WROOM-32D. It handles battery voltage sensing, WS2812B battery indication, braking-resistor PWM, emergency/power button input, and a UDP JSON API over Ethernet.

> ℹ️ This section documents IO Board firmware **v1.0.0.4**. For firmware downloads and USB flashing, see [IO Board Firmware](/fourier-grx-M4/docs/en/release/ioboard); for version changes, see [Firmware Changelog](/fourier-grx-M4/docs/en/ioboard/changelog).

## Quick Links

| Page | Content |
|---|---|
| [Hardware and Interfaces](/fourier-grx-M4/docs/en/ioboard/hardware) | Pins, Ethernet, buttons, relay states, ADC, and electrical parameters |
| [Communication and UDP API](/fourier-grx-M4/docs/en/ioboard/communication) | Network settings, READ/WRITE commands, response fields, and examples |
| [Python Host API](/fourier-grx-M4/docs/en/ioboard/host_api) | Functions and usage examples for `host/ioboard.py` |
| [Battery Display and LEDs](/fourier-grx-M4/docs/en/ioboard/battery_led) | SOC curve, 17-level battery bar, colors, and filtering |
| [OTA Update](/fourier-grx-M4/docs/en/ioboard/ota) | HTTP OTA workflow, `.bin` selection, and caveats |
| [Firmware Changelog](/fourier-grx-M4/docs/en/ioboard/changelog) | Changes in v1.0.0.4 / v1.0.0.3 / v1.0.0.2 |
| [Troubleshooting](/fourier-grx-M4/docs/en/ioboard/troubleshooting) | Network, serial port, voltage display, and OTA issues |

## Hardware Summary

| Item | Specification |
|---|---|
| MCU | ESP32-WROOM-32D |
| Ethernet | LAN8720 (RMII), static IP `192.168.137.131` |
| LED strips | 2 × WS2812B, 17 LEDs each, GPIO 32 / 33 |
| Battery ADC | GPIO 14, 19.1 kΩ + 1 kΩ divider, 27–37.7 V |
| Motor ADC | GPIO 2, braking-resistor bus voltage |
| Braking resistor | GPIO 5, PWM 5 kHz / 8 bit |
| Emergency button | GPIO 34, active HIGH |
| Power button | GPIO 35, active LOW |
| Status LEDs | GPIO 15 (green), GPIO 16 (red) |
| OTA | Ethernet HTTP, `http://192.168.137.131` |

## Default Network Settings

| Parameter | Value |
|---|---|
| Static IP | `192.168.137.131` |
| Gateway | `192.168.137.1` |
| Subnet mask | `255.255.255.0` |
| UDP port | `2335` |
| HTTP (OTA) port | `80` |

## Role in the M4 System

- M4LP1 / M4LT1 robots are equipped with an IO board. The SDK reads battery and emergency-stop state through `fi_ioboard`; see [Configuration File Reference · IO Board](/fourier-grx-M4/docs/en/reference/config_file#io-board).
- The emergency-stop button state feeds the `fourier-grx` emergency handling; see [Emergency Stop High-Damping Protection](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping).
- `fourier-grx` 4.4.5 and later print IOBoard node firmware versions at startup, and 4.4.6 adds firmware version-check flags. A mismatch is reported as a warning; see [Fourier-GRX Firmware Releases](/fourier-grx-M4/docs/en/release/fourier-grx).

## Versions and Compatibility

| Version | Key differences |
|---|---|
| v1.0.0.4 | SOC-curve battery display and calibrated ADC; fixes battery indication not reaching 100% |
| v1.0.0.3 | Emergency button becomes read-only; adds power button, delayed 5 V shutdown, and Ethernet timeout |
| v1.0.0.2 | Initial stable release; emergency button cuts the 38 V relay |

> ⚠️ Since v1.0.0.3, the emergency button only reports its state and no longer cuts the 38 V relay directly. Use `TURN_OFF_SYSTEM` or the power button to power off.
