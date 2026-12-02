---
layout: default
title: IO Board 固件
parent: 固件发布
nav_order: 3
has_toc: true
---

# IO Board 固件

> ℹ️ 硬件接口、UDP JSON API、Python 调用和电量显示说明见 [IO Board 文档](/fourier-grx-M4/docs/ioboard)。本页只保留版本、下载和烧录信息；各版本详细变更见 [固件版本说明](/fourier-grx-M4/docs/ioboard/changelog)。

## 版本列表

| 发布日期 | 版本 | 下载 | 支持状态 |
|----------|------|------|----------|
| 2026-11-19 | **1.0.0.4** | [⬇ 下载](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/m4/ioboard_v1.0.0.4_20261119.zip) | ✅ 支持中 |
| 2026-07-21 | 1.0.0.3 | [⬇ 下载](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/m4/ioboard_v1.0.0.3_20260721.zip) | ✅ 支持中 |
| 2026-05-12 | 1.0.0.2 | [⬇ 下载](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/m4/ioboard_v1.0.0.2_20260512.zip) | ✅ 支持中 |

## 烧录方法

从上方下载对应版本的 zip 包，解压后按照包内说明完成烧录：

- **1.0.0.3 及以后**：双击 `1_Setup_Flash_Env.bat` 安装环境（仅首次），再双击 `2_Flash_Firmware.bat` 一键烧录。`.bat` 启动器会自动解除文件下载阻止标记，执行完毕后窗口保持打开，方便查看结果。也可以直接在 PowerShell 中运行 `setup_release_env.ps1` 和 `flash_release.ps1`。快速开始见包内 `README.txt`，完整说明（中英双语）见 `RELEASE.md`。
- **1.0.0.2**：按照包内 `RELEASE.md` 的说明，在 PowerShell 中运行 `setup_release_env.ps1` 和 `flash_release.ps1` 完成烧录。

环境要求：Windows 10 / 11，PowerShell 5.1 或更高版本，USB 数据线连接开发板。

> ℹ️ **说明**
>
> 如果烧录脚本提示 `No serial ports detected`，或设备管理器中没有出现 COM 口，说明电脑未安装 USB 转串口驱动，请参考 [Windows 串口驱动安装](/fourier-grx-M4/docs/faq/serial_driver) 页面安装驱动后重试。

硬件平台：ESP32-WROOM-32D
