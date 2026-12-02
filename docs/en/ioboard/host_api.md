---
layout: default
title: Python Host API
parent: IO Board
nav_order: 3
has_toc: true
nav_exclude: true
---

# Python Host API

* TOC
{:toc}

The firmware repository `fsn-sensor-ioboard` includes `host/ioboard.py`, a UDP reference client built only on the Python standard library. It is not part of the M4 SDK package; add the `host/` directory to `sys.path` or run scripts from inside `host/`.

> ℹ️ The module creates a UDP socket at import time with a 2-second receive timeout. Most functions print the raw request/response JSON and return `None` on timeout.

## Function Reference

| Function | Parameters | Returns | Description |
|---|---|---|---|
| `getInfo(server_ip)` | IO board IP | `(address, json_str)` or `None` | Read `READ_INFO` aggregated state |
| `getRoot(server_ip)` | IO board IP | `(address, json_str)` or `None` | Read `READ_ROOT`, including firmware version |
| `getVoltage(server_ip)` | IO board IP | `float` or `None` | Battery voltage (V) |
| `getBrakingVoltage(server_ip)` | IO board IP | `float` or `None` | Braking-resistor threshold (V) |
| `getEmergencyState(server_ip)` | IO board IP | `bool` or `None` | Emergency button state |
| `getSystemState(server_ip)` | IO board IP | `bool` or `None` | System on/off state |
| `getRelay5VState(server_ip)` | IO board IP | `bool` or `None` | 5 V relay state |
| `getRelay38VState(server_ip)` | IO board IP | `bool` or `None` | 38 V relay state |
| `getOTAState(server_ip)` | IO board IP | `bool` or `None` | Whether the OTA server is running |
| `OTAupdate(server_ip)` | IO board IP | `bool` or `None` | Send `START_OTA` |
| `setBrakingVoltage(server_ip, braking_voltage=48.0)` | IP, threshold (V) | `float` or `None` | Setting is clamped to 26–56 V |
| `setLEDStrip(server_ip, on_number=17, color_type='RGB', param_1=50, param_2=50, param_3=50)` | IP, LED count, color mode, parameters | `dict` or `None` | Control the LED strips manually |
| `reboot(server_ip)` | IO board IP | `bool` or `None` | Reboot after about 10 s |

## Example

```python
import sys

# Point to the fsn-sensor-ioboard/host directory
sys.path.insert(0, "/opt/fsn-sensor-ioboard/host")

from ioboard import getInfo, getVoltage, reboot, setBrakingVoltage, setLEDStrip

IP = "192.168.137.131"

print("voltage:", getVoltage(IP))
setBrakingVoltage(IP, 50.0)
setLEDStrip(IP, on_number=17, color_type="RGB", param_1=0, param_2=50, param_3=0)
print(getInfo(IP))

# reboot(IP)
```

LED color parameters:

- `color_type="RGB"`: `param_1/2/3` are red, green, and blue, 0–255.
- `color_type="HSV"`: `param_1/2/3` are hue, saturation, and value, 0–255.

> ⚠️ The firmware redraws the battery bar every 200 ms, so a single `setLEDStrip()` call usually lasts less than 200 ms. For a persistent pattern, call it periodically or modify the firmware to suspend automatic battery display.

## Unsupported Helpers

`host/ioboard.py` also contains `getRelay5VDuration()` and `setRelay5VDuration()`, which send `READ_RELAY_5V_DURATION` / `WRITE_RELAY_5V_DURATION`. Firmware v1.0.0.4 does not implement these commands; calls return `NOT_FIND_CMD` or time out. Do not rely on them.

The 5 V shutdown delay is currently fixed at 5000 ms (`relay_5v_duration_time`). Changing it requires a firmware change and reflashing.

## Using UDP Directly

You can also send UDP packets directly using the message format in [Communication and UDP API](/fourier-grx-M4/docs/en/ioboard/communication). The firmware returns one JSON response per packet with the same fields used by `host/ioboard.py`.
