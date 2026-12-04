---
layout: default
title: IO Board
parent: Hardware System
nav_order: 5
has_children: true
has_toc: true
nav_exclude: true
---

# IO Board

The IO board (IOBoard) is the sensor and power interface board on M4L-series robots, based on the ESP32-WROOM-32D. It handles battery voltage sensing, WS2812B battery indication, braking-resistor PWM, emergency/power button input, and a UDP JSON API over Ethernet.

> ℹ️ This section uses IO Board firmware **v1.0.0.4** version notes/implementation as its documentation baseline. The actual relay and 38 V drive path and board differences require confirmation from the hardware schematic and device specification. For firmware downloads and USB flashing, see [IO Board Firmware](/fourier-grx-M4/docs/en/release/ioboard); for version changes, see [Firmware Changelog](/fourier-grx-M4/docs/en/ioboard/changelog).

## Quick Links

| Page | Content |
|---|---|
| [Hardware and Interfaces](/fourier-grx-M4/docs/en/ioboard/hardware) | Pins, Ethernet, buttons, relay states, ADC, and electrical parameters |
| [Communication and UDP API](/fourier-grx-M4/docs/en/ioboard/communication) | Network settings, READ/WRITE commands, response fields, and examples |
| [Python Host API](/fourier-grx-M4/docs/en/ioboard/host_api) | Functions and usage examples for the host-side Python reference client |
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

- From the SDK and configuration perspective, the M4L robot base always initializes one IOBoard (`192.168.137.131`). The shipped real-robot configurations for P1/T1 expect firmware `1.0.0.2`, and the T2 real-robot configuration also declares `fi_ioboard` with expected firmware `1.0.0.3`.
- These expected versions are used only for the startup version check; a mismatch is a warning. Actual fitting and the installed firmware version are determined by the device specification and the robot itself. See [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models) for model differences and [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety) for power and emergency-stop paths; for configuration items, see [Configuration File Reference · IO Board](/fourier-grx-M4/docs/en/reference/config_file#io-board).
- The emergency-stop button state feeds the `fourier-grx` emergency handling; see [Emergency Stop High-Damping Protection](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping).
- `fourier-grx` 4.4.5 and later print IOBoard node firmware versions at startup, and 4.4.6 adds firmware version-check flags. A mismatch is reported as a warning; see [Fourier-GRX Firmware Releases](/fourier-grx-M4/docs/en/release/fourier-grx).

## Versions and Compatibility

| Version | Key differences recorded in the version notes |
|---|---|
| v1.0.0.4 | SOC-curve battery display and calibrated ADC; fixes battery indication not reaching 100% |
| v1.0.0.3 | Emergency button becomes read-only; adds power button, delayed 5 V shutdown, and Ethernet timeout |
| v1.0.0.2 | Initial stable release; the version notes record that the emergency button cuts the 38 V relay (actual drive requires schematic confirmation) |

> ⚠️ The table comes from the IO Board version notes and describes the behavior recorded for each version; the actual relay drive circuit, board revision, and per-unit fitting require the device specification, schematic, and on-robot checks.
>
> ⚠️ According to the version notes, since v1.0.0.3 the emergency button only reports its state and no longer cuts the 38 V relay directly. The actual relay drive and board differences still require schematic or specification confirmation. For power removal, prefer a physical disconnect independent of the software chain; `TURN_OFF_SYSTEM` and the power button are power controls, not an independently verified physical power-disconnect guarantee.
