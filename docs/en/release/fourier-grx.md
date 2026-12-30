---
layout: default
title: Fourier-GRX Firmware
parent: Firmware Releases
nav_order: 1
has_toc: true
nav_exclude: true
---

# Fourier-GRX Firmware

* TOC
{:toc}

## Version List

> ⚠️ Only **4.4.40, 4.4.43, 4.4.72, 4.4.78, and 4.4.103** are genuine official Fourier-GRX releases, and all five stay under **long-term support**. Every other `blaze` package is an internal build delivered through the `blaze` directory: not an official release, and outside long-term support (4.4.78 and 4.4.103 first shipped the same way and were recognised as official releases on 2026-11-04 and 2026-12-22 respectively).
>
> **Release type** and **Support** are independent columns: *Release type* separates official releases from internal builds (`blaze` is only a delivery channel and does not imply an official release), while *Support* says whether the version is still maintained. Official releases stay long-term supported; internal builds newer than the latest official release are marked "Active" by default, older ones "No longer supported". On official rows the version number and release type are **bold** so they stand out at a glance.
>
> New deployments should use the latest official release, **4.4.103**. Versions 4.4.40, 4.4.43, 4.4.72 and 4.4.78 remain in support, so machines already running them can stay put with no forced upgrade. Builds earlier than **4.4.40** (and 4.4.41) have been removed from the download server and are marked "Delisted"; the rows are kept so their change history stays readable.

<!-- BEGIN GENERATED version-table —— 由 tools/gen_release_table.py 维护，请勿手改 -->

| Release Date | Version | Download | Release Notes | Release Type | Support |
|--------------|---------|----------|---------------|--------------|---------|
| 2026-12-30 | 4.4.104 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.104-linux-arm64-cpu-m4l-blaze.deb) | [Details](#44104) | Internal build | ✅ Active |
| 2026-12-17 | **4.4.103** | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.103-linux-arm64-cpu-m4l-blaze.deb) | [Details](#44103) | **Official** | ✅ Long-term support |
| 2026-12-17 | 4.4.102 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.102-linux-arm64-cpu-m4l-blaze.deb) | [Details](#44102) | Internal build | ❌ No longer supported |
| 2026-12-16 | 4.4.101 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.101-linux-arm64-cpu-m4l-blaze.deb) | [Details](#44101) | Internal build | ❌ No longer supported |
| 2026-12-15 | 4.4.100 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.100-linux-arm64-cpu-m4l-blaze.deb) | [Details](#44100) | Internal build | ❌ No longer supported |
| 2026-12-07 | 4.4.99 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.99-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4499) | Internal build | ❌ No longer supported |
| 2026-12-04 | 4.4.98 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.98-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4498) | Internal build | ❌ No longer supported |
| 2026-12-03 | 4.4.97 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.97-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4497) | Internal build | ❌ No longer supported |
| 2026-12-02 | 4.4.96 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.96-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4496) | Internal build | ❌ No longer supported |
| 2026-12-02 | 4.4.95 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.95-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4495) | Internal build | ❌ No longer supported |
| 2026-12-01 | 4.4.94 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.94-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4494) | Internal build | ❌ No longer supported |
| 2026-12-01 | 4.4.93 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.93-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4493) | Internal build | ❌ No longer supported |
| 2026-11-30 | 4.4.92 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.92-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4492) | Internal build | ❌ No longer supported |
| 2026-11-29 | 4.4.91 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.91-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4491) | Internal build | ❌ No longer supported |
| 2026-11-27 | 4.4.90 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.90-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4490) | Internal build | ❌ No longer supported |
| 2026-11-27 | 4.4.89 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.89-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4489) | Internal build | ❌ No longer supported |
| 2026-11-26 | 4.4.88 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.88-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4488) | Internal build | ❌ No longer supported |
| 2026-11-26 | 4.4.87 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.87-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4487) | Internal build | ❌ No longer supported |
| 2026-11-23 | 4.4.86 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.86-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4486) | Internal build | ❌ No longer supported |
| 2026-11-20 | 4.4.85 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.85-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4485) | Internal build | ❌ No longer supported |
| 2026-11-17 | 4.4.84 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.84-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4484) | Internal build | ❌ No longer supported |
| 2026-11-16 | 4.4.82 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.82-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4482) | Internal build | ❌ No longer supported |
| 2026-11-13 | 4.4.81 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.81-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4481) | Internal build | ❌ No longer supported |
| 2026-11-13 | 4.4.80 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.80-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4480) | Internal build | ❌ No longer supported |
| 2026-11-13 | 4.4.79 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.79-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4479) | Internal build | ❌ No longer supported |
| 2026-11-04 | **4.4.78** | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.78-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4478) | **Official** | ✅ Long-term support |
| 2026-11-04 | 4.4.77 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.77-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4477) | Internal build | ❌ No longer supported |
| 2026-11-03 | 4.4.76 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.76-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4476) | Internal build | ❌ No longer supported |
| 2026-11-03 | 4.4.75 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.75-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4475) | Internal build | ❌ No longer supported |
| 2026-11-03 | 4.4.74 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.74-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4474) | Internal build | ❌ No longer supported |
| 2026-11-02 | 4.4.73 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.73-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4473) | Internal build | ❌ No longer supported |
| 2026-10-29 | **4.4.72** | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.72-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4472) | **Official** | ✅ Long-term support |
| 2026-10-28 | 4.4.71 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.71-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4471) | Internal build | ❌ No longer supported |
| 2026-10-28 | 4.4.70 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.70-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4470) | Internal build | ❌ No longer supported |
| 2026-10-26 | 4.4.69 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.69-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4469) | Internal build | ❌ No longer supported |
| 2026-10-26 | 4.4.68 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.68-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4468) | Internal build | ❌ No longer supported |
| 2026-10-23 | 4.4.67 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.67-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4467) | Internal build | ❌ No longer supported |
| 2026-10-22 | 4.4.66 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.66-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4466) | Internal build | ❌ No longer supported |
| 2026-10-22 | 4.4.65 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.65-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4465) | Internal build | ❌ No longer supported |
| 2026-10-21 | 4.4.64 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.64-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4464) | Internal build | ❌ No longer supported |
| 2026-10-20 | 4.4.63 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.63-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4463) | Internal build | ❌ No longer supported |
| 2026-10-20 | 4.4.62 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.62-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4462) | Internal build | ❌ No longer supported |
| 2026-10-20 | 4.4.61 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.61-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4461) | Internal build | ❌ No longer supported |
| 2026-10-20 | 4.4.60 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.60-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4460) | Internal build | ❌ No longer supported |
| 2026-10-20 | 4.4.59 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.59-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4459) | Internal build | ❌ No longer supported |
| 2026-10-20 | 4.4.58 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.58-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4458) | Internal build | ❌ No longer supported |
| 2026-10-19 | 4.4.57 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.57-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4457) | Internal build | ❌ No longer supported |
| 2026-10-15 | 4.4.54 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.54-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4454) | Internal build | ❌ No longer supported |
| 2026-10-14 | 4.4.53 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.53-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4453) | Internal build | ❌ No longer supported |
| 2026-10-12 | 4.4.51 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.51-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4451) | Internal build | ❌ No longer supported |
| 2026-10-12 | 4.4.50 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.50-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4450) | Internal build | ❌ No longer supported |
| 2026-10-12 | 4.4.49 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.49-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4449) | Internal build | ❌ No longer supported |
| 2026-10-10 | 4.4.48 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.48-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4448) | Internal build | ❌ No longer supported |
| 2026-10-10 | 4.4.47 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.47-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4447) | Internal build | ❌ No longer supported |
| 2026-10-10 | 4.4.46 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.46-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4446) | Internal build | ❌ No longer supported |
| 2026-10-10 | 4.4.45 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.45-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4445) | Internal build | ❌ No longer supported |
| 2026-10-08 | 4.4.44 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.44-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4444) | Internal build | ❌ No longer supported |
| 2026-09-01 | **4.4.43** | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.43-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4443) | **Official** | ✅ Long-term support |
| 2026-08-28 | 4.4.42 | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.42-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4442) | Internal build | ❌ No longer supported |
| 2026-08-28 | 4.4.41 | Delisted | [Details](#4441) | Internal build | ❌ No longer supported |
| 2026-08-12 | **4.4.40** | [⬇ Download](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.40-linux-arm64-cpu-m4l-blaze.deb) | [Details](#4440) | **Official** | ✅ Long-term support |
| 2026-08-06 | 4.4.39 | Delisted | [Details](#4439) | Internal build | ❌ No longer supported |
| 2026-08-03 | 4.4.38 | Delisted | [Details](#4438) | Internal build | ❌ No longer supported |
| 2026-07-29 | 4.4.35 | Delisted | [Details](#4435) | Internal build | ❌ No longer supported |
| 2026-07-29 | 4.4.34 | Delisted | [Details](#4434) | Internal build | ❌ No longer supported |
| 2026-07-29 | 4.4.33 | Delisted | [Details](#4433) | Internal build | ❌ No longer supported |
| 2026-07-28 | 4.4.32 | Delisted | [Details](#4432) | Internal build | ❌ No longer supported |
| 2026-07-24 | 4.4.31 | Delisted | [Details](#4431) | Internal build | ❌ No longer supported |
| 2026-07-24 | 4.4.30 | Delisted | [Details](#4430) | Internal build | ❌ No longer supported |
| 2026-07-24 | 4.4.29 | Delisted | [Details](#4429) | Internal build | ❌ No longer supported |
| 2026-07-23 | 4.4.28 | Delisted | [Details](#4428) | Internal build | ❌ No longer supported |
| 2026-07-17 | 4.4.27 | Delisted | [Details](#4427) | Internal build | ❌ No longer supported |
| 2026-07-17 | 4.4.26 | Delisted | [Details](#4426) | Internal build | ❌ No longer supported |
| 2026-07-16 | 4.4.25 | Delisted | [Details](#4425) | Internal build | ❌ No longer supported |
| 2026-07-16 | 4.4.24 | Delisted | [Details](#4424) | Internal build | ❌ No longer supported |
| 2026-07-06 | 4.4.23 | Delisted | [Details](#4423) | Internal build | ❌ No longer supported |
| 2026-07-02 | 4.4.22 | Delisted | [Details](#4422) | Internal build | ❌ No longer supported |
| 2026-07-01 | 4.4.21 | Delisted | [Details](#4421) | Internal build | ❌ No longer supported |
| 2026-06-30 | 4.4.20 | Delisted | [Details](#4420) | Internal build | ❌ No longer supported |
| 2026-06-30 | 4.4.19 | Delisted | [Details](#4419) | Internal build | ❌ No longer supported |
| 2026-06-30 | 4.4.14 | Delisted | [Details](#4414) | Internal build | ❌ No longer supported |
| 2026-06-29 | 4.4.10 | Delisted | [Details](#4410) | Internal build | ❌ No longer supported |
| 2026-06-29 | 4.4.9 | Delisted | [Details](#449) | Internal build | ❌ No longer supported |
| 2026-05-22 | 4.4.8 | Delisted | [Details](#448) | Internal build | ❌ No longer supported |
| 2026-05-22 | 4.4.7 | Delisted | [Details](#447) | Internal build | ❌ No longer supported |
| 2026-05-14 | 4.4.6 | Delisted | [Details](#446) | Internal build | ❌ No longer supported |
| 2026-05-14 | 4.4.5 | Delisted | [Details](#445) | Internal build | ❌ No longer supported |
| 2026-05-13 | 4.4.4 | Delisted | [Details](#444) | Internal build | ❌ No longer supported |
| 2026-05-11 | 4.4.3 | Delisted | [Details](#443) | Internal build | ❌ No longer supported |
| 2026-04-10 | 4.4.2 | Delisted | [Details](#442) | Internal build | ❌ No longer supported |
| 2026-04-08 | 4.4.1 | Delisted | [Details](#441) | Internal build | ❌ No longer supported |
| 2026-04-03 | 4.4.0 | Delisted | [Details](#440) | Internal build | ❌ No longer supported |

<!-- END GENERATED version-table -->

## Installation

For first-time installation, see [Firmware Installation](/fourier-grx-M4/docs/en/quickstart/firmware_install). To upgrade an already-installed device, see [Firmware Update](/fourier-grx-M4/docs/en/quickstart/firmware_update).

## Pre-release Channel

A `blaze` package in the table above is **not necessarily an official release**. Only 4.4.40, 4.4.43, 4.4.72, 4.4.78, and 4.4.103 are official; all other `blaze` packages are internal builds. Pre-release channel builds use `prerelease` instead of `blaze` as the last segment of the file name and the `X-Variant`, leaving the model segment unchanged — for example `fourier-grx-4.4.53-linux-arm64-cpu-m4l-prerelease.deb`.

- Pre-release packages are **never** found by the automatic probe of `fourier-grx update` and are not listed in the table above.
- Install one explicitly: `fourier-grx update <version>-prerelease`, e.g. `fourier-grx update 4.4.53-prerelease`. This syntax is available since v4.4.53; on earlier versions, install with `sudo dpkg -i <deb>` instead.
- `fourier-grx update` completes the deployment automatically after a successful install; older clients still require `fourier-grx install`.
- Current latest official release: `fourier-grx update 4.4.103`. Versions 4.4.40, 4.4.43, 4.4.72 and 4.4.78 are also official releases and remain long-term supported, so they are a stable baseline for existing machines; new deployments should use 4.4.103.
- Current pre-release: `fourier-grx update 4.4.73-prerelease` (built 2026-11-02, `X-Variant` = `linux-arm64-cpu-m4l-prerelease`), **clearing stale velocity and effort commands when M4L tasks dispatch PD or position targets**. Feedforward variants subsequently write their valid velocity feedforward, preserving existing feedforward behaviour. See the [changelog](/fourier-grx-M4/docs/en/changelog).
- ⚠️ **Do not install `4.4.55-prerelease` on M4LP1**: that build (and the v4.4.52 – 4.4.55 blaze internal builds) exits right after start on P1 because a joint-protection counter attribute is missing. Use `4.4.56-prerelease` or later. M4LT1 / M4LT2 are unaffected.

For details, see [Command Line Tool · Pre-release Channel](/fourier-grx-M4/docs/en/reference/command_line_tool#pre-release-channel).

---

## Release Notes

### 4.4.104

> **Internal build · Active** &nbsp;·&nbsp; 2026-12-30 &nbsp;·&nbsp; `linux/arm64` &nbsp;·&nbsp; `blaze` channel

Run `fourier-grx update 4.4.104` on test devices. **4.4.103** remains the recommended official release with long-term support for new deployments.

**Startup and Web controls**

- The bundled `run.sh` defaults to M4L / T2 / `release`, enabling virtual panel and virtual user input and disabling the local keyboard. Upgrades may retain earlier settings. Check the model, hardware revision and active mode on each device.
- **PAUSE stays set across task changes.** RESUME clears the signal and may immediately resume trajectory playback. Walking and marking time require task re-entry if they latched a pause. START and STOP still use 0.3-second pulses.
- Web commands return HTTP 503 if discovery has no target or local UDP transmission fails. A successful emergency stop request confirms local transmission only. Check the robot state to verify execution. Heartbeat timeout warnings now distinguish high damping on M4LT2 (4600) from servo off on M4LT1 and M4LP1 (36).
- The Web panel adds protection flags, actuator link status, task and rehabilitation telemetry, right-stick controls and knee extension limits. Edits made during a request remain in the draft, and failed submissions can be retried.

**Fault logging and verification**

- Persistent actuator timeouts, actuator errors, joint overloads and playback input faults produce fewer duplicate logs. A changed actuator code or a fault that recurs after recovery generates a new alert. Protection actions and watchdog checks retain their original cadence.
- All 339 offline controller tests and 61 documentation and example tests passed. The build used Ubuntu 22.04 ARM64. The packaged Web service served the home page, JavaScript, state and task endpoints in an isolated container. Installation and motion on a physical robot were not tested.
- This build uses PyArrow 25.0.1 from `uv.lock`. Import checks passed with NumPy 1.26.4 and Rerun 0.22.1.

**Package verification**

- `X-Commit` `d2af6285cb10-clean` · `X-Release-Class` `beta` · `X-Build-Time` `2026-12-30T06:14:30Z`
- SHA-256 `18c9766f8e12e09ffd9a88717ff77b7fce013b96679c689a7c2f24bef3a8b57c`

---

### 4.4.103

> ✅ Release class: **official release** &nbsp;·&nbsp; Support: **long-term support**. This version first shipped as a `blaze` internal build and was recognised as an official release on 2026-12-22, then rebuilt from the same source with `CHANNEL=stable` and published over the same artifact name.

> 📅 2026-12-17 (re-released as stable on 2026-12-22) &nbsp;·&nbsp; Platform: `linux/arm64`

📦 **Package identity (after re-release)**

- Current package: `X-Commit` `615eb4b31c20-clean`, `X-Release-Class` `stable`, `X-Build-Time` `2026-12-22T07:05:02Z`, sha256 `156a76f8afa874e316b1e6d69891e9cb890d9bdd3fb1d1e6a5325c0440a15a4a`.
- Replaced first package: `X-Commit` `ce19cef286fc-clean`, `X-Release-Class` `beta`, sha256 `92cd8ce56e7e3d0349313980e1b6f409587647e0653c7f264ffbe39eac576d48`. `fourier-grx update` downloads by the new checksum in the index, so devices that installed the earlier package get the re-release when upgrading to the same version.
- The only source difference between the two builds is `release/channels.json` (ledger-only commit `615eb4b3`, not packaged; `run.spec` collects `src/`, `fourier-core/`, `release/run.py` and `scripts/rthooks/` only). Rebuild dependencies were pinned to the first build's package versions, so motion-control behavior is unchanged.

🛠 **Explicit zero control parameters are now forwarded (fourier-core 3.3.2)**

- `JointBase.flash_control_pid()` in `fourier-core` now tests target PID values with `is not None`: an explicit `0.0` is no longer skipped as unset, while `None` still keeps the actuator's existing value.
- Fixes standing tasks keeping the previous PD tier when `Kp` is set to `0.0`: the 0.2 s damping warm-up in Stand Motion Control (4020) and Knee-Restricted Stand (4300) now actually runs with `Kp=0` (only `Kd` damping), then restores the medium tier afterwards.
- The same rule applies to explicit zeros for `kp`, `ki`, and `kd` in position / velocity / effort / PD control modes.
- `fourier-core` version 3.3.1 -> 3.3.2; the embedded `fourier-grx` submodule pointer is updated to the matching commit.

✅ **Validation**

- All **312** main-repository safe tests and **56** documentation/example tests pass (offline configuration, mocked network, no hardware communication).
- New `test_flash_control_pid.py` covers explicit zeros, `None`, and mixed zero/none forwarding in each control mode; new `test_m4l_stand_warmup_kp.py` covers the stand warm-up `Kp=0` and medium-tier restore.
- The release package is built in an Ubuntu 22.04 container, preventing dependencies on glibc newer than 2.35 from entering the package.
- No real-machine installation or motion was validated; whether `Kp=0` reaches the actuator during warm-up still needs confirmation with support and an emergency stop ready.

---

### 4.4.102

> ⚠️ Release class: **internal build (blaze channel), not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at publication time remains 4.4.78, still under long-term support.

> 📅 2026-12-17 &nbsp;·&nbsp; Platform: `linux/arm64`

🛠 **Rotary calibration position protection window covers return targets**

- Calibration tasks such as 4104 border detection/return and 4120 auto-calibration now merge the current command target into the position protection window on every control cycle, and no longer clamp that target to the nominal mechanical limits (hip −1.571…0.698 rad, knee 0…1.919 rad). With a drifted zero, a knee return target below the nominal lower bound no longer falsely trips position protection and powers off.
- The protection window still keeps the union of the hardware limits and the measured position at activation, plus the margin; normal tasks still clamp command targets to the nominal limits before merging them into the window, so their protection bounds are unchanged.
- Calibration algorithm return fields are now `initial_measured_position` / `sweep_target_position` / `frozen_border_position` / `return_start_position` / `return_target_position`; task flags are renamed to `allow_position_target_beyond_limits` and `request_global_servo_off_on_failure`, and the unused uncalibrated beyond-limits switch is removed.
- T1 and T2 register rotary auto-calibration separately (new `TaskM4LT2RotaryJointAutoCalibrate`); T1 keeps its existing dedicated implementation with unchanged behavior.

✅ **Validation**

- All **308** main-repository safe tests and **56** documentation/example tests pass (offline configuration, mocked network, no hardware communication).
- New regression tests cover the position protection window (a return target outside the nominal limits with a drifted zero) and T1/T2 rotary auto-calibration task registration.
- The release package is built in an Ubuntu 22.04 container, preventing dependencies on glibc newer than 2.35 from entering the package.
- No real-machine rotary calibration was validated; return behavior and position protection under a drifted zero still need confirmation with mechanical support and an emergency stop ready.

---

### 4.4.101

> ⚠️ Release class: **internal build (blaze channel), not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at publication time remains 4.4.78, still under long-term support.

> 📅 2026-12-16 &nbsp;·&nbsp; Platform: `linux/arm64`

🛠 **Rotary auto-calibration return target no longer clipped to nominal limits**

- The Phase 3 return target for 4104 border detection/return and 4120 auto-calibration is now "frozen command + `joint_back_offset`" and is no longer clipped to the nominal mechanical limits (hip −1.571…0.698 rad, knee 0…1.919 rad).
- When the current zero has drifted, the correct return target may lie outside the nominal limits; the old logic clamped it to the boundary and could press against the limit before writing a wrong zero. It now follows the original return offset; a physically unreachable target still fails through the Phase 3 timeout without writing a zero point.
- Failure paths (Phase 1 timeout, non-finite values, return timeout) are unchanged; normal return and subsequent SetHome behavior for 4104 / 4120 are unchanged.

✅ **Validation**

- All **307** main-repository safe tests and **55** documentation/example tests pass (offline configuration, mocked network, no hardware communication).
- A new regression test covers a drifted zero where the knee return target lies below the nominal 0 rad lower bound.
- The release package is built in an Ubuntu 22.04 container, preventing dependencies on glibc newer than 2.35 from entering the package.
- No real-machine rotary calibration was validated; return behavior and zero writes under a drifted zero still need confirmation with mechanical support and an emergency stop ready.

---

### 4.4.100

> ⚠️ Release class: **internal build (blaze channel), not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at publication time remains 4.4.78, still under long-term support.

> 📅 2026-12-15 &nbsp;·&nbsp; Platform: `linux/arm64`

🛠 **Installation/configuration interruptions no longer lose `run.sh` settings**

- The bundled `run.sh` now defaults to **M4L / T2 / debug** and checks that the target configuration file exists before launch; when unconfigured or the config file is missing it exits with a clear message (exit code 3) before starting the binary.
- `config.sh` only accepts configuration files actually shipped in the package and writes `run.sh` atomically through a temporary file, so an interrupted configuration run cannot leave mixed old/new fields; missing or invalid configuration keeps the previous settings and reports an error.
- `--auto` deployment in a non-interactive terminal with no reusable previous configuration now fails explicitly, telling the operator to run `fourier-grx config` from a terminal instead of hanging or continuing with a partial configuration.
- On installation/configuration failure, script exit or INT / TERM / HUP, `deb_run.sh` restores the pre-install configuration from `~/fourier-grx-bak/run.sh` first, falling back to the package backup only when no valid previous configuration exists.

✅ **Validation**

- All **306** main-repository safe tests and **55** documentation/example tests pass (offline configuration, mocked network, no hardware communication).
- Eight new startup / configuration / restore regression tests cover the bundled default configuration, pre-launch config check, atomic writes and missing-config protection, non-interactive `--auto` failure, and previous-config-first restore with package-backup fallback.
- Harmonic original-coefficient lock tests now also assert the generated table hash and original levels 1..4 source tables / knee-swing peaks; test and comment updates only, with no gait output change.
- The release package is built in an Ubuntu 22.04 container, preventing dependencies on glibc newer than 2.35 from entering the package.
- No real-machine installation/configuration was validated; interruption recovery and configuration checks still need the usual confirmation on a target device.

---

### 4.4.99

> ⚠️ Release class: **internal build (blaze channel), not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at publication time remains 4.4.78, still under long-term support.

> 📅 2026-12-07 &nbsp;·&nbsp; Platform: `linux/arm64`

🎛 **Restore the original Harmonic hip-amplitude levels**

- Reverts the level remapping introduced in 4.4.97: 4131 and its feedforward / assist / knee-restricted / planner variants return to using the original **`ys_gait_land_1..4` tables directly for levels 1 / 2 / 3 / 4**, with no adjacent-level blending.
- Restores the original hip spans of **30.1° / 36.1° / 40.1° / 45.1°** (0° knee restriction, URDF frame) and each level's original curve shape; the peak knee swing remains 53.0° / 55.0°.
- `land_N` in `gait_name` again maps one-to-one to the original `ys_gait_land_N` table, `source.table` no longer contains a `mean(...)` blend record, and `param_1` again matches m4's `robot_gait_length_level`.
- Hosts that tuned training profiles against the 4.4.97 remapping and rely on the blended old level 3 curve must re-check their amplitude level after upgrading.

✅ **Validation**

- All **296** main-repository safe tests and **45** documentation/example tests pass (offline configuration, mocked network, no hardware communication).
- Harmonic level tests now assert the original levels 1..4, hip spans and one-to-one source tables; the coefficient table is regenerated from the original tables.
- The release package is built in an Ubuntu 22.04 container, preventing dependencies on glibc newer than 2.35 from entering the package.
- No real-machine walking was validated; the restored levels come from the existing original coefficient tables, but direction, amplitude and left/right symmetry still need the usual confirmation with mechanical support and an emergency stop ready.

---

### 4.4.98

> ⚠️ Release class: **internal build (blaze channel), not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at publication time remains 4.4.78, still under long-term support.

> 📅 2026-12-04 &nbsp;·&nbsp; Platform: `linux/arm64`

🦿 **Configurable MoveOffset single-command limit**

- The default single relative-adjustment limit of 4207 remains **±0.02 m**; behavior is unchanged unless the configuration is modified.
- Set `prismatic_joint_move_offset_max` in the controller configuration's `debug` section to explicitly relax the limit, capped at **0.098 m**; restart the controller after changing it.
- Invalid, non-finite, Boolean and non-positive values safely fall back to the default, while values above the joint travel are capped at 0.098 m. A log is printed only when the effective limit changes, avoiding control-rate log flooding.
- See [Move by Offset (Prismatic Joint)](/fourier-grx-M4/docs/en/tasks/move_offset_prismatic_joint) for parameters and safety notes.

📦 **Trajectory SFTP deployment and preview workflow**

- The trajectory deployment guide now uses SFTP with a `.part` temporary file followed by an atomic rename in the same directory, preventing the playlist from seeing an incomplete file.
- It documents playlist-rescan triggers, same-name replacement precautions, and the recommended sequence of previewing the playlist / active file / error fields / reference envelope with 4704 before executing 4700–4703 at low speed.
- This is a deployment and usage documentation update and does not change trajectory loading or playback behavior. See [Joint Trajectory Playback](/fourier-grx-M4/docs/en/tasks/trajectory_playback).

✅ **Validation**

- All **298** main-repository safe tests and **36** documentation/example tests pass (offline configuration, mocked network, no hardware communication).
- Nine new MoveOffset limit tests cover the default, configuration override, 0.098 m cap, invalid-input fallback and single log emission.
- The release package is built in an Ubuntu 22.04 container, preventing dependencies on glibc newer than 2.35 from entering the package.
- No real-machine adjustment or SFTP upload was validated; any hardware adjustment with a relaxed limit requires mechanical support and an emergency stop ready.

---

### 4.4.97

> ⚠️ Release class: **internal build (blaze channel), not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at publication time remains 4.4.78, still under long-term support.

> 📅 2026-12-03 &nbsp;·&nbsp; Platform: `linux/arm64`

🎛 **Harmonic hip-amplitude level remapping**

- The hip-amplitude levels of 4131 and its feedforward / assist / knee-restricted / planner variants are remapped: new levels **1 / 2 / 4** use old levels **2 / 3 / 4**, and new level **3** is the equal-weight average of the old level 3 / 4 Fourier coefficients; old level 1 is no longer used.
- With 0° knee restriction, the four levels have hip spans of approximately **36.1° / 40.1° / 42.6° / 45.1°**, resolving the nearly identical hip ranges of the old levels 3 and 4.
- `land_N` in `gait_name` now denotes the current panel amplitude level; the actual source table is recorded in the coefficient entry's `source.table`, with the blended level recorded as `mean(ys_gait_land_3, ys_gait_land_4)`.

🦿 **DSP double-support ratio can be explicitly zero**

- The valid `param_8` range is now **[0.0, 0.3]**; an explicit `0.0` generates a zero-double-support (single-support-only) trajectory instead of being treated as unset.
- The unset sentinel is now **-1**; negative values restore the default **0.2**, and NaN / ±Inf are likewise treated as unset and restore the default.
- The robot still latches the last valid value: omitting the field or switching tasks does not reset it; restarting the controller restores the initial sentinel. The Web debug page now includes matching parameter guidance.

🛠 **Calibration safety and debug interfaces**

- Prismatic SetHome (4203) refuses activation while any actuator is still enabled: it logs an error and returns to IDLE without backing up or writing `Joint.home_position`. It does not automatically run ServoOff, so the caller must power off first. The 4210 auto-calibration sequence is unaffected.
- Adds the debug-only `robot/client.clear_flag_robot_calibration`, effective only with `debug.allow_clear_flag_calibration=true` (default false). It clears only the robot-wide calibration flag, leaving `Joint.home_position` and the per-leg calibration flags unchanged.
- `TaskM4LBase` adds an optional uncalibrated target-limit clamp bypass, disabled by default. Tasks that do not explicitly opt in keep the previous clamping behavior, and an unknown calibration state cannot bypass the limits.

🐞 **Other fixes**

- Fixes a possible `TypeError` in the task-base error-log call for unsupported robot types.

✅ **Validation**

- All **289** main-repository safe tests and **11** documentation/example tests pass (offline configuration, mocked network, no hardware communication).
- New regression tests cover Harmonic level mapping, zero / non-finite DSP ratios, the calibration-flag debug entry, the 4203 enable guard and task-base logging.
- The release package is built in an Ubuntu 22.04 container, preventing dependencies on glibc newer than 2.35 from entering the package.
- These changes have **not been validated with real motion or calibration writes on hardware**; the new Harmonic levels, zero double support and calibration guards still require hardware validation with mechanical support and an emergency stop ready.

---

### 4.4.96

> ⚠️ Release class: **internal build (blaze channel), not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at publication time remains 4.4.78, still under long-term support.

> 📅 2026-12-02 &nbsp;·&nbsp; Platform: `linux/arm64`

🦿 **M4L joint trajectory playback (TID 4700–4704)**

- Adds trajectory playback tasks (see [Joint Trajectory Playback](/fourier-grx-M4/docs/en/tasks/trajectory_playback)): 4700 PD, 4701 PD + velocity feedforward, 4702 assist PD, 4703 assist DT, and 4704 planner (previews the reference trajectory without driving the joints).
- Supports `fourier-grx-gait` v1 JSON, CSV and NPZ; the trajectory directory becomes a playlist sorted by format (JSON → NPZ → CSV) then file name, switchable at runtime with `virtual_panel_command_picker_1`.
- 4702 interpolates PD gains between buttery and soft with `param_3`; 4703 scales playback speed (0.5–1.0×) with the same parameter, and `switch_2` enables automatic assistance based on hip torque/gravity.
- 4704 reuses the 4700 file/playlist/pause-stop semantics and only reports the reference trajectory and envelope through `rehab.reference_joint_position/velocity`, `reference_joint_position_max/min` and `motion_ratio`; it does not enable actuators or write joint targets.
- Ships three M4L reference trajectories (stand, 40% forward, standard forward) and a README; the recommended hardware sequence is 01 → 02 (0.3–0.5×) → 03 (0.2–0.3×).

🎛 **Gait assist DT auto-adjust normalization**

- Forward-walk and mark-time assist DT auto-adjust now use time normalization; the ratio change rate is normalized by the control period, so 50/100/200 Hz behave consistently.
- Trajectory-playback assist DT auto-adjust is time-normalized as well, preventing different assistance rates at different control periods.
- Adds `test_m4l_gait_assist_dt_rates.py` and trajectory-assist regression tests.

🧹 **Other**

- Removes the unused Aurora branch from `TaskM4LBase`.
- Updates gait-editor/planner docs: four-joint JSON/CSV format, 4704 planner fields, reference curves and joint limits.
- Adds three reference trajectories and a README under `resource/m4l/trajectory/`.

✅ **Verification**

- All **246** main-repository and **11** documentation/example safe tests pass (offline config, mocked network, no hardware communication).
- New trajectory loader/model/playback/PD_FF/assist/planner tests cover playlist switching, looping, pause/stop, planner not writing joint targets, and assist DT time normalization.
- Release binaries are built inside an Ubuntu 22.04 container, so dependencies requiring glibc newer than 2.35 cannot leak into the bundle.

---

### 4.4.95

> ⚠️ Release class: **internal build (blaze channel), not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at publication time remains 4.4.78, still under long-term support.

> 📅 2026-12-02 &nbsp;·&nbsp; Platform: `linux/arm64`

🛡 **Per-actuator communication timeout protection and telemetry**

- Any actuator that times out continuously for **0.2 s** now triggers protection: M4LT2 switches to the high-damping task, M4LT1/P1 switch to `TASK_SERVO_OFF`. The previous implementation only reacted when all eight actuators timed out.
- A partial loss latches the independent `flag_robot_actuator_timeout` fault; a simultaneous loss of all actuators is still treated as the e-stop button / total power loss and is not latched.
- Adds per-actuator telemetry: `flag_actuator_timeout`, `actuator_timeout_count`; `flag_actuator_accessible` / `flag_actuator_error` now reflect the real state.
- The latch can be released with `clear_flag_robot_actuator_timeout` or the clear-fault task (TID 34); the request is rejected while any actuator is still timing out, so the protection window cannot be opened briefly.

🔧 **v3 / v2 communication robustness**

- fsa v3: `fast_watchdog` now performs a real `GetPVCTTe` probe; the subscription watchdog uses `subs_data.cnt` to detect fresh data and falls back when the SDK does not implement `cnt`.
- Devices that fail `EnableSubscribe` are excluded from the subscription watchdog, avoiding a v3 SDK segfault when `GetSubsData` is called on an uninitialized handle; such startup-time missing actuators are caught by the `fast_watchdog` self-check.
- fsa v2: a timeout in either the PVCT or error query now keeps `flag_timeout=SET`; the version query no longer truncates the JSON at 512 bytes and reads the comm port / `firmware_version` field, so P1 firmware versions are displayed correctly.
- Actuators with communication explicitly disabled (`comm_enable=false`) are excluded from timeout protection, preventing false trips in offline environments.

✅ **Verification**

- All **90** main-repository and **5** documentation/example safe tests pass.
- M4LP1 hardware: right-leg 164/173/174 unconnected; `ActuatorFIFSA.check` returns failure and the startup self-check exits at 164. A read-only state test sets `flag_actuator_timeout` / `flag_emergent_stop` after 0.2 s (50 Hz × 10 ticks), and the protection task switches to `TASK_SERVO_OFF`.
- M4LT2 hardware: right-leg 50/51/52/53 unconnected; the startup self-check fails and the 0.2 s (200 Hz × 40 ticks) dry-run switches to the high-damping task.
- Release binaries are built inside an Ubuntu 22.04 container, so dependencies requiring glibc newer than 2.35 cannot leak into the bundle.

---

### 4.4.94

> ⚠️ Release class: **internal build (blaze channel), not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at publication time remains 4.4.78, still under long-term support.

> 📅 2026-12-01 &nbsp;·&nbsp; Platform: `linux/arm64`

🛠 **Prismatic auto-calibration no longer trips the position protection**

- A prismatic joint's zero is written to `Joint.home_position` only at the end of calibration, so the measured position before calibration is still in the raw encoder frame. The sweep task used to initialise its position-protection window from the hardware limits ± margin alone; on M4LT1 joint 6 read 0.2508 m at activation, above the 0.25 m window maximum, so the protection latched ServoOff before the joint moved.
- Sweep tasks (MoveMax / MoveMin and the rotary border-and-return task) now initialise the window from the union of the hardware limits and the current measured position, ± margin. The raw frame is covered, while already-calibrated joints keep exactly the previous window.
- The sweep offset (0.2 m) must stay below the protection margin (0.25 m); the constraint is documented in the code.
- Release binaries are now built inside an Ubuntu 22.04 container, so a newer build host can no longer leak a `libstdc++.so.6` that requires `GLIBC_2.38` into the bundle.

✅ **Verification**

- Adds **3** offline regression tests: MoveMax / MoveMin targets must fit the window from an uncalibrated start, and the window must match the previous logic when the start is already inside the hardware limits. The old implementation fails them with the same values as the real-robot log.
- All **54** main-repository and **5** documentation/example safe tests pass (offline config, mocked network, no hardware communication).
- The build script checks that the bundled `libstdc++.so.6` / `libgcc_s.so.1` do not require glibc newer than 2.35.

---

### 4.4.93

> ⚠️ Release class: **internal build (blaze channel), not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at publication time remains 4.4.78, still under long-term support.

> 📅 2026-12-01 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **`fourier-grx update` completes deployment in one command**

- On an interactive terminal, a successful `dpkg` install now continues into the deployment layer: it backs up `~/fourier-grx`, unpacks the new version, runs environment setup, and silently reuses the existing configuration from `~/fourier-grx-bak`. Running `fourier-grx install` separately is no longer required.
- `FOURIER_GRX_NO_AUTO_INSTALL=1` explicitly disables automatic deployment; non-interactive terminals (CI / scripts) automatically keep the original two-step flow, installing only the package and printing the follow-up command.
- The deployment layer is now a single shared implementation, leaving `fourier-grx install` behavior unchanged; `config.sh` gains `--auto`, which skips configuration prompts and does not enter an interactive shell during automatic deployment.
- During automatic deployment the `dpkg` postinst no longer prints the "run install" reminder.

✅ **Verification**

- Adds **5** regression tests covering script safety, the auto-deploy switch, TTY detection and config reuse. All **51** main-repository and **5** documentation/example safe tests pass (offline config and mocked networking; no hardware communication).

---

### 4.4.92

> ⚠️ Release type: **internal blaze build, not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at the time was 4.4.78, which remains long-term supported.

> 📅 2026-11-30 &nbsp;·&nbsp; Platform: `linux/arm64`

🐛 **Socket auto-discovery fixes**

- The server no longer advertises the hostname-resolved `127.0.1.1`. It sends one discovery packet per non-loopback IPv4 interface to that subnet's broadcast address, carrying the real interface address.
- The client prefers the UDP datagram source address, checks the payload only when the source is unavailable, and rejects every `127.*` candidate. A remote host can no longer mistake the controller for itself.
- Broadcast failures still sleep for the configured interval instead of spinning. With no usable interface, the warning is logged once per state transition.

🔧 **Unused backend removal**

- Removes the ZMQ sync client, server and test entry, none of which was used by shipped configurations. `communication.type` now supports `socket` / `zenoh`; unknown values still follow the Zenoh default. Config comments and Chinese/English communication docs are synchronized.

✅ **Verification**

- Adds tests for per-interface broadcast targets, client source-address preference, loopback rejection, failure pacing and warning deduplication.
- All **46** main-repository safe tests pass, along with all **5** documentation/example tests. They use offline config and mocked networking, with no hardware communication or real discovery broadcasts.

---

### 4.4.91

> ⚠️ Release type: **internal blaze build, not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at the time was 4.4.78, which remains long-term supported.

> 📅 2026-11-29 &nbsp;·&nbsp; Platform: `linux/arm64`

🐛 **Calibration failure and write safety**

- Border-detection/return timeouts and non-finite measurements/commands now enter explicit failure instead of proceeding to SetHome. Standalone BorderAndReturn requests ServoOff after failure; AutoCalibrate performs ServoOff and returns to IDLE without setting the finish flag.
- SetHome validates every sample and the average, plus the return value and exceptions of each home, direction and offset write. A failed write aborts without commit. Rollback proceeds item by item, so one persistent joint failure does not prevent restoration of the others.
- Automatic/manual calibration explicitly reset component stages and sample accumulators at transitions, preventing repeated commands or re-entry from reusing stale state.

🐛 **Control, testing and runtime fixes**

- The FSM validates invalid/unregistered TIDs, resolves deferred component commands and synchronizes task state, avoiding invalid commands or unintended component resets.
- Publishes task/actuator-enable, self-check and target-current telemetry. The CLI exits explicitly after normal cleanup so residual non-daemon helper threads cannot block shutdown.
- Sine-wave and rotary test tasks widen position protection with their trajectories. Default rotary sine amplitude is 0.2 rad; the prismatic test sweeps downward from the current pose with 0.005 m amplitude instead of driving upward into the limit.
- In `fourier-core`, `use_virtual_user` is no longer incorrectly mapped from `use_virtual_panel`. Internal bulk sync no longer leaks the external-host heartbeat, and ZMQ publishing now uses write fields.

📚 **Development entry and example documentation**

- Adds an M4LT2 source-development config and `scripts/run_dev.sh`; SDK configs now carry model-specific control periods and virtual panel/user switches.
- Examples now cover IDLE switching, stop/pause clearing, stopping and heartbeat semantics. The Developer move example exits on completion, and the SetHome example documents the actual unregistered-TID log.
- Both safe suites pass **39 tests** and **5 tests** respectively, using offline config, mocked networking and no real calibration/hardware writes. Tests run in a temporary working directory, and generated configs/credentials are removed afterwards.

---

### 4.4.90

> ⚠️ Release type: **internal blaze build, not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at the time was 4.4.78, which remains long-term supported.

> 📅 2026-11-27 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **New knee-restricted assist and Planner tasks**

- High-lift DSP: **4308 (PD) / 4309 (dt)** combine the high-lift and assist behavior of 4136 / 4137 with a shared knee floor; Planners are **4508 / 4509**. High-lift assist without the additional restriction gains Planners **4411 / 4412**.
- Harmonic fitting: **4310 (PD) / 4311 (dt)** add virtual-user knee floors to 4132 / 4133. The stricter of the coefficient-table restriction and additional user restriction wins; Planners are **4510 / 4511**.
- All Planners generate and report references without driving joints. Zenoh/P1/T1/T2 registration counts are now **61 / 75 / 75 / 76**.

🐛 **Safer calibration defaults**

- Prismatic MoveMax / MoveMin and rotary border detection now use **a copy of the current measured position** as the default PD target before a stage-specific output exists, avoiding a jump toward zero from a nonzero initial posture.

📚 **Documentation corrections**

- Corrected generator mappings: normal forward PD/dt assist defaults to DSP, while in-place assist retains VHIP. Documented assist-ratio default 0.0 and the separate `None` fallback to 1.0.
- Updated high-lift Beta windows, normalized smoothing, actual-height solving and knee-restriction behavior. Removed fixed 20 ms assumptions, corrected harmonic default cadence level 3, per-model control periods and the Planner lightweight activation path.
- Added the passive harmonic entry (4131) and four assist pages to the knee-restriction group, distinguishing coefficient-table and additional virtual-user restrictions. Reordered new pages to `nav_order` 4.291–4.296 so they are no longer filtered out of the sidebar.

✅ **Verification**

- All new TIDs, model types, multiple-inheritance routing and Planner compute-only paths pass. Additional harmonic restriction, regeneration after parameter changes and unchanged normal-harmonic regression checks pass.
- High-lift PD/dt assist produces finite outputs and preserves both knee floors at 0.35 rad, with actual lift around 10 cm. All three calibration models return the measured position as an independent initial-target copy.

---

### 4.4.89

> ⚠️ Release type: **internal blaze build, not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at the time was 4.4.78, which remains long-term supported.

> 📅 2026-11-27 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **New knee-restricted high-lift and Planner tasks**

- Executing task **4307** combines the high-lift DSP trajectory and panel parameters of 4134 with the knee-restricted task's user leg lengths, left/right restrictions and base-height calculation. The larger restriction becomes a shared minimum knee angle for both legs; `param_6` has no effect.
- Planners **4410 / 4507** preview normal and knee-restricted high-lift trajectories respectively. Panel and user-input mappings match the executing tasks; they generate and report references without driving the joints.
- The knee-angle floor is restored after high-lift IK, binomial base smoothing and Gaussian smoothing, preventing post-processing from violating the restriction.

✅ **Verification**

- Task registration, TIDs, model types, multiple-inheritance routing and Planner compute-only paths pass on P1/T1/T2/Zenoh. P1/T1/T2 registration counts are **65 / 65 / 66**.
- Outputs are finite and final knee angles respect the floor at 200/100/50 Hz with restrictions of 0/0.2/0.35/0.6/1.0 rad. Actual lift is about 10 cm in the regular 0/0.2/0.35 rad cases. With larger knee angles, the base DSP trajectory may already exceed 10 cm; lift-only solving retains that trajectory and reports that the target was not reached.

---

### 4.4.88

> ⚠️ Release type: **internal blaze build, not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at the time was 4.4.78, which remains long-term supported.

> 📅 2026-11-26 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **High lift now solves for final actual height**

- The default `lift_height_mode="actual"` makes `lift_peak_height` the **final actual ground-clearance target**, defaulting to **10 cm** rather than merely the raw target passed to IK.
- A bisection solver finds the raw lift target needed to bring the steady-state peak after binomial and Gaussian smoothing within ±5 mm of the goal. Generation checks at 50/200 Hz and 0.25–1.0 m/s all reach 10 cm.
- Gaussian smoothing defaults to `sigma = 0.08 × T_step`, while binomial base smoothing defaults to `0.10 × T_step`, so smoothing strength no longer drifts with walking speed. Absolute times can still be supplied explicitly.

🔧 **Angular acceleration becomes a diagnostic**

- Actual mode has no acceleration limit by default; `lift_acc_effective_deg` is now an output diagnostic. An optional `lift_acc_limit` provides a hard cap. If the base DSP trajectory already exceeds it, the height solution is retained and `lift_acc_cap_met=False` is reported.
- `lift_height_reached` reports whether the actual peak is within tolerance, while `lift_raw_target` and `lift_smooth_sigma` expose the solved values.
- `lift_height_mode="peak"` retains the original raw-IK-target semantics and default 500 deg/s² cap for backwards-compatible behaviour.

🛠️ **New fixed-cap vs automatic-solve comparison animation**

- `dsp_high_lift_manual_vs_auto_animation.py` compares fixed acceleration caps with automatic height solving, showing raw targets, actual peaks, sigma and acceleration diagnostics at different speeds.

---

### 4.4.87

> ⚠️ Release type: **internal blaze build, not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at the time was 4.4.78, which remains long-term supported.

> 📅 2026-11-26 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **New high-lift DSP assist tasks 4136 / 4137**

- **4136 adjusts PD**, interpolating between buttery and soft only at startup. **4137 adjusts dt**, mapping assist ratio to 0.5–1.0× playback speed with automatic-assist support. Both use the same high-lift DSP trajectory as 4134.
- `param_3` sets the lift target and `param_4` sets assist ratio; `param_6/7/8` retain the 4134 semantics. Both register on P1/T1/T2/Zenoh, bringing task counts to **62 / 62 / 63**.

🔧 **Smoother high-lift trajectories**

- Adds a Beta lift window with default `lift_shape=4.0`; the original smootherstep remains available with `lift_shape=0`. The default peak phase moves from 0.34 to **0.42**, separating foot-lift peaks from joint-velocity zero crossings.
- After the existing binomial smoothing, a Gaussian-sigma search in seconds now limits joint angular acceleration to **500 deg/s²** by default, using a consistent physical time scale at 50 and 200 Hz. `lift_acc_limit=0` disables the limit.
- The final default lift target is **15 cm**. Actual peaks depend on joint reachability and acceleration limits—about **9.8 / 10.0 cm** in the 50 / 200 Hz generation checks, so the target is not a measured lift height.
- Adds a DSP vs DSP high-lift comparison animation with skeletons, actual ground clearance, target windows and joint angular velocities.

---

### 4.4.86

> ⚠️ Release type: **internal blaze build, not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at the time was 4.4.78, which remains long-term supported.

> 📅 2026-11-23 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Rehab gains assist and reserved reporting fields**

- `assist_ratio` reports the effective assist ratio of the active task: the clamped host command in manual mode, or the controller's current torque-adjusted value in DT automatic mode. It is cleared on task exit and is not a measure of patient active effort.
- Adds `active_ratio`, but **its calculation is not implemented and it remains 0, so it must not be used to assess patient participation**. The planned definition is accumulated active-effort time divided by valid training time, not a torque or mechanical-work contribution. It is also cleared on task exit.

🔧 **Non-harmonic assist forward walking now defaults to DSP**

- Assist forward walking with PD adjustment (4116) and dt adjustment (4118) changes its default gait generator from VHIP to DSP, matching normal forward walking. Knee-restriction assist tasks inherit the same default.
- Harmonic tasks, calls that explicitly select a generator and PD-tier semantics are unchanged.

🛠️ **New assist experiment and analysis tooling**

- Adds PD/DT and DSP/Harmonic parameter-matrix capture and analysis scripts for automatic assist changes, cadence, torque, tracking error, cycle smoothness and kinematic active-ratio feasibility.
- Fixes the recorder's stale passive harmonic TID 4113 to the correct **4131**, preventing accidental use of the PD_FF variant.
- Large raw telemetry directories are excluded as local artifacts rather than committed to Git history; analysis scripts and selected comparison plots are included.

---

### 4.4.85

> ⚠️ Release type: **internal blaze build, not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at the time was 4.4.78, which remains long-term supported.

> 📅 2026-11-20 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **New high-lift DSP forward-walk tasks 4134 / 4135**

- 4134 re-solves swing-leg hip / knee angles for a target ground clearance over the normal DSP trajectory; 4135 is its PD + velocity-feedforward variant. Both support P1/T1/T2.
- Panel `param_3` sets the compensated target lift peak in **cm**, defaulting to 10 cm and clipped to 5–25 cm. `param_7` remains the original pre-compensation DSP foot lift, a different semantic.
- Lift parameters are included in the generation signature, so changes before start trigger regeneration; they do not switch the active trajectory mid-walk. Task documentation and Harmonic / DSP / DSP+lift offline comparison tooling are included.
- Velocity fields on P1/T1 remain limited by FSA v2 fast. PD_FF reference compensation is visualization-only and does not modify actual joint targets.

🔧 **Medium → rock PD ramp after standing settles**

- Standing and knee-restriction standing hold their target posture after settling and linearly ramp Kp/Kd to rock over **1.0 s**. On every model, rock is kp `[5000,2500,5000,2500]` / kd `[120,60,120,60]`.
- `motion_ratio` remains capped at **99.9%** during the ramp; 100% and task completion, including `flag_task_finish`, are reported only after rock is reached.
- This is a significant stiffness behaviour change. After upgrading, first check standing impact, vibration and torque protection without a load before loaded testing.

🔧 **Gait PD outputs now use one decimal place**

- Load-driven climbing, assist PD interpolation and the standing rock ramp now consistently use `round(..., 1)`. The minimum nonzero climbing increment changes from 0.01 to 0.1; the tail still reaches hard exactly without overshoot.
- Verified the complete standing state machine on P1/T1/T2, load-driven climbing and assist interpolation on P1/T1, and registration / trajectory generation for 4134/4135. Task counts are now **60 / 60 / 61**.

---

### 4.4.84

> ⚠️ Release type: **internal blaze build, not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at the time was 4.4.78, which remains long-term supported.

> 📅 2026-11-17 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Visual timing compensation for PD_FF gait references on P1/T1**

- Adds the robot parameter `algo_gait_ff_replica_time`: **0.10 s** on P1/T1 and **0** on T2. Only PD_FF tasks set the compensation marker through their mixin on activation; at 100 Hz the total compensation on P1/T1 moves from 0.06 s to 0.16 s, while T2 is unchanged.
- Normal gait tasks, POSITION_FF and Planner tasks do not enable this compensation. Only the host-side reference curve selected by `_update_reference_trajectory_buffer()` changes, improving visual time alignment. **Actual joint position, velocity and effort targets are not modified**, and neither PD tiers nor protection thresholds change.
- The baseline is captured on first activation so repeated task entry cannot accumulate compensation. T2 PD FF tasks now have separate implementations for future model-specific tuning, with no TID, registration-count or runtime-semantics change.

🛠️ **New gait development and comparison tools**

- Adds `AlgorithmGaitGeneratorDSPHighLift`, which re-solves swing-leg IK for a target ground clearance on top of the original DSP output and applies zero-phase smoothing. It is currently a development/comparison tool only, is not registered as a robot task and does not affect existing motion control.
- `harmonic_dsp_gait_compare_animation.py` can now compare Harmonic / DSP / DSP+lift side by side, with adjustable lift peak, phase and smoothing time.
- HighLift generation passed in the default development scenario, producing an actual lift peak of about 0.149 m and finite position and velocity outputs.

---

### 4.4.82

> ⚠️ Release type: **internal blaze build, not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at the time was 4.4.78, which remains long-term supported.

> 📅 2026-11-16 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Retuned target stride periods for the six harmonic-walk cadence levels**

- Target stride times for levels 1–6 change from approximately `5.25 / 4.83 / 3.98 / 3.34 / 2.85 / 2.45 s` to **`5.25 / 5.00 / 4.50 / 4.00 / 3.50 / 3.00 s`**. The fastest level is slowed from 2.45 s to 3.0 s, and the default level 3 now targets 4.5 s.
- At 50 Hz, the quantised actual stride times are `5.24 / 5.00 / 4.50 / 4.00 / 3.50 / 3.00 s`, corresponding to about `22.9 / 24.0 / 26.7 / 30.0 / 34.3 / 40.0 steps/min`. At 100 / 200 Hz every target, including 5.25 s at level 1, lands on a whole frame.
- This applies to harmonic forward walk 4131, its feedforward variants, assist variants 4132 / 4133 and planners 4407–4409. Panel level numbers and the default level are unchanged.
- Only playback timing changes: Fourier coefficients, joint-curve shapes, PD tiers and protection thresholds are untouched. Cadence changes still trigger regeneration through the existing signature cache.

✅ **Verification**

- Frame counts, actual periods and cadence were checked at every level under 50 / 100 / 200 Hz control periods, all matching the intended quantisation.
- The real control model confirmed that switching level 3 to 6 regenerates a 3.0 s trajectory while an unchanged level reuses the cache; task registration remains 58 / 58 / 59 across the three models.

---

### 4.4.81

> ⚠️ Release type: **internal blaze build, not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at the time was 4.4.78, which remains long-term supported.

> 📅 2026-11-13 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **New harmonic assist forward-walk planners 4408 / 4409**

- **4408** is the plan-only counterpart of 4132 PD assist, and **4409** corresponds to 4133 cadence assist. Panel `param_1`–`param_4` match the executing tasks; 4409 also supports the `switch_1` automatic-assist preview.
- Both planners register on M4LP1 / M4LT1 / M4LT2 / M4LZenoh. They generate and report reference trajectories, cadence and harmonic gait levels without sending PD or position targets to the robot.
- The Planner page and dynalink `gait_*` field descriptions now cover 4408 / 4409.

🐛 **Fixed missing buffer initialization on Planner activation**

- The Planner non-enabling activation path did not initialize buffers, so the first execution could access the nonexistent `robot_joint_target_position` during position-protection updates and raise `AttributeError`.
- Activation now initializes input / output buffers, resets the torque-protection counter and applies robot-specific parameters. It still does not enter the normal task activation path that re-enables actuators.
- Simulated runs of 4408 / 4409 verified activation, trajectory generation, reporting and exit cleanup, with zero joint-target writes throughout.

🐛 **Fixed the model-specific registration path of 4132 / 4133**

- The two harmonic assist executing tasks introduced in 4.4.79 called model-parameter hooks absent from their inheritance chain, which could raise `AttributeError` during registration. They now set the load-detection threshold directly from the actual model (P1 = 50 J, T1/T2 = 30 J).
- Both tasks have `flag_load_detection=False`, so this threshold does not participate in runtime control; their trajectories and assist algorithms are unchanged.

---

### 4.4.80

> ⚠️ Release type: **internal blaze build, not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at the time was 4.4.78, which remains long-term supported.

> 📅 2026-11-13 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Less repeated work and log spam in the control loop**

- Forward walking, mark-time and harmonic gait models now cache generated trajectories. The first `STAGE_INIT` still forces generation; while waiting to start in `STAGE_START`, the trajectory is rebuilt only when a parameter that actually feeds generation changes, rather than on every control cycle.
- Motion progress in forward walking, mark-time and sine-wave tasks is logged in 1% steps. Standing logs its damping countdown in 0.1 s steps and deduplicates settle progress and state. Harmonic tasks no longer resend and log an unchanged cadence level.
- These changes do not alter trajectory contents, PD tiers, protection thresholds or motion-state transition conditions.

🛠️ **Complete state cleanup on task switches and exit**

- POSITION_FF tasks restore the position- and velocity-loop PID values saved on entry; tasks with velocity feedforward clear target velocity on exit so it cannot leak into the next task.
- Transient actuator commands (SERVO_ON / SERVO_OFF / SET_HOME / CLEAR_FAULT and similar) clear their transient control mode when a task aborts or exits. Subset tasks such as single-leg calibration touch only their own actuators.
- Normal and Planner tasks now consistently reset reference trajectories, motion progress, cadence, task start / pause flags and gait-level echoes on exit. `flag_task_finish` survives Idle and is cleared when the next non-Idle task activates.

✅ **Calibration components now follow their full lifecycle**

- Automatic and manual calibration component switches run the old component's `on_deactivate` followed by the new component's `on_activate`; switching no longer merely replaces the component key and leaves the previous component's state behind.
- Activating the software home-setting component no longer re-enables actuators that were powered off. It backs up software home, application direction and offset on entry, rolls them back if calibration exits unfinished, and keeps them after a complete commit.

🔧 **Updater downloads now tolerate slow networks**

- Includes the `fourier-grx update` download fix landed after 4.4.79: `curl -C -` resume, up to 5 retries and a 600 s limit per attempt. Integrity is still verified against the release index sha256 before installation.

---

### 4.4.79

> ⚠️ Release type: **internal blaze build, not an official release** &nbsp;·&nbsp; Support: **Active**. The latest official release at the time was 4.4.78, which remains long-term supported.

> 📅 2026-11-13 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **New harmonic-coefficient assist forward-walk tasks 4132 (PD adjust) / 4133 (cadence adjust)**

- Gait source is identical to [4131 harmonic forward walk](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic): playback of the Fourier-coefficient trajectory from the fourier-m4 x4 master table — curve shape set by the amplitude / knee-restriction levels, cadence set by the cadence level.
- **4132 PD adjust**: assist semantics as in [4116](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_pd) — the assist ratio interpolates PD gains between buttery and soft, applied once when the task starts; load detection and automatic PD climbing are disabled.
- **4133 cadence adjust**: assist semantics as in [4118](/fourier-grx-M4/docs/en/tasks/forward_walk_assist_adjust_dt) — the assist ratio maps to playback speed play_speed (0.5–1.0×), can auto-adjust against "actuator torque vs Pinocchio gravity compensation"; PD stays at the medium tier throughout.
- The three panel levels (amplitude / knee restriction / cadence) keep the 4131 semantics; the assist ratio moves to `param_4` (`param_3` is taken by cadence). 4133 can also enable auto assist adjustment with `switch_1`.
- Two task pages added — [PD adjust](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_pd) and [cadence adjust](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_dt); the [task table](/fourier-grx-M4/docs/en/tasks) and the 4131 page are updated; the dynalink `gait_*` fields now cover 4132 / 4133.

Everything else is unchanged from v4.4.78 — no motion-control, protection-threshold or calibration-flow changes.

---

### 4.4.78

> ✅ Release type: **official release** &nbsp;·&nbsp; Support: **long-term support**. This version first shipped as a `blaze` internal build and was rebuilt with `CHANNEL=stable` on the same day after being recognised as official, overwriting the artifact of the same name.

> 📅 2026-11-04 &nbsp;·&nbsp; Platform: `linux/arm64`

📦 **Package identity (after the re-release)**

- Current artifact: `X-Commit` `ea95ec2c04ba-clean`, `X-Release-Class` `stable`, `X-Build-Time` `2026-11-04T08:26:34Z`, sha256 `8acc34f192e58358b249875e4191fcd9ac57d4be33daa62830803c200711a91b`.
- Superseded first artifact: `X-Commit` `1127cfbbd4fa-clean`, `X-Release-Class` `beta`, sha256 `d9e16897b4ad2bc680e5c1e9594873a0a8076d52c156fddf0ce263dfa350bcde`. `fourier-grx update` verifies downloads against the checksum now in the index, so machines holding the older package pick up the rebuilt one when they move to this version number.
- The two builds differ only in `release/channels.json` and `scripts/release_meta.py`, neither of which is packaged (`run.spec` collects `src/`, `fourier-core/`, `release/run.py` and `scripts/rthooks/` only), so motion-control behaviour is unchanged.

✨ **`fourier-grx version` now reports provenance**

- Besides the version number it prints `branch` / `variant` / `release` (release class, with a bilingual explanation) / `commit` / `built`, so one command on a field machine pins the exact commit and delivery channel.
- Only packages built from 4.4.77 onwards carry these fields; on older packages the command prints a note saying so instead of empty values.
- When fourier-grx is not installed via dpkg the command errors out with a non-zero status, like the other subcommands, instead of printing an empty `version:` line.

🔧 **Release and build**

- `make upload_cos` now refuses to run when the object already exists on COS: `coscmd` asks for interactive confirmation before overwriting, which hangs scripts and CI. Re-publishing the same version takes an explicit `ALLOW_OVERWRITE=1`.
- After uploading and verifying the remote, the release script automatically runs the documentation site's table generator, so the version tables on both release pages are no longer maintained by hand (rows are only ever added; delisted historical rows are preserved).

Everything else is unchanged from v4.4.77 — no motion control, protection threshold or calibration changes in this build.

---

### 4.4.77

> ⚠️ Release type: **internal blaze build, not an official release** &nbsp;·&nbsp; Support: **no longer supported**. The latest official release at the time was 4.4.72, which remains long-term supported.

> 📅 2026-11-04 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **`fourier-grx update` now reads the release index**

- One request lists every later version of the machine variant, each entry labelled with its release type (**official** / internal build / pre-release). The old "current version + 20 patch numbers" window is gone: measured on a device pinned to 4.4.53, the old client could never see anything beyond 4.4.73.
- After downloading, the package is verified against the `sha256` recorded in the index before `dpkg -i` runs; a mismatch aborts the installation. `fourier-grx update <version>` verifies the same way.
- If the index cannot be fetched (offline, older server) the client falls back to the previous version-by-version probing, behaving exactly as before.
- A check now costs one GET (~0.5 s) instead of 26 HEAD requests (~5.7 s), measured on a 4.4.53 device.

✨ **Packages now carry their own identity**

- The deb metadata gains `X-Release-Class` (`stable` / `beta` / `prerelease`), `X-Commit` (12-character commit, with a `-dirty` suffix when the working tree was not clean) and `X-Build-Time`. Any device can be traced back to an exact commit, and official releases are told apart from internal builds by the package itself rather than by a table in the documentation.

🔧 **Build and release pipeline**

- Every build now ends with an automatic artifact check: required control fields present, version identical across source / lockfile / installed metadata, and the version string embedded in the binary correct. A failing artifact never reaches the upload step.
- Releases go through a single script in the repository (version bump → build → verify → upload → tag → push); any failing step rolls back the local commit and tag, so a "version bumped but no package" state cannot be left behind.

Everything else is unchanged from v4.4.76 — no motion control, protection threshold or calibration changes in this build.

---

### 4.4.76

> ⚠️ Release type: **internal blaze build, not an official release** &nbsp;·&nbsp; Support: **no longer supported**. The latest official release at the time was 4.4.72, which remains long-term supported.

> 📅 2026-11-03 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **The standing arrival check now waits for the robot to settle**

- Standing and knee-restriction standing used to move to the hold stage as soon as the interpolation timer expired (0.2 s warm-up + 5.0 s ramp). Finishing the timer only means the *commanded* target reached the standing posture — the measured position still lags it by a dynamic error, and switching at that instant discards the support torque tied to that error, which reads as a twitch.
- A settle confirmation is added on top of the timer: after the target is pinned, the position must stay within **0.01 rad** of where it was at the start of the window **and** every rotary joint must stay below **0.05 rad/s**, for 0.2 s in a row. Any renewed movement restarts the window. The test uses *position change within the window* rather than *error against the standing posture*, because under load the PD steady-state error `tau / kp` is never zero and the latter could never be satisfied.
- The wait is capped at **2.5 s**, after which the task proceeds and logs a warning with the position change and peak velocity, so it can never hang.
- Until the robot is settled, `motion_ratio` is capped at 99.9% and `flag_task_finish` is delayed along with the stage, so a host no longer sees "standing complete" early.
- Setting `flag_settle_check = False`, or running without position feedback, falls back to the previous time-only behaviour.
- Both conditions are needed: velocity alone is fooled by the slow ramp itself (3–5° over 5 s is about 0.01–0.02 rad/s, already under the 0.05 rad/s velocity gate), while a position window alone would miss in-place oscillation with zero net displacement — which is why the check only starts after the ramp ends.

✨ **Faster hand-off into the gait start position**

- The transition from the current posture into the gait start position is halved from 5.0 s to 2.5 s for forward walking and mark time, making the entry into the gait tighter. The parameter is defined in seconds and converted through `control_period`, so the real duration is identical on 50 / 100 / 200 Hz models.
- Variants that share the control model are affected as well: knee restriction, assist (adjust-PD / adjust-dt), the feedforward versions (POSITION_FF / PD_FF) and the harmonic-coefficient walk.

Everything else is unchanged from v4.4.75.

---

### 4.4.75

> ⚠️ Release type: **internal blaze build, not an official release** &nbsp;·&nbsp; Support: **no longer supported**. The latest official release at the time was 4.4.72, which remains long-term supported.

> 📅 2026-11-03 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **A 0.1 s debounce is added to the task-level torque protection**

- Standing, forward walking, mark time, the knee-restriction variants and the harmonic-coefficient walk used to trip on the first over-limit reading: one control cycle above the "torque protection limit" was enough to pause motion, set the over-torque flag and switch to the idle task, so momentary spikes such as a heel strike could end a perfectly good task.
- Protection now requires the limit to be exceeded **continuously** for `torque_protection_debounce_period` (0.1 s); a single cycle back at or below the limit resets the counter. The number of cycles is derived from `control_period`, so the wall-clock window is the same on every model: 5 cycles at 50 Hz, 10 at 100 Hz, 20 at 200 Hz — 100 ms either way.
- The counter is cleared on every task activation and while protection is disabled or no limit was sent, so nothing carries over between tasks.
- 0.1 s matches `joint_protection_debounce_period` on the robot side, so the task-level and actuator-level protections now share one timing convention.
- Everything after the trip is unchanged from v4.4.74: motion pauses, `flag_robot_torque_protection` is set and stays latched until the host writes `clear_flag_robot_torque_protection`, the task switches to `TASK_IDLE`, and the warning log states the confirmation window.
- The hard safety net is untouched: the actuator overload protection driven by `joint_protect_effort` remains a separate channel with its own thresholds and behaviour.

Everything else is unchanged from v4.4.74.

---

### 4.4.74

> ⚠️ Release type: **internal blaze build, not an official release** &nbsp;·&nbsp; Support: **no longer supported**. The latest official release at the time was 4.4.72, which remains long-term supported.

> 📅 2026-11-03 &nbsp;·&nbsp; Platform: `linux/arm64`

🐛 **The over-torque protection flag is now latched**

- The `flag_robot_torque_protection` flag set by torque protection used to be cleared on task exit (in `function_on_deactivate()` of stand, forward walk, mark time and their variants). Because the same cycle also switches to the idle task, the flag existed for a single control cycle and a 50 Hz host polling loop could miss the event entirely.
- That automatic clearance is removed: the flag now stays set until the host writes `clear_flag_robot_torque_protection` on `robot/client` (write 1 to request the clear; the server resets that request bit itself).
- The over-torque flag now matches the latching behaviour of `flag_robot_over_load`, `flag_robot_velocity_protection`, and `flag_robot_position_protection`.
- The protection action is unchanged: on over-torque the robot still pauses movement and switches to the idle task (`TASK_IDLE`). The log line moves from info to warning and states that the host must clear the flag. See [User API · Robot state](/fourier-grx-M4/docs/en/reference/user#robotserver-interface-protocol-state-information).

🔧 **The stand task reuses the base-class torque check**

- The stand task carried an inline copy of the torque check that duplicated `_check_torque_protection()` in the base class; it now calls the base implementation so latching semantics live in one place. The condition and the resulting action are identical.

Everything else is unchanged from v4.4.73.

---

### 4.4.73

> ⚠️ Release type: **internal blaze build, not an official release** &nbsp;·&nbsp; Support: **no longer supported**. The latest official release at the time was 4.4.72, which remains long-term supported.

> 📅 2026-11-02 &nbsp;·&nbsp; Platform: `linux/arm64`

🐛 **Stale velocity and effort commands are cleared between tasks**

- When M4L rotary and prismatic tasks dispatch PD or position targets, they now explicitly write zero as the actuator velocity and effort targets, preventing feedforward values left by the previous task from taking effect after a task switch.
- Coverage includes standing, knee-restriction standing, forward walking, marching, assist (adjust-PD / adjust-dt), joint tests, border-and-return, prismatic movement, and the M4LT2 emergency-stop high-damping task.
- The high-damping task previously cleared these commands only on its `function_standalone()` path; the `function_component()` path could still inherit stale values. Both paths are now aligned.

🔧 **Feedforward behaviour is unchanged**

- PD and POSITION feedforward variants run the normal task output first, then the feedforward mixin writes the differentiated velocity feedforward, so the new zeroing does not overwrite valid feedforward.
- Velocity feedforward continues to be clamped to the model-specific protection velocity, and effort feedforward remains zero.

Everything else is identical to v4.4.72.

---

### 4.4.72

> ✅ Release type: **official release** &nbsp;·&nbsp; Support: **long-term supported**.

> 📅 2026-10-29 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Standing and knee-restriction standing switch to the medium PD tier**

| Model | v4.4.71 kp | v4.4.71 kd | v4.4.72 kp | v4.4.72 kd |
|-------|------------|------------|------------|------------|
| M4LP1 | `[250×4]` | `[25×4]` | **`[350×4]`** | `[25×4]` |
| M4LT1 / M4LT2 | `[350×4]` | `[35,25,35,25]` | **`[500×4]`** | **`[30×4]`** |

- Every task activation now reapplies the model-specific medium tier after the generic baseline mapping; knee-restriction standing shares the same algorithm and inherits the change.
- The 0.2 s pure-damping warm-up (kp = 0) and approximately 5 s interpolation to the standing posture are unchanged; the medium tier above is restored after warm-up.
- Other tasks keep their existing baseline or explicitly selected tiers, and neither the baseline nor hard tier values changed.

🔧 **M4LP1 medium-tier damping unified**

- kd changes from `[30,25,30,25]` to **`[25×4]`**: hip damping drops from 30 to 25 on both sides while knee damping stays at 25; kp remains `[350×4]`.
- Besides standing and knee-restriction standing, the forward-walk and mark-time adjust-dt assist tasks and their knee-restriction variants use this tier and inherit the change.

> ⚠️ **Behaviour change**: kp is higher while holding the standing posture, giving stronger position constraint than in the previous release; on T1/T2, hip kd also changes from 35 to 30 and knee kd from 25 to 30. For the first on-robot check after upgrading, inspect standing impacts and vibration without a passenger before proceeding to loaded tests.

Everything else is identical to v4.4.71.

---

### 4.4.71

> 📅 2026-10-28 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **The v4.4.70 tuning is reverted** (values return to v4.4.69)

| Item | v4.4.70 | v4.4.71 |
|------|---------|---------|
| hard tier kp (T1/T2) | `[1500×4]` | **`[1000×4]`** |
| hard tier kd (T1/T2) | `[90×4]` | **`[60×4]`** |
| Gait smoothing filter cutoff | 8.0 Hz | **2.5 Hz** |
| Total delay compensation | 0.03 s | **0.06 s** |
| Load-detection PD ramp floor | 0.1 | **0.01** |

- Damping ratios return to hip ζ=0.63 unloaded / 0.52 loaded and knee ζ=1.12 / 1.04, and the tracking error needed to reach the 140 N·m over-torque protection goes back to about 8°.
- M4LP1 was never affected (hard stays kp 500 / kd 45).
- Apart from the two items below, this release's source matches v4.4.69 (verified file by file against the `v4.4.69` tag).

✨ **Improvements**

- **The emergency-stop high-damping task now logs which trigger fired** (TID 4600, M4LT2 only). Every path previously logged "Emergency stop detected", which could not distinguish button, communication and host causes during field debugging. Reasons are now derived from the flags, joined with " and " when several hold at once, and reported as a manual activation when none does:

  | Cause | Log text |
  |-------|----------|
  | ioboard stop button (comms healthy) | `Emergency stop (ioboard button) detected — switching to high-damping control.` |
  | All-actuator communication timeout (or with the button) | `Emergency stop or all-actuator communication timeout detected — …` |
  | Host heartbeat timeout | `Host heartbeat timeout detected — …` |
  | Button + heartbeat together | `Emergency stop (ioboard button) and Host heartbeat timeout detected — …` |
  | Manual dispatch of 4600 | `High-damping task activated manually.` |

  Because `flag_emergent_stop` is **shared** by the stop button and the all-actuator communication timeout, the two cannot be separated from the flag itself, so when the timeout also holds the message states both rather than guessing a single cause; a missing `flag_all_actuator_timeout` is handled defensively and never raises.

> ⚠️ **Not reverted**
>
> **The keyboard walking default speed stays at 0.5 m/s** (since v4.4.70; the unit is m/s, not a normalized level — `T_step = step_length / walk_velocity`, so cadence is doubled relative to 4.4.69 at the same step length). This already shipped in 4.4.70, and flipping it back would make cadence oscillate between releases. Use the panel or host velocity parameter for a slower pace.

📚 **Documentation fixes**

- 8 stale cycle-count statements corrected: after the seconds-based refactor and M4LT2's move to 200 Hz, phrasings such as "debounced over 5 control cycles", "timed out for ≥ 50 consecutive control cycles" and "sampled for about 1 second (50 control cycles)" only held at 50 Hz (200 cycles on T2 now). They are now stated in seconds with the cycle count derived from the control period, across the protection, emergency-stop high-damping, and automatic / manual calibration pages (4 pages per language).

Everything else is identical to v4.4.69.

---

### 4.4.70

> 📅 2026-10-28 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Changed**

- **hard PD tier retuned again** (M4LT1 / M4LT2; T2 inherits T1): kp `[1000×4]` → `[1500,1500,1500,1500]`, kd `[60×4]` → `[90,90,90,90]`. From the CRBA inertias: hip ζ=0.77 unloaded / 0.64 loaded, knee ζ=1.37 / 1.28 (overdamped); natural frequency 4.11 Hz at the hip, 7.29 Hz at the knee. M4LP1 unchanged — hard stays kp 500 / kd 45.
- **Gait trajectory shaping retuned for 200 Hz** (forward walk and marching in place; the harmonic walk inherits it): smoothing filter cutoff 2.5 → 8.0 Hz, cutting group delay from about 59 ms (T1) / 61 ms (T2) to 15 ms / 17 ms; the total reference-trajectory delay compensation is halved from 0.06 s to 0.03 s accordingly (dominated by the filter's group delay — 3 frames at 100 Hz, 6 at 200 Hz).
- **Load-detection PD ramp floor** raised from 0.01 to 0.1: the body still follows the 2.0 s exponential time constant while the tail now closes in via the floor, so baseline 350 → hard 1500 converges in about 8.7 s (T2) / 10.1 s (T1); the ceiling remains the remaining gap, so no overshoot.
- **Keyboard-initiated walking default speed** 0.25 → 0.5 m/s (see the behaviour change below).

> ⚠️ **Behaviour changes**
>
> - **Keyboard walking speed doubles**: the default `command_walk_velocity` in the keyboard branches of forward walking, assisted forward walking (adjust-PD) and assisted forward walking (adjust-dt) rises from 0.25 to 0.5 m/s, and the knee-restriction, harmonic and feedforward variants inherit it. Since `T_step = step_length / walk_velocity`, step duration halves and cadence doubles at the same step length. The old 0.25 was below the 0.5 default of both gait generators and is now aligned; to get the previous slow pace, set the velocity parameter back via the panel or host.
> - **The hard tier is stiffer**: the tracking error needed to reach the 140 N·m over-torque protection falls from about 8° to about 5.3°, so protection trips sooner under strong resistance. The knee's natural frequency rises to 7.29 Hz, which costs more phase margin from control delay on the still-100 Hz M4LT1 — suspect that first if high-frequency knee buzzing appears.

Everything else is identical to v4.4.69.

---

### 4.4.69

> 📅 2026-10-26 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **New**

- **Sinusoidal-trajectory feedforward variants**: `SIN_WAVE_POSITION_FF` (4124, position loop + velocity feedforward) and `SIN_WAVE_PD_FF` (4110, PD + velocity feedforward). Curve, amplitude/frequency settings and Dynalink reporting are inherited from the original task.
- **Harmonic forward-walk feedforward variants**: `FORWARD_WALK_HARMONIC_POSITION_FF` (4127) and `FORWARD_WALK_HARMONIC_PD_FF` (4113). Gait source and the three panel levels (amplitude / knee-restriction / cadence) are inherited from the harmonic task; the POSITION variant disables load detection and auto-adjust, the PD variant keeps the parent's gains and load-driven PD ramp.
- Both families are registered per robot (P1 / T1 / T2); the harmonic variants' base class is not registered for `M4LZenoh` (the parent task does not exist on the Zenoh robot).
- The feedforward family grows from 4 tasks to 8. Velocity feedforward is always differentiated from the position target actually dispatched, so it matches the filtered/clipped command exactly.
- `sin_wave` promotes its hardcoded `JointControlMode.PD` to a `joint_control_mode` class attribute, which the POSITION variants override with `POSITION`; it also gains empty `_apply_robot_param_m4lp1` / `_apply_robot_param_m4lt1` hooks, aligning its structure with `forward_walk` / `mark_time` for future per-robot divergence.

🐛 **Fixes**

- **Web task misgrouping**: grouping was derived from numeric ranges (`< 4114` basic, `< 4120` assist, `< 4200` calibration). With the regrouping below, all eight feedforward tasks and the four locomotion tasks at 4128–4131 would have appeared under "rotary joint · calibration" in the web UI. Now segmented per block: feedforward (4110–4113, 4124–4127), assist (4114–4119), calibration (4120–4123), basic (4100–4106 and 4128–4131).
- References invalidated by the regrouping were cleaned up: "TID 4113" in the harmonic planner docs became 4131, the harmonic feedforward variants' Zenoh note follows suit, and the reversed `# original …` annotations in the task enum are now explicit `was …` notes explaining how the IDs were reshuffled.

> ⚠️ **Behaviour change: rotary-joint TIDs regrouped (breaking for integrators)**
>
> To group the feedforward variants by control mode, this release reshuffles the rotary-joint block, and **a given TID now maps to a different task**:
>
> | Task | v4.4.68 and earlier | v4.4.69 onwards |
> |------|---------------------|-----------------|
> | Sinusoidal trajectory | 4110 | **4128** |
> | Passive forward walking | 4111 | **4129** |
> | Passive marching in place | 4112 | **4130** |
> | Harmonic-coefficient forward walking | 4113 | **4131** |
> | Forward walking · POSITION + feedforward | 4124 | **4125** |
> | Marching in place · POSITION + feedforward | 4125 | **4126** |
> | Forward walking · PD + feedforward | 4126 | **4111** |
> | Marching in place · PD + feedforward | 4127 | **4112** |
> | The 4 new feedforward variants (sinusoidal / harmonic) | none (new) | 4124 / 4110 / 4127 / 4113 |
>
> - **4111 needs the most care**: after upgrading, a host that still calls 4111 gets "forward walking PD + feedforward" instead of passive forward walking. Use **4129**.
> - Assist (4114–4119), calibration (4120–4123) and the 4100–4106 basic block keep their numbers.
> - The "must stay aligned with m4" note in `TaskMenuM4L` spans the whole rotary-joint section. If the m4 product still uses the old numbering, the two now diverge — confirm with the m4 side before rolling out.
> - Registry verified per robot: each TID maps to exactly one executable task, no enum aliasing; PD variants dispatch in PD mode, POSITION variants in POSITION mode, and the four original tasks remain in PD mode.

Everything else is identical to v4.4.68.

---

### 4.4.68

> 📅 2026-10-26 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **New & changed**

- **M4LT2 control rate raised to 200 Hz**: `control_period` changes from `0.01` (100 Hz) to `0.005` (200 Hz) in the four T2 configs (client / debug / offline / release). M4LT1 stays at 100 Hz and M4LP1 at 50 Hz. The loop delay roughly halves, leaving more phase margin for higher position gains.
- **hard PD tier retuned** (M4LT1 / M4LT2; T2 inherits T1): kp `[800,1000,800,1000]` → `[1000,1000,1000,1000]`, kd `[80,50,80,50]` → `[60,60,60,60]`. From the CRBA inertias: hip ζ=0.63 unloaded / 0.52 loaded, knee ζ=1.12 / 1.04 (overdamped, which suppresses resonance at high stiffness).
- **medium PD tier**: kp `[400,500,400,500]` → `[500,500,500,500]`, kd unchanged at `[30,30,30,30]`; the assist-adjust (adjust_dt) tasks use this tier throughout.
- The total reference-trajectory delay compensation drops from `0.12 s` to `0.06 s` for both the passive forward-walk and mark-time tasks (converted to a frame index from the control period: 12 frames at 200 Hz, 6 at 100 Hz).
- M4LP1 PD tiers unchanged (baseline kp 250 / kd 25, hard kp 500 / kd 45).

🐛 **Fixes**

- **The feedforward tasks' velocity feedforward never ran** (TID 4124 / 4125 / 4126 / 4127): `TaskM4LRotaryJointVelocityFeedforwardMixin` injected `v_ff` only in `function_component`, but these four tasks are scheduled as `STANDALONE` by default, so the feedforward was never called. A `function_standalone` hook is now wired up as well.
- **The joint home-position averaging window** is now defined in seconds (`position_sample_time = 1.0 s`, converted to cycle counts from `control_period`) instead of a fixed 50 cycles. The old form would have shortened the averaging window to 0.5 s / 0.25 s at 100 Hz / 200 Hz, leaving encoder noise under-averaged.
- **Removed ineffective delay-compensation terms**: in `forward_walk` / `mark_time`, `gait_trajectory_total_delay_compensation_index` was first summed from the filter + PD terms and then overwritten wholesale by the seconds-based conversion, so edits to those terms (e.g. `gait_trajectory_pd_control_delay_compensation_index`) had no effect. Only the seconds-based definition remains.
- **fourier-core `f09669e`**: the FSA v3 error-code parser now **filters by severity** — only entries with `err_level ≥ 2` (warning-that-limits-function / error) in the SDK error dictionary are raised as faults to trigger protection; plain warnings (level 1) and informational entries are logged only, and bits undefined in the dictionary (persistent actuator status bits) are not treated as faults by default — set `GL_FSA_UNDEFINED_BIT_AS_FAULT` to `True` for strict mode.
  > ⚠️ This is a behaviour change: versus v4.4.67, a level-1 warning no longer switches the task to IDLE, which reduces nuisance trips; genuine faults and function-limiting warnings still trigger protection.

> ⚠️ **Upgrade notes**
>
> - With the M4LT2 control rate doubled, each control cycle's budget on the single-threaded scheduler drops from 10 ms to 5 ms. `control_check_frequency: true` in the config reports at runtime whether the control / communication rates are met; if you see periodic overruns, check CPU load and actuator link quality before deciding to roll `control_period` back.
> - With hard kp raised to 1000, the position tracking error needed to reach the 140 N·m over-torque protection falls from about 10° to about 8°, so protection is entered more readily under strong external resistance — watch the protection frequency in high-load scenarios.

Everything else is identical to v4.4.67.

---

### 4.4.67

> 📅 2026-10-23 &nbsp;·&nbsp; Platform: `linux/arm64`

🐛 **Fixes** (fourier-core `46854a6`, affects only the M4LT2 FSA v3 chain)

- **The FSA v3 clear-fault interface is now implemented**: `fast_set_clear_fault` was a no-op (it returned success after merely checking the device exists); faults are now cleared via Disable → Enable(NONE), with a warning logged on failure.
- **Fixed the v3 error-code parser returning None unconditionally**: the old implementation never assigned `error_code` after parsing, so v3 actuator error codes never reached the robot layer and the actuator-error protection never triggered. The eight error words are now merged into an integer and returned; decoding + readable logging happen only when the error code changes (no spam at the 500 Hz subscription rate), and the function never raises so the subscription thread is protected.
  > ⚠️ This is a behaviour change: on M4LT2 an actuator fault now switches the task to IDLE (the protection logic works again). M4LP1 / T1 use the v2 protocol and are unaffected.

Everything else is identical to v4.4.66.

---

### 4.4.66

> 📅 2026-10-22 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **New**

- **Medium PD tier**: the assist_adjust_dt Forward Walk / Mark Time tasks now use the **medium tier for the whole task** instead of hard — in the human-led, robot-follows assist scenario the hard tier was too stiff and fought the user. The medium tier is kp `[400,500,400,500]` / kd `[30×4]` on T1/T2 and kp `[350×4]` / kd `[30,25,30,25]` on M4LP1, and it does not ramp with load detection (implemented by overriding `configure_from_robot_param` to re-pin the gains after the baseline mapping — a plain `__init__` assignment would be overwritten by the baseline at task activation).
  > ⚠️ This is a behaviour change: the assist tasks' stiffness drops from hard to medium — the assist feels noticeably softer. All other tasks (stand / passive walk / calibration / etc.) are unaffected.

🔧 **Changes**

- **T1/T2 hard-tier hip kd raised from 50 to 80**: fixes the underdamped hard tier — no-load hip ζ 0.47 → 0.94, loaded 0.77; knee kd stays 50 (ζ=0.93). M4LP1's hard tier is unchanged (500 / 45).

Everything else is identical to v4.4.65 (including the feedforward variants 4124–4127).

---

### 4.4.65

> 📅 2026-10-22 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **New**

- **Feedforward variants of Forward Walk / Mark Time (TID 4124–4127)**: position loop + velocity feedforward (4124 / 4125) and PD + velocity feedforward (4126 / 4127). The velocity feedforward is derived by numerically differentiating the actually-commanded position target and clamped to the protection velocity; the POSITION variants run the actuator position loop with PID values centralised in the robot parameter class (`algo_rotary_position_control_kp` / velocity kp/ki, M4LP1 tuned separately); the PD variants map kd × target velocity to an equivalent feedforward torque. Note: the FSA v2 fast protocol has no velocity field, so the PD feedforward is silently dropped on P1 / T1 and only takes effect on M4LT2 (v3 protocol). Supporting changes: the POSITION chain forwards velocity_ff end to end (fourier-core `ad7f1c0`), POSITION mode now sends the target velocity, and the `velocity_control_ki = 0.0` truthiness check is fixed. The POSITION_FF variants disable load detection (the position loop does not use PD gains). Forward Walk also gains an optional track-deviation statistic (`flag_track_deviation_log`, off by default, counted only during the cyclic-walking stage with a 10 s windowed summary).

🔧 **Changes**

- **Hard tier retuned to kp `[800,1000]` / kd `[40,50]`** (hip / knee): knee ζ=0.93; hip ζ=0.47 (underdamped — as tuned on the real robot, much stiffer loaded support).
  > ⚠️ This is a behaviour change: on T1 / T2 the load-detection ramp endpoint (hard tier) is stiffer; M4LP1's hard tier is unchanged (500 / 45).

Everything else is identical to v4.4.64.

---

### 4.4.64

> 📅 2026-10-21 &nbsp;·&nbsp; Platform: `linux/arm64`

🐛 **Fixes**

- **Zero-displacement guard for the prismatic move_length / move_offset tasks**: with a zero target displacement the motion period is 0, and the old code computed `motion_t / 0.0` in the sweep stage, producing NaN position commands. The task now detects this up front, holds the current position, and completes normally.

🔧 **Changes**

- **Per-cycle command-change clamp of prismatic move_min / move_max relaxed from 0.25 mm to 0.5 mm**: faster PD-error build-up once the joint is pressed against the hard stop, so the torque criterion fires sooner. Note the value is per-cycle: equivalent to 25 mm/s on P1 (50 Hz) and 50 mm/s on T1 / T2 (100 Hz).

Everything else is identical to v4.4.63 (including the physical-unit gait filter / delay-compensation scaling).

---

### 4.4.63

> 📅 2026-10-20 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Changes**

- **The gait-trajectory smoothing filter is defined by its cutoff frequency and scales with the control period**: the hardcoded `alpha = 0.25` becomes a 2.5 Hz cutoff folded through a first-order EMA (`1 − exp(−2π·fc·dt)`; equivalent to 0.2696 at 50 Hz, close to the old value; identical frequency response at 100 Hz), adapting to the T1/T2 100 Hz control rate introduced in 4.4.62.
- **The total delay compensation is defined in physical time and scales with the control period**: the hardcoded −6 frames becomes 0.12 s (still −6 frames at 50 Hz, −12 frames at 100 Hz — same physical delay).

50 Hz models (M4LP1) are essentially unchanged. Everything else is identical to v4.4.62 (100 Hz control rate, hard-tier hip kp 700, and the load-ramp fix included).

---

### 4.4.62

> 📅 2026-10-20 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Changes**

- **M4LT1 / T2 control rate raised from 50 Hz to 100 Hz** (`robot.control_period: 0.02 → 0.01` across the client / debug / offline / release configs; the 400 Hz SDK server configs and the 50 Hz communication loop are unchanged). The required timing adaptations ship in this same version: calibration tasks (prismatic move_min / move_max / move_length / move_offset, rotary border_and_return) now take dt from `control_period` instead of a hardcoded 0.02; protection debounce (overload / velocity / position) changed from a fixed 5 cycles to a 0.1 s confirmation window; the load-detection power filter and PD ramp became 0.19 s / 2.0 s time constants — at 100 Hz all of these behave identically in wall-clock time to 50 Hz.
  > ⚠️ This is a behaviour change: T1 / T2 command updates are twice as fast and smoother; M4LP1 stays at 50 Hz.
- **Hard-tier hip kp raised from 500 to 700** (kd 50 unchanged; no-load hip ζ≈0.63, stiffer loaded support); T1/T2 baseline kd made symmetric `[35,25,35,25]`.

🐛 **Fixes**

- **Load-detection PD ramp rounding stall**: the per-cycle increment went through `numpy.round` to integers, so any increment below 0.5 was rounded back — kp actually froze at ~450 (never reaching the hard tier's 500/700) and kd never moved at all from baseline. The ramp now uses a two-decimal increment with a 0.01 minimum step, climbing all the way to the hard tier exactly (measured: 350 → 700/500 converges in ≈13 s, kd follows to target).

Everything else is identical to v4.4.61 (including its medium-tier baseline for T1/T2).

---

### 4.4.61

> 📅 2026-10-20 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Changes**

- **The M4LT1 / T2 rotary baseline gain becomes a standalone medium tier**: kp `[350×4]`, kd `[35,25,55,25]` (left hip 35 / right hip 55, tuned per leg on real hardware) — rotary tasks no longer start from the hard tier (500), giving a softer, more compliant no-load start-up; the load-detection auto-adjust still ramps toward the hard tier. A new `algo_rotary_pd_medium` tier is declared (not yet referenced by any task mapping).
- **Hard-tier hip kd raised from 45 to 50** (M4LP1 / T1 / T2 alike): no-load hip damping ratio ζ 0.67 → 0.75, further suppressing high-frequency vibration; knee kd stays 30.
  > ⚠️ This is a behaviour change: upgrading from v4.4.60 or earlier, all T1 / T2 rotary tasks (stand / forward walk / mark time / calibration / test) now start at the medium tier (kp 350) instead of hard (kp 500) — the motion feels softer and more compliant. M4LP1 is unaffected (baseline stays `[250×4]`, hard hip kd stays 45).

Everything else is identical to v4.4.60 (including the hip kd 45 vibration fix from 4.4.60 and the prismatic-joint calibration fix from 4.4.59).

---

### 4.4.60

> 📅 2026-10-20 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Changes**

- **Hip-joint hard-tier kd raised from 30 to 45** (M4LP1 / T1 / T2 alike), eliminating the no-load high-frequency vibration. Pinocchio CRBA analysis on the URDF: the hip's effective inertia is 2.25 kg·m² — about 3× the knee's 0.72 kg·m² — so the old kd=30 gave a damping ratio of ζ=0.45 (underdamped, phase margin only 19°); kd=45 brings ζ=0.67 and PM≈41°. The knee keeps kd=30 (ζ=0.79, already adequate). Stall-holding torque is unchanged (kp untouched); encoder-noise amplification and extra heat are negligible (< 1 W during normal walking).
  > ⚠️ This is a behaviour change: on M4LT1 / T2 the rotary baseline gain is a copy of the hard tier, so every rotary task (stand / forward walk / mark time / calibration / test) gets more hip damping and feels steadier. M4LP1 keeps its soft `[250×4]` baseline — only the load-ramp endpoint's hip kd changes from 30 to 45.

Everything else is identical to v4.4.59 (including the prismatic-joint auto-calibration fix and the 25 s velocity-only criterion).

---

### 4.4.59

> 📅 2026-10-20 &nbsp;·&nbsp; Platform: `linux/arm64`

🐛 **Fixes**

- **Prismatic-joint auto calibration not moving the motor** (present since v4.4.49, affecting M4LP1 / T1 / T2): v4.4.49 introduced a task-layer clamp of target positions to the hardware limits to stop gait generators from commanding out of range — the same clamp broke the calibration sweep design of "commanding ±0.2 m past the software limits to press the joint against the mechanical hard stop". The prismatic stroke is only 0.098 m, so once the joint is at/near the limit (typically right after a previous calibration, where it sits exactly at the software zero), the clamped target equals the measured position, the motor never moves, and the velocity-only criterion then falsely reports arrival and zeroes the wrong point. **Machines whose prismatic joints were auto-calibrated on v4.4.49 – v4.4.58 without any visible sweep motion should be recalibrated after upgrading to this version.** See [Prismatic Joint Zero Calibration](/fourier-grx-M4/docs/en/tasks/calibrate_home_prismatic_joint).
- **Position-protection false trigger mid-sweep in the rotary-joint auto calibration** (present since v4.4.49): the protection bounds were initialised as "position at activation ± 0.25 rad", but the sweep's joint travel regularly exceeds that margin, so the robot was flagged out of range and servoed off mid-way. From this version on, calibration sweep tasks (prismatic MoveMin / MoveMax, rotary BorderAndReturn) initialise the bounds as hardware limits ± margin. See [Rotary Joint Auto Calibration](/fourier-grx-M4/docs/en/tasks/rotary_joint_auto_calibrate).

🔧 **Changes**

- MoveMax arrival log text fixed (it previously read "reach min position").
- The calibration sweep progress log now prints in 1% steps instead of once per control cycle (≈6000 → ≈100 lines per sweep).

Everything else is identical to v4.4.58 (including the 25 s velocity-only arrival timer of the prismatic calibration).

---

### 4.4.58

> 📅 2026-10-20 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Changes**

- **The velocity-only arrival timer of the prismatic-joint calibration goes from 5 s to 25 s** (M4LP1 / T1 / T2 alike): in the tail of the 120 s S-curve sweep (r > 0.8295) the reference velocity naturally falls below the 0.001 m/s threshold and stays there for about 20.5 s, so with the old 5 s continuous window a joint that had not yet touched the limit could be falsely declared "arrived" — at the latest around start + 104.5 s, roughly 3.5 mm before the hard stop — shortening the calibrated zero. The 25 s window exceeds that tail and removes the false trigger; the low-torque fallback now fires 25 s after contact instead. The torque + velocity criterion (0.2 s accumulated over qualifying control cycles with ≥ 6 Nm and ≤ 0.001 m/s, without reset when the condition breaks) is unchanged. See [Prismatic Joint Zero Calibration](/fourier-grx-M4/docs/en/tasks/calibrate_home_prismatic_joint).

Everything else is identical to v4.4.57 (Harmonic-Coefficient Forward Walk 4113 / planner 4407, the M4LP1 start-up crash fix, and the rotary-joint PD hard-tier kp flattened to 500).

---

### 4.4.57

> 📅 2026-10-19 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **Added**

- **Harmonic-Coefficient Forward Walk (TID 4113) and its planner (TID 4407)**: replays a periodic joint curve sampled from the pre-stored Fourier harmonic coefficients of the Fourier-GRX main table; the trajectory shape is picked from 4 × 4 = 16 curves along the hip-swing-amplitude × knee-extension-limit axes, while timing is set independently by the cadence level. The planner variant only generates the preview and sends no joint commands. `rehab/server` gained 5 gait-level echo fields, and the planner deactivation clear now covers `rehab.gait_*`. See [Harmonic-Coefficient Forward Walk](/fourier-grx-M4/docs/en/tasks/rotary_joint_forward_walk_harmonic) and [Planner](/fourier-grx-M4/docs/en/tasks/planner). (Shipped through the v4.4.55 prerelease cycle; 4.4.55 / 4.4.56 never got their own official release — this internal blaze build made the feature available.)

🐛 **Fixed**

- **M4LP1 control thread exiting right after start**: the joint-protection debounce counters were initialised in `RobotM4L._init_actuator()`, but the P1 variant overrides that method wholesale without calling `super()`, so the control thread raised `AttributeError` in the first control cycle. The counters are now initialised in the base constructor, where a variant override cannot skip them. The defect existed since v4.4.52 and was not fixed in the v4.4.53 / 4.4.54 internal builds (M4LT1 / M4LT2 were never affected); **M4LP1 users should upgrade directly to v4.4.57**.

🔧 **Changed**

- **The rotary-joint PD hard-tier kp is flattened to `[500,500,500,500]`** (kd stays `[30,30,30,30]`, now aligned with the algorithm's built-in default): on M4LT1 / M4LT2 the baseline gain is a copy of the hard tier, so every rotary task (stand / forward walk / mark time / calibration / test) starts at a flat 500 instead of hip 600 / knee 500.
  > ⚠️ Behaviour change: upgrading from the v4.4.53 / 4.4.54 internal builds lowers the T1 / T2 start-up stiffness (hip 600 → 500, knee 500 → 500) — the motion feels softer. M4LP1 keeps its soft `[250×4]` baseline; only its load-ramp target becomes a flat 500. The buttery / soft compliance interpolation of the assist_adjust_pd tasks is unaffected.
- Removed the never-implemented streamlit UI and its process mount (cleanup).

---

### 4.4.54

> 📅 2026-10-15 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Fixed / Changed**

- **Torque protection works again in knee-restriction forward walk (4301) and mark time (4302)**: both tasks accepted `grx.virtual_panel_command_switch_1` (enable torque protection) and `grx.virtual_panel_command_param_9` (protection torque limit) but never evaluated them, so the parameters were silently ignored. The check is now identical to 4111 / 4112: as soon as the measured effort of any joint exceeds the threshold (capped at 200 Nm), the task exits to `TASK_IDLE` and the over-torque flag is raised.
  > ⚠️ This is a behaviour change: motions that previously ran through on 4.4.53 and earlier will now abort when protection is enabled. After the first upgrade, start from a conservative threshold.
- **The assist coefficient is adjustable again in the knee-restriction assist tasks (4303 / 4304 / 4305)**: the coefficient was missing from the algorithm call, so `grx.virtual_panel_command_param_3` had no effect. Their behaviour now matches the unrestricted counterparts (4116 / 4117 / 4118) and 4306.
  > ℹ️ Side effect: only when **neither a joystick nor the virtual panel is connected** does the coefficient fall back to "unspecified", which the algorithm resolves to 1.0 (no adjustment), whereas 4.4.53 and earlier always used 0.0. Whenever a virtual panel (including the web debugging UI) or a joystick is connected, its current value is used — and a panel that never received the parameter still reports the default 0.0, exactly like before. No action is needed to keep the old feel; send `param_3` explicitly for a stiffer assist.
- **Mark time (4112) honours the panel pause command**: `grx.virtual_panel_command_pause` was simply not read (the code read start and stop but not pause); it now works, and 4302 benefits as well.
- **The UDP channel is back in SDK mode**: the `communication` section was missing from `config_M4L_*_sdk.yaml`, so the communication loop was never scheduled and the SDK User API could not reach the robot over UDP 5566. The section now matches the release / debug / offline configurations.
- The knee-restriction tasks now pass the measured-effort channel to their algorithms, which they previously omitted.

---

### 4.4.53

> 📅 2026-10-14 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **New**

- **Separate left-leg / right-leg manual calibration**: added `TASK_ROTARY_JOINT_MANUAL_CALIBRATE_LEFT_LEG` (4122) / `TASK_ROTARY_JOINT_MANUAL_CALIBRATE_RIGHT_LEG` (4123). Only the joints on that side are powered off and have their zero point set (left leg joint indices 0-1, right leg 2-3) while the other leg stays under position control throughout. The robot-wide `flag_calibration` is only set once both legs have completed calibration, so "running 4122 followed by 4123" and "running 4121 once" are equivalent in terms of the calibration flags. See [Manual Calibrate (Rotary Joint)](/fourier-grx-M4/docs/en/tasks/rotary_joint_manual_calibrate) for details.

🔧 **Adjusted**

- **Rotary joint PD baseline unified to the hard profile on M4LT1 / M4LT2** (kp 600, 500, 600, 500 / kd 30 × 4): all rotary joint tasks now start from the hard profile instead of starting soft and ramping up afterwards. The compliance-related assist_adjust_pd tasks still interpolate between the buttery and soft profiles according to `assist_ratio`, so the feel of the compliance adjustment is unaffected.
- **Pure velocity criterion added to the arrival detection of leg-length adjustment (prismatic joints)**: in the `motion_ratio ≥ 0.20` range, the position is considered reached once the velocity stays below 0.001 m/s for 5 s (the previous criterion required an effort ≥ 6 Nm sustained for 0.2 s), fixing the cases where arrival was never detected because the effort never built up. (The hold time was raised to 25 s in v4.4.58 — see [4.4.58](#4458).)
- **Knee-restriction tasks reuse the robot model parameters**: for M4LP1 the knee-restriction forward-walk energy threshold now takes the model value of 50 J instead of the hard-coded 30 J; for mark_time it is 70 J on all models, unchanged.
- **Pre-release channel and the `fourier-grx update <version>-prerelease` syntax added**: pre-release packages are not found by the argument-free automatic probe. This syntax is available since v4.4.53; on earlier versions, install manually with `sudo dpkg -i <deb>`.

---

### 4.4.51

> 📅 2026-10-12 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **New**

- **Virtual panel switched to draft mode (edit and send separated)**: the parameter panel of the web debugging host no longer dispatches commands immediately while you drag a slider — changes accumulate as a draft first and are only actually sent to the robot once you click "Send" after confirming them. The panel also provides a "Reset" button that returns all parameters to the currently effective values. This prevents accidentally triggering robot motion while tuning parameters.

---

### 4.4.50

> 📅 2026-10-12 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **New**

- **Second-level grouping of task buttons**: the task list of the web debugging host automatically groups tasks into second-level groups by TID range (e.g. "Rotary Joint · Basic", "Rotary Joint · Assist", "Rotary Joint · Calibrate"), so buttons of the same sub-category stay in one continuous block and long lists are faster to search.
- **Semantic labels for panel parameters**: the 9 parameter slots of the virtual panel now display semantic names (base height, step lift height, double-support ratio, etc.) instead of only param_N.
- **Virtual user leg length commands**: the web debugging host can now directly send the host user parameters `upper_leg_length` / `lower_leg_length` (thigh / shank length, unit m).

---

### 4.4.49

> 📅 2026-10-12 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **New**

- **Built-in web debugging host**: the firmware now ships a LAN web debugging interface. Run `fourier-grx web` on the robot, then open `http://<robot-IP>:8000` in a browser on any computer in the same LAN (`--host` sets the robot IP; `--bind` / `--port` change the web service's listen address and port, `0.0.0.0:8000` by default). The interface provides task dispatch, a virtual joystick, virtual panel parameters, an emergency stop button, and real-time state monitoring; it communicates with the robot over UDP + msgpack and discovers the robot address automatically via UDP broadcast, so the IP does not need to be filled in manually. A pure debugging tool — it does not take part in normal robot operation. See [M4L Robot · Web Debugging over the LAN](/fourier-grx-M4/docs/en/quickstart/m4l#web-debugging-over-the-lan).
- **User configuration preserved on upgrade install**: `fourier-grx install` now first backs the old directory up to `~/fourier-grx-bak` when upgrading, and the configuration step preferentially offers to reuse the old configuration from the backup, so options such as networking do not need to be configured again after an upgrade.

---

### 4.4.48

> 📅 2026-10-10 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **New**

- **Gait parameter interface extension (host-adjustable)**: since v4.4.48, the virtual panel adds 3 unified reserved parameters (see each task page for details):
  - `grx.virtual_panel_command_param_6` = base height `base_height` (m, [0.6, 1.2]; defaults to the sum of thigh + shank lengths) — forward-walk and mark-time basic/assist tasks
  - `grx.virtual_panel_command_param_7` = step lift height `step_height` (m, [0.05, 0.2], default 0.1) — forward-walk tasks only
  - `grx.virtual_panel_command_param_8` = double-support ratio `dsp_ratio` ([0.1, 0.3], default 0.2) — forward-walk tasks only, effective only for the DSP gait generator
  - Common semantics: a value ≤ 0 or not sent uses the algorithm default (existing host programs need no changes); out-of-range values are clipped automatically; **takes effect at the next start of walking (trajectory regeneration)** — changes made while walking do not affect the trajectory currently being executed. For knee-restriction tasks, the base height is still computed automatically from the knee restriction angle (param_6 has no effect).

🐛 **Fixed**

- **Missing position protection bounds update in knee-restriction gait tasks (safety-related)**: the 6 knee-restriction forward-walk / mark-time tasks (including assist variants) previously did not update the joint position protection bounds every cycle — the bounds stayed frozen at "measured position ±0.25 rad" from the moment of task activation, so position protection would false-trigger servo-off as soon as the joints started moving. Per-cycle bounds updates have been added, matching the behavior of the basic tasks. Devices using knee-restriction tasks should re-verify the corresponding gaits after upgrading.

🔧 **Changed**

- **Unified gait generator parameter naming (internal refactor, no behavior change)**: `H_max` renamed to `step_height` (maximum swing-foot lift height, matching the existing naming in the mark-time chain), `H_com` renamed to `base_height` (base/pelvis height); `generate_mark_gait` no longer takes the redundant `step_height`/`H_max` dual parameters. Host interface fields and the `gait_data` data contract (keys such as `com_height`) remain unchanged.

---

### 4.4.47

> 📅 2026-10-10 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **New**

- **Step frequency (`step_frequency`) reporting**: the `rehab/server` interface adds a `step_frequency` field (float, unit: **steps/min** = 60 / single-step period), derived automatically from the current gait trajectory and updated in real time when step length / speed commands change. Published every cycle by the forward-walk and mark-time task families (including assist and knee-restriction variants) **and the trajectory Planner tasks**; automatically cleared to 0 when the task exits, so it is 0 whenever no gait task is running. The host PC can read it directly for cadence display and training-volume statistics. See [User API](/fourier-grx-M4/docs/en/reference/user) for details.

---

### 4.4.46

> 📅 2026-10-10 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Adjusted**

- **Overload protection (over_load) now debounced by 5 control cycles**: aligned with the velocity/position protections — the protection triggers only when the joint effort exceeds the threshold (140 Nm rotary / 18 N prismatic) for 5 consecutive control cycles (100 ms), preventing false triggers from current/torque measurement spikes (motor commutation, transient impacts, sudden patient kicks). For sustained overload, the original safety semantics are preserved: `TASK_SERVO_OFF` is re-forced every 5 cycles until the effort recovers or the host clears the flag.

---

### 4.4.45

> 📅 2026-10-10 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Adjusted**

- **Velocity/position protection thresholds calibrated on hardware** (see [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection) for details):
  - Velocity protection threshold adjusted from 15 rad/s to **4.5 rad/s** (~258°/s). Basis: measured normal gait joint velocity peaks at ~3.5 rad/s, and the maximum speed a therapist can pull the leg by hand is ~240–260°/s; the old value of 15 rad/s exceeds the actuator's physical output-speed limit and could never trigger.
  - Position protection margin adjusted from 0.35 rad to **0.25 rad** (~14.3°). Basis: measured on hardware, a joint position deviation beyond 15° from the reasonable range is already the extreme, and the margin must cover the worst-case tracking error of ~0.21 rad.
  - Both the position protection bounds and the task-layer target positions are now clamped to the hardware joint limits (`joint_max/min_position`), preventing commands from exceeding joint limits under extreme parameter combinations (long step length + slow speed).

🐛 **Fixed**

- **Gait generator atan2 branch jump causing violent joint whipping (safety-related)**: during the stop transition of a long-step + slow-speed combination (e.g. step length 0.8 m, speed 0.1 m/s), the COM transition trajectory overshoots into an unreachable region, and the `atan2` in the IK jumps by 2π at the ±180° branch cut; the low-pass filter smears this into a high-speed ramp, producing measured joint velocities of up to 12.5 rad/s. The jump is now removed by per-frame `numpy.unwrap`; the measured velocity peak in this scenario drops to 0.95 rad/s. Verified by a 33-group full-parameter closed-loop simulation regression: zero false triggers under normal gait, and reliable triggering within 0.08 s under injected faults.

---

### 4.4.44

> 📅 2026-10-08 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **New**

- **Joint velocity protection**: continuously monitors the velocity of the 4 rotary joints; if the velocity exceeds the threshold (default 15 rad/s in v4.4.44, **calibrated to 4.5 rad/s since v4.4.45**) for 5 consecutive control cycles, all actuators are disabled (`TASK_SERVO_OFF`), the protection state is entered and latched, preventing harm from abnormal over-speed.
- **Joint position protection**: if a joint position goes far beyond the reasonable motion range published by the active task (the range adapts automatically to the task and gait parameters, covering the stand / mark-time / forward-walk task families), all actuators are disabled, and the protection state is entered and latched.
- **Host clearable**: both protections set independent flags (`flag_robot_velocity_protection` / `flag_robot_position_protection`); the host writes `clear_flag_robot_velocity_protection` / `clear_flag_robot_position_protection` to clear the error and resume control. See [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection) for details.

🐛 **Fixed**

- **Overload protection clear request not taking effect**: fixed the robot-side flag never being cleared after the host wrote `clear_flag_robot_over_load`, which caused the flag to be set again at the next communication cycle.

---

### 4.4.43

> ✅ Release type: **official release** &nbsp;·&nbsp; Support: **long-term supported**.

> 📅 2026-09-01 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Changed**

- **Host heartbeat timing logic refined**: the heartbeat timeout now starts counting from the **first** received `host_heartbeat_counter`; before that, disconnect protection is not triggered.

---

### 4.4.42

> 📅 2026-08-28 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Changed**

- **Host heartbeat timeout adjusted**: the default value of `host_heartbeat_timeout` is changed from 1.0 s to **6.0 s**.

---

### 4.4.41

> 📅 2026-08-28 &nbsp;·&nbsp; Platform: `linux/arm64`

🛡️ **New**

- **Host heartbeat and disconnect protection**:
  - New writable field `host_heartbeat_counter` in the `comm` topic; the host keeps writing it to maintain the connection.
  - New read-only fields `host_heartbeat_timeout` (default 1.0 s) and `host_heartbeat_connection_lost`.
  - If no heartbeat is received within `host_heartbeat_timeout`, the controller automatically triggers an emergent stop: standard robots enter `TASK_SERVO_OFF`, M4LT2 enters high-damping soft braking.
  - The HEX protocol `HEART_BEAT` command also refreshes the heartbeat timer.
  - See the [Communication Interface](/fourier-grx-M4/docs/en/reference/communication) documentation for details.

---

### 4.4.40

> ✅ Release type: **official release** &nbsp;·&nbsp; Support: **long-term supported**.

> 📅 2026-08-12 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Changed**

- **Removed the DynalinkCore module**: moved `robot_serial_number` and `control_period` fields to `DynalinkRobot`, now exposed through the `robot` topic; removed `core` from the sync/DDS transport topic key lists.
- **Updated M4L serial number definitions**: cleaned up unused M1/M2/M3/MB serial number enums, added M4L P1/T1/T2 related serial numbers, and set default serial numbers in the corresponding robot models.

---

### 4.4.39

> 📅 2026-08-06 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Changed**

- **Forward walk DSP gait generator hip backward-swing scaling factor adjusted**: `hip_movement_ratio` changed from `(1.0, 0.52)` to `(1.0, 0.62)`, relaxing the backward-swing compression of the DSP gait (vhip/fhip remain `(1.0, 0.68)` unchanged). Under the constraint conditions (step length 0.75 m, walking speed 0.8 m/s, actual maximum leg length 0.46/0.55 m), the cyclic-segment hip backward-swing peak is about 18.7°. The step-length compensation formula syncs automatically; the physical step length is unchanged. Forward walk tasks use the dsp gait generator by default, covering TID 4111/4116/4118/4301/4303/4305.

---

### 4.4.38

> 📅 2026-08-03 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **Added**

- **DSP double-support gait generator**: added `AlgorithmGaitGeneratorDSP`, which forward walk tasks can enable via `gait_generator_type="dsp"`. Each step is divided into a single-support phase (SSP, LIPM COM trajectory) and a double-support phase (DSP, Hermite low-speed weight transfer), with continuous velocity at the leg-switch seam; the support leg's backward (-x) motion slows down significantly once the hip reaches its forward-most position. New parameters: `dsp_ratio` (double-support phase time fraction, default 0.2), `dsp_com_ratio` (weight-transfer distance ratio, default 0.8), `swing_blend` (swing-foot smooth trapezoidal velocity, default 0.3).
- **Relative leg-length adjustment task**: added `TASK_PRISMATIC_JOINT_MOVE_OFFSET` (TID 4207), which adjusts leg length by an offset relative to the current measured position, independent of the calibrated zero — safe for fine adjustments even after a software restart without re-calibration; a single offset is limited to ±0.02 m. See [Relative Length Adjustment (Prismatic Joint)](/fourier-grx-M4/docs/en/tasks/move_offset_prismatic_joint).
- **Swing-foot smooth trapezoidal velocity profile** (vhip/fhip/dsp): the `swing_blend` parameter (0~0.5] sets liftoff/touchdown velocity to 0, eliminating touchdown velocity jumps; disabled by default for vhip/fhip (keeps the original linspace behavior).

🔧 **Changed**

- **Forward walk hip backward-swing scaling factor now set per gait generator**: under the worst-case conditions (step length 0.75 m, walking speed 0.8 m/s, actual maximum leg length 0.46/0.55 m), the hip backward-swing ≤ 17° constraint is satisfied — vhip/fhip changed from `(1.0, 0.7)` to `(1.0, 0.68)` (backward-swing peak ≈ 16.9°), dsp is `(1.0, 0.52)` (backward-swing peak ≈ 16.8°). The step-length compensation formula syncs automatically; the physical step length is unchanged. Covers all forward walk tasks (TID 4111/4116/4118/4301/4303/4305).
- **Step-boundary COM speed ratio parameter** (vhip/fhip): added `com_boundary_speed_ratio` (0~2], which warps intra-step time to slow down (<1) or speed up (>1) the support leg's backward-swing speed near the leg switch; endpoint displacement, step length, and cadence are unchanged; default 1.0 (no change to the original trajectory).

🐛 **Fixed**

- **Gait joint velocity trajectory not self-consistent**: joint velocities are now computed by differentiating the final position trajectory (after joint trim scaling, knee clamping, and low-pass filtering), fixing the mismatch between the velocity feedforward and the position trajectory (fixed for vhip/fhip/dsp alike).
- **Support knee bending during the DSP gait start transition**: during the start transition, the COM height now takes the larger of the Hermite profile and the support leg's geometric height, keeping the support leg fully extended throughout, consistent with steady state.

---

### 4.4.35

> 📅 2026-07-29 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Changed**

- **Forward walk hip trim ratio adjusted again**: `hip_movement_ratio` changed from `(1.0, 0.77)` to `(1.0, 0.7)` (the same ratio as v4.4.28 and earlier), covering all forward walk tasks (TID 4111/4116/4118/4301/4303/4305). The step-length compensation factor syncs automatically via the dynamic derivation formula introduced in v4.4.33 — no extra change needed.

---

### 4.4.34

> 📅 2026-07-29 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Changed**

- **Forward walk hip trim ratio adjusted**: `hip_movement_ratio` changed from `(1.0, 0.8)` to `(1.0, 0.77)`, covering all forward walk tasks (TID 4111/4116/4118/4301/4303/4305). The step-length compensation factor syncs automatically via the dynamic derivation formula introduced in v4.4.33 — no extra change needed.

> ⚠️ This version was superseded by v4.4.35 shortly after release; installing it on its own is not recommended.

---

### 4.4.33

> 📅 2026-07-29 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Changed**

- **Forward walk hip trim ratio adjusted**: `hip_movement_ratio` changed from `(1.0, 0.85)` to `(1.0, 0.8)`, covering all forward walk tasks (TID 4111/4116/4118/4301/4303/4305).

🔧 **Code Quality**

- **Step-length compensation factor now derived dynamically**: previously, every adjustment to `hip_movement_ratio` required manually syncing a hard-coded step-length compensation factor (e.g. `20/17`, `40/37`), and a missed sync once caused a bug (see v4.4.31). The factor is now derived directly from `hip_movement_ratio` (`2 / (hip_movement_ratio[0] + hip_movement_ratio[1])`), so future ratio adjustments can no longer get out of sync.

> ⚠️ This version was superseded by v4.4.34/v4.4.35 shortly after release; installing it on its own is not recommended.

---

### 4.4.32

> 📅 2026-07-28 &nbsp;·&nbsp; Platform: `linux/arm64`

🐛 **Fixed**

- **GUI min/max reference joint angles included transient extremes from the start/finish transitions**: `reference_joint_position_max/min` previously took `max()/min()` over the entire `gait_generator.gait_data` (covering the start transition, cyclic walking, and finish transition segments), so the displayed values were affected by transient steps at both ends and did not match the "steady cyclic walking/marching" angle range that users actually care about (for example, in one measurement the left hip minimum angle was -32.56° over the whole segment, but only -25.23° over the cyclic segment). The max/min is now computed only within the cyclic walking phase (the index range covered by `_run_loop_step`), more accurately reflecting the steady-state gait's joint angle range. Covers all forward walk and mark time tasks (TID 4111/4116/4118/4301/4303/4305 and 4112/4117/4119/4302/4304/4306).

  **This fix only affects the statistics of the GUI-displayed `reference_joint_position_max/min`; it does not affect the robot's actual motion trajectory.**

---

### 4.4.31

> 📅 2026-07-24 &nbsp;·&nbsp; Platform: `linux/arm64`

🐛 **Fixed**

- **Forward walk step-length compensation factor mismatched with hip_movement_ratio**: v4.4.29 changed `hip_movement_ratio` from `(1.0, 0.7)` to `(1.0, 0.85)`, but the compensation factor used to cancel the scaling's effect on actual step length (originally `20/17`, derived specifically for the old `0.7` ratio) was not updated accordingly. It is now corrected to `40/37` (`= 1/((1.0+0.85)/2)`), restoring an exact match between commanded step length and actual physical step length, covering all forward walk tasks (TID 4111/4116/4118/4301/4303/4305).

---

### 4.4.30

> 📅 2026-07-24 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Changed**

- **Faster response in Mark Time Assist DT mode**: in `MarkTimeAssistAdjustDt` (TID 4119/4306) auto-assist mode, the assist coefficient increment when torque exceeds the upper limit changed from `0.02` to `0.04`, speeding up the assist ramp under heavy effort; the decrement `-0.001` (since v4.4.25) is unchanged.

🔧 **Code Quality**

- Unified the code style of the `motion_index`/`motion_index_range`-related code in the cyclic walking phase of `ForwardWalkAssistAdjustDt` (TID 4118/4305) and `MarkTimeAssistAdjustDt` (TID 4119/4306), consistent with the base class/PD variants; no motion behavior is affected (an independent simulation script verified that the generated trajectories are identical before and after the change).

---

### 4.4.29

> 📅 2026-07-24 &nbsp;·&nbsp; Platform: `linux/arm64`

🐛 **Fixed**

- **Assist DT mode GUI reference trajectory stuck on the start-transition segment**: the cyclic walking phase (`_run_loop_step`) of the two algorithms `ForwardWalkAssistAdjustDt` (TID 4118/4305) and `MarkTimeAssistAdjustDt` (TID 4119/4306) previously missed refreshing `motion_index_range`, leaving the range permanently frozen in the narrow interval set during the "start transition" phase before entering the loop. The `reference_joint_position`/`reference_joint_velocity` uploaded to the GUI therefore kept wrapping and replaying that small start-transition segment instead of reflecting the real cyclic walking trajectory, showing up as clearly asymmetric left/right leg reference curves (e.g. one knee staying near 0 for long periods).

  **This defect only affected the reference trajectory data shown in the GUI, not the robot's actual motion** — the PD control targets driving the actuators used the algorithm's internal, unwrapped real indices, so the robot's actual walking trajectory was always correct.

🔧 **Changed**

- **Forward walk joint trim ratio adjusted**: `hip_movement_ratio` changed from `(1.0, 0.7)` to `(1.0, 0.85)`, reducing the scaling of the backward-swing hip angle, covering all forward walk tasks (TID 4111/4116/4118/4301/4303/4305). The step-length compensation factor was updated in v4.4.31 — see that version's notes for details.

---

### 4.4.28

> 📅 2026-07-23 &nbsp;·&nbsp; Platform: `linux/arm64`

🐛 **Fixed**

- **Actuator enable status flag (`flag_actuator_enables`) never reflected the true state**: this field was previously hard-coded once at robot startup (always "enabled"), and was never updated afterwards — neither when the user ran `servo_off`/`servo_on`, nor when the system automatically re-enabled actuators during task switching (which happens when almost every M4L task is activated) — so the actuator enable status seen by the host computer/GUI was persistently inconsistent with the real state.

  Fix: in `fourier-core`'s `ActuatorMotor.set_target_control_mode()` (the single entry point for setting the control mode of all actuator types), the enable state is now maintained as a latched value — it only flips when a `SERVO_ON`/`SERVO_OFF` command is received, and is unaffected by other motion-control mode switches; on the `fourier-grx` side, the state is synced to the Dynalink upload field every communication cycle. This fix preserves the existing "automatically enable actuators on task activation" design and does not change task-switching behavior.

---

### 4.4.27

> 📅 2026-07-17 &nbsp;·&nbsp; Platform: `linux/arm64`

🐛 **Fixed** (this version originates from a fine-grained whole-repository code review)

- **Knee restriction angle ineffective in knee-restricted assist modes (safety-related)**: the 4 algorithm files `ForwardWalk`/`MarkTime` `AssistAdjustPD`/`AssistAdjustDT` mistakenly passed extra parameters to the parent class as `kwargs=kwargs` (instead of unpacking with `**kwargs`), silently dropping the `H_com` and `knee_restriction` parameters. **Actual impact**: in all 4 "knee-restricted + assist (PD/DT)" tasks, the patient-configured knee restriction angle never actually reached the gait generator, rendering the restriction feature non-functional. Fixed to the correct `**kwargs` unpacking.

- **Invalid/unregistered TID could crash the control process**: when `set_task_command(value_type="value")` received an unregistered TID, `FSMManager._callback_task_command_update` would try to access the `.name` attribute of a bare int and throw an exception (this interface corresponds to the Zenoh network task command channel, which is externally reachable). A guard has been added, and a warning log is now emitted when a "TID matches no registered task" is detected, making similar missing-registration issues easier to catch early.

- **M4LZenoh missing prismatic joint auto-calibration task registration**: `TASK_PRISMATIC_JOINT_AUTO_CALIBRATE` (TID 4210) was previously not registered for M4LZenoh, even though its internal subtasks (MoveMax/SetHome) already supported this model. The registration has been added.

🔧 **Code Quality Cleanup**

- Fixed a naming typo in `fi_task_m4l_rotary_joint_mark_time.py`: a task class inheriting from MarkTime was mistakenly named `TaskM4LT1RotaryJointForwardWalk` (conflicting with the same-named class in the forward walk module); it has been renamed to `TaskM4LT1RotaryJointMarkTime`.

---

### 4.4.26

> 📅 2026-07-17 &nbsp;·&nbsp; Platform: `linux/arm64`

🐛 **Fixed**

- **M4LP1 Planner-mode tasks not registered**: all 12 Planner task classes in `fi_task_m4l_rotary_joint_planner.py` (TID 4401-4406, 4501-4506, covering forward walk / mark time and their assist variants and knee-restricted variants) were previously registered only for M4LT1 / M4LT2 / M4LZenoh, with M4LP1 missed. As a result, when M4LP1 switched to Planner mode, the tasks were not actually executed by the FSM (silently skipped without an error), and fields such as `reference_joint_position_max` / `reference_joint_position_min` kept their initial empty values because they were never written, while registered models such as M4LT2 worked fine. `RobotName.M4LP1` registration has been added for all 12 Planner task classes. The knee-restriction-related base tasks themselves already support M4LP1, and this fix does not force-enable knee restriction behavior.

---

### 4.4.25

> 📅 2026-07-16 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Changed**

- **Mark Time Assist DT mode `assist_ratio` decayed too fast**: in `AlgorithmM4LRotaryJointMarkTimeAssistAdjustDtControlModel`, when the measured torque drops below the lower threshold, the `assist_ratio` decay step is reduced from `-0.01` to `-0.001`, avoiding unstable assist behavior caused by the assist ratio falling off too quickly during mark time. Forward Walk Assist DT mode is not affected.

---

### 4.4.24

> 📅 2026-07-16 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Changed**

- **Reference trajectory time-domain alignment (Forward Walk & Mark Time)**: enabled reference trajectory delay compensation (`gait_trajectory_total_delay_compensation_index = -6`), correcting the time-domain offset between the `reference_joint_position` uploaded to the GUI and the robot's actual `measured_joint_position`, improving the visual alignment of the two curves in the GUI

- **Faster Assist DT mode response** (Forward Walk & Mark Time): the `assist_ratio` increment on assist trigger changed from `0.01` to `0.02`, doubling the assist ramp-up speed for a faster response

- **M4LP1 / M4LT1 load mode kp parameter tuning**: `algo_rotary_pd_kp_hard` hip joints (indices 0, 2) changed from `500` to `600`, knee joints (indices 1, 3) unchanged at `500`, improving stiffness during loaded walking

---

### 4.4.23

> 📅 2026-07-06 &nbsp;·&nbsp; Platform: `linux/arm64`

🐛 **Fixed**

- **Forward walk step length was too short**: `hip_movement_ratio=(1.0, 0.7)` scales the backward hip swing angle to 70% after IK, so the actual physical step length was only 85% of the commanded step length (in a symmetric step, the forward swing contributes `S/2×1.0` and the backward swing contributes `S/2×0.7`, totaling `0.85S`). Pre-multiplied by a compensation factor of `20/17` (≈ 1.176) at the Cartesian level so the commanded step length matches the actual step length.

  Covers all of the following forward walk tasks (fixed in one place via the `_run_gait_generation` inheritance chain):
  - TID 4111 Passive Forward Walking
  - TID 4116 Assisted Forward Walking (PD)
  - TID 4118 Assisted Forward Walking (DT)
  - TID 4301 Knee-Restricted Forward Walking
  - TID 4303 Knee-Restricted Assisted Forward Walking (PD)
  - TID 4305 Knee-Restricted Assisted Forward Walking (DT)

  The Mark Time series uses a separate `generate_mark_gait` with no step-length parameter and is not affected.

---

### 4.4.22

> 📅 2026-07-02 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **Added**

- **Rotary joint manual calibration task** (TID 4121, `TASK_ROTARY_JOINT_MANUAL_CALIBRATE`, for M4LP1 / M4LT1 / M4LT2): lets the user manually move the joint to the desired zero position and trigger calibration. The execution sequence is:
  1. **ServoOff**: automatically powers off, allowing the user to freely move the joint to the target pose
  2. **SetHomePosition**: averages samples of the current position (~1 s / 50 frames) and writes them via `set_home_position()`
  3. **Target position reset**: after calibration, syncs the joint target to the measured position under the new coordinate frame, preventing a target jump shock the next time the task is enabled

  Difference from TID 4120 (AutoCalibrate): AutoCalibrate automatically drives the joint to find its boundary and then zeroes it; ManualCalibrate is triggered after manual positioning by the user, suitable for quick on-site calibration scenarios.

---

### 4.4.21

> 📅 2026-07-01 &nbsp;·&nbsp; Platform: `linux/arm64`

🐛 **Fixed**

- **Rotary joint set-home task actuator index error**: fixed an issue where `TaskM4LRotaryJointSetHome`, when setting the target control mode in `ACTUATOR_SPACE` mode, used the global robot actuator index (`robot.actuators[i]`) instead of the actual index mapped by the task model (`task_model.index_of_actuators_real_robot[i]`). This bug caused the wrong actuator to be configured on models such as M4LP1, where joint indices are not contiguous starting from 0

---

### 4.4.20

> 📅 2026-06-30 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Changed**

- **Shortened Stand task warm-up time**: `STAGE_WARM_UP` damping transition duration changed from `0.5 s` to `0.2 s`

---

### 4.4.19

> 📅 2026-06-30 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **Added**

- **`fourier-grx update <version>` install a specific version directly**: added the `fourier-grx update <version>` usage; the variant is automatically read from the installed package, no need to specify it manually. Example: `fourier-grx update 4.4.14`

🔧 **Improved**

- **Optimized `fourier-grx update` probing range**:
  - Patch probing range for the current minor version expanded from +10 to +20, miss threshold kept at 5, to handle cases where multiple patches are skipped
  - Only probes minor+1 for the next minor version (previously +1~+3), each with patches 0~10, miss=3
  - Only probes major+1.0.y for the next major version (patches 0~5, miss=3), no longer scanning multiple minor versions
  - Overall worst-case request count reduced from ~76 to ~36

🐛 **Fixed**

- **`fourier-grx install` broken**: fixed an issue where inserting a new function accidentally deleted the `if [ $# -eq 0 ]` guard line, causing all subcommands to execute immediately when the script loaded

---

### 4.4.14

> 📅 2026-06-30 &nbsp;·&nbsp; Platform: `linux/arm64`

🐛 **Fixed**

- **Stand task enable shock (complete fix)**: pure `kp=0` damping is now applied across all three stages — `STAGE_INIT`, `STAGE_START`, and `STAGE_WARM_UP`:
  - `STAGE_INIT` (entered when switching from another task, 1 tick): added `output_joint_position = measured_position` with `kp=0`, avoiding a PD frame targeting zero position
  - `STAGE_START` (entry tick for any activation path): `kp=0`, target position follows the measured position
  - `STAGE_WARM_UP` (lasts 0.5 s): `kp=0`, target position continues to follow the measured position; after timeout, interpolation starts from the current measured position, gains are restored to normal, and the task enters `STAGE_PROCESS_01`
  - Added a stage-name prefix to log output for easier debugging
  - Also applies to `TaskM4LRotaryJointKneeRestrictionStand` (inherits the same `_function_meta`)

---

### ~~4.4.13~~ *(reverted)*

> ⚠️ `STAGE_INIT` was missing the `output_joint_position` assignment, so the PD frame targeted zero. Fixed in 4.4.14.

---

### ~~4.4.12~~ *(reverted)*

> ⚠️ `STAGE_WARM_UP` was placed incorrectly (based on a misunderstanding of FSM stage management). Corrected in a later version.

---

### ~~4.4.11~~ *(reverted)*

> ⚠️ Same as above — the `STAGE_WARM_UP` design was flawed.

---

### 4.4.10

> 📅 2026-06-29 &nbsp;·&nbsp; Platform: `linux/arm64`

> 🔶 Known issue: incomplete suppression of the Stand task enable shock (`kp=0` only lasts one tick and is not triggered again on a second activation). Upgrading to 4.4.14 is recommended.

🐛 **Fixed**

- **Preset target position before actuator enable**: in `TaskM4LBase.function_on_activate`, each actuator's target position is synced to the current measured position before `SERVO_ON` (later verified to have no effect; replaced by the STAGE_WARM_UP approach in 4.4.14)
- **Stand task first-frame kp=0**: temporarily zeroed `kp` during `STAGE_INIT` to reduce the enable shock (limited effect)

---

### 4.4.9

> 📅 2026-06-29 &nbsp;·&nbsp; Platform: `linux/arm64`

> 🔶 Known issue: the change to preset the actuator target position in `function_on_activate` was verified to have no effect (the `SERVO_ON` communication frame only sends the enable command and carries no position data). Upgrading to 4.4.14 is recommended.

🐛 **Fixed**

- **Preset target position before actuator enable**: each actuator's target position is synced to the current measured position before `SERVO_ON`

---

### 4.4.8

> 📅 2026-05-22 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Fixed / Changed**

- **Tightened prismatic joint travel lower bound**: `min_thigh_length` and `min_shank_length` changed from `-0.100 m` to `-0.095 m`, further limiting the maximum compression travel of the thigh and shank prismatic joints

---

### 4.4.7

> 📅 2026-05-22 &nbsp;·&nbsp; Platform: `linux/arm64`

🔧 **Fixed / Changed**

- **Relaxed prismatic joint travel lower bound**: `min_thigh_length` and `min_shank_length` in `fi_task_m4l_prismatic_joint_move_length` changed from `-0.090 m` to `-0.100 m`, allowing the thigh and shank prismatic joints to move further in the compression direction

---

### 4.4.6

> 📅 2026-05-14 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **Added**

- **Firmware version detection flags**: added `flag_version_check_error` (`FlagState`, `0` = normal, `1` = error) and `version_check_error_info` (`List[str]`, error details) fields to `DynalinkGRX`, included in `read_fields` so the upper-level application can poll them in real time via the Dynalink interface. Detection covers firmware version mismatches, non-responses, and errors for the IOBoard, FSA actuators, and FSE sensors

---

### 4.4.5

> 📅 2026-05-14 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **Added**

- **Node version info printing**: during robot initialization, the firmware version of all nodes is queried and printed in the order IOBoard → FSA actuators → FSE sensors, making it easy to quickly confirm the actual firmware state of each hardware node
- **Firmware version consistency check**: added an optional `expected_firmware_version` field to the configuration file. At startup, the actual node version is compared against the expected version, and a `WARNING` is printed on mismatch; omitting this field disables the check. M4LT2 configs are pre-filled with the expected IOBoard version (`1.0.0.2`) and expected FSA version (`3.104.225.222`); M4LP1 / M4LT1 configs are pre-filled with the expected IOBoard version (`1.0.0.2`)

---

### 4.4.4

> 📅 2026-05-13 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **Added**

- **`fourier-grx update` command**: added a CLI update tool that automatically detects the currently installed package variant, probes the server for available newer versions, and guides the user through an interactive list to select and complete the download/install. Supports `fourier-grx update` (auto-detect variant), `fourier-grx update <variant>` (manually specify the variant, for older installed packages), and `fourier-grx update --help`. See [CLI Tools · update](/fourier-grx-M4/docs/en/reference/command_line_tool#fourier-grx-update-detailed-instructions) for details (note: the `update <variant>` form was replaced by `update <version>` in v4.4.53; the variant can no longer be passed manually)
- **`X-Variant` deb control field**: added an `X-Variant` field to the installed package's deb control file, recording the platform/model identifier (e.g. `linux-arm64-cpu-m4l-blaze`) so `fourier-grx update` can automatically identify the current variant

🔧 **Changed**

- Added a target-level `BUILDTYPE` variable to the Makefile (`nuitka` / `pyinstaller` / `blaze` / `test`), fixing an incorrect version number in the deb package filenames produced by each build target

---

### 4.4.3

> 📅 2026-05-11 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **Added**

- **M4LT2 emergency stop high-damping protection task** (TID 4600): when the hardware emergency stop switch (ioboard) is triggered, joints no longer cut power immediately — the system automatically switches to high-damping mode (`kp=0`, `kd=80`) to prevent limbs from dropping suddenly. See [High-Damping Protection Task](/fourier-grx-M4/docs/en/tasks/emergency_stop_high_damping)
- **Configurable assist trigger force interface for Mark Time Assist (DT mode)**: new `assist_trigger_force_upper` / `assist_trigger_force_lower` parameters (defaults: `2.0 Nm` / `1.0 Nm`), configurable via panel `param_4` / `param_5`. Applies to TID 4119 and TID 4306

🔧 **Changed**

- Assist trigger force thresholds changed to absolute torque values: formula updated from `G[i] + offset` to `G[i] * 0.0 + offset` (gravity component zeroed). Experimental testing confirmed that including `G[i]` caused system instability

---

### 4.4.2

> 📅 2026-04-10 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **Added**

- **HXC whole-body RL CPG walk task** (TID 3302, for HXCT1): controls 12 leg joints (position control); 4 wheel joints (indices 12–15) are locked at zero velocity via PD braking (`kp=0, kd=10`)

🐛 **Fixed**

- Fixed `fourier-core`: `fi_fsa_v2.5` encoder zero point could not be written

---

### 4.4.1

> 📅 2026-04-08 &nbsp;·&nbsp; Platform: `linux/arm64`

🐛 **Fixed**

- Fixed configuration key mismatch: robot name field changed from `robot_name` to `name` to match the actual YAML config structure

🔧 **Changed**

- Added `pdm` and `PyInstaller` to the `dependencies.sh` install script
- Added `build_pyinstaller.py` to support M4L packaging builds
- Added `fi_fsa_v3` PyInstaller runtime hook (`rthook_fi_fsa_v3.py`) to ensure M4LT2 libraries load correctly after packaging

---

### 4.4.0

> 📅 2026-04-03 &nbsp;·&nbsp; Platform: `linux/arm64`

✨ **Added**

- **M4LP1** hardware model support (new variant with prismatic joints)
  - Automatic prismatic joint calibration (detects travel limits and resets to zero)
  - Task for moving prismatic joints to a specified length
  - Rotary joint calibration updated to a "travel to boundary then return" approach for improved reliability
- **M4LT2** hardware model support (FSA v3 async protocol); shares all algorithms and tasks with M4LT1
- **Knee Restriction** task set for limited knee range-of-motion scenarios:
  - Standing posture control (TID 4300)
  - Passive forward walking (TID 4301) · Passive marching in place (TID 4302)
  - Assisted forward walking — PD (TID 4303) · Assisted marching in place — PD (TID 4304)
  - Assisted forward walking — DT (TID 4305) · Assisted marching in place — DT (TID 4306)
- **Assisted mode subdivision**: split into separate PD and DT variants:
  - Assisted forward walking — PD (TID 4116) · Assisted marching in place — PD (TID 4117)
  - Assisted forward walking — DT (TID 4118) · Assisted marching in place — DT (TID 4119)
- **Planner** tasks: trajectory planning in a device-disabled state for upper-level display (TID 4401–4406)
- Automatic rotary joint calibration task (TID 4120): boundary detection → power-off drop → zero-point write
- Keyboard shortcut input support
- IO board communication and read/write support

🐛 **Fixed**

- Fixed multiple issues in prismatic joint length calibration
- Fixed flag set/clear inconsistencies
- Fixed `virtual_panel` not responding
- Fixed several issues during walking

🔧 **Changed**

- Tuned PD parameters for assisted mode (DT algorithm) to improve response stiffness
- Reduced false triggers in the load/energy detection algorithm
- Improved gait generator stability in knee-restriction scenarios
- Packaging now supports PyInstaller bundling of the `fi_fsa_v3` library (required for M4LT2)
