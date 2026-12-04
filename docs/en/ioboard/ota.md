---
layout: default
title: OTA Update
parent: IO Board
nav_order: 5
has_toc: true
nav_exclude: true
---

# OTA Update

* TOC
{:toc}

The IO Board supports over-the-air updates over Ethernet HTTP. This is intended for boards that already have working network connectivity; use USB flashing for the first install or when the network is unavailable. See [IO Board Firmware](/fourier-grx-M4/docs/en/release/ioboard).

## Prerequisites

- The IO board is powered and on the same subnet as the host (default `192.168.137.0/24`).
- Firmware is v1.0.0.x and UDP port `2335` is reachable.
- The compiled **application image** `ioboard_v1004.ino.bin` is available. Do not upload `bootloader.bin` or `partitions.bin`.
- Keep power and network stable during the update. Do not power off.

## Update Steps

### 1. Start the OTA Server

Send over UDP:

```json
{ "method": "WRITE", "cmdTarget": "START_OTA" }
```

Or call the host-side Python reference client:

```python
from ioboard import OTAupdate

OTAupdate("192.168.137.131")
```

The response should contain `ota_runing_state: true`. The firmware then starts an HTTP server on port 80.

### 2. Upload the Firmware

Browser method:

1. Open `http://192.168.137.131`.
2. Log in with `admin` / `admin` to reach the upload page (the login check runs in the browser).
3. Select `ioboard_v1004.ino.bin` and upload it.

Command-line method:

```bash
curl -F "action=upload" \
     -F "filename=@ioboard_v1004.ino.bin" \
     http://192.168.137.131/update
```

### 3. Wait for Reboot and Verify

The firmware reboots automatically after a successful upload. Query the version again:

```json
{ "method": "READ", "cmdTarget": "READ_ROOT" }
```

`software_serial_number` should be `1.0.0.4`.

## Runtime State

- After the OTA server starts, `READ_OTA_STATE` returns `ota_runing_state: true`.
- During OTA, the LED strips show gray.
- After OTA completes, the device reboots and the battery display returns to normal.

## Notes

- The `admin/admin` login is a browser-side check only; it is not security authentication. Use OTA only on a controlled network.
- Upload the application image only; uploading a partition image by mistake can leave the device unable to boot.
- If the upload fails or the device does not boot, recover with USB flashing using the release package and the steps in [IO Board Firmware](/fourier-grx-M4/docs/en/release/ioboard).
- OTA uses the same application firmware as USB flashing, but it does not update the bootloader or partition table. Use USB flashing to update those.
