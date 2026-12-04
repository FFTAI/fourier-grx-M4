---
layout: default
title: Troubleshooting
parent: IO Board
nav_order: 7
has_toc: true
nav_exclude: true
---

# Troubleshooting

* TOC
{:toc}

## USB flashing fails with `No serial ports detected`

The PC did not detect the USB-to-serial chip. Install the driver and reconnect the board:

- See [Windows Serial Driver Installation](/fourier-grx-M4/docs/en/faq/serial_driver).
- Confirm the cable is a data cable, not a power-only cable.
- Confirm a COM port appears in Device Manager.

## Cannot ping `192.168.137.131`

- Confirm the host is on the same subnet (`192.168.137.0/24`).
- Confirm the Ethernet link is up. The firmware waits up to 5 seconds at startup; if the link comes up later, communication can still recover.
- Check whether another device is using the same IP.
- Check the cable, switch, and PHY power (GPIO 4 controls PHY power enable).
- On a robot-internal network, confirm no firewall blocks UDP `2335`.

## Voltage reading differs from the actual battery voltage

- Confirm the firmware is v1.0.0.4; older versions use a different linear mapping and divider ratio.
- v1.0.0.4 converts using a 20.1× divider and the eFuse calibration from `analogReadMilliVolts()`.
- If the divider resistors have tolerance, measure the battery terminal voltage with a multimeter and compare it with `READ_VOLTAGE`, then apply a per-board correction.
- Do not judge immediately after power-up; the filter window is about 20 seconds.

## Battery never reaches 100%

- v1.0.0.4 fixes the old issue where the display could not reach 100%; confirm the version first.
- The full reference is 36.5 V; below that, the 17th LED does not light.
- Check the divider resistors and ADC calibration; a low reading lowers the percentage.
- Under heavy load the battery terminal voltage drops, and the display changes slowly through the filter window.

## LED battery indication changes very slowly

This is by design: voltage uses a 100-sample moving average and the LED count then passes through a 100-sample median filter. At 200 ms per sample, the window is about 20 seconds. For fast indication, control the strips manually with `WRITE_LED_STRIP`.

## Manual LED pattern flashes briefly

The firmware redraws the battery bar every 200 ms, so a single `WRITE_LED_STRIP` or `setLEDStrip()` call is overwritten at the next refresh. For a persistent pattern, resend it periodically or modify the firmware to suspend automatic battery display.

## Emergency button does not cut 38 V

According to the IO Board release notes, since v1.0.0.3 the emergency button is read-only and the firmware no longer cuts the 38 V relay directly. The documented shutdown methods are sending `TURN_OFF_SYSTEM` or pressing the power button.

The actual relay driver, board revision, and final disconnect path must be confirmed against the hardware schematic, device specification, and physical robot. These commands only describe firmware-state transitions; they are not independently verified guarantees of physical power disconnection. Systems requiring an emergency-stop power cut must implement an independent hardware disconnect and mechanical-support procedure appropriate to the actual robot. Do not rely only on `fourier-grx` handling `emergency_state`, and do not downgrade firmware to bypass this issue. See [Electrical and Safety Chain](/fourier-grx-M4/docs/en/hardware/electrical_safety).

## `setRelay5VDuration` returns `NOT_FIND_CMD`

Firmware v1.0.0.4 does not implement `READ_RELAY_5V_DURATION` / `WRITE_RELAY_5V_DURATION`; the two helpers in the host-side Python reference client are unavailable. The 5 V delay is fixed at 5000 ms; changing it requires a firmware change and reflashing.

## OTA upload fails or the version does not change

- Confirm `START_OTA` was sent first and `READ_OTA_STATE` returns `true`.
- Confirm the uploaded file is the application image `ioboard_v1004.ino.bin`, not the bootloader or partition table.
- Confirm you are posting to `http://192.168.137.131/update` and the network is stable.
- The device reboots after a successful update; confirm `software_serial_number` with `READ_ROOT`.
- If the device does not boot, recover with USB flashing; see [IO Board Firmware](/fourier-grx-M4/docs/en/release/ioboard).

## Response is `NOT_FIND_CMD`

Check the `cmdTarget` spelling. Several historical spellings are part of the protocol:

- `READ_VOLTAGE_PRECENT` (not `PERCENT`)
- `WRITE_BREAKING_VOLTAGE` (not `BRAKING`)
- Fields `voltage_value_precent` and `ota_runing_state`

See [Communication and UDP API](/fourier-grx-M4/docs/en/ioboard/communication) for the full command table.

## UDP requests time out

- Confirm the target IP and port `2335`.
- Confirm the host firewall allows UDP send/receive.
- The firmware returns one response per packet; the host-side Python reference client uses a 2-second receive timeout.
- Implement retries in the application when packets are lost.
