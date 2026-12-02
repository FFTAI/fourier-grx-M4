---
layout: default
title: Firmware Changelog
parent: IO Board
nav_order: 6
has_toc: true
nav_exclude: true
---

# Firmware Changelog

* TOC
{:toc}

This page records behavior changes in IO Board firmware. For downloads and USB flashing, see [IO Board Firmware](/fourier-grx-M4/docs/en/release/ioboard).

| Version | Release date | Support |
|---|---|---|
| 1.0.0.4 | 2026-11-19 | ✅ Active |
| 1.0.0.3 | 2026-07-21 | ✅ Active |
| 1.0.0.2 | 2026-05-12 | ✅ Active |

## 1.0.0.4

> 📅 2026-11-19 · Platform: ESP32-WROOM-32D

**Battery voltage adaptation (ported from the v1.0.0.2 field patch):**

- **SOC-curve display**: replaces the linear 27–37 V mapping with a 101-point 5.1 A discharge curve; the display is normalized between 27.5 V (empty) and 36.5 V (full), with continuous interpolation at both ends.
- **Calibrated ADC reading**: uses `analogReadMilliVolts()` (eFuse factory calibration) with the corrected 20.1 divider ratio instead of `analogRead() × 3.3 / 4095 × 20.39`.
- **12-bit / 11 dB setup**: explicitly calls `analogReadResolution(12)` and `analogSetPinAttenuation(ADC_PIN, ADC_11db)` before sampling.
- **Filter improvements**: `initFilter()` primes the window from 16 live samples instead of a fixed 38 V; the LED-level window uses a median filter (`FilterMedian`) instead of a minimum filter; the +2-level rise hysteresis is removed so all 17 levels are reachable.
- **LED mapping**: percentage maps evenly to the 17 physical LEDs; LED 1 remains the zero-percent status lamp.

All v1.0.0.3 features are retained: power button, delayed 5 V shutdown, Ethernet timeout, UDP JSON API, and OTA.

## 1.0.0.3

> 📅 2026-07-21 · Platform: ESP32-WROOM-32D

**Design changes versus v1.0.0.2:**

- **Emergency button is read-only**: `BUTTON_EMERGENT` (GPIO 34) is reported through UDP as `emergency_state` but no longer affects relay output. v1.0.0.2 cut the 38 V relay; in v1.0.0.3 and later, relay control is fully software-driven.
- **Power button added**: `BUTTON_GREEN` (GPIO 35) toggles system power locally with debounce logic.
- **Delayed 5 V relay shutdown**: on shutdown, the 38 V relay opens immediately while the 5 V relay stays on for 5 seconds (`relay_5v_duration_time`), letting downstream systems shut down gracefully. The LEDs show purple during this transition.
- **Ethernet timeout**: `setup()` no longer waits indefinitely for an ETH link; it times out after 5 seconds and continues.
- **Richer serial logging**: step-by-step `[1/6]…[6/6]` startup log with reset reason, pin assignments, and IP configuration; `loop()` logs relay, voltage, emergency button, and UDP command state changes.
- **Serial line endings**: all `Serial.printf()` calls use `\r\n` for terminals such as MobaXterm.
- **ArduinoJson v7**: migrated from `DynamicJsonDocument` / `StaticJsonDocument` / `createNestedObject()` to `JsonDocument` and `doc[key].to<JsonObject>()`.
- **Emergency button debounce**: 50 ms software debounce on GPIO 34 prevents repeated TRIGGERED/released prints from mechanical contact bounce.

## 1.0.0.2

> 📅 2026-05-12 · Platform: ESP32-WROOM-32D

- Initial stable release.
- Emergency button (GPIO 34) cuts the 38 V relay when triggered.
- Power button (GPIO 35) toggles system power locally with delayed 5 V shutdown.
- WS2812B LED strip battery bar.
- UDP JSON API for remote read/write control.
- HTTP OTA firmware update.

> ⚠️ Since v1.0.0.3, the emergency button only reports its state and no longer cuts 38 V directly. Systems that rely on "emergency stop cuts 38 V" must update their upper-level logic or remain on v1.0.0.2.
