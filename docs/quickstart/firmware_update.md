---
layout: default
title: 固件更新
parent: 快速开始
nav_order: 1.3
has_toc: true
---

# 固件更新

* TOC
{:toc}

本页说明已完成首次安装的设备如何升级 `fourier-grx` 固件版本；全新设备或尚未完成首次安装时，请按[固件安装](/fourier-grx-M4/docs/quickstart/firmware_install)操作。

## 前提

- 设备已完成首次安装，有线网络为静态 IP `192.168.137.220/24`，`fourier-grx` 命令可正常运行。
- 使用 `fourier-grx update` 时，设备需能访问外网；无法访问时改用手动安装。
- 记录当前配置，便于更新后核对：

```bash
fourier-grx list
```

> ⚠️ **注意**
>
> - 部署层会无条件重跑 `setup_static_ipv4.sh`，将有线网口重置为静态 IP `192.168.137.220/24`、网关 `192.168.137.1`、DNS `8.8.8.8,8.8.4.4`。此前手动修改过这些参数时，先记录再更新。
> - 该脚本会重启有线连接，通过这条链路建立的 SSH 会话将中断。优先使用机器人主控电脑的本机终端，或在 `tmux` 中执行；更新前停止机器人任务并做好机械支撑。详见[安装或更新时 SSH 突然断开](/fourier-grx-M4/docs/faq/install#安装或更新时-ssh-突然断开)。

## 方式一：使用 `fourier-grx update`（推荐）

`fourier-grx update` 从已安装的 deb 读取当前版本和机型变体（`X-Variant`），查询发布索引 `grx/manifest.json`，一次列出该变体的全部后续版本并标注发布性质（正式版本 / 内测构建 / 预发布）。

索引不可用时退回按版本号逐个探测，候选标注为发布性质未知。选中版本后，索引中有 `sha256` 记录时先校验再执行 `sudo dpkg -i`，无记录时提示后跳过校验。

> ℹ️ **版本兼容性**
>
> v4.4.93 起交互式终端中的 `update` 在 `dpkg` 成功后自动部署（之前版本需手动运行 `fourier-grx install`），v4.4.77 起从发布索引读取版本列表，v4.4.53 起支持 `<version>-prerelease` 语法（更早版本需用 `sudo dpkg -i` 安装预发布包），v4.4.78 起 `fourier-grx version` 输出可追溯字段；完整变更见[更新日志](/fourier-grx-M4/docs/changelog)。

| 目的 | 命令 | 示例 |
|------|------|------|
| 列出可升级版本并交互式安装 | `fourier-grx update` | — |
| 安装指定版本 | `fourier-grx update <version>` | `fourier-grx update 4.4.53` |
| 安装预发布构建 | `fourier-grx update <version>-prerelease` | `fourier-grx update 4.4.53-prerelease` |
| 查看命令帮助 | `fourier-grx update --help` | — |

交互式列表按版本号升序，末行标注 `← 最新 latest`，每行标注发布性质；输入编号安装对应版本，直接回车安装最新版本，输入 `n` 取消。

指定版本时，机型变体自动从当前安装包读取。预发布构建不会出现在自动探测结果中，只能显式指定；该写法将变体末段替换为 `prerelease`，机型部分仍取自当前安装包。渠道规则见[命令行工具 · 预发布渠道](/fourier-grx-M4/docs/reference/command_line_tool#预发布渠道)。

`update` 的自动部署在 `dpkg` 成功后执行：先把现有 `~/fourier-grx` 备份为 `~/fourier-grx-bak`（覆盖旧备份），再解压新版本并沿用备份中的旧配置；新版本没有对应配置文件时，改为询问机器人型号、版本和运行模式。

非交互终端或设置 `FOURIER_GRX_NO_AUTO_INSTALL=1` 时，`update` 只完成软件包层，需继续执行 `fourier-grx install`。

## 方式二：手动安装软件包

设备无法访问外网（`fourier-grx update` 探测失败）或需要安装指定历史版本时使用。与[固件安装](/fourier-grx-M4/docs/quickstart/firmware_install)相比，本流程无需处理安装前的网络模式切换；其余安装与机型配置细节以安装页为准。

1. 从[固件发布](/fourier-grx-M4/docs/release)选择版本，下载对应的 `.deb`（示例为 4.4.53，按实际版本替换 URL）；设备不能联网时，先在可联网的电脑下载再拷贝到主控电脑：

    ```bash
    wget https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/fourier-grx-4.4.53-linux-arm64-cpu-m4l-blaze.deb
    ```

2. 安装软件包：

    ```bash
    sudo dpkg -i fourier-grx-xxx.deb  # xxx 为具体版本号
    ```

3. 以登录用户部署运行内容，不要加 `sudo`：

    ```bash
    fourier-grx install
    ```

若 `~/fourier-grx-bak` 中有可用配置，`fourier-grx install` 会询问是否沿用其中的机器人型号、版本和运行模式；选择重新配置或没有旧配置时，按更新前 `fourier-grx list` 的记录填写。型号与运行模式说明见[固件安装 · 机器人型号配置](/fourier-grx-M4/docs/quickstart/firmware_install#机器人型号配置)，备份与部署细节见[安装的两个层次](/fourier-grx-M4/docs/reference/command_line_tool#安装的两个层次)。

> ⚠️ **注意**
>
> 只执行 `dpkg -i` 不会让机器人运行新版本；`fourier-grx` 实际运行 `~/fourier-grx/` 中已部署的内容，必须完成第 3 步。

## 验证

1. 启动控制程序；若它仍在运行，先停止：

    ```bash
    fourier-grx stop       # 若控制程序仍在运行
    fourier-grx start      # 或 fourier-grx background
    ```

2. 核对配置与版本：

    ```bash
    fourier-grx list
    fourier-grx version
    ```

`fourier-grx list` 的机器人型号、版本和运行模式应与更新前记录一致。`fourier-grx version` 显示软件包版本及可追溯字段：

```text
version: 4.4.103
branch:  m4-lfs
variant: linux-arm64-cpu-m4l-blaze
release: stable（正式版本 official release）
commit:  615eb4b31c20-clean
built:   2026-12-22T07:05:02Z
```

3. 查看启动日志开头的 `fourier_grx version:` 行，确认控制程序实际运行的版本；日志位于 `~/fourier-grx/log/`。`fourier-grx version` 读取软件包版本，不能替代这一步。

## 故障处理

| 现象 | 处理 |
|------|------|
| `fourier-grx update` 无法读取发布索引或探测失败 | 确认设备可访问外网；出现「发布索引不可用，退回逐个探测」时多为上位机共享网络未成功，回退候选也无发布性质和 `sha256` 校验。先按[网络连接与远程登录](/fourier-grx-M4/docs/usage/network_connection)恢复网络并重试，详见[发布索引不可用并退回逐个探测](/fourier-grx-M4/docs/faq/install#固件更新提示发布索引不可用并退回逐个探测)；仍失败时改用方式二。 |
| SSH 会话中断 | 重新连接后先执行 `fourier-grx list` 核对配置；不要因断线直接重跑 `fourier-grx install`。完整步骤见[安装或更新时 SSH 突然断开](/fourier-grx-M4/docs/faq/install#安装或更新时-ssh-突然断开)。 |
| 提示安装成功但机器人仍运行旧版本 | 若更新只完成了软件包层，先运行 `fourier-grx install`；随后停止并重启控制程序，查看启动日志确认版本。详见[更新显示成功但机器人仍运行旧版本](/fourier-grx-M4/docs/faq/install#更新显示成功但机器人仍运行旧版本)。 |
| `dpkg` 前端锁被占用 | 重启系统后重新执行 `fourier-grx update`；不要删除 `/var/lib/dpkg/lock-frontend` 等锁文件。详见[固件更新提示 dpkg 前端锁被占用](/fourier-grx-M4/docs/faq/install#固件更新提示-dpkg-前端锁被占用)。 |
| 机器人型号或运行模式配置错误 | 执行 `fourier-grx config` 重新选择；配置项说明见[固件安装 · 机器人型号配置](/fourier-grx-M4/docs/quickstart/firmware_install#机器人型号配置)。 |

## 相关链接

- [固件发布](/fourier-grx-M4/docs/release)：版本列表与更新内容
- [固件安装](/fourier-grx-M4/docs/quickstart/firmware_install)：全新设备安装与机器人型号配置
- [命令行工具](/fourier-grx-M4/docs/reference/command_line_tool)：`update` 用法、安装的两个层次与预发布渠道
- [安装问题](/fourier-grx-M4/docs/faq/install)：SSH 断开、dpkg 锁与版本未生效的排查
- [网络连接与远程登录](/fourier-grx-M4/docs/usage/network_connection)：无路由器时共享网络并通过 SSH 登录
- [运行模式](/fourier-grx-M4/docs/reference/run_type)：开发者模式与发布模式
