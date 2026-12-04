---
layout: default
title: Fourier-M4 Firmware
parent: Firmware Releases
nav_order: 2
has_toc: true
nav_exclude: true
---

# Fourier-M4 Firmware

> ⚠️ **Deprecated**: `fourier-m4` is the predecessor of `fourier-grx` (the "legacy version") and is no longer actively maintained; neither 2.0.6 nor 2.0.5 is supported. If your device supports the newer `fourier-grx`, use it instead — see [Firmware Installation](/fourier-grx-M4/docs/en/quickstart/firmware_install) for first-time installation and [Firmware Update](/fourier-grx-M4/docs/en/quickstart/firmware_update) for upgrades.

This page lists `fourier-m4` releases in reverse chronological order. Each entry gives the release date and release type, user-visible changes, installation and compatibility, and a package download link. Entry content follows the original release records and only the presentation is standardised; build metadata (sha256, commit, branch, test counts) is not maintained here.

* TOC
{:toc}

## Version List

| Release Date | Version | Download | Release Notes | Support |
|---------------|---------|----------|----------------|---------|
| 2025-07-22 | 2.0.6 | [⬇ Download](https://fourier-m4-1302548221.cos.ap-shanghai.myqcloud.com/fourier-m4-2.0.6.deb) | [Details](#206) | ❌ EOL |
| 2025-06-09 | 2.0.5 | [⬇ Download](https://fourier-m4-1302548221.cos.ap-shanghai.myqcloud.com/fourier-m4-2.0.5.deb) | [Details](#205) | ❌ EOL |

## Installation

```bash
# Install the fourier-m4-xxx.deb file; the fourier-m4 program tool will be available on the system afterwards
sudo dpkg -i fourier-m4-xxx.deb  # xxx is the specific version number

# Install the full fourier-m4 content
fourier-m4 install
```

### Supported Models

| Robot Model | Robot Version | Compatible Robot Model                                       |
|-------|-------|------------------------------------------------|
| M4L   | V2    | M4 8-motor version, Fourier Intelligence proprietary actuator V1, using an RK3399 embedded board        |
| M4L   | V3    | M4 8-motor version, Fourier Intelligence proprietary actuator V1, using an RK3588 embedded board (LubanCat board) |

---

## Release Notes

### 2.0.6

> 📅 2025-07-22 &nbsp;·&nbsp; Release type: **historical release (end of support)**

**User-visible changes**

- 🐛 **Fixed**: placing the device down while standing did not trigger force protection
- 🔧 **Changed**: M4LV3 control cycle corrected from `0.03 s` to `0.025 s` (~1/6 faster), with a correspondingly faster stepping cadence; stability impact still pending verification

⚠️ **Known limitations**

- Force protection during walking is not implemented (absent in earlier versions; requirement not yet confirmed)
- Position protection cannot be triggered while moving backward (difficult to fix; occurrence frequency to be confirmed)

**Installation / compatibility**: run `sudo dpkg -i fourier-m4-2.0.6.deb`, then `fourier-m4 install` (see [Installation](#installation)). Supports M4L V2 (RK3399) and M4L V3 (RK3588, LubanCat board), both M4 8-motor versions with Fourier Intelligence proprietary actuator V1.

**Package**: [⬇ Download fourier-m4-2.0.6.deb](https://fourier-m4-1302548221.cos.ap-shanghai.myqcloud.com/fourier-m4-2.0.6.deb)

---

### 2.0.5

> 📅 2025-06-09 &nbsp;·&nbsp; Release type: **historical release (end of support)**

**User-visible changes**

- 🐛 **Fixed**: assisted mode during marching in place could easily trigger unintended assisted movement

**Installation / compatibility**: run `sudo dpkg -i fourier-m4-2.0.5.deb`, then `fourier-m4 install` (see [Installation](#installation)). Supports M4L V2 (RK3399) and M4L V3 (RK3588, LubanCat board), both M4 8-motor versions with Fourier Intelligence proprietary actuator V1.

**Package**: [⬇ Download fourier-m4-2.0.5.deb](https://fourier-m4-1302548221.cos.ap-shanghai.myqcloud.com/fourier-m4-2.0.5.deb)
