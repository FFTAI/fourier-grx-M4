# Fourier-GRX-M4

Fourier-GRX-M4 SDK 的中英文开发文档与示例代码仓库，面向傅利叶智能 M4L 系列机器人；M4 相关页面仅保留已停止维护的旧版 `fourier-m4` 资料。内容涵盖设备安装、User / Developer 接口、运动与标定任务、配置、日常运维和固件发布。

> 本仓库提供文档和示例，不包含 `fourier-grx` SDK 的核心实现。正式固件及安装方式请查看[固件发布](docs/release.md)。

## 在线文档

- [中文文档](https://fftai.github.io/fourier-grx-M4/)
- [English Documentation](https://fftai.github.io/fourier-grx-M4/docs/en/)

## 文档导航

- [快速开始](docs/quickstart.md)：按设备状态选择系统烧录、首次安装、固件更新或机型快速开始流程。
- [硬件系统](docs/hardware.md)：查阅机型与设备参数、执行器与传动（含类型、传动、协议和版本记录）、训练任务的机型参数差异，以及电气与安全链路。
- [示例代码](docs/examples.md)：了解 User、Developer 和 UDP 示例的运行方式与适用场景。
- [参考指南](docs/reference.md)：查阅通信接口、API、配置文件、运行模式和命令行工具。
- [任务描述](docs/tasks.md)：查阅任务 ID、触发方式、参数、状态接口与安全注意事项。
- [常用操作](docs/usage.md)：查阅校准、开机自启动、日志、数据记录和网络连接方法。
- [康复使用](docs/rehab.md)：面向治疗师的训练流程、模式选择、参数解释和停止标准。
- [设备集成](docs/integrations.md)：脑电 / BCI 等第三方设备与机器人联合使用的工程示例。
- [常见问题](docs/faq.md)：排查硬件、安装、初始化、网络与性能问题。
- [固件发布](docs/release.md)：获取正式固件、下载链接和版本历史。
- [更新日志](docs/changelog.md)：了解 SDK 与文档的重要更新。
- [许可证与使用条款](docs/license.md)：文档、代码、品牌素材和第三方资源的授权范围。

## 示例代码

本仓库的 `demo/` 目录提供可直接查阅和运行的示例：

| 目录 | 示例类型 | 依赖与运行位置 |
|------|----------|----------------|
| [`demo/user/`](demo/user) | User API 高层控制与状态读取 | 需要 `fourier_grx` 开发环境；机器人主程序保持运行，可在主控电脑或同一局域网内的电脑上执行 |
| [`demo/developer/`](demo/developer) | Developer API 底层硬件控制 | 需要 `fourier_grx` 开发环境；只能在机器人主控电脑上执行，运行前需停止机器人主程序 |
| [`demo/udp/`](demo/udp) | 纯 Python socket 通信 | Python 3.10+，无第三方依赖；需要机器人主程序启用 UDP 通信 |
| [`demo/gait-editor/`](demo/gait-editor) | 离线步态轨迹编辑与导出 | 纯前端、无第三方依赖；浏览器直接打开 `index.html` |

获取仓库：

```bash
git clone https://github.com/FFTAI/fourier-grx-M4.git
cd fourier-grx-M4
```

不同示例的启动顺序、配置要求和安全注意事项并不相同，运行前请阅读[示例代码文档](docs/examples.md)及对应接口页面。更多 M4L 机型示例位于 [Wiki-GRx-Deploy](https://github.com/FFTAI/Wiki-GRx-Deploy) 仓库的 `FourierM4L` 分支；`FourierM4` 分支属于旧版 `fourier-m4`（已停止维护）。

## 仓库结构

```text
├── index.md          # 中文文档首页
├── docs/             # 中文文档及 docs/en/ 英文文档
├── demo/             # User、Developer、UDP 示例与步态轨迹编辑器
├── assets/           # 文档图片、脚本和视频
├── _includes/        # 文档站自定义组件
├── _config.yaml      # Jekyll 与 just-the-docs 配置
├── LICENSE           # 文档许可证（CC BY-NC-SA 4.0）
├── LICENSE-code      # 代码许可证（MIT）
└── NOTICE.md         # 第三方组件、品牌素材与参考数据说明
```

## 参与贡献

欢迎通过 [Issue](https://github.com/FFTAI/fourier-grx-M4/issues) 或 Pull Request 反馈问题、修正文档和改进示例。提交前请阅读[贡献指南](docs/contributing.md)，并注意中英文文档同步、导航元数据和站内链接检查。

## 许可证

本仓库按内容类型分别授权：

| 内容 | 许可证 | 说明 |
|---|---|---|
| `docs/` 文档正文与原创插图 | [CC BY-NC-SA 4.0](LICENSE) | 公开阅读；允许非商业分享和改编；禁止商业使用 |
| `demo/`、站点代码、`tools/`、`tests/` | [MIT](LICENSE-code) | 允许商业使用；需保留版权与许可声明 |
| Logo、产品照片、截图、商标 | 保留所有权利 | 不在 CC BY-NC-SA 或 MIT 授权范围内 |
| 第三方组件与参考文献数据 | 各自许可证 | 见 [NOTICE.md](NOTICE.md) |

文档公开可读，但未经书面许可不得用于商业目的；商业授权请联系 [xin.chen@fftai.com](mailto:xin.chen@fftai.com)。

详细说明见[许可证与使用条款](docs/license.md)、[LICENSE](LICENSE)、[LICENSE-code](LICENSE-code) 和 [NOTICE.md](NOTICE.md)。
