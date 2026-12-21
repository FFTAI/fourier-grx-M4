---
layout: default
title: Battery Display and LEDs
parent: IO Board
nav_order: 4
has_toc: true
nav_exclude: true
---

# Battery Display and LEDs

* TOC
{:toc}

Firmware v1.0.0.4 replaces the fixed linear voltage mapping with a discharge-curve-normalized display and uses calibrated ADC readings. This page describes the percentage, LED count, colors, and filtering.

## Display Percentage

The firmware uses a 101-point 5.1 A discharge curve (SOC 0–100% → battery terminal voltage) and normalizes the display range to:

| Reference | Voltage | Display |
|---|---|---|
| Display empty | 27.5 V | 0% |
| Display full | 36.5 V | 100% |

- Below 27.5 V it returns 0%; above 36.5 V it returns 100%.
- The curve is interpolated continuously at both ends.
- `voltage_value_precent` is the **display percentage** (0.0–1.0), not raw battery SOC. For example, the real SOC is about 2.5% at 27.5 V and about 97% at 36.5 V.
- Both the LED count and the percentage are driven by this normalized result.

## 17-Level LED Mapping

Each of the two strips has 17 LEDs. For display percentage `p`:

- `p <= 0`: 1 LED (the zero-percent status lamp).
- `p >= 1`: 17 LEDs.
- Otherwise: `led_count = 1 + floor(p × 16)`.

| Display percentage | LED count |
|---|---|
| 0% | 1 |
| 6.25% | 2 |
| 50% | 9 |
| 93.75% | 16 |
| 100% | 17 |

> ℹ️ v1.0.0.4 removed the "+2 levels to rise" hysteresis, so all 17 levels are reachable; stability comes from the 100-sample median filter.

## Colors

| State | Color |
|---|---|
| LED count 1–2 (low) | Red |
| LED count 3–4 (mid) | Yellow |
| LED count 5–17 (high) | Green |
| Emergency button pressed (system on) | Red; while the system is off, the shutdown-delay / off state still applies |
| Shutdown delay (5 V still on) | Purple |
| OTA in progress | Gray |
| System off and shutdown complete | Off |

Colors are emitted as RGB values by the firmware; the exact appearance depends on the LED batch and supply voltage.

## Filtering and Response Time

- Battery logic runs every 200 ms.
- Battery voltage uses a 100-sample moving average; at 200 ms per sample this is about a 20-second window.
- The LED count then passes through a 100-sample median filter, also about 20 seconds.
- At startup, `initFilter()` primes the window with 16 live samples instead of a fixed value.

As a result, battery changes appear slowly on the display. This suppresses load transients and voltage spikes. For fast observation, use `READ_VOLTAGE` with your own processing, or read the serial log.

## Charging-State Flag

`robot_charging_state` is not a charger-detection signal; it indicates the direction of the battery level:

- Set to 1 when the LED count rises.
- Set to 0 when the LED count falls.

It indicates "battery level is rising" and cannot be used alone to determine whether a charger is connected.

## Version Differences

| Version | Behavior |
|---|---|
| v1.0.0.4 | SOC curve; normalized display 27.5–36.5 V; calibrated ADC; median filter; all 17 levels reachable |
| v1.0.0.3 | Linear 27–37 V; 0.5 V per level; minimum filter; +2-level rise hysteresis |
| v1.0.0.2 | Linear 27–35 V; 0.4 V per level; minimum filter |

v1.0.0.4 fixes the old issue where the battery indication could not reach 100%. If a board still does not light all 17 LEDs when full, first confirm the firmware version is v1.0.0.4, then check the divider resistors and ADC calibration.

## Calibration Notes

- The firmware converts using a 20.1× divider ratio and the eFuse calibration from `analogReadMilliVolts()`.
- For production boards with divider tolerance, measure the battery terminal voltage with a multimeter and compare it with `READ_VOLTAGE`, then apply a per-board correction.
- Do not rely on GPIO 14 (ADC2) readings while Wi-Fi is enabled. This firmware uses Ethernet and does not start Wi-Fi.
