---
layout: default
title: 开发环境问题
parent: 常见问题
nav_order: 6.6
---

# 开发环境问题

本文面向在机器人主控电脑或同一局域网开发机上配置 User API 与 Python 开发环境的开发者，说明通信连接失败和运行环境依赖缺失的排查方法。

## 用户接口通信问题

**现象**：User API 示例长时间停在 `等待连接到机器人...`，或始终不打印 `已连接到机器人 <机器人IP>:5566`。

按以下顺序排查。

### 1. 网络连接

- 使用有线网口连接机器人；排查时断开无线网卡，避免双网卡路由冲突。
- 确认本机与机器人处于同一网段。机器人默认静态地址为 `192.168.137.220/24`，本机需配置同子网地址（如 `192.168.137.0/24` 内的其他地址）。
- 广播发现不跨越路由器，跨子网时无法自动发现机器人。

静态地址与网卡配置见[网络配置](/fourier-grx-M4/docs/faq/network#外网访问配置)。

### 2. 通信配置与端口

在机器人主控电脑上检查当前生效配置中的通信字段：

```yaml
dynalink:
  enable: true

communication:
  enable: true
  type: "socket"
```

- `communication.enable` 必须为 `true`；User API 使用 socket 后端，`communication.type` 为 `"socket"`。
- 机器人监听 UDP `5566`（数据），自动发现使用 UDP `9527`（广播）；本机与机器人的防火墙需放行这两个端口。

M4L Real 后端（P1 / T1 / T2）随包的 `release`、`debug`、`sdk` 配置已启用通信；自定义配置缺少 `communication` 段时需补上。字段含义与数据流见[通信接口](/fourier-grx-M4/docs/reference/communication#配置文件参数)。

### 3. 配置与服务状态

1. 执行 `fourier-grx list`，查看当前生效的 `config file path` 与运行模式；User 接口示例使用 `sdk` 运行模式。
2. 确认控制程序已启动：`fourier-grx start` 的终端持续显示当前任务且进程不退出。通过 `fourier-grx background` 启动时，查看 `~/fourier-grx/log/` 下的最新日志。
3. 配置路径或运行模式不正确时，执行 `fourier-grx config` 重新选择，然后重启控制程序。

命令说明见[命令行工具](/fourier-grx-M4/docs/reference/command_line_tool)。

### 4. 仍无法连接时

收集以下信息后联系技术支持：

- `fourier-grx list` 的完整输出（含 `config file path`、运行模式）
- `fourier-grx version` 输出
- 本机与机器人的 IP 地址、子网掩码
- 当前配置文件中的 `dynalink` 与 `communication` 段
- `~/fourier-grx/log/` 下的最新日志
- 客户端打印的完整错误信息

## 依赖问题

**现象**：导入 `fourier_grx` 时报 `ImportError: GLIBC_2.34 not found`。

**原因**：`fourier_grx` 相关 wheel / 二进制面向 Ubuntu 22.04 构建基线，运行环境要求 glibc 2.34 及以上；低于该版本时无法加载。

### 确认 glibc 版本

```bash
ldd --version | head -n 1
```

输出中的版本号需不低于 `2.34`，Ubuntu 22.04 LTS 满足该要求。

### 处理

| 场景 | 做法 |
|------|------|
| 系统版本过低 | 升级到 Ubuntu 22.04 LTS 或满足 glibc 要求的更高版本，再执行 `fourier-grx setup_uv` 重建环境 |
| 需要保留旧系统 | 在与构建基线一致的环境中安装并运行 wheel，例如 Ubuntu 22.04 容器或 glibc ≥ 2.34 的主机 |
| 本地编译源码 | 安装 `build-essential` 获取编译器与头文件 |

```bash
sudo apt update && sudo apt install build-essential
```

`build-essential` 只提供编译工具链，不会升级 glibc，不能修复该导入错误。

系统要求（以 `fourier-grx` 仓库 README 为准）：

- 推荐：Ubuntu 22.04 LTS
- 最低：glibc 2.34（`fourier-grx setup_uv` 使用的部署脚本 `release/setup_uv_env.sh` / `release/setup_uv_env_py310.sh` 不校验发行版或 glibc 版本，需自行确认；源码仓的 `shells/setup_uv_env.sh`（由 `install_env.sh` 调用）会通过 `ldd --version` 检查，低于 2.34 时提示 `请在 Ubuntu 22.04 或更高版本系统上进行开发。` 并退出 1）
- 其他发行版与未验证版本：未验证

## `setup_uv` / `setup_uv_py310` 失败

**现象**：执行 `fourier-grx setup_uv` 或 `fourier-grx setup_uv_py310` 时出现：

- `错误：未找到 $FOURIER_GRX_HOME 目录，请确认 fourier-grx 已正确安装`
- `错误：uv 安装失败`
- `错误：uv 虚拟环境创建失败`
- `警告：未找到 $FOURIER_GRX_HOME/whl 目录，跳过 whl 包安装`
- 激活环境后导入 `fourier_grx` 仍失败（glibc 问题见上一节）

**排查步骤**：

1. 确认已先完成软件包和部署层安装：`ls ~/fourier-grx` 应存在，`fourier-grx list` 可输出配置；没有安装时先执行[固件安装](/fourier-grx-M4/docs/quickstart/firmware_install)。
2. 确认联网和命令可用：`ping www.baidu.com`、`curl -I https://astral.sh/uv/install.sh`、`uv --version`。脚本安装 `uv` 后命令可能在 `~/.local/bin`，重新登录或执行 `source ~/.local/bin/env` 后再试。
3. 检查 Python 与磁盘空间：`python3 --version`（3.11 或 3.10 版本）、`df -h`。虚拟环境创建失败时确认 `~/fourier-grx/.venv/bin/activate` 是否存在；目录残缺时先备份再重建。
4. 确认 `~/fourier-grx/whl/` 是否存在。`setup_uv_env.sh` / `setup_uv_env_py310.sh` 只在该目录存在时安装其中的 `fourier_core-*.whl` 和 `fourier_grx-*.whl`，目录缺失时打印警告并跳过 wheel 安装（当前 `Makefile` 生成的 zip 不包含 `whl/` 目录）。出现该警告时，需要自行将匹配版本的 wheel 放入 `~/fourier-grx/whl/`，或按 `fourier-grx` 源码仓库从源码安装 `fourier-core` / `fourier-grx`；仅重装 `.deb` 不会生成该目录。
5. `torch` 下载或安装失败通常是无法访问 PyTorch 软件源或磁盘不足；检查代理/网络和磁盘后重新运行同一 `setup_uv` 命令。若仍显示 `ImportError: GLIBC_2.34 not found`，按上一节处理。

## 相关链接

- [User 接口示例](/fourier-grx-M4/docs/examples/user)：运行方法与预期输出
- [通信接口](/fourier-grx-M4/docs/reference/communication)：通信字段、端口与网络建议
- [网络配置](/fourier-grx-M4/docs/faq/network)：静态 IP 与有线、无线网络切换
- [二次开发环境配置](/fourier-grx-M4/docs/examples#二次开发环境配置)：`setup_uv` 与 wheel 位置
- [命令行工具](/fourier-grx-M4/docs/reference/command_line_tool)：`list`、`start`、`background`、`config`
