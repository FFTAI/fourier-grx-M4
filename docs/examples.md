---
layout: default
title: 示例代码
nav_order: 2
has_children: true
has_toc: true
---

# 示例代码

* TOC
{:toc}

本页说明示例代码的来源、运行环境与入口。

示例代码来自两个位置：

- 本仓库的 `demo/` 目录提供 User API、Developer API、UDP 纯 socket 示例和离线步态轨迹编辑器，各接口页面会说明具体的获取与运行方法。
- 外部 [Wiki-GRx-Deploy](https://github.com/FFTAI/Wiki-GRx-Deploy.git) 仓库的 `FourierM4L` 分支提供更多 M4L 机型示例；`FourierM4` 分支对应已停止维护的旧版 `fourier-m4`，当前 `fourier-grx` 不提供 M4 机型实现。

这些示例适用于不同层次的开发需求，请根据接口类型、机器人型号和运行环境选择。

## 示例入口

- [User 接口示例](/fourier-grx-M4/docs/examples/user)：适用于高层应用开发，可在机器人主控电脑或同一局域网内的其他电脑上运行。
- [Developer 接口示例](/fourier-grx-M4/docs/examples/developer)：适用于底层开发，需要在机器人主控电脑上运行。
- [UDP 示例（纯 Python socket 实现）](/fourier-grx-M4/docs/examples/user#udp-纯-socket-示例无-sdk-依赖)：只用 Python 标准库与机器人通信，不需要安装 `fourier_grx` SDK，适合在不想搭建 SDK 环境的电脑上快速验证协议。
- [步态轨迹编辑器（离线）](/fourier-grx-M4/demo/gait-editor/)：在浏览器中拖动关节轨迹、预览步态动画，并按指定频率导出 CSV / JSON；不连接真机。
- 如需查看接口字段和协议说明，请结合[参考指南](/fourier-grx-M4/docs/reference)一起阅读。

## 外部示例代码仓库

以下命令用于同步 `Wiki-GRx-Deploy` 中的 M4L 机型示例；运行本仓库 `demo/` 中的示例时，无需再克隆该外部仓库。

### M4L 系列机器人

```bash
# 在机器人主控电脑 $HOME 目录下执行
git clone https://github.com/FFTAI/Wiki-GRx-Deploy.git --branch=FourierM4L
cd $HOME/Wiki-GRx-Deploy
```

> ℹ️ 建议同步到 `$HOME` 目录下，方便与 `fourier-grx` 的安装目录并列管理。

> ℹ️ **旧版 M4**：`FourierM4` 分支属于旧版 `fourier-m4`（已停止维护）。当前 `fourier-grx` 的配置与代码只包含 M4L 机型，不提供 M4 机型实现；旧版安装方式与版本状态见 [Fourier-M4 固件](/fourier-grx-M4/docs/release/fourier-m4)。

## 二次开发环境配置

`fourier-grx` 工具提供了 `fourier-grx setup_uv` 命令，用于一键搭建基于 [uv](https://docs.astral.sh/uv/) 的 Python 3.11 开发环境，供机器人二次开发使用。

```bash
# 1. 在机器人主控电脑上搭建开发环境（需联网）
fourier-grx setup_uv

# 2. 激活该环境（虚拟环境固定位于 $HOME/fourier-grx/.venv）
source $HOME/fourier-grx/.venv/bin/activate

# 3. 验证 fourier_grx 可以正常导入，无输出即为成功
python -c "import fourier_grx"
```

补充说明：

- 若需要 Python 3.10 环境，改用 `fourier-grx setup_uv_py310`，虚拟环境位置不变。
- `setup_uv` / `setup_uv_py310` 会安装 CPU 版 `torch`，并在 `$HOME/fourier-grx/whl` 存在时安装其中的 `fourier_core-*.whl` 和 `fourier_grx-*.whl`。当前打包脚本生成的 zip/deb 不包含 `whl/` 目录，目录不存在时脚本只打印警告并跳过 wheel 安装；需要手动搭建时，可按 `fourier-grx` 源码仓库的 `pyproject.toml` 安装其余依赖，再从源码或匹配版本的 wheel 安装 `fourier-core` / `fourier-grx`。
- 判断当前环境是否已就绪：`python -c "import fourier_grx"` 能成功导入即可运行本仓库的 SDK 示例；`demo/udp` 下的示例不需要该环境。
