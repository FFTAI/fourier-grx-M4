---
layout: default
title: Hardware and Interfaces
parent: IO Board
nav_order: 1
has_toc: true
nav_exclude: true
---

# Hardware and Interfaces

* TOC
{:toc}

This page lists the pins, peripherals, and default behavior used by IO Board firmware v1.0.0.4. Connector pinouts and harness wiring follow the hardware schematic; this page only covers interfaces that the firmware directly observes or controls.

## Core Specifications

| Item | Specification |
|---|---|
| MCU | ESP32-WROOM-32D |
| Ethernet PHY | LAN8720 (RMII) |
| Ethernet address | PHY address 1, static IP `192.168.137.131` |
| LED strips | 2 × WS2812B, 17 LEDs each (GRB) |
| Battery ADC | 12 bit / 11 dB, 19.1 kΩ + 1 kΩ divider |
| Motor ADC | Braking-resistor bus voltage |
| Braking resistor PWM | 5 kHz, 8 bit |
| Emergency button | Active HIGH, 50 ms software debounce |
| Power button | Active LOW, local power on/off |
| Status LEDs | Green GPIO 15, red GPIO 16 |
| OTA | Ethernet HTTP, port 80 |

## Firmware Pin Map

| Function | GPIO / interface | Notes |
|---|---|---|
| Battery voltage ADC | GPIO 14 | 19.1 kΩ + 1 kΩ divider, firmware uses a 20.1× ratio; SOC table range 27–37.7 V |
| Motor bus ADC | GPIO 2 | Braking-resistor bus voltage, firmware uses a 21.39× ratio |
| Braking resistor PWM | GPIO 5 | LEDC channel 0, 5 kHz, 8 bit |
| LED strip 1 data | GPIO 33 | WS2812B, 17 LEDs |
| LED strip 2 data | GPIO 32 | WS2812B, 17 LEDs |
| Emergency button | GPIO 34 | Input, active HIGH |
| Power button | GPIO 35 | Input, active LOW |
| Green status LED | GPIO 15 | Output, active HIGH |
| Red status LED | GPIO 16 | Output, active HIGH |

## Ethernet

| Parameter | Value |
|---|---|
| PHY type | LAN8720 |
| PHY address | 1 |
| PHY power enable | GPIO 4 |
| MDC | GPIO 23 |
| MDIO | GPIO 18 |
| Clock mode | `ETH_CLOCK_GPIO0_IN` |
| Static IP | `192.168.137.131` |
| Gateway | `192.168.137.1` |
| Subnet mask | `255.255.255.0` |
| UDP port | `2335` |
| OTA HTTP port | `80` |

During startup the firmware waits up to 5 seconds for an Ethernet link; if the link is not up, it continues booting and communication resumes when the link comes up.

## Power and Relay States

- Both the 5 V and 38 V relays are off after power-up. Press the power button or send `TURN_ON_SYSTEM` over UDP to power on.
- On shutdown, the 38 V relay opens immediately and the 5 V relay opens after a 5-second delay, giving downstream systems time to shut down. The LEDs show purple during this delay.
- The firmware reports both relay states as `relay_5v_state` and `relay_38v_state`.
- According to the firmware notes, since v1.0.0.3 the emergency button only reports `emergency_state` and no longer cuts the 38 V relay directly. The documented shutdown methods are `TURN_OFF_SYSTEM` and the power button.

> ⚠️ These relay behaviors come from the IO Board release notes. The actual relay driver, board revision, and final disconnect path must be confirmed against the hardware schematic, device specification, and physical robot. `TURN_OFF_SYSTEM` and the power button are not independently verified guarantees of physical power disconnection. Keep an independent physical disconnect method available; see [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety).

## Buttons

| Button | Active level | Firmware behavior |
|---|---|---|
| Emergency button (GPIO 34) | HIGH | Updates `emergency_state` after 50 ms debounce; v1.0.0.2 cut the 38 V relay, v1.0.0.3 and later are read-only |
| Power button (GPIO 35) | LOW | First press powers on; another press powers off; shutdown triggers the delayed 5 V off sequence |

## Battery Sensing

- The battery voltage is divided by 19.1 kΩ + 1 kΩ and fed to GPIO 14. The firmware converts it back using a 20.1× ratio.
- v1.0.0.4 uses `analogReadMilliVolts()` with eFuse calibration and explicitly sets 12-bit resolution and 11 dB attenuation.
- Display mapping uses a 101-point 5.1 A discharge SOC curve with display empty/full reference points at 27.5 V / 36.5 V; see [Battery Display and LEDs](/fourier-grx-M4/docs/en/ioboard/battery_led) for details.
- Production boards with divider tolerance should still be calibrated point-by-point with a multimeter.

## Braking Resistor Control

- When the motor bus voltage exceeds `braking_voltage_value` (default 50 V), GPIO 5 outputs PWM with a duty cycle proportional to the excess voltage.
- A 5 V or larger excess drives the duty cycle to 255; the PWM turns off when the voltage falls back.
- The SDK Python API clamps the setting to 26–56 V; the firmware itself accepts the UDP value directly, so keep it within a safe range.

## LED Strips

- Two WS2812B strips with 17 LEDs each are driven by GPIO 33 and GPIO 32.
- During normal operation they show a battery bar (red / yellow / green); purple during shutdown delay; gray during OTA; off after shutdown completes.
- See [Battery Display and LEDs](/fourier-grx-M4/docs/en/ioboard/battery_led) for LED counts, color thresholds, and filtering behavior.

> ℹ️ GPIO 14 is an ADC2 pin. ESP32 ADC2 is unavailable while Wi-Fi is enabled. This firmware uses Ethernet and does not start Wi-Fi, so battery sensing is not affected.
