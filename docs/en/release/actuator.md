---
layout: default
title: Actuator Firmware
parent: Firmware Releases
nav_order: 4
has_toc: true
nav_exclude: true
---

# Actuator Firmware

* TOC
{:toc}

This page lists downloadable actuator firmware objects for the current M4L baselines, the applicable models, and their SHA256 checksums. Version compatibility, observed versions, and query methods are in [Actuator Version Records](/fourier-grx-M4/docs/en/hardware/actuation/versions).

> ⚠️ This page records confirmed COS objects only and does not provide unverified upgrade steps. Actuator firmware upgrades involve power isolation, per-unit operations, and rollback conditions; follow the actuator vendor or on-site procedure.

## Baseline A (M4LP1 / M4LT1) {#baseline-a}

Applies to `fi_fsa.version: v2_async`. The observed baseline is comm firmware `0.3.12.25` and driver `0.2.10.20`; P1 has been queried 8/8, T1 is pending spot check.

| Component | Version | COS upload date | File size | SHA256 | Download |
|---|---|---|---|---|---|
| Comm firmware (ESP32) | `0.3.12.25` | 2025-03-14 | 1,121,632 B | `a18bdfc922632c863144229fe9fe1785dcf485732555c48a1a9c91787ab8f153` | [fsa_comm_ota_v0.3.12.25.bin](https://fsa-1302548221.cos.ap-shanghai.myqcloud.com/fsa_comm_ota_v0.3.12.25.bin) |
| Driver (ARM Cortex-M) | `0.2.10.20` | 2025-02-06 | 80,772 B | `346dc08fcbba52ec6fa7877ec9123376fcd08646e6124e10d99f21b9f41c09fc` | [fsa_driver_ota_v0.2.10.20.bin](https://fsa-1302548221.cos.ap-shanghai.myqcloud.com/fsa_driver_ota_v0.2.10.20.bin) |

## Baseline B (M4LT2) {#baseline-b}

Applies to `fi_fsa.version: v3_async`. The observed `firmware_version` and `driver_version` are both `3.104.225.222`; the T2 left leg was queried 4/4, and the right leg was removed for repair and is recorded as the same as the left leg.

| Component | Version | COS upload date | File size | SHA256 | Download |
|---|---|---|---|---|---|
| v3 OTA image | `3.104.225.222` | 2025-11-07 | 353,056 B | `434ea65342e02fe4f2ffee8d759a3065dadd469ac6ef95871c9cc92340278468` | [fsav3_ota_v3.104.225.222.bin](https://fsa-1302548221.cos.ap-shanghai.myqcloud.com/v3/fsav3_ota_v3.104.225.222.bin) |

## Verification

Verify the SHA256 before starting any upgrade:

```bash
sha256sum fsa_comm_ota_v0.3.12.25.bin
sha256sum fsa_driver_ota_v0.2.10.20.bin
sha256sum fsav3_ota_v3.104.225.222.bin
```

The output must match the tables above. `fsa_comm` and `fsa_driver` are separate objects; updating only one does not make the whole unit's versions consistent.

## Access and Upgrade Boundaries

- The objects above are publicly readable; a direct download returns HTTP 200. Anonymous bucket-root or prefix listing returns 403. The version search on this page was confirmed through the existing local COS credentials (`coscmd`).
- The bucket's `ota_config.json` only defines default versions for `factory` / `test` / `devel` / `other` (for example, comm firmware `v0.2.15.5` and driver `v0.1.10.7`). It **does not** contain the current versions listed here and must not be treated as a version index.
- `fourier-core`'s `fi_fsa_protocol_ota.py` defines actuator-side requests such as `/ota`, `/ota_cloud`, `/ota_custom`, and `/ota_driver*`. This repository has no user-facing actuator upgrade procedure, tool usage, or rollback flow, so this page does not provide those steps.
- Baseline A and baseline B firmware must not be cross-flashed. Before upgrading, confirm the model, the current `firmware_version` / `driver_version`, and the target object.

## Related Pages

- [Actuator Version Records](/fourier-grx-M4/docs/en/hardware/actuation/versions)
- [Actuators and Transmission](/fourier-grx-M4/docs/en/hardware/actuation)
- [Models and Device Parameters](/fourier-grx-M4/docs/en/hardware/models)
- [Firmware Releases Overview](/fourier-grx-M4/docs/en/release)
