---
layout: default
title: 命令行工具
parent: 参考指南
nav_order: 3.7
has_toc: true
---

# 命令行工具

安装 Fourier-GRX-M4 SDK 后，可用命令行工具 `fourier-grx` 管理和控制机器人。

在终端直接运行 `fourier-grx`，会列出全部子命令。支持的子命令如下：

| 子命令               | 说明                                             |
|-------------------|------------------------------------------------|
| `version`         | 显示版本号与可追溯信息（分支 / 变体 / 发布性质 / 提交号 / 构建时间）          |
| `install`         | 部署 Fourier-GRX-M4 SDK 运行环境，并配置机器人型号与运行模式        |
| `uninstall`       | 删除 `~/fourier-grx` 部署目录                        |
| `config`          | 重新配置 Fourier-GRX-M4 SDK 的启动参数                  |
| `list`            | 列出 Fourier-GRX-M4 SDK 的启动参数                    |
| `start`           | 启动 Fourier-GRX-M4 SDK 运行环境和机器人                 |
| `stop`            | 停止 Fourier-GRX-M4 SDK 运行环境和机器人 （强制杀死相关进程）      |
| `enable_service`  | 启用 Fourier-GRX-M4 SDK 的服务功能，电脑重启后会自动启动机器人控制程序  |
| `disable_service` | 禁用 Fourier-GRX-M4 SDK 的服务功能，电脑重启后不会自动启动机器人控制程序 |
| `background`      | 将 Fourier-GRX-M4 SDK 运行环境和机器人程序放到后台运行          |
| `setup_uv`        | 一键创建 uv 开发环境（Python 3.11）并安装依赖库                |
| `setup_uv_py310`  | 同上，使用 Python 3.10                             |
| `update`          | 检查服务器上的新版本，交互式选择后完成安装与部署                           |
| `web`             | 启动网页调试上位机，供同一局域网内的浏览器访问                    |

---

## 安装的两个层次

`fourier-grx` 的安装动作分两层：

| 层次 | 命令 | 作用 |
|------|------|------|
| 软件包层 | `sudo dpkg -i fourier-grx-<版本>-<变体>.deb` | 仅把程序包解压到 `/usr/share/fourier-grx/`，并安装 `fourier-grx` 这个命令行工具本身 |
| 部署层 | `fourier-grx install` | 把上面的 zip 部署到 `~/fourier-grx/`，搭建运行环境并询问机器人型号、版本、运行模式 |

`fourier-grx update` 会在软件包层安装成功后**自动执行部署层**，并直接沿用旧配置，因此更新通常只需一条命令；非交互终端或设置 `FOURIER_GRX_NO_AUTO_INSTALL=1` 时只完成软件包层。

> ⚠️ **注意**
>
> 只执行 `dpkg -i` 时机器人**不会**用上新版本 —— 实际运行的是 `~/fourier-grx/` 里的旧内容，之后必须再执行 `fourier-grx install`。

`fourier-grx install` 的具体动作：

1. 若 `~/fourier-grx` 已存在，先整体备份为 `~/fourier-grx-bak`（旧备份会被覆盖）
2. 删除 `~/fourier-grx`，从 `/usr/share/fourier-grx/fourier-grx.zip` 重新解压
3. 执行 `setup.sh` 配置系统环境
4. 执行 `config.sh --from-bak`：如备份目录里有可用的旧配置，会询问是否沿用；选择否（或无旧配置）时进入交互式选择

---

## `fourier-grx update` 详细说明

`update` 从 Fourier 服务器检查新版本，完成下载与 `dpkg` 安装；安装成功后默认继续执行部署层并沿用旧配置，所以一般一条命令即可完成更新。非交互终端或设置 `FOURIER_GRX_NO_AUTO_INSTALL=1` 时只覆盖软件包层，需再执行 `fourier-grx install`。

自 **v4.4.77** 起，版本清单来自服务器上的发布索引 `grx/manifest.json`（由仓库 `scripts/release_meta.py` 维护），下载完成后还会按索引记录的 `sha256` 校验，校验不过不会安装。

### 用法

```bash
fourier-grx update                        # 读发布索引列出可升级版本，交互式选择安装
fourier-grx update <version>              # 直接安装指定版本，机型变体自动从已安装包读取
fourier-grx update <version>-<渠道>        # 安装指定渠道的构建，如 4.4.53-prerelease
fourier-grx update --help                 # 显示帮助信息
```

机型变体指软件包的平台/机型标识符（deb 的 `X-Variant` 字段），例如 `linux-arm64-cpu-m4l-blaze`，由已安装的软件包自动提供，无需手动输入。

### 版本来源

- **发布索引（v4.4.77 起）**：读取服务器上的 `grx/manifest.json`，一次请求取回该机型变体的全部已发布版本、发布性质与 `sha256`，列表按版本号升序，没有窗口限制。
- **退回探测（索引不可用时）**：索引拉取失败（离线、老服务器）时退回按版本号逐个 HTTP HEAD 探测——当前次版本 `patch + 1` 至 `patch + 20`（连续 5 次 404 停止）、下一 `minor`（patch 0~10，连续 3 次 404 停止）、下一 `major` 的 `minor 0`（patch 0~5，连续 3 次 404 停止）。该窗口意味着停在某个较旧版本时可能看不见之后的部分补丁版本，属于退回路径的已知局限。HEAD 只能确认包是否存在，无法判断发布性质，因此该路径的候选版本统一标为「发布性质未知」，不会误标为内测或正式版本。
- 索引显示「没有更新版本」时，客户端还会额外抽查紧邻的下一个版本号（1 次 HEAD），以防有包绕过发布流程上传而未登记进索引。

### 运行流程

1. 从 deb 记录中读取当前版本号和机型变体
2. 拉取发布索引，取回该变体所有比当前更新的版本及其 `sha256`
3. 索引不可用时退回逐个版本探测
4. 列出候选版本并标注最新一个；索引条目显示发布性质，退回探测条目显示「发布性质未知」
5. 提示选择版本编号（直接回车安装最新，输入 `n` 取消）
6. 下载所选版本的 `.deb` 软件包；索引记录了 `sha256` 时进行校验，否则明确提示并跳过校验
7. 执行 `sudo dpkg -i` 完成安装

### 示例输出

```text
当前版本 / Current version : 4.4.71
当前变体 / Current variant  : linux-arm64-cpu-m4l-blaze
正在检查更新... / Checking for updates...

发现以下新版本 / Found the following newer versions:
----------------------------------------------------
  [1] v4.4.72  fourier-grx-4.4.72-linux-arm64-cpu-m4l-blaze.deb  [正式版本 · 长期支持]
  [2] v4.4.73  fourier-grx-4.4.73-linux-arm64-cpu-m4l-blaze.deb  [内测构建]
  [3] v4.4.74  fourier-grx-4.4.74-linux-arm64-cpu-m4l-blaze.deb  [内测构建]
  [4] v4.4.75  fourier-grx-4.4.75-linux-arm64-cpu-m4l-blaze.deb  [内测构建]
  [5] v4.4.76  fourier-grx-4.4.76-linux-arm64-cpu-m4l-blaze.deb  [内测构建]
  [6] v4.4.77  fourier-grx-4.4.77-linux-arm64-cpu-m4l-blaze.deb  [内测构建]
  [7] v4.4.78  fourier-grx-4.4.78-linux-arm64-cpu-m4l-blaze.deb  [正式版本 · 长期支持]  ← 最新 latest
----------------------------------------------------

请选择要安装的版本编号（直接回车安装最新 [7]，输入 n 取消）:
```

确认后依次输出 `正在下载 / Downloading: …`、`校验通过 / checksum ok: <sha256>`、`正在安装 / Installing: …`。若索引里没有该版本的 `sha256` 记录（历史包），会输出「索引里没有这个版本的 sha256 记录，跳过校验」并继续安装。

### 安装完成后

`update` 会自动执行部署层：先备份 `~/fourier-grx`，再解压新版本并沿用旧配置。非交互终端或设置 `FOURIER_GRX_NO_AUTO_INSTALL=1` 时，需要手动执行 `fourier-grx install` 完成部署，详见上文[安装的两个层次](#安装的两个层次)。

### 预发布渠道

预发布构建的文件名与 `X-Variant` 末段为 `prerelease`（`blaze` 仅表示渠道，不保证是正式发布版；正式版本仅为 4.4.40、4.4.43、4.4.72、4.4.78），机型段保持不变，例如 `fourier-grx-4.4.53-linux-arm64-cpu-m4l-prerelease.deb`。

- 上述自动探测按已安装包的 `X-Variant`（`...-blaze`）拼文件名，**永远不会**发现预发布包。
- 只能通过 `<version>-prerelease` 显式安装：

```bash
fourier-grx update 4.4.53-prerelease
```

- 该写法会把机型变体末段替换为 `prerelease`，机型部分仍取自当前安装包。
- 该语法自 v4.4.53 起可用；更早版本请用 `sudo dpkg -i <deb>` 手动安装预发布包。
- 安装成功后同样会自动完成部署；非交互终端或 `FOURIER_GRX_NO_AUTO_INSTALL=1` 时仍需手动执行 `fourier-grx install`。

### 注意事项

- **缺少变体信息的旧包**：更早的部分安装包 deb 中没有 `X-Variant` 字段，此时 `fourier-grx update` 会直接报错退出，且无法用参数补传变体。请先用 `sudo dpkg -i` 安装一个较新版本的 `.deb`，再执行 `fourier-grx update`。

- **网络要求**：更新过程需要访问 Fourier 软件包服务器，请确保网络连接正常。

- **权限要求**：只有系统层面的步骤（安装 `dpkg` 包、`apt`、`nmcli` 等）需要 `sudo`，`fourier-grx update` 在执行 `dpkg` 时自行提示输入密码；不要对 `fourier-grx` 整个管理命令加 `sudo`，`install`、`config`、`list` 等都以登录用户运行，原因见[避免使用 sudo 运行 fourier-grx 管理命令](/fourier-grx-M4/docs/faq/install#避免使用-sudo-运行-fourier-grx-管理命令)。

---

## `fourier-grx version` 详细说明

自 **v4.4.78** 起，除版本号外还会打印安装包携带的可追溯字段：

```text
version: 4.4.78
branch:  m4-lfs
variant: linux-arm64-cpu-m4l-blaze
release: stable（正式版本 official release）
commit:  ea95ec2c04ba-clean
built:   2026-11-04T08:26:34Z
```

| 字段 | 含义 |
|------|------|
| `version` | dpkg 包版本号 |
| `branch` | 构建时所在分支 |
| `variant` | 平台 / 机型 / 构建类型，决定 `fourier-grx update` 匹配哪一批安装包 |
| `release` | 发布性质：`stable` 正式版本（长期支持）、`beta` 内测构建、`prerelease` 预发布 |
| `commit` | 12 位提交号；带 `-dirty` 说明构建时工作区有未提交改动，这类包不应对外交付 |
| `built` | 构建时间（UTC） |

字段取自 deb 元数据，`dpkg -s fourier-grx` 能看到同样的内容。4.4.77 及更早的包没有 `X-Release-Class` / `X-Commit`，此时只打印已有字段并提示版本过旧；未通过 dpkg 安装时打印错误并返回非零。

## `fourier-grx web` 详细说明

`web` 在机器人主控电脑上启动一个局域网网页调试界面（详见 [M4L 机器人 · 局域网网页调试](/fourier-grx-M4/docs/quickstart/m4l#局域网网页调试)）。

```bash
fourier-grx web                            # 自动发现机器人，监听 0.0.0.0:8000
fourier-grx web --host 192.168.137.220     # 跳过自动发现，直接指定机器人 IP
fourier-grx web --port 8080                # 修改 web 服务端口
fourier-grx web --bind 127.0.0.1           # 修改 web 服务监听地址
```

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--host` | 无 | **机器人的 IP 地址**。不填时通过 UDP 9527 广播自动发现 |
| `--robot-port` | `5566` | 机器人的 UDP 数据端口 |
| `--bind` | `0.0.0.0` | **web 服务的监听地址**，保持默认即可供局域网访问 |
| `--port` | `8000` | web 服务的监听端口 |

> ⚠️ **注意**：`--host` 指向机器人，`--bind` 指向 web 服务自身，两者含义不同，不要混用。

启动后，同一局域网内的电脑浏览器访问 `http://<机器人IP>:8000` 即可打开界面。`Ctrl+C` 退出。
