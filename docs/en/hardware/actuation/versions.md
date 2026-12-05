---
layout: default
title: Version Records
parent: Actuators and Transmission
nav_order: 4
has_toc: true
nav_exclude: true
---

# Version Records

* TOC
{:toc}

This page records the observed actuator firmware versions, driver versions, and model baselines for the three M4L variants, and gives the query method. The implementation baseline is `fourier-grx` **4.4.98**; version data comes from on-robot queries, with the query date and evidence recorded in the tables.

> ⚠️ This page records "what version is installed on the robot", not "what version the configuration expects", and not an actuator datasheet. Configuration expectations are in [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models); protocol and transmission background is in [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation).

## Version Baselines

| Baseline | Applicable models | Firmware version | Driver version | `fi_fsa.version` | Verification status |
|---|---|---|---|---|---|
| A | M4LP1 / M4LT1 | `0.3.12.25` | `0.2.10.20` | `v2_async` | P1: 8/8 queried (2026-12-05); T1: pending spot check |
| B | M4LT2 | `3.104.225.222` | `3.104.225.222` | `v3_async` | Left leg 4/4 queried (2026-12-05); right leg removed for repair, same version as left leg |

P1 and T1 ship on the same version baseline, but their actuator type constants differ: P1 uses four `FSA_TYPE_60_20_120B` rotary actuators and four `FSA_TYPE_36_11_50` prismatic actuators; T1 uses four `FSA_TYPE_8029E` rotary actuators and four `FSA_TYPE_36_14_80Z` prismatic actuators. For the model mapping, see [Types and Models](/fourier-grx-M4/docs/en/hardware/actuation/types). T2 uses a different baseline; its firmware and P1/T1 firmware must not be cross-flashed.

T2 reports firmware/driver `3.104.225.222`; `protocol_version` is 3 in the response, matching the `v3_async` configuration. The right leg was removed for repair at query time and is recorded as the same version as the left leg; a full 8/8 query can be added after reassembly. Firmware objects, file sizes, and SHA256 checksums are in [Actuator Firmware](/fourier-grx-M4/docs/en/release/actuator).

## Version History

| Record date | Baseline | Model | Firmware version | Driver version | Evidence | Notes |
|---|---|---|---|---|---|---|
| 2026-12-05 | A | M4LP1 | `0.3.12.25` | `0.2.10.20` | UDP 2334 `GET /`, 8/8 responded | All eight actuators report the same version |
| Pending | A | M4LT1 | Pending | Pending | — | Ships on the same baseline; spot check required |
| 2026-12-05 | B | M4LT2 | `3.104.225.222` | `3.104.225.222` | UDP 2334 `GET /`, left leg 4/4 responded | Right leg removed for repair; recorded as same as left leg |

> ℹ️ Records are append-only. When several robots of the same model are queried on the same day, state the count and whether all values matched in the Notes column; serial numbers stay in the internal asset record and are not published here.

## Query Methods

### Startup log

During robot initialization, `fourier-grx` prints node versions in this form:

```text
Node Version Information:
  [FSA Actuator 0] ip=192.168.137.161  info={'version': '0.3.12.25'}
```

This log prints the firmware version only; use the direct query below for the driver version.

### Direct actuator query

The actuator exposes a JSON interface on UDP port 2334. The following read-only script queries the root information of one actuator:

```python
import json
import socket

ip = "192.168.137.161"
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(1.0)
request = {"method": "GET", "reqTarget": "/", "reply_enable": True}
sock.sendto(json.dumps(request).encode(), (ip, 2334))
data, _ = sock.recvfrom(4096)
info = json.loads(data.decode())
print(info["firmware_version"], info["driver_version"])
```

Key response fields:

| Field | Meaning |
|---|---|
| `firmware_version` | Actuator firmware version |
| `driver_version` | Actuator driver version |
| `serial_number` | Actuator serial number (unique per unit) |
| `ip_address` | Current actuator IP address |

> ℹ️ The actuator does not respond to ICMP, so a failed `ping` does not mean it is offline. Check the ARP table first, then confirm with a UDP query. Before querying, make sure the host and actuator are on the same subnet (the M4L default is `192.168.137.0/24`).

### Runtime version check

At startup, `fourier-grx` compares the versions of the IOBoard, FSA actuators, and FSE sensors, and writes the result to Dynalink:

- `flag_version_check_error`: `0` means all node versions are normal; `1` means an error exists.
- `version_check_error_info`: a list of error details.

Field descriptions are in [Status Information Interface](/fourier-grx-M4/docs/en/reference/user). The P1/T1 release configurations do not declare `fi_fsa.expected_firmware_version`, so no FSA firmware mismatch warning is raised; the T2 configuration declares the expectation `3.104.225.222`.

## Interpretation Boundaries

- `fi_fsa.version` is the SDK protocol/library version, not the actuator firmware version; do not mix them.
- `expected_firmware_version` in the configuration is an expectation, not an observed value.
- The observed T2 value `3.104.225.222` matches the configured expectation; a match only confirms this query result, not every robot or later batch.
- Actuator type constants only describe the type and protocol version issued by software; they are not evidence of reducer form, rated torque, or mechanical generation.
- Baseline A (P1/T1) and baseline B (T2) firmware must not be cross-flashed; confirm the model and package notes before upgrading.

## Related Pages

- [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation)
- [Types and Models](/fourier-grx-M4/docs/en/hardware/actuation/types)
- [Transmission and Conversions](/fourier-grx-M4/docs/en/hardware/actuation/transmission)
- [Protocol and Velocity Feedforward](/fourier-grx-M4/docs/en/hardware/actuation/protocol)
- [Actuator Firmware (downloads and checksums)](/fourier-grx-M4/docs/en/release/actuator)
- [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models)
- [Status Information Interface](/fourier-grx-M4/docs/en/reference/user)
