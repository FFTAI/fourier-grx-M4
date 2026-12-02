---
layout: default
title: OTA 升级
parent: IO Board
nav_order: 5
has_toc: true
---

# OTA 升级

* TOC
{:toc}

IO Board 支持通过以太网 HTTP 进行 OTA 升级。它适用于已经能正常联网的板子；首次烧录或网络异常时，仍使用 USB 烧录，见 [IO Board 固件发布](/fourier-grx-M4/docs/release/ioboard)。

## 前置条件

- IO 板已上电，且与上位机在同一网段（默认 `192.168.137.0/24`）。
- 固件版本为 v1.0.0.x，UDP 端口 `2335` 可访问。
- 准备好编译生成的 **应用镜像** `ioboard_v1004.ino.bin`。不要上传 `bootloader.bin` 或 `partitions.bin`。
- 升级过程中保持供电和网络稳定，不要断电。

## 升级步骤

### 1. 启动 OTA 服务器

通过 UDP 发送：

```json
{ "method": "WRITE", "cmdTarget": "START_OTA" }
```

或调用 `host/ioboard.py`：

```python
from ioboard import OTAupdate

OTAupdate("192.168.137.131")
```

响应中的 `ota_runing_state` 应为 `true`。之后固件会在端口 80 启动 HTTP 服务。

### 2. 上传固件

浏览器方式：

1. 打开 `http://192.168.137.131`。
2. 使用用户名 `admin`、密码 `admin` 进入上传页面（登录校验在浏览器端完成）。
3. 选择 `ioboard_v1004.ino.bin` 并上传。

命令行方式：

```bash
curl -F "action=upload" \
     -F "filename=@ioboard_v1004.ino.bin" \
     http://192.168.137.131/update
```

### 3. 等待重启并确认版本

上传成功后固件会自动重启。重新查询版本：

```json
{ "method": "READ", "cmdTarget": "READ_ROOT" }
```

`software_serial_number` 应为 `1.0.0.4`。

## 运行时状态

- OTA 服务器启动后，`READ_OTA_STATE` 返回 `ota_runing_state: true`。
- OTA 期间 LED 灯条显示灰色。
- OTA 完成后设备重启，灯条和电池显示恢复正常。

## 注意事项

- 登录页的 `admin/admin` 只是浏览器端校验，不构成安全认证；请只在受控网络中使用 OTA。
- 上传的必须是应用镜像；上传错误的分区镜像可能导致设备无法启动。
- 如果上传失败或设备无法启动，使用 USB 烧录恢复：下载发布包并按 [IO Board 固件发布](/fourier-grx-M4/docs/release/ioboard) 的烧录步骤操作。
- OTA 与 USB 烧录使用同一份应用固件，但 OTA 不会更新 bootloader 和分区表；需要更新这两者时必须使用 USB 烧录。
