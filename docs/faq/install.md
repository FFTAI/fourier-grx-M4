---
layout: default
title: 安装问题
parent: 常见问题
nav_order: 6.2
---

# 安装问题

## 安装过程中断

**现象**：安装或配置过程中按 `Ctrl+C`、SSH 断开、终端意外退出，或过程报错退出。

**处理**：

1. 先确认当前配置是否保留。自 `fourier-grx` v4.4.100 起，部署层执行 `config.sh` 期间发生配置失败、脚本退出或收到 INT / TERM / HUP 时，脚本优先从 `~/fourier-grx-bak/run.sh` 恢复安装前的 `robot_type`、`robot_version`、`run_type`；没有可用旧配置时才回退到包内备份。执行 `fourier-grx list` 核对当前配置。
2. 配置缺失或不正确时，重新执行 `fourier-grx config` 选择随包提供的组合；需要重新部署时可重新运行 `fourier-grx install`，它会先把现有 `~/fourier-grx` 备份为 `~/fourier-grx-bak`。
3. 不要连续多次重跑安装：每次 `fourier-grx install` 都会覆盖 `~/fourier-grx-bak`。如果唯一可用的旧配置只存在于备份中，请先另存备份再重试。
4. 若输出包含 `ERROR: ... is missing after unzip`、`ERROR: cannot back up/write run.sh` 等部署错误，检查磁盘空间、目录权限和安装包完整性；必要时重新安装 `.deb` 后再运行 `fourier-grx install`。

## 安装过程中网络或系统环境配置失败

**现象**：`fourier-grx install` 输出以下一种或多种提示，但最后仍可能继续完成：

- 网络连接不正常，环境软件安装跳过，请检查网络连接。
- `未找到有线网络连接！`
- `apt` / `nmcli` / `sudo` 相关错误
- 安装完成后 `ip addr` 显示没有 `192.168.137.220/24`，或网卡仍为 DHCP

**原因**：部署层的 `setup.sh` 会尽力执行系统依赖、IPv6 关闭和静态 IP 配置，但子脚本失败通常不会中止整个安装流程。因此出现 `fourier-grx installation completed` 不代表所有系统环境步骤都已成功。

**处理**：

1. 查看完整安装输出，确认失败的是网络、`apt`、IPv6 还是静态 IP 步骤。
2. 检查当前网络：`ip addr`、`nmcli connection show`、`ping www.baidu.com`；无线/有线网卡名称以实际 `ip link` 输出为准。
3. 无外网时无法执行 `apt` 安装和 `fourier-grx update`。先按[网络连接与远程登录](/fourier-grx-M4/docs/usage/network_connection)恢复上位机网络共享，再按需重试安装或单独安装缺失软件包。
4. 没有有线连接配置时，`setup_static_ipv4.sh` / `setup_disable_ipv6.sh` 会提示 `未找到有线网络连接！`。确认网卡已识别且 NetworkManager 中存在 Ethernet 连接，再按[网络配置](/fourier-grx-M4/docs/faq/network#外网访问配置)手动配置或重新启用共享。
5. 静态 IP 未生效时，按[外网访问配置](/fourier-grx-M4/docs/faq/network#外网访问配置)使用 `nmcli` 切换到 DHCP 后再切回静态地址，并确认 SSH 已重新连接。
6. 包含 `sudo` 的步骤请以登录用户运行整个 `fourier-grx` 命令，由脚本内的 sudo 步骤按需询问密码；不要使用 `sudo fourier-grx install`。

## 固件更新提示 dpkg 前端锁被占用

**现象**：执行 `fourier-grx update` 后，安装包已下载并通过校验，但安装阶段报错并退出：

```text
dpkg: 错误: dpkg 前端锁 已被另一个 pid 为 7310 的进程加锁
错误：安装失败 / Error: Installation failed
```

其中 PID 仅为示例，实际数值可能不同。该错误表示 dpkg 前端锁正被另一个进程占用。

**解决方案**：

1. 保存其他工作，确认没有正在进行的系统更新或软件安装。
2. 执行 `sudo reboot` 重启系统。
3. 重启后重新登录，再次执行 `fourier-grx update`，选择刚才要安装的版本。

> 注意：不要手动删除 `/var/lib/dpkg/lock-frontend` 等 dpkg 锁文件，以免损坏软件包管理状态。

## 安装或更新时 SSH 突然断开

**现象**：通过 SSH 远程执行 `fourier-grx install` 或 `fourier-grx update`，一段时间后终端卡住并提示连接断开。

**原因**：部署层会重新配置有线网络：设置静态地址 `192.168.137.220/24`，并用 `nmcli connection down/up` 重新激活连接。如果 SSH 正通过这条有线连接，会话会随之中断，安装进程也可能随会话一起结束。

安装或更新前应先停止机器人任务并做好机械支撑。

**解决方案**：

1. 安装和更新首选机器人主控电脑的本机终端（连接显示器和键盘）。
2. 只能远程操作时，若系统里已有 `tmux`，先在 `tmux` 会话中执行命令；连接断开后重新 `ssh cat@192.168.137.220`，用 `tmux attach` 回到原会话查看进度。
3. 重连后先执行 `fourier-grx list` 确认机器人型号与运行模式；确认配置缺失或不对时，再执行 `fourier-grx config` 重新配置。
4. 不要因为连接断开就反复重装：`fourier-grx install` 会先把现有 `~/fourier-grx` 备份到 `~/fourier-grx-bak`，并覆盖已有备份。若上一次安装已把唯一的旧配置留在这个目录，重复安装会将其覆盖。

## 固件更新提示发布索引不可用并退回逐个探测

**现象**：执行 `fourier-grx update` 后，在「正在检查更新...」之后出现：

```text
发布索引不可用，退回逐个探测 / index unavailable, falling back to probing
```

**原因**：客户端从 v4.4.77 起通过发布索引 `https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/manifest.json` 获取该变体的完整版本列表、发布性质和 `sha256`。设备无法访问该地址时，就会输出该提示并退回旧版逐版本 HEAD 探测。该提示表示**发布索引读取失败**，不等同于安装包无法下载，命令可能仍能继续列出探测到的版本。

**常见原因是上位机共享网络没有成功**：Windows 上位机没有把外网共享给 LubanCAT 控制器、共享网卡被重启或切换后失效，或 IPv6 / 域名解析异常，导致控制器无法访问外网。其他可能原因包括设备侧代理或 HTTPS 证书异常、系统时间不正确，或发布索引暂时不可用。

**影响**：

- 回退探测只覆盖有限的版本号窗口，停在较旧版本时可能看不到后续部分补丁版本；
- 探测得到的候选标注为「发布性质未知」，无法区分正式版本 / 内测构建 / 预发布；
- 索引中没有该版本的 `sha256` 记录，选中后会提示「索引里没有这个版本的 sha256 记录，跳过校验」并跳过下载校验。

**解决方案**：

1. 先确认上位机共享网络是否成功：在设备上执行 `ping www.baidu.com`。若无法解析域名或不可达，多为上位机共享网络未生效，请参照[网络连接与远程登录](/fourier-grx-M4/docs/usage/network_connection)重新开启共享（必要时关闭 Windows 共享网卡的 IPv6），或按[下载固件无法解析域名](#下载固件无法解析域名)逐项排查。
2. 确认设备能上网后，再检查发布索引的 HTTPS 访问：

    ```bash
    curl -I --max-time 10 https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/manifest.json
    ```

    正常应返回 `HTTP/1.1 200 OK` 或 `HTTP/2 200`。若 `ping` 正常但仍无法读取索引，请检查设备代理、系统时间与证书配置，或稍后重试。
3. 先等待回退探测结束。若仍能列出目标版本且版本号确认无误，可以继续安装；但这会跳过 `sha256` 校验，不建议在无法确认来源时安装。网络恢复后重新执行 `fourier-grx update`，确认不再提示回退，且候选版本带有发布性质标注。
4. 已知目标版本时可直接执行 `fourier-grx update <version>`；若索引仍不可用，同样会跳过校验。设备完全离线时，可在可联网电脑下载 `.deb` 并核对发布索引中的 `sha256` 后拷贝到设备，再按[固件更新 · 方式二](/fourier-grx-M4/docs/quickstart/firmware_update#方式二手动安装软件包)手动安装。

## 更新包下载、校验或版本选择失败

**现象**：执行 `fourier-grx update` / `fourier-grx update <version>` 时出现以下一种或多种提示：

```text
下载中断，2 秒后断点续传（第 n/5 次）/ download interrupted, resuming in 2 s (attempt n/5)...
错误：下载失败 / Error: Download failed
错误：校验和不匹配，已放弃安装 / Error: sha256 mismatch, install aborted
索引里没有这个版本的 sha256 记录，跳过校验 / no sha256 in index, skipping verification
错误：版本 X.Y.Z (variant) 不存在或无法访问
错误：无法读取软件包变体信息（X-Variant 字段不存在）
错误：未检测到通过 dpkg 安装的 fourier-grx
```

**处理**：

1. **下载中断**：脚本会对当前 `.deb` 最多尝试 5 次断点续传，每次最多 600 秒。先确认网络稳定、磁盘有足够空间；全部失败后重试 `fourier-grx update`，或改用[固件更新 · 方式二](/fourier-grx-M4/docs/quickstart/firmware_update#方式二手动安装软件包)手动下载。
2. **校验和不匹配**：安装脚本会删除临时文件并放弃安装。不要修改或绕过校验；重新检查网络/代理后重试，确认安装包变体与当前 `X-Variant` 一致。若持续不匹配，保留期望/实际 `sha256` 联系技术支持。
3. **索引里没有 `sha256` 记录、跳过校验**：通常与发布索引不可用同时出现，先按[发布索引不可用](#固件更新提示发布索引不可用并退回逐个探测)恢复索引访问再重试；索引恢复前的候选包不要作为长期安装来源。
4. **版本不存在或无法访问**：确认版本号存在且属于当前变体；预发布版本使用 `<version>-prerelease`。旧版本若缺少 `X-Variant`，先用 `sudo dpkg -i` 安装一个较新的 `.deb`，再使用 `fourier-grx update`。
5. **未检测到 dpkg 安装**：说明当前系统没有通过 `.deb` 安装 `fourier-grx`，或 `dpkg` 记录损坏；按[固件安装](/fourier-grx-M4/docs/quickstart/firmware_install)重新安装软件包。

## 更新显示成功但机器人仍运行旧版本

**现象**：`fourier-grx update` 提示安装成功，`fourier-grx version` 也显示新版本号，但机器人实际运行的仍是旧版本。

**原因**：`fourier-grx version` 读取的是 dpkg 软件包版本，实际运行的是 `~/fourier-grx/` 中部署的内容。自 **v4.4.93** 起，只有交互式终端中的 `update` 会在 `dpkg` 成功后自动完成部署层；非交互终端或设置了 `FOURIER_GRX_NO_AUTO_INSTALL=1` 时，只安装了软件包。已经部署新版本但尚未重启控制程序时，正在运行的进程也仍是旧版本。

**解决方案**：

1. 先确认更新方式：使用 **v4.4.93 之前的客户端**、非交互终端，或设置了 `FOURIER_GRX_NO_AUTO_INSTALL=1` 时，以登录用户执行 `fourier-grx install`（不要加 `sudo`）完成部署，并选择沿用 `~/fourier-grx-bak` 中的旧配置；若交互式终端中的更新已明确完成自动部署，不要重复执行 `install`，直接进入下一步。
2. 确认机器人处于安全状态后，先执行 `fourier-grx stop`，再按原运行方式执行 `fourier-grx start` 或 `fourier-grx background`；也可以直接重启系统。
3. 查看新一次启动日志开头的 `fourier_grx version:` 一行，确认实际运行版本；日志位于 `~/fourier-grx/log/`。

## 避免使用 sudo 运行 fourier-grx 管理命令

**现象**：用 `sudo fourier-grx ...` 执行管理命令后，配置改动没有生效，开机自启动也没有按预期工作。

**原因**：工具以 `$HOME/fourier-grx` 作为部署目录，开机自启动写入当前用户的 `crontab`。在 Ubuntu 默认 `sudo` 配置下，`$HOME` 会切换为 `/root`，命令读写的是 `/root/fourier-grx`，`@reboot` 条目也写进 root 的 `crontab`；登录用户这边既看不到这些改动，重启后还可能因为 `/root/fourier-grx/run.sh` 不存在而无法自启动。

**解决方案**：

1. 只有系统层面的步骤需要 `sudo`（`update` 中是 `dpkg` 安装，`install` 部署时是 `apt`、`nmcli` 等）；`fourier-grx update` 会在执行 `dpkg` 时自行提示输入密码，不要把 `sudo` 加在整条命令前。
2. `install`、`config`、`list`、`start`、`stop`、`background`、`enable_service`、`disable_service`、`setup_uv`、`setup_uv_py310`、`uninstall`、`version`、`web` 均以登录用户运行。
3. 已经误用 `sudo` 时先做只读检查：`ls ~/fourier-grx`、`sudo ls /root/fourier-grx`、`crontab -l`、`sudo crontab -l`，确认配置和自启动条目落在哪里；若确认存在 `/root/fourier-grx`，先用 `sudo cp -a /root/fourier-grx ~/fourier-grx-sudo-bak` 备份，再以登录用户重新执行 `fourier-grx install`，必要时重新执行 `fourier-grx enable_service`。确认清楚并完成备份前，不要删除 `/root/fourier-grx` 或修改 root 的 `crontab`。

## 机型配置失败

**现象**：安装时提示输入数字配置机型，输入后报配置错误并退出。

**解决方案**：

1. 确认输入符合提示：机器人型号、副版本用**数字编号**，主版本与运行模式还可用 **A/B/C 字母**；不要输入选项名称文本
2. 重启安装程序后重新配置

## 配置组合不存在或旧配置不可用

**现象**：执行 `fourier-grx config`、`fourier-grx install` 或自动部署时出现：

- `ERROR: 配置文件不存在: <路径>`，后面列出可用配置
- `旧配置 (<型号> <版本> <模式>) 在新版本中不存在，请重新配置`
- `ERROR: 自动部署（--auto）在非交互终端下没有可沿用的旧配置，无法完成配置。`

**处理**：

1. 查看错误后列出的「可用配置」，重新执行 `fourier-grx config` 选择随包提供的型号、版本和运行模式组合；例如 M4L 可能不提供 `teleoperation` 配置。
2. 不存在的旧配置不会自动迁移。如果旧配置对应文件已被移除，按实际随包配置重新选择；旧目录仍会保留在 `~/fourier-grx-bak`。
3. 在非交互终端（脚本、CI、无 TTY 的远程命令）执行自动部署时，若没有可沿用的旧配置，需先在登录终端完成一次 `fourier-grx config`，再重新运行安装或更新；或按[固件更新](/fourier-grx-M4/docs/quickstart/firmware_update)使用交互式终端操作。
4. 配置脚本使用原子写入；失败时保留原有 `run.sh`。不要手动拼接 `robot_type` / `robot_version` / `run_type` 后启动，优先用 `fourier-grx config`。

## 下载固件无法解析域名

**现象**：在 LubanCAT 上执行 `wget` 等下载命令时，提示 `域名解析出现暂时性错误` 或 `无法解析主机地址`，无法访问外网。

**解决方案**：

1. 确认镜像烧录的是 [20260805_ubuntu-22.04-desktop-arm64-lubancat-4.img.xz](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/20260805_ubuntu-22.04-desktop-arm64-lubancat-4.img.xz)
2. 执行 `ifconfig`，确认 IP 地址为 `192.168.137.xxx` 网段
3. 尝试 `ping www.baidu.com`。如果 ping 不通，说明上位机没有成功共享网络给 LubanCAT，需要重启上位机的网络共享，具体配置步骤见 [网络连接与远程登录](/fourier-grx-M4/docs/usage/network_connection)
4. 如果仍无法解析，在 Windows 上位机连接 LubanCAT 的有线网卡上关闭 IPv6，操作方法见 [关闭 Windows 上位机有线网 IPv6](/fourier-grx-M4/docs/faq/network#关闭-windows-上位机有线网-ipv6)
5. 如果以上步骤仍无法访问，尝试整机重启
