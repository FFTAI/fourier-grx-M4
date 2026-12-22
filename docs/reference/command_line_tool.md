---
layout: default
title: 命令行工具
parent: 参考指南
nav_order: 3.7
has_toc: true
---

# 命令行工具

`fourier-grx` 是 Fourier-GRX-M4 SDK 的管理入口，用于部署运行环境、启停机器人、更新软件包和启动网页调试界面。本文面向在机器人主控电脑上操作的开发者，列出全部子命令，并说明安装层次与 `update`、`version`、`web` 的行为和参数。

## 子命令

在终端运行 `fourier-grx` 列出全部子命令。

| 子命令               | 说明                                             |
|-------------------|------------------------------------------------|
| `version`         | 显示版本号与可追溯信息（分支、变体、发布性质、提交号、构建时间）                |
| `install`         | 部署 Fourier-GRX-M4 SDK 运行环境，配置机器人型号与运行模式        |
| `uninstall`       | 删除 `~/fourier-grx` 部署目录                        |
| `config`          | 重新配置 Fourier-GRX-M4 SDK 的启动参数                  |
| `list`            | 列出 Fourier-GRX-M4 SDK 的启动参数                    |
| `start`           | 启动 Fourier-GRX-M4 SDK 运行环境和机器人                 |
| `stop`            | 停止 Fourier-GRX-M4 SDK 运行环境和机器人（强制杀死相关进程）       |
| `enable_service`  | 启用服务：电脑重启后自动启动机器人控制程序                           |
| `disable_service` | 禁用服务：电脑重启后不自动启动机器人控制程序                          |
| `background`      | 将 Fourier-GRX-M4 SDK 运行环境和机器人程序放到后台运行          |
| `setup_uv`        | 创建 uv 开发环境（Python 3.11）并安装依赖库                  |
| `setup_uv_py310`  | 同上，使用 Python 3.10                             |
| `update`          | 检查服务器上的新版本，交互式选择后完成安装与部署                        |
| `web`             | 启动网页调试上位机，供同一局域网内的浏览器访问                         |

## 安装的两个层次

`fourier-grx` 的安装分为两层，职责不同，不能互相替代。

| 层次 | 命令 | 作用 |
|------|------|------|
| 软件包层 | `sudo dpkg -i fourier-grx-<版本>-<变体>.deb` | 将程序包解压到 `/usr/share/fourier-grx/`，并安装 `fourier-grx` 命令本身 |
| 部署层 | `fourier-grx install` | 将 `/usr/share/fourier-grx/fourier-grx.zip` 部署到 `~/fourier-grx/`，搭建运行环境，并询问机器人型号、版本与运行模式 |

`fourier-grx update` 在软件包层成功后自动执行部署层，并沿用旧配置，因此更新通常只需一条命令。非交互终端或设置 `FOURIER_GRX_NO_AUTO_INSTALL=1` 时，`update` 只完成软件包层。

> ⚠️ **注意**
>
> 只执行 `dpkg -i` 时机器人不会用上新版本：实际运行的是 `~/fourier-grx/` 中的旧内容，必须再执行 `fourier-grx install`。

`fourier-grx install` 依次执行以下动作：

1. 若 `~/fourier-grx` 已存在，整体备份为 `~/fourier-grx-bak`（旧备份会被覆盖）。
2. 删除 `~/fourier-grx`，从 `/usr/share/fourier-grx/fourier-grx.zip` 重新解压。
3. 执行 `setup.sh` 配置系统环境。
4. 执行 `config.sh --from-bak`：备份中存在可用的旧配置时询问是否沿用；选择否或没有旧配置时进入交互式选择。

## `fourier-grx update` 详细说明

`update` 从 Fourier 服务器获取可用版本，下载并安装选定的 `.deb`，安装成功后默认继续执行部署层。

### 用法

```bash
fourier-grx update                        # 读取发布索引列出可升级版本，交互式选择安装
fourier-grx update <version>              # 直接安装指定版本，机型变体从已安装包读取
fourier-grx update <version>-<渠道>        # 安装指定渠道的构建，如 4.4.53-prerelease
fourier-grx update --help                 # 显示帮助信息
```

机型变体是软件包的平台/机型标识符（deb 的 `X-Variant` 字段），例如 `linux-arm64-cpu-m4l-blaze`，由已安装的软件包自动提供，不能作为参数传入。

### 版本来源

| 来源 | 行为 |
|------|------|
| 发布索引 | 客户端 v4.4.77 起读取服务器上的 `grx/manifest.json`（由发布流水线维护），一次请求取回该机型变体的全部已发布版本、发布性质与 `sha256`；列表按版本号升序，没有窗口限制 |
| 退回探测 | 索引拉取失败（离线、老服务器）时按版本号逐个 HTTP HEAD：当前次版本 `patch + 1` 至 `patch + 20`（连续 5 次 404 停止）、下一 `minor`（`patch` 0–10，连续 3 次 404 停止）、下一 `major` 的 `minor 0`（`patch` 0–5，连续 3 次 404 停止） |
| 索引无更新 | 客户端额外对紧邻的下一个版本号做 1 次 HEAD，防止有包绕过发布流程上传而未登记 |

退回探测只覆盖上述窗口，停在较旧版本时可能看不到之后的部分补丁版本。HEAD 只能确认包是否存在，无法判断发布性质，因此探测得到的候选统一标为「发布性质未知」，不会误标为内测或正式版本。出现「发布索引不可用，退回逐个探测」通常表示设备无法联网，常见原因是上位机共享网络未成功；排查见[安装问题](/fourier-grx-M4/docs/faq/install#固件更新提示发布索引不可用并退回逐个探测)。

### 运行流程

1. 从 deb 记录读取当前版本号与机型变体。
2. 拉取发布索引，收集该变体所有高于当前版本的条目及 `sha256`；索引不可用时退回逐个版本探测。
3. 列出候选并标注最新一个：索引条目显示发布性质，探测条目显示「发布性质未知」。
4. 提示选择版本编号：直接回车安装最新，输入 `n` 取消。
5. 下载所选 `.deb` 并按索引记录的 `sha256` 校验，校验不通过则不安装；索引无该版本的校验记录时明确提示并跳过校验。随后执行 `sudo dpkg -i` 安装，安装成功后默认继续执行部署层。

### 示例输出

列表与选择提示的片段如下（版本号仅作示例）：

```text
当前版本 / Current version : 4.4.71
当前变体 / Current variant  : linux-arm64-cpu-m4l-blaze

发现以下新版本 / Found the following newer versions:
  [1] v4.4.72  fourier-grx-4.4.72-linux-arm64-cpu-m4l-blaze.deb  [正式版本 · 长期支持]
  [2] v4.4.73  fourier-grx-4.4.73-linux-arm64-cpu-m4l-blaze.deb  [内测构建]
  ...
  [7] v4.4.78  fourier-grx-4.4.78-linux-arm64-cpu-m4l-blaze.deb  [正式版本 · 长期支持]
  ...
  [31] v4.4.103  fourier-grx-4.4.103-linux-arm64-cpu-m4l-blaze.deb  [正式版本 · 长期支持]  ← 最新 latest

请选择要安装的版本编号（直接回车安装最新 [31]，输入 n 取消）:
```

选择后依次输出 `正在下载 / Downloading: …`、`校验通过 / checksum ok: <sha256>`、`正在安装 / Installing: …`。

### 预发布渠道

预发布构建的文件名与 `X-Variant` 末段为 `prerelease`，机型段保持不变，例如 `fourier-grx-4.4.53-linux-arm64-cpu-m4l-prerelease.deb`。`blaze` 仅表示交付渠道，不保证是正式发布版；各版本的发布性质以[更新日志](/fourier-grx-M4/docs/changelog)为准。

自动探测按已安装包的 `X-Variant`（`...-blaze`）拼包名，因此不会发现预发布包。预发布包只能显式安装，该写法把机型变体末段替换为 `prerelease`，机型部分仍取自当前安装包：

```bash
fourier-grx update 4.4.53-prerelease
```

该语法要求客户端 v4.4.53 及以上；更早版本请用 `sudo dpkg -i <deb>` 手动安装预发布包。

### 注意事项

- **缺少变体信息的旧包**：部分早期 deb 中没有 `X-Variant` 字段，`update` 会直接报错退出，且没有参数可以补传变体。请先用 `sudo dpkg -i` 安装一个较新版本的 `.deb`，再执行 `fourier-grx update`。
- **网络**：更新过程需要访问 Fourier 软件包服务器，确保网络连接正常。
- **权限**：只有系统层面的步骤（安装 `dpkg` 包、`apt`、`nmcli` 等）需要 `sudo`，`update` 在执行 `dpkg` 时自行提示输入密码。不要对整个 `fourier-grx` 管理命令加 `sudo`：`install`、`config`、`list` 等均以登录用户运行，原因见[避免使用 sudo 运行 fourier-grx 管理命令](/fourier-grx-M4/docs/faq/install#避免使用-sudo-运行-fourier-grx-管理命令)。

## `fourier-grx version` 详细说明

`version` 打印已安装软件包的版本号与可追溯字段。

```text
version: 4.4.103
branch:  m4-lfs
variant: linux-arm64-cpu-m4l-blaze
release: stable（正式版本 official release）
commit:  615eb4b31c20-clean
built:   2026-12-22T07:05:02Z
```

| 字段 | 含义 |
|------|------|
| `version` | dpkg 包版本号 |
| `branch` | 构建时所在分支 |
| `variant` | 平台 / 机型 / 构建类型，决定 `fourier-grx update` 匹配哪一批安装包 |
| `release` | 发布性质：`stable` 正式版本（长期支持）、`beta` 内测构建、`prerelease` 预发布 |
| `commit` | 12 位提交号；带 `-dirty` 表示构建时工作区有未提交改动，这类包不应对外交付 |
| `built` | 构建时间（UTC） |

字段取自 deb 元数据，`dpkg -s fourier-grx` 能看到相同内容。4.4.77 及更早的包没有 `X-Release-Class` / `X-Commit`，此时只打印已有字段并提示版本过旧；未通过 dpkg 安装时打印错误并返回非零。

## `fourier-grx web` 详细说明

`web` 在机器人主控电脑上启动局域网网页调试界面，详见 [M4L 机器人 · 局域网网页调试](/fourier-grx-M4/docs/quickstart/m4l#局域网网页调试)。

```bash
fourier-grx web                            # 自动发现机器人，监听 0.0.0.0:8000
fourier-grx web --host 192.168.137.220     # 跳过自动发现，直接指定机器人 IP
fourier-grx web --port 8080                # 修改 web 服务端口
fourier-grx web --bind 127.0.0.1           # 修改 web 服务监听地址
```

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--host` | 无 | 机器人的 IP 地址；不填时通过 UDP 9527 广播自动发现 |
| `--robot-port` | `5566` | 机器人的 UDP 数据端口 |
| `--bind` | `0.0.0.0` | web 服务的监听地址，保持默认即可供局域网访问 |
| `--port` | `8000` | web 服务的监听端口 |

> ⚠️ **注意**：`--host` 指向机器人，`--bind` 指向 web 服务自身，两者含义不同，不要混用。

启动后，同一局域网内的电脑用浏览器访问 `http://<机器人IP>:8000` 打开界面，`Ctrl+C` 退出。

## 相关链接

- [固件安装](/fourier-grx-M4/docs/quickstart/firmware_install)：首次安装流程
- [固件更新](/fourier-grx-M4/docs/quickstart/firmware_update)：版本升级流程
- [安装问题](/fourier-grx-M4/docs/faq/install)：`sudo` 使用、更新后仍运行旧版本等排查
- [更新日志](/fourier-grx-M4/docs/changelog)：各版本的发布记录
