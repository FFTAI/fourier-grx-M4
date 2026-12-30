---
layout: default
title: 更新日志
nav_order: 8
has_toc: true
---

# 更新日志

本文档记录了 Fourier-GRX-M4 SDK 及其文档的所有重要更新。

> **版本口径**
>
> - 本页包含两套独立编号：文档站版本 `v1.2.x` 随页面、导航与文档内容修订递增；固件版本 `fourier-grx 4.4.x` 随安装包构建递增。两者独立演进，不一一对应。
> - 条目按发布时间倒序排列；同一天发布的多条按版本号倒序。
> - 发布条目只保留用户可见变化、安装方式与兼容性。构建元数据（sha256、`X-Commit`、分支、测试数等）以[固件发布页](/fourier-grx-M4/docs/release/fourier-grx)对应版本小节为准，本页不复制。
> - 历史条目保留其发布时的原有格式，未按现行模板回改。

## 2026 年 12 月

### v1.2.101 (2026-12-30)

**fourier-grx 4.4.104 内测构建**（`blaze` 渠道）。最新正式版本仍为 **4.4.103**，继续提供长期支持。

- 随包的 M4L T2 启动脚本默认使用 `release` 配置，启用虚拟面板与虚拟用户输入。升级时沿用原配置的设备请核对实际运行模式。
- Web 面板新增 RESUME。PAUSE 会持续保持，解除暂停可能立即恢复轨迹回放。急停请求会报告本地发送失败，发送成功后仍需核对机器人状态。
- Web 面板保留下发期间的新编辑。持续故障的重复日志减少，保护动作和通信看门狗保持原有执行频率。
- UDP 行走示例会重发停止指令并等待任务结束反馈。中英文硬件文档的代码基线更新至 4.4.104。

内测安装请使用 `fourier-grx update 4.4.104`。详见[固件发布记录](/fourier-grx-M4/docs/release/fourier-grx#44104)。

### v1.2.100 (2026-12-22)

**发布**

- 📦 **`fourier-grx` v4.4.103 以正式版本重发**：以 `CHANNEL=stable` 从 `v4.4.103` 源码重新构建并覆盖同名对象，包内 `X-Release-Class` 转为 `stable`；此前带 `beta` 标记的同名对象已被覆盖，`fourier-grx update` 按索引里的新校验和取包，已装旧包的设备升级到同一版本号时会换成重发包。重建时依赖按首次构建的包版本固定，源码差异只有不进包体的 `release/channels.json`
- ✅ **上传前完成安装与启动验证**：在 Ubuntu 22.04 容器内执行 `dpkg -i`、`fourier-grx install` 与 35 秒 `fourier-grx start`，版本与可追溯字段正确、安装完成后控制循环与通信循环持续运行并出现 “You can start playing with the robot right now.”，日志无 `ERROR` / `Traceback`；验证通过后才覆盖线上对象与索引
- 🏷️ **tag `v4.4.103` 移到重发提交**：与当前发布包的 `X-Commit` 一致；tag 是强推改写，早先已拉取过 `v4.4.103` 的克隆要执行 `git fetch --tags --force` 才会更新本地引用
- 📄 两张发布页的 4.4.103 小节改为记录重发后的包身份，中英 4 处 `fourier-grx version` 样例输出同步为新值；`doc_version` 对齐为 v1.2.100。中英文同步

**发布页**：[Fourier-GRX 固件 4.4.103](/fourier-grx-M4/docs/release/fourier-grx#44103)（正式发布 · 长期支持）

### v1.2.99 (2026-12-22)

**发布**

- 📌 **4.4.103 追认为正式版本**：与 4.4.40、4.4.43、4.4.72、4.4.78 一并纳入长期支持，并作为新部署推荐版本。台账 `fourier-grx/release/channels.json` 与文档镜像 `tools/channels.json` 登记 `channel=stable` / `lts=true`，版本表 4.4.103 行转为加粗的「正式发布 · 长期支持」，4.4.79–4.4.102 内测构建的支持状态随之变为「不再支持」
- ✅ **发布索引已同步**：通过 `scripts/release_meta.py promote --version 4.4.103` 更新 COS 上的 `manifest.json` 与该产物的 `.meta.json`；`latest[linux-arm64-cpu-m4l-blaze].stable` 由 4.4.78 变为 4.4.103，其余产物记录不变
- ⚠️ **包体未重新构建**：4.4.103 的 `X-Release-Class` 仍是打包时写死的 `beta`，在该包上 `fourier-grx version` 照旧打印内测字样；发布性质以台账与发布索引为准
- 📄 中英发布页、版本汇总页（`docs/{,en/}release.md`）与发布页顶部/预发布渠道的正式版本集合叙述同步为五个版本，4.4.103 小节改写为「正式发布（由内测构建追认）」；站点 `firmware_version` 更新为 4.4.103，`doc_version` 对齐为 v1.2.99；DocsGPT 基准用例的正式版本清单与推荐版本同步更新。中英文同步

### v1.2.98 (2026-12-17)

**发布性质**：`fourier-grx` **v4.4.103 内测构建（`blaze` 渠道，非正式发布）**；当前正式版本仍为 **4.4.78**，本构建不替代正式版本。

**用户可见变化**

- **显式零值控制参数正常下发（fourier-core 3.3.2）**：`JointBase.flash_control_pid()` 改为按 `is not None` 判断，位置 / 速度 / 力矩 / PD 模式显式设置的 `0.0` 不再被跳过，`None` 仍沿用执行器原值
- **站立任务阻尼预热 `Kp=0` 生效**：站立姿态控制（4020）与膝受限站立（4300）的 0.2 s 预热阶段真正以 `Kp=0`（仅 `Kd` 阻尼）运行，预热后恢复 medium 档；站立任务页兼容性说明已同步
- **硬件实现基线同步**：硬件系统各页面与任务 / 运行时基准版本更新为 `fourier-grx` 4.4.103

**安装与兼容性**

- 安装包 `fourier-grx-4.4.103-linux-arm64-cpu-m4l-blaze.deb`（`linux/arm64`）；安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.103`
- 在 Ubuntu 22.04 环境构建
- ⚠️ 本版未做真机安装或运动验证；预热阶段 `Kp=0` 的实际下发仍需在支撑与急停就绪条件下确认
- 🏷 **站点版本**：`doc_version` 对齐为 v1.2.98

**发布页**：[Fourier-GRX 固件 4.4.103](/fourier-grx-M4/docs/release/fourier-grx#44103)（内测构建 · 支持中）

### v1.2.97 (2026-12-17)

**发布性质**：`fourier-grx` **v4.4.102 内测构建（`blaze` 渠道，非正式发布）**；当前正式版本仍为 **4.4.78**，本构建不替代正式版本。

**用户可见变化**

- **旋转关节标定位置保护窗口覆盖回程目标**：4104 / 4120 等标定任务每周期将当前指令目标并入位置保护窗口，且不钳制到标称限位，零点漂移时落在标称限位外的膝回程目标不再误触发位置保护并下电
- **T1 / T2 旋转自动校准分别注册**：新增 `TaskM4LT2RotaryJointAutoCalibrate`；算法模型回程字段与任务标志整理更名（`allow_position_target_beyond_limits`、`request_global_servo_off_on_failure`），移除未使用的未校准越界开关，行为不变
- **硬件实现基线同步**：硬件系统各页面与任务 / 运行时基准版本更新为 `fourier-grx` 4.4.102；[自动校准（旋转关节）](/fourier-grx-M4/docs/tasks/rotary_joint_auto_calibrate)兼容性说明同步

**安装与兼容性**

- 安装包 `fourier-grx-4.4.102-linux-arm64-cpu-m4l-blaze.deb`（`linux/arm64`）；安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.102`
- 在 Ubuntu 22.04 环境构建
- ⚠️ 本版未做真机旋转标定验证；零点漂移场景仍需在支撑与急停就绪条件下确认
- 🏷 **站点版本**：`doc_version` 对齐为 v1.2.97

**发布页**：[Fourier-GRX 固件 4.4.102](/fourier-grx-M4/docs/release/fourier-grx#44102)（内测构建 · 支持中）

### v1.2.96 (2026-12-17)

**文档更新**

- 📦 **安装与更新排障补齐**：[安装问题](/fourier-grx-M4/docs/faq/install)补充安装中断后的旧配置恢复、网络/系统环境准备失败、更新包下载/校验/版本选择失败、配置组合缺失与旧配置不可用；[开发环境问题](/fourier-grx-M4/docs/faq/dev_env)补充 `setup_uv` / `setup_uv_py310` 失败排查
- 🚀 **初始化排障补齐**：[初始化问题](/fourier-grx-M4/docs/faq/initialize)补充启动前退出码与配置校验错误、自检失败按日志定位节点、固件版本不匹配或节点无响应
- 🛡️ **新增运行与保护 FAQ**：[运行与保护问题](/fourier-grx-M4/docs/faq/runtime)覆盖执行器报错、过力矩/速度/位置保护、执行器通信超时、程序异常退出、`fourier-grx web` 与开机自启动/卸载残留
- 🧭 **FAQ 导航同步**：`docs/faq.md` 与英文版登记新增条目、补上原先遗漏的「发布索引不可用」入口，并加入运行与保护分类
- 🏷 **站点版本**：`doc_version` 对齐为 v1.2.96

### v1.2.95 (2026-12-17)

**文档站更新**

- 🖼️ **DocsGPT 聊天窗口支持上传图片**：站点配置新增 `docsgpt.allowed_file_extensions`，开放 `.png` / `.jpg` / `.jpeg` / `.webp`；问答组件把配置传给 `allowedFileExtensions`，聊天窗口启用附件按钮、拖拽上传和粘贴上传
- 🧪 **验证**：新增配置与模板回归测试；通过 `POST /api/store_attachment` 上传 1×1 PNG，后端 `ImageParser` 返回 `SUCCESS`（附件仅随当前提问使用，不进入知识库索引）
- 🏷 **站点版本**：`doc_version` 对齐为 v1.2.95

### v1.2.94 (2026-12-17)

**文档更新**

- 🛠 **新增更新排障条目**：[安装问题](/fourier-grx-M4/docs/faq/install)新增「固件更新提示发布索引不可用并退回逐个探测」，说明常见原因是上位机共享网络未成功，并补充 `ping` / `curl` 检查步骤、回退探测缺少发布性质和 `sha256` 校验的影响，以及恢复网络后重试和离线手动安装路径
- 🔗 **关联入口同步**：[固件更新](/fourier-grx-M4/docs/quickstart/firmware_update)故障表与[命令行工具](/fourier-grx-M4/docs/reference/command_line_tool)的版本来源说明补充该提示的含义和排障入口
- 🏷 **站点版本**：`doc_version` 对齐为 v1.2.94

### v1.2.93 (2026-12-16)

**发布性质**：`fourier-grx` **v4.4.101 内测构建（`blaze` 渠道，非正式发布）**；当前正式版本仍为 **4.4.78**，本构建不替代正式版本。

**用户可见变化**

- **旋转关节回位目标不再按标称限位裁剪**：4104 / 4120 的 Phase 3 回位目标改为冻结指令 + 回位偏移；零点漂移时正确的回位目标可落在标称机械限位之外，避免目标被钳在边界并写入错误零点；目标不可达仍由 Phase 3 超时判失败
- **硬件实现基线同步**：硬件系统各页面与任务 / 运行时基准版本更新为 `fourier-grx` 4.4.101

**安装与兼容性**

- 安装包 `fourier-grx-4.4.101-linux-arm64-cpu-m4l-blaze.deb`（`linux/arm64`）；安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.101`
- 在 Ubuntu 22.04 环境构建
- ⚠️ 本版未做真机旋转标定验证；零点漂移场景仍需在支撑与急停就绪条件下确认
- 🏷 **站点版本**：`doc_version` 对齐为 v1.2.93

**发布页**：[Fourier-GRX 固件 4.4.101](/fourier-grx-M4/docs/release/fourier-grx#44101)（内测构建 · 支持中）

### v1.2.92 (2026-12-15)

**发布性质**：`fourier-grx` **v4.4.100 内测构建（`blaze` 渠道，非正式发布）**；当前正式版本仍为 **4.4.78**，本构建不替代正式版本。

**用户可见变化**

- **安装/配置中断不再丢失 `run.sh` 配置**：随包 `run.sh` 默认配置改为 M4L / T2 / debug，启动前校验配置文件存在；`config.sh` 只接受随包配置并原子写入，`--auto` 非交互且无旧配置时明确失败；安装或配置失败时优先恢复 `~/fourier-grx-bak/run.sh` 中的旧配置，无旧配置才回退包内备份
- **硬件实现基线同步**：硬件系统各页面与任务 / 运行时基准版本更新为 `fourier-grx` 4.4.100

**安装与兼容性**

- 安装包 `fourier-grx-4.4.100-linux-arm64-cpu-m4l-blaze.deb`（`linux/arm64`）；安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.100`
- 在 Ubuntu 22.04 环境构建
- ⚠️ 本版未做真机安装或配置验证；配置校验与中断恢复仍需在目标设备上按常规流程确认
- 🏷 **站点版本**：`doc_version` 对齐为 v1.2.92

**发布页**：[Fourier-GRX 固件 4.4.100](/fourier-grx-M4/docs/release/fourier-grx#44100)（内测构建 · 支持中）

### v1.2.91 (2026-12-07)

**发布性质**：`fourier-grx` **v4.4.99 内测构建（`blaze` 渠道，非正式发布）**；当前正式版本仍为 **4.4.78**，本构建不替代正式版本。

**用户可见变化**

- **恢复 Harmonic 原始髋幅度档位**：撤回 4.4.97 的重映射，1 / 2 / 3 / 4 档重新直接使用原始 `ys_gait_land_1..4`，髋摆幅恢复为 30.1° / 36.1° / 40.1° / 45.1°（0° 伸膝限制）；`gait_name` 的 `land_N` 与原始表重新一一对应，`param_1` 重新等价于 `robot_gait_length_level`
- 按 4.4.97 新映射整定过档位、且依赖原 3 档融合曲线的上位机配置，升级后需重新确认幅度档

**安装与兼容性**

- 安装包 `fourier-grx-4.4.99-linux-arm64-cpu-m4l-blaze.deb`（`linux/arm64`）；安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.99`
- 在 Ubuntu 22.04 环境构建
- ⚠️ 本版未做真机行走验证；恢复后的档位仍需按常规流程确认方向、幅度和左右对称性
- 🏷 **站点版本**：`doc_version` 对齐为 v1.2.91

**发布页**：[Fourier-GRX 固件 4.4.99](/fourier-grx-M4/docs/release/fourier-grx#4499)（内测构建 · 支持中）

### v1.2.90 (2026-12-05)

**授权与许可**

- 📄 **文档改为 CC BY-NC-SA 4.0**：`docs/` 下的文档正文与原创插图公开可读，允许非商业分享和改编，但禁止商业使用；商业授权需联系 Fourier Intelligence
- 💻 **代码统一为 MIT**：`demo/`、站点代码、`tools/` 和 `tests/` 采用 MIT；30 个 demo Python 文件原有的 GPLv3+ 头已改为 MIT，解决与根许可证的冲突
- 🧾 **授权边界说明**：新增[许可证与使用条款](/fourier-grx-M4/docs/license)、[NOTICE.md](https://github.com/FFTAI/fourier-grx-M4/blob/main/NOTICE.md) 与 `LICENSE-code`，明确品牌素材、第三方组件和步态参考数据的授权边界；README、页脚和贡献指南同步更新

**硬件文档结构**

- 🧩 **执行器与传动拆分为组**：中英文“执行器与传动”改为二级组入口，下设“类型与型号”“传动与换算”“协议与速度前馈”“版本记录”四个子页；新增执行器版本记录，录入 M4LP1 8/8 实测固件 `0.3.12.25`、驱动 `0.2.10.20`，以及 M4LT2 左腿 4/4 实测固件/驱动 `3.104.225.222`（右腿拆修，按同左腿记录）；M4LT1 待抽检，并补充 UDP 查询方法与判读边界
- 📦 **执行器固件发布页**：新增中英文“执行器固件”页，按基线 A（P1/T1）和基线 B（T2）列出 COS 下载和文件大小；当前只记录可下载对象，不提供未验证的升级步骤

### v1.2.89 (2026-12-05)

**文档更新**

- 🔍 **源码一致性校对**：对照 `fourier-grx` 4.4.98 与 `fourier-core` 源码，修正执行器错误码 `OPDFault` 的十进制值（`0x800` = **2048**，原表误写 2049）、直线关节长度调节任务实际生效的 PD 增益（`algo_prismatic_pd_kp/kd` = 10 / 1，而非算法类内的 100 / 1），以及助力 PD 页面把 soft 档写成“最软”的描述（soft 的 Kp/Kd 高于 buttery）
- 🧭 **基线更新**：硬件系统各页面的实现基线更新为 `fourier-grx` **4.4.98**；任务生命周期与运行时架构的基准版本同步到 4.4.98，并在安全覆盖中补充逐执行器 0.2 s 通信超时保护
- 🧾 **配置默认值说明**：启动配置文件参考补充“随包配置默认值”与“字段缺省时代码回退值”的区别，避免把 release / sdk 配置值当成代码缺省值
- 🗂 **参考指南侧栏补全**：侧栏新增“运行时与任务”分组，收录运行时架构和任务生命周期，修复这两个页面在侧栏缺失的问题
- 🏷 **站点版本**：`doc_version` 对齐为 v1.2.89

### v1.2.88 (2026-12-04)

**发布性质**：`fourier-grx` **v4.4.98 内测构建（`blaze` 渠道，非正式发布）**；当前正式版本仍为 **4.4.78**，本构建不替代正式版本。

**用户可见变化**

- **MoveOffset 限幅可配置**：4207 默认单次相对调节限幅仍为 ±0.02 m；调试配置 `debug.prismatic_joint_move_offset_max` 可显式放宽，最大 0.098 m，非法或非正数配置回退默认值
- **轨迹部署流程补充**：新增 SFTP 临时文件上传与原子改名、播放列表重扫条件、同名覆盖注意事项，以及先用 4704 预检再低倍速执行 4700–4703 的推荐流程；不改变轨迹回放行为

**安装与兼容性**

- 安装包 `fourier-grx-4.4.98-linux-arm64-cpu-m4l-blaze.deb`（`linux/arm64`）；安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.98`
- 在 Ubuntu 22.04 环境构建；未修改 MoveOffset 配置时仍保持默认 ±0.02 m 限幅
- ⚠️ 本版未做真机调节或 SFTP 上传验证；放宽限幅后的真机调节需在支撑与急停就绪条件下进行

**发布页**：[Fourier-GRX 固件 4.4.98](/fourier-grx-M4/docs/release/fourier-grx#4498)（内测构建 · 支持中）

### v1.2.87 (2026-12-03)

**文档更新**

- 🧩 **新增「硬件系统」栏目**：中英文新增[硬件系统](/fourier-grx-M4/docs/hardware)入口，下设[机型与设备参数](/fourier-grx-M4/docs/hardware/models)、[执行器与传动](/fourier-grx-M4/docs/hardware/actuation)、[训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)与[电气与安全链路](/fourier-grx-M4/docs/hardware/electrical_safety)四类页面，分别整理机型与设备参数、执行器型号与传动接口、同一任务在不同机型的参数差异，以及供电、急停与保护链路
- 🗂️ **IO Board 归栏**：将 [IO Board](/fourier-grx-M4/docs/ioboard) 及其子页并入「硬件系统」栏目，侧栏形成「硬件系统 → IO Board → 子页」三级结构，页面 URL 保持不变
- 🔗 **全站入口**：文档首页「常用文档」卡片与 README 文档导航在快速开始之后新增硬件系统入口，侧栏与中英文页面互链同步
- 🔧 **参数口径校正**：同步任务页的 P1 前向负载门限（50 J）与直线校准接触阈值（5.5 Nm），将 T2 PD 前馈统一表述为“v3 帧可携带速度字段，固件语义与效果待确认”，并补充通信失联时保护命令不保证送达的安全说明
- ⚠️ **待硬件确认**：机械规格、器件分类与设计意图以硬件团队确认为准；页面只把源码与配置可验证的内容作为事实，不从 URDF 或保护阈值反推整机或额定参数

### v1.2.86 (2026-12-03)

**文档更新**

- 🛠 **安装与更新排查**：中英文[安装问题](/fourier-grx-M4/docs/faq/install)新增「安装或更新时 SSH 突然断开」「更新显示成功但机器人仍运行旧版本」「避免使用 `sudo` 运行 `fourier-grx` 管理命令」三个条目，并同步 FAQ 分类导航；英文安装问题页补译中文已有的「下载固件无法解析域名」条目
- 🚀 **启动报错速查**：中英文[初始化问题](/fourier-grx-M4/docs/faq/initialize)新增「启动报错速查」小节，并在 FAQ 分类导航中登记
- ⏱ **4210 时长修正**：中英文[使用说明](/fourier-grx-M4/docs/usage/calibrate)中直线关节自动校准（TID 4210）的移动阶段由约 20 s 更正为最长约 120 s，所有关节满足到位判据后可提前结束，与任务实现的 120 s 运动时长一致

### v1.2.85 (2026-12-03)

**文档更新**

- 🛠 **安装问题排查**：中英文[安装问题](/fourier-grx-M4/docs/faq/install)新增 `fourier-grx update` 在下载与校验完成后提示 `dpkg 前端锁` 被其他进程占用的处理方法：重启系统后重新执行更新；同步 FAQ 分类导航，并明确不要手动删除 dpkg 锁文件

### v1.2.84 (2026-12-03)

**发布性质**：`fourier-grx` **v4.4.97 内测构建（`blaze` 渠道，非正式发布）**；当前正式版本仍为 **4.4.78**，本构建不替代正式版本。

**用户可见变化**

- **Harmonic 髋幅度档重映射**：新 1 / 2 / 4 档使用原 2 / 3 / 4 档，新 3 档为原 3 / 4 档 Fourier 系数等权平均；`gait_name` 的 `land_N` 表示当前面板档，实际来源见 `source.table`
- **`param_8` 支持零双支撑**：DSP 前向行走可显式传入 `0.0`；未设置哨兵改为 `-1`，负值与 NaN / ±Inf 恢复默认 `0.2`；Web 调试页同步参数提示
- **4203 使能时拒绝写入**：直线关节 SetHome 在执行器仍使能时拒绝写入并切回 IDLE，不自动下电，4210 组合流程不变；新增默认关闭的校准标志调试清除入口与未校准限幅开关
- **修复 `TypeError`**：不支持机器人类型时，任务基类错误日志不再抛出 `TypeError`

**安装与兼容性**

- 安装包 `fourier-grx-4.4.97-linux-arm64-cpu-m4l-blaze.deb`（`linux/arm64`）；安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.97`
- 在 Ubuntu 22.04 环境构建，包内 `libstdc++` 最高依赖 `GLIBC_2.34`、`libgcc_s` 最高 `GLIBC_2.35`
- ⚠️ 本版未做真机运动或校准写入验证；新 Harmonic 档位、零双支撑和校准保护仍需真机验证

**发布页**：[Fourier-GRX 固件 4.4.97](/fourier-grx-M4/docs/release/fourier-grx#4497)（内测构建 · 支持中）

### v1.2.83 (2026-12-02)

**文档更新**

- 🆕 **新增任务页**：中英文[关节轨迹回放](/fourier-grx-M4/docs/tasks/trajectory_playback)，覆盖 4700–4704 的任务信息、JSON / CSV / NPZ 轨迹格式、播放列表切换与状态字段、助力模式、4704 规划器和安全行为；任务总表、任务文档索引和侧边栏「轨迹回放」分组同步登记
- 🛡 **保护文档补齐**：[速度保护与位置保护](/fourier-grx-M4/docs/reference/protection)新增逐执行器 0.2 s 通信超时保护、锁存与清错流程、遥测字段，并补充规划器 / 轨迹回放的保护包络；[高阻尼保护](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)增加部分执行器掉线触发条件与激活日志说明
- 🗂️ **资源与接口**：[资源文件](/fourier-grx-M4/docs/reference/resource_file)补充 `trajectory/` 目录约定；[User 接口](/fourier-grx-M4/docs/reference/user)补充 `flag_actuator_accessible` 离线语义和轨迹回放状态字段
- 📝 **标定更新日志**：直线与旋转关节自动校准页补充 v4.4.94 保护窗口改为「硬件限位 ∪ 当前实测位置 ± 裕量」的说明
- ✅ 文档 / 示例安全测试 **11 项**、发布版本表一致性检查全部通过

### v1.2.82 (2026-12-02)

**发布**

- `fourier-grx` **v4.4.96 内测构建（非正式发布）**：`fourier-grx-4.4.96-linux-arm64-cpu-m4l-blaze.deb`（2026-12-02 构建，分支 `m4-lfs`，包内 `X-Commit` 为 `6537fce17845-clean`、`X-Release-Class` 为 `beta`、`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.96`，sha256 `1d7f1815ab707294f926d9c22d04b42d4a7c0b7f0a72f3535f0a524f0a40e6eb`
- 新增 M4L 关节轨迹回放任务 **4700–4704**（PD / PD+速度前馈 / 助力 PD / 助力 DT / 规划器），支持 JSON/CSV/NPZ 播放列表、运行中 picker 切换、暂停/停止和规划器只预览不驱动关节
- 步态助力 DT 自动调节改为时间归一化，前向行走、原地踏步和轨迹回放的助力变化速率跨 50/100/200 Hz 控制频率一致
- 移除 `TaskM4LBase` 中已无用的 Aurora 分支；新增 M4L 参考轨迹（站立、40% 前向、标准前向）与轨迹回放说明
- 主仓 **246 项**、文档/示例 **11 项**安全测试全部通过；新增轨迹加载、模型、回放、PD_FF、助力与规划器回归测试
- [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)新增 4.4.96 行与更新内容小节（内测构建 · 支持中），当前正式版本仍为 **4.4.78**

### v1.2.81 (2026-12-02)

**发布**

- `fourier-grx` **v4.4.95 内测构建（非正式发布）**：`fourier-grx-4.4.95-linux-arm64-cpu-m4l-blaze.deb`（2026-12-02 构建，分支 `m4-lfs`，包内 `X-Commit` 为 `3a8942ee3bdb-clean`、`X-Release-Class` 为 `beta`、`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.95`，sha256 `e6dabceb77c9e726ad89b41e339621d47fc9460fea3436ecb1a3bb49608ab1a9`
- 新增逐执行器 0.2 s 通信超时保护：任一执行器连续超时即触发保护（M4LT2 高阻尼，M4LT1/P1 `TASK_SERVO_OFF`），部分掉线锁存 `flag_robot_actuator_timeout`，并新增 `flag_actuator_timeout` / `actuator_timeout_count` 等遥测，支持清错解除
- 修复 fsa v3 自检与订阅看门狗：`fast_watchdog` 改为真实 `GetPVCTTe`，订阅使用 `subs_data.cnt`，`EnableSubscribe` 失败的设备不再进入看门狗（避免 SDK 段错误）
- 修复 fsa v2 PVCT/错误码超时互相覆盖、版本查询 JSON 截断/端口/字段问题（P1 固件版本可正确显示）
- 主仓 **90 项**、文档/示例 **5 项**安全测试全部通过；M4LP1/M4LT2 真机验证了缺失执行器自检与 0.2 s 保护
- [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)新增 4.4.95 行与更新内容小节（内测构建 · 支持中），当前正式版本仍为 **4.4.78**

### v1.2.80 (2026-12-01)

**发布**

- `fourier-grx` **v4.4.94 内测构建（非正式发布）**：`fourier-grx-4.4.94-linux-arm64-cpu-m4l-blaze.deb`（2026-12-01 构建，分支 `m4-lfs`，包内 `X-Commit` 为 `eacd8d1dcefc-clean`、`X-Release-Class` 为 `beta`、`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.94`，sha256 `d0a54d9fc522210e83a62c3f5ffad0a18ecd0d46020963bba855665a8b6aaca2`
- 直线关节自动标定的位置保护窗口改为「硬件限位与当前实测位置的并集 ± 裕量」，修复标定前实测位置处于原始编码器坐标系时、关节尚未移动就触发保护并锁存 ServoOff 的问题；已标定关节的保护窗口不变
- 新增 **3 项**离线回归测试（未标定起点 + MoveMax / MoveMin，以及起点在限位内时窗口不变）；主仓 **54 项**、文档/示例 **5 项**安全测试全部通过
- 新增 Ubuntu 22.04 Docker 构建环境（`scripts/build_in_docker.sh`）及 `release.sh --docker`；构建脚本会检查包内 C++ 运行时不再依赖高于 glibc 2.35 的符号，避免在 Ubuntu 24.04 构建机上打包出无法在 22.04 设备启动的二进制
- [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)新增 4.4.94 行与更新内容小节（内测构建 · 支持中），当前正式版本仍为 **4.4.78**

### v1.2.79 (2026-12-01)

**发布**

- `fourier-grx` **v4.4.93 内测构建（非正式发布）**：`fourier-grx-4.4.93-linux-arm64-cpu-m4l-blaze.deb`（2026-12-01 构建，分支 `m4-lfs`，包内 `X-Commit` 为 `7c4ea8e7f478`、`X-Release-Class` 为 `beta`、`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.93`，sha256 `c76322475d515ef1e32f40a86416bbdd08aa3d3a7fe6899d7521d7995b294db9`
- `fourier-grx update` 在交互终端下于 `dpkg` 成功后自动完成部署层安装并静默沿用旧配置，一般一条命令即可完成更新；新增 `FOURIER_GRX_NO_AUTO_INSTALL=1` 关闭自动部署，非交互终端保留两步流程
- 部署层抽取为统一实现，`fourier-grx install` 行为不变；`config.sh` 新增 `--auto`；自动部署时 postinst 不再提示手动 install
- 新增脚本安全、自动部署开关、TTY 判定与配置沿用等 **5 项**回归测试；主仓 **51 项**、文档/示例 **5 项**安全测试全部通过
- [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)新增 4.4.93 行与更新内容小节（内测构建 · 支持中），当前正式版本仍为 **4.4.78**

## 2026 年 11 月

### v1.2.78 (2026-11-30)

**发布**

- `fourier-grx` **v4.4.92 内测构建（非正式发布）**：`fourier-grx-4.4.92-linux-arm64-cpu-m4l-blaze.deb`（2026-11-30 19:23 构建，分支 `m4-lfs`，包内 `X-Commit` 为 `f651efa8276c`、`X-Release-Class` 为 `beta`、`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.92`，sha256 `939b9e07a63f313f8a63288c92c40519b191bc839a52c44a7872752e13e631c3`
- socket 自动发现改为逐非环回 IPv4 网卡广播真实接口地址；客户端优先使用 UDP 源地址回连并拒绝 `127.*`，修复远端上位机收到 `127.0.1.1` 后连接到自身的问题
- 广播发送异常时保持周期休眠，消除潜在忙循环；无可用网卡时警告只在状态变化时记录一次。移除未使用的 ZMQ sync 客户端、服务端和测试入口，配置及中英文通信文档同步
- 新增自动发现地址选择、广播目标、异常节流和告警去重测试；主仓 **46 项**、文档/示例 **5 项**安全测试全部通过
- [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)新增 4.4.92 行与更新内容小节（内测构建 · 支持中），当前正式版本仍为 **4.4.78**

### v1.2.77 (2026-11-29)

**发布**

- `fourier-grx` **v4.4.91 内测构建（非正式发布）**：`fourier-grx-4.4.91-linux-arm64-cpu-m4l-blaze.deb`（2026-11-29 14:46 构建，分支 `m4-lfs`，包内 `X-Commit` 为 `6385e0ab40bf`、`X-Release-Class` 为 `beta`、`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.91`，sha256 `7be519b3b45f9060b97d834f9d104f2879d7ce97c1da4c7d48440ebe77fc7dc2`
- 校准边界检测/回位超时或非有限输入会失败中止，不再继续写零点；SetHome 增加采样、平均值和每次 home/方向/偏移写入的返回值及异常检查，写入失败不 commit。退出回滚按关节逐项执行，持续单项故障不影响其他关节恢复
- FSM 增加非法/未注册 TID 校验和延迟组件命令解析；补齐任务、使能、自检和目标电流遥测，CLI 清理完成后显式退出。旋转正弦默认幅值降为 0.2 rad，直线测试从当前位置向下扫掠，测试任务按轨迹扩大位置保护范围
- `fourier-core` 修复虚拟用户开关错误绑定虚拟面板开关的问题；内部同步不再误发外部主机心跳，ZMQ 发布改用写字段。新增源码开发入口并补齐 SDK 配置；示例补充 IDLE、stop/pause、停止与心跳处理
- 主仓安全测试 **39 项**、文档/示例测试 **5 项**全部通过；测试使用临时工作目录，生成文件结束后清理。中英文校准、通信、任务生命周期和示例文档同步更新
- [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)新增 4.4.91 行与更新内容小节（内测构建 · 支持中），当前正式版本仍为 **4.4.78**

### v1.2.76 (2026-11-27)

**发布**

- `fourier-grx` **v4.4.90 内测构建（非正式发布）**：`fourier-grx-4.4.90-linux-arm64-cpu-m4l-blaze.deb`（2026-11-27 14:38 构建，分支 `m4-lfs`，包内 `X-Commit` 为 `f4567f89ed81`、`X-Release-Class` 为 `beta`、`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.90`，sha256 `4d0e81e73e08e3f099483d335fb183464157e749925baf28360c67445af9079a`
- 新增膝限高抬腿 PD/dt 助力 **4308 / 4309** 及规划器 **4508 / 4509**，无膝限高抬腿助力规划器 **4411 / 4412**；新增谐波膝限 PD/dt 助力 **4310 / 4311** 及规划器 **4510 / 4511**，系数表伸膝限制与虚拟用户额外膝角下限取更严格者。Zenoh/P1/T1/T2 任务注册数为 **61 / 75 / 75 / 76**
- 直线关节 MoveMax / MoveMin 与旋转关节边界检测的默认 PD 目标由全零改为当前实测位置副本，避免非零初始姿态下目标跳向零点
- 验证全部新 TID、模型类型、多继承路由、面板与用户输入映射、规划器只计算路径；谐波额外膝限与缓存重建、高抬腿膝限及三个校准模型初始目标均通过检查
- 文档同步校正普通前向助力默认 DSP、原地助力 VHIP、助力系数默认值 0.0、高抬腿 Beta 窗与实际高度反解、控制周期、谐波默认步频档 3 和规划器轻量激活路径；中英文共 30 对页面完成一致性修订
- 补齐膝受限任务组的谐波被动入口（4131）及高抬腿 / 谐波助力四个页面；新增页面明确区分系数表膝限与额外虚拟用户膝限。修复新页面 `nav_order` 超出 4.30 导致侧边栏不显示的问题，统一重排为 4.291～4.296
- [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)新增 4.4.90 行与更新内容小节（内测构建 · 支持中），当前正式版本仍为 **4.4.78**

### v1.2.75 (2026-11-27)

**发布**

- `fourier-grx` **v4.4.89 内测构建（非正式发布）**：`fourier-grx-4.4.89-linux-arm64-cpu-m4l-blaze.deb`（2026-11-27 11:52 构建，分支 `m4-lfs`，包内 `X-Commit` 为 `ca0cd29bbb86`、`X-Release-Class` 为 `beta`、`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.89`，sha256 `e6e0ea425730e216a8356fc31ea79ccdb84b11d9a686997fd952563563bf5f5c`
- 新增伸膝限制高抬腿执行版 **4307**，以及普通高抬腿和膝受限高抬腿规划器 **4410 / 4507**。4307 复用 4134 的高抬腿轨迹及面板参数，左右伸膝限制取较大值作为双腿共同最小膝角，`param_6` 不生效；规划器只生成和上报参考，不驱动关节
- 高抬腿逆解、binomial 基础平滑和高斯平滑后均重新保持膝角下限，避免后处理突破伸膝限制。P1/T1/T2 的任务注册数为 **65 / 65 / 66**
- 已验证 200/100/50 Hz 和 0/0.2/0.35/0.6/1.0 rad 膝限组合：输出有限、膝角不越限；常规 0/0.2/0.35 rad 工况实际抬脚峰值约 10 cm。较大膝角下原始 DSP 可能已高于目标，只抬不压策略会保留轨迹并上报未达到目标
- 中英文高抬腿、规划器、任务总表和生成器映射文档已同步；固件版本表新增 4.4.89 行与更新内容小节（内测构建 · 支持中），当前正式版本仍为 **4.4.78**

### v1.2.74 (2026-11-26)

**发布**

- 📦 `fourier-grx` **v4.4.88 内测构建（非正式发布）**：`fourier-grx-4.4.88-linux-arm64-cpu-m4l-blaze.deb`（2026-11-26 20:23 构建，分支 `m4-lfs`，包内 `X-Commit` 为 `51fe35cfb43f`、`X-Release-Class` 为 `beta`、`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.88`，sha256 `9fcf7a972d6c9195100129f96d270be970602312a20c3cd135bf40bf0923d232`
- 🔧 **高抬腿改为最终实际高度反解**：默认 actual 模式以 10 cm 为最终离地目标，生成器二分反解原始抬升目标，使平滑后稳态峰值进入 ±5 mm 容差；50/200 Hz、0.25～1.0 m/s 均验证命中
- 🔧 **平滑按单步时间归一化**：高斯 sigma 默认 0.08×T_step，binomial 基础平滑默认 0.10×T_step，仍可显式指定绝对时间，避免不同步速下平滑强度漂移
- 🔧 **角加速度改为输出诊断**：actual 默认不限加速度，可选 `lift_acc_limit` 硬上限；`lift_height_reached` / `lift_acc_cap_met` 标记结果，原始目标与 sigma 可读取。peak 兼容模式保留原始 IK 目标和 500 deg/s² 默认限制
- 🛠️ 新增固定上限 vs 自动反解对比动画；任务文档更新 actual/peak 语义、容差和诊断字段
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)新增 4.4.88 行与更新内容小节（内测构建 · 支持中），当前正式版本仍为 **4.4.78**。中英文同步

### v1.2.73 (2026-11-26)

**发布**

- 📦 `fourier-grx` **v4.4.87 内测构建（非正式发布）**：`fourier-grx-4.4.87-linux-arm64-cpu-m4l-blaze.deb`（2026-11-26 18:05 构建，分支 `m4-lfs`，包内 `X-Commit` 为 `0dd07e804d45`、`X-Release-Class` 为 `beta`、`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.87`，sha256 `75d2b706e762674e3f3fead1f5fd48a7374e2c14f0f24f8928084e696fd088d4`
- ✨ **新增高抬腿 DSP 助力任务 4136 / 4137**：4136 调 PD、4137 调 dt，轨迹与 4134 一致；`param_3` 设置抬脚目标，`param_4` 设置助力系数，支持 P1/T1/T2/Zenoh，任务注册数为 62 / 62 / 63
- 🔧 **高抬腿平顺度优化**：Beta 抬升窗默认 `lift_shape=4.0`，峰值相位改为 0.42；新增按秒搜索高斯 sigma 的角加速度约束，默认 500 deg/s²，兼容旧 smootherstep 与不限加速度模式
- 🔧 **默认抬脚目标调整为 15 cm**：实际峰值受关节可达性和加速度约束影响，50/200 Hz 生成检查约为 9.8 / 10.0 cm，目标值不等于实测抬脚高度
- 🛠️ 新增 DSP 与 DSP high lift 对比动画；中英文任务页补充 4136 / 4137、面板映射、算法原理与更新说明
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)新增 4.4.87 行与更新内容小节（内测构建 · 不再支持），当前正式版本仍为 **4.4.78**。中英文同步

### v1.2.72 (2026-11-24)

**文档更新**

- 🆕 **新增指南页面**：运行时架构、任务生命周期与切换、康复治疗师指南、EEG 脑机接口集成与 M4L 快速开始等中英文页面
- 🗂️ **站点改版与导航**：套用 Kimi Design 文档站样式；运动任务拆分为被动与助力两组，侧边栏增加二级分组并统一页面命名与术语，助力模式标签统一为「PD 模式」与「dt 模式」
- 📋 **固件版本表**：按发布台账刷新 `fourier-grx` 4.4.79–4.4.86 共 7 个内测构建的支持状态为支持中，中英文同步

**工具与流程**

- 🤖 **文档站接入 DocsGPT 问答助手**：右下角悬浮入口，中英双语文案、傅利叶品牌图标与来源引用；仅使用已发布 Agent 的公开密钥，模型密钥不入库
- 🧪 **新增问答质量基准** `tools/docsgpt-benchmark/`：66 条问答用例，期望值取自文档正文并标注出处，提供问答与检索两档判分、CI 门禁与锚点有效性检查，基线与已知缺口见其 README
- 🔁 **文档同步进入 CI**：合并到 `main` 后由 `.github/workflows/docs-sync.yml` 按文件增量同步到 DocsGPT；同步令牌仅在边缘节点对指定端点换取内部凭据，同时把 DocsGPT 的公网接口面收敛为助手实际调用的 5 个端点

### v1.2.71 (2026-11-23)

**发布**

- 📦 `fourier-grx` **v4.4.86 内测构建（非正式发布）**：`fourier-grx-4.4.86-linux-arm64-cpu-m4l-blaze.deb`（2026-11-23 16:49 构建，分支 `m4-lfs`，包内 `X-Commit` 为 `725d965268d8`、`X-Release-Class` 为 `beta`、`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.86`，sha256 `a35aa7d80a79b47f7e9fb7662cedc14a9dcf14991ccb8d5642c5c9fc28f06fdc`
- 🔧 **Rehab 新增 `assist_ratio` 与 `active_ratio` 上报**：前者是助力任务实际生效系数，手动为限幅命令值、DT 自动为力矩调整值；后者仅为预留字段，当前固定为 0，不可用于患者主动参与度评估。任务退出均清零，中英文 User API 已同步说明
- 🔧 **非谐波助力前向行走默认使用 DSP**：4116 / 4118 默认生成器由 VHIP 改为 DSP，与普通前向行走一致，膝限位助力继承默认值
- 🛠️ **新增助力实验矩阵与分析工具**：覆盖 PD/DT、DSP/Harmonic 参数矩阵、自动助力、跟踪误差、平滑性及运动学主动占比可行性；修复被动谐波采集误用旧 TID 4113 的问题，正确使用 4131
- 📄 原始约 752 MB 遥测数据作为本地产物排除，不进入 Git 历史；分析脚本和精选对比图随版本提供
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)新增 4.4.86 行与更新内容小节（内测构建 · 不再支持），当前正式版本仍为 **4.4.78**。中英文同步

### v1.2.70 (2026-11-20)

**发布**

- 📦 `fourier-grx` **v4.4.85 内测构建（非正式发布）**：`fourier-grx-4.4.85-linux-arm64-cpu-m4l-blaze.deb`（2026-11-20 18:00 构建，分支 `m4-lfs`，包内 `X-Commit` 为 `8235360da62e`、`X-Release-Class` 为 `beta`、`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.85`，sha256 `caac567d219ce51dab2f2d7f10db38ea125baeaee954262d1540ccf95b834cc7`
- ✨ **新增高抬腿 DSP 前向行走 4134 / 4135**：目标离地高度重解摆动腿 IK，4135 增加速度前馈；`param_3` 以 cm 设置最终抬脚目标，默认 10 cm、限幅 5～25 cm。新增中英文任务页与任务总表条目，对比工具支持 Harmonic / DSP / DSP+lift 多方法及 10/15 cm 对照
- 🔧 **站立停稳后过渡到 rock PD**：站立与膝限位站立用 1.0 s 从 medium 线性过渡至 kp `[5000,2500,5000,2500]` / kd `[120,60,120,60]`；过渡期间完成度封顶 99.9%，到达后才上报完成。任务页已补充该行为与空载优先验证提示
- 🔧 **步态 PD 输出统一保留一位小数**：负载爬升、助力插值和站立过渡统一量化，爬升最小非零增量改为 0.1，仍精确到达 hard 且不超调
- ✅ 验证三机型完整站立状态机、P1/T1 负载爬升与助力插值、4134/4135 注册及 15 cm 轨迹生成；任务注册数为 60 / 60 / 61
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)新增 4.4.85 行与更新内容小节（内测构建 · 不再支持），当前正式版本仍为 **4.4.78**。中英文同步

### v1.2.69 (2026-11-18)

**文档整理**

- 🗂️ **导航与分组**：任务页按「基础控制 → 零点与校准 → 运动 → 膝关节受限 → 腿长调节 → 规划器 → 急停保护」重排为 `nav_order` 4.01–4.30；统一使用两位小数，修复 `4.1` 与 `4.10` 数值相同导致的排序冲突。`docs/tasks.md` 补充 `has_children`，侧边栏可展开全部任务页；模块说明从「任务文档索引」移入独立的「机器人模块」章节。
- 📄 **格式统一**：全库 front matter 按 `layout` / `title` / `parent` / `nav_order` / `has_children` / `has_toc` / `nav_exclude` 排序；移除无效的 `toc` / `toc_min_header` / `toc_max_header` 元数据，为任务页补充 `* TOC` / `{:toc}` 正文目录；`run_type`、`reference/user`、`usage/calibrate`、`usage/data_record` 的伪标题改为正确标题层级，并修正 `reference/user` 等页面的 H1。
- 🔗 **链接与内容**：修复 `docs/release.md` 中指向版本历史页的相对链接、示例索引中重复的 User 入口，以及 `docs/tasks.md` 将 M4L 任务表误写为 M4 的表述；统一中文任务页的标点。
- 🌐 **双语同步**：72 对中英文页面的标题层级与任务 TID 保持一致；校验 146 个页面的站内链接、锚点与表格解析，未发现站内失效链接。

### v1.2.68 (2026-11-17)

**发布**

- 📦 `fourier-grx` **v4.4.84 内测构建（非正式发布）**：`fourier-grx-4.4.84-linux-arm64-cpu-m4l-blaze.deb`（2026-11-17 17:40 构建，分支 `m4-lfs`，包内 `X-Commit` 为 `0115c4d32bbb`、`X-Release-Class` 为 `beta`、`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.84`，sha256 `b959f5726935d64d2dff8dd0f4a9cca6d5fa658cd0f45f24c9428f68ca3b840b`
- 🔧 **P1/T1 的 PD_FF 任务增加可视化时序补偿**：`algo_gait_ff_replica_time=0.10 s`，100 Hz 下参考轨迹总补偿由 0.06 s 变为 0.16 s；仅 PD_FF 激活标记后生效，普通步态、POSITION_FF 与 Planner 不补偿，T2 为 0。只改变上位机参考曲线，不修改实际关节目标，重复激活不累加
- 🔧 **T2 PD FF 类拆分独立实现**：便于后续按机型整定，TID、任务注册数量与运行语义不变
- 🛠️ **新增步态开发工具**：`AlgorithmGaitGeneratorDSPHighLift` 在原 DSP 上按目标离地高度重解摆动腿 IK 并做零相位平滑；对比动画支持 Harmonic / DSP / DSP+lift 三方法同屏。仅供开发对比，未注册为机器人任务，不影响现有控制
- ✅ 验证普通 / POSITION_FF / Planner / PD_FF 的补偿范围、重复激活和实际目标不变；HighLift 默认工况实际抬脚峰值约 0.149 m，输出位置和速度均为有限值
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)新增 4.4.84 行与更新内容小节（内测构建 · 不再支持），当前正式版本仍为 **4.4.78**。中英文同步

### v1.2.67 (2026-11-16)

**发布**

- 📦 `fourier-grx` **v4.4.82 内测构建（非正式发布）**：`fourier-grx-4.4.82-linux-arm64-cpu-m4l-blaze.deb`（2026-11-16 19:52 构建，分支 `m4-lfs`，包内 `X-Commit` 为 `bb1df43ad2f7`、`X-Release-Class` 为 `beta`、`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.82`，sha256 `02759129137da0c5a62d5967c3247bd96ce2cd06441215da2df44e966ae26017`
- 🔧 **谐波前向行走六档目标周期重新整定**：1～6 档改为 **5.25 / 5.00 / 4.50 / 4.00 / 3.50 / 3.00 s/大步**，最快档由 2.45 s 放宽至 3.0 s；50 Hz 下实际为 5.24 / 5.00 / 4.50 / 4.00 / 3.50 / 3.00 s，对应约 22.9 / 24.0 / 26.7 / 30.0 / 34.3 / 40.0 步/分。仅改回放节奏，曲线系数、PD 与保护阈值不变
- 📄 同步谐波行走 4131、助力 4132 / 4133、前馈及规划器 4407～4409 的档位说明；中文 / 英文任务参数表、User API 的 `gait_speed_level` 与 `gait_stride_time_s` 示例均更新为新量化口径
- ✅ 在 50 / 100 / 200 Hz 下逐档验证帧数、实际周期与步频；真实控制模型确认档位变化触发重建、不变时复用缓存，任务注册数保持 58 / 58 / 59
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)新增 4.4.82 行与更新内容小节（内测构建 · 不再支持），当前正式版本仍为 **4.4.78**。中英文同步

### v1.2.66 (2026-11-13)

**发布**

- 📦 `fourier-grx` **v4.4.81 内测构建（非正式发布）**：`fourier-grx-4.4.81-linux-arm64-cpu-m4l-blaze.deb`（2026-11-13 13:11 构建，分支 `m4-lfs`，包内 `X-Commit` 为 `a558587fb3a7`、`X-Release-Class` 为 `beta`、`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.81`，sha256 `2b1b3fa98e6ad4a104c85ac6d6dc4e514f1c05abcadce907117a01e71b097e39`
- ✨ **新增谐波助力规划器 4408 / 4409**：分别对应 4132 调 PD 与 4133 调步频，面板映射一致，4409 支持自动助力预览；均注册到 P1/T1/T2/Zenoh，生成并上报参考轨迹、步频与档位，但不下发控制目标。规划器页与 dynalink `gait_*` 字段说明同步
- 🐛 **修复 Planner 首次激活缺少缓冲区初始化**：非使能激活路径现初始化输入 / 输出缓冲区、清零力矩保护计数并应用机型参数，避免位置保护更新访问不存在的 `robot_joint_target_position`；仍不重新使能执行器。两个新规划器实测零关节写入，M4LT2 全部 15 个 Planner 类注册 / 激活 / 退出回归通过
- 🐛 **修复 4132 / 4133 机型注册路径**：4.4.79 的两个执行版调用了继承链上不存在的机型参数钩子，现按实际机型直接设置负载检测门限；两个任务均关闭负载检测，轨迹与助力算法不变
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)新增 4.4.81 行与更新内容小节（内测构建 · 不再支持），当前正式版本仍为 **4.4.78**。中英文同步

### v1.2.65 (2026-11-13)

**发布**

- 📦 `fourier-grx` **v4.4.80 内测构建（非正式发布）**：`fourier-grx-4.4.80-linux-arm64-cpu-m4l-blaze.deb`（2026-11-13 12:30 构建，分支 `m4-lfs`，包内 `X-Commit` 为 `3fcd774d30dd`、`X-Release-Class` 为 `beta`、`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.80`，sha256 `06529b98ef17c8388070dce23a21e0e9ed359622547c55000acc354642f51593`
- 🔧 **降低控制循环重复开销**：前向行走、原地踏步与谐波步态在等待启动阶段按生成参数签名复用轨迹，参数不变不重建、变化时必重建；运动进度与站立倒计时日志按百分比或时间步进去重，谐波步频档不变时跳过重复下发。代码审查与真实算法对象测试确认缓存命中和失效行为正确，三机型任务注册数保持 56 / 56 / 57
- 🛠️ **补齐任务退出清理与校准生命周期**：POSITION_FF 退出恢复 PID、速度前馈退出清零；瞬态执行器控制模式按负责范围清理；普通任务与 Planner 退出复位上报字段，完成事件跨 Idle 保留。校准子组件切换执行完整停用 / 激活流程，软件零点设置不再重新使能执行器，未完成校准退出时回滚软件零点、方向和偏移
- ⬇️ **弱网下载修复正式随包交付**：4.4.79 发布后合入的 `curl -C -` 断点续传、最多 5 次重试和单次 600 s 上限从本版起包含在安装包内；安装前仍按索引 sha256 校验
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)新增 4.4.80 行与更新内容小节（内测构建 · 不再支持），当前正式版本仍为 **4.4.78**。中英文同步

### v1.2.64 (2026-11-13)

**发布**

- 📦 `fourier-grx` **v4.4.79 内测构建（非正式发布）**：`fourier-grx-4.4.79-linux-arm64-cpu-m4l-blaze.deb`（2026-11-13 10:48 构建，分支 `m4-lfs`，包内 `X-Commit` 为 `f20a677606c1`、`X-Release-Class` 为 `beta`、`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.79`，sha256 `c28dc804838cba1f3938eda368a49984cfdd0e10f4e0e1e69618d3a583cf5f67`
- ✨ **新增谐波系数助力前向行走任务 4132 / 4133**：4132 助力调 PD（助力系数在 buttery ↔ soft 间插值增益，仅任务开启时调整一次，负载检测与自动爬升关闭）；4133 助力调步频（助力系数映射回放速度 0.5..1.0 倍速，可按「执行器力矩 vs Pinocchio 重力补偿」自动增减，PD 固定 medium 档）。面板三档同 4131，助力系数走 `param_4`；新增两页任务说明，任务总表、4131 页与 dynalink `gait_*` 字段说明同步
- 🔧 **修复 `fourier-grx update` 下载在弱网链路下必失败的问题**（`release/deb_run.sh`）：原实现 300 s 硬上限、无断点续传、无重试，325 MB 包在慢链路上下载必然中断（本版实装验证时现场复现：300 s 仅下到 59%）。改为 `curl -C -` 断点续传 + 最多 5 次重试，单次上限放宽到 600 s，完整性仍由索引里的 sha256 校验兜底。注意该修复在本版发布之后合入（commit `a11864b2`），随 4.4.80 起交付
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)新增 4.4.79 行与更新内容小节（内测构建 · 不再支持），当前正式版本仍为 **4.4.78**。中英文同步

### v1.2.63 (2026-11-04)

**发布**

- 📦 `fourier-grx` **v4.4.78 以正式版本重发**：以 `make ROBOT=m4l CHANNEL=stable` 重新构建并覆盖同名对象，包内 `X-Release-Class` 转为 `stable`、`X-Commit` 为 `ea95ec2c04ba-clean`、`X-Build-Time` 为 `2026-11-04T08:26:34Z`（北京时间 16:26），sha256 `8acc34f192e58358b249875e4191fcd9ac57d4be33daa62830803c200711a91b`；此前带 `beta` 标记的包（sha256 `d9e16897…`）已被同名对象覆盖，`fourier-grx version` 现在打印 `release: stable（正式版本 official release）`
- 🔧 **修复 `make upload_cos` 的 `ALLOW_OVERWRITE=1` 不生效**：Makefile 里的对象存在性检查无条件拒绝，提示语却又让使用者加这个变量，同版本重发只能手工敲 `coscmd`。现在该变量确实放行并打印覆盖警告；不加时行为不变，仍然先拒绝，以免 `coscmd` 的交互确认挂住脚本或 CI
- ✅ **重发链路在本机验证通过**：`fourier-grx update 4.4.78` 完成下载、按索引里的新校验和校验、dpkg 覆盖安装，安装后元数据与可追溯性检查 12/12 通过；发布索引逐字段比对只有 4.4.78 一条变化，其余 63 个产物的 sha256 / size / url 未动
- 🏷️ **tag `v4.4.78` 移到重发提交**：原指向版本号提交 `1127cfbb`，现指向 `ea95ec2c`，与当前发布包的 `X-Commit` 相同，`git describe` 和 `release_meta.py` 从 tag 反推的提交号因此与发布索引里的记录一致。tag 是强推改写，早先已拉取过 `v4.4.78` 的克隆要执行 `git fetch --tags --force` 才会更新本地引用
- 📄 两次构建的源码差异只有 `release/channels.json` 与 `scripts/release_meta.py`，都不进包体，运动控制行为一致。两张发布页的 4.4.78 小节改为记录重发后的包身份，中英另有 4 处 `fourier-grx version` 样例输出同步为新值。中英文同步

### v1.2.62 (2026-11-04)

**发布性质**

- 📌 **4.4.78 追认为正式版本**：与 4.4.40、4.4.43、4.4.72 一并纳入长期支持，并作为新部署推荐版本。台账 `release/channels.json` 登记 `channel=stable` / `lts=true`，版本表该行随之转为加粗的「正式发布 · 长期支持」
- 🔧 **`scripts/release_meta.py` 新增 `promote` 子命令**：事后追认已发布的内测构建时，除台账外还要同步 COS 上的 `manifest.json` 与该产物的 `.meta.json`——`publish` 写入的 `channel` 取自包内 `X-Release-Class`，而 `rebuild` 优先沿用这些权威记录，只改台账会被下一次 rebuild 抹回 `beta`。台账未登记 stable 时直接拒绝，`prerelease` / `test` 渠道产物不会被顺带提升
- ✅ **发布索引已同步**：`manifest.json` 里 4.4.78 变为 `channel=stable` / `lts=true`，`latest[linux-arm64-cpu-m4l-blaze].stable` 由 4.4.72 变为 4.4.78，其余 63 个产物的 sha256 / size / url 逐字段核对无变化；`fourier-grx update` 现在把 4.4.78 标为 `[正式版本 · 长期支持]`
- ⚠️ **当时包体未重新构建**：那一次只改台账与发布索引，4.4.78 的 `X-Release-Class` 仍是打包时写死的 `beta`，在该包上 `fourier-grx version` 照旧打印「内测构建」；该不一致由 v1.2.63 记录的 `stable` 重发消除
- 📄 中英两侧的发布页、版本汇总页与命令行工具页共 8 处正式版本集合叙述同步为四个版本；历史小节里的「当前正式版本仍为 4.4.72」改为「发布当时最新正式版本为 4.4.72」。中英文同步

### v1.2.61 (2026-11-04)

**修复**

- 🐛 **修复固件版本表在页面上渲染成一堆裸文本**：上一版把生成用的 HTML 注释标记紧贴表格上下放置，而 kramdown 将 HTML 注释视为块级原始 HTML，会一直吞到下一个空行为止，整张表因此不再按 Markdown 表格解析——线上看到的是原始管道字符，分隔行的 `--` 还被印刷排版替换成了 `—`。中英两张发布页现在在标记的表格侧与内容侧各留一个空行
- 🔧 **`tools/gen_release_table.py` 增加版式自检**：拼装统一为「空行 → 标记 → 空行 → 表格 → 空行 → 标记 → 空行」，写盘前断言标记两侧空行齐全，缺失即报错退出，同类排版回归不会再静默上线
- 📄 本次仅修复渲染，表格数据（行序、日期、发布性质、支持状态）与 v1.2.60 完全一致。中英文同步

### v1.2.60 (2026-11-04)

**发布**

- 📦 `fourier-grx` **v4.4.78 内测构建（非正式发布）**：`fourier-grx-4.4.78-linux-arm64-cpu-m4l-blaze.deb`（2026-11-04 11:38 构建，分支 `m4-lfs`，包内 `X-Commit` 为 `1127cfbbd4fa`、`X-Release-Class` 为 `beta`、`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.78`
- ✨ **`fourier-grx version` 输出可追溯信息**：在版本号之外打印 `branch` / `variant` / `release` / `commit` / `built`，现场一条命令即可定位提交与发布渠道；4.4.77 之前的包会提示字段缺失而不是打印空值，未安装时按其它子命令口径报错退出
- 🔧 **`make upload_cos` 拒绝覆盖已有对象**：`coscmd` 覆盖前会交互式确认，脚本与 CI 里会挂住，现在改为直接拒绝并给出办法，确需重发同一版本时用 `ALLOW_OVERWRITE=1`；元数据对象（`.sha256` / `.meta.json` / `manifest.json`）本就幂等，仍允许覆盖
- 🔧 **发布脚本联动文档站**：上传并核对远端后自动运行 `tools/gen_release_table.py --write` 刷新两张发布页的版本表——本次 4.4.78 表格行即由该脚本写入
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)新增 4.4.78 行与更新内容小节（内测构建 · 不再支持），当前正式版本仍为 **4.4.72**
- 📄 中英发布页各新增 4.4.78 更新内容小节，两页表格区域由生成标记圈定。中英文同步

### v1.2.59 (2026-11-04)

**工具与流程**

- 🔧 固件发布页的版本表改由仓库内脚本从发布索引 `manifest.json` 与正式版本台账生成：行只增不删，「发布性质 / 支持状态」两列按数据源刷新，加粗规则随之统一。表格区域由 `BEGIN/END GENERATED` 注释圈定，区域内不要再手工增删行。
- ➕ 生成脚本提供 `--check`（漂移检测，退出码非 0 即有漂移，可接入 CI）、`--write`（重新生成）、`--manifest <文件>`（离线校验）、`--print-latest`。`fourier-grx` 仓库的发布脚本在上传成功后会自动调用它刷新版本表。
- 📋 `tools/channels.json` 是 `fourier-grx/release/channels.json` 的镜像，只在看不到代码工作副本时作为后备；两份不一致时 `--check` 会报错。
- 📄 贡献指南补充了生成区域的约定与提交前检查项（中英同步）。
- ℹ️ `fourier-grx version` 将从下一个固件构建起同时输出 branch / variant / release class / commit / build time；v4.4.77 仍只打印版本号。

### v1.2.58 (2026-11-04)

**发布**

- 📦 `fourier-grx` **v4.4.77 内测构建（非正式发布）**：`fourier-grx-4.4.77-linux-arm64-cpu-m4l-blaze.deb`（2026-11-04 11:01 构建，分支 `m4-lfs`，包内 `X-Commit` 为 `9904486a0f39`、`X-Release-Class` 为 `beta`、`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（读发布索引）或 `fourier-grx update 4.4.77`
- ✨ **`fourier-grx update` 改为读发布索引**：一次请求取回该变体的全部后续版本，列表标注每个版本的发布性质（正式版本 / 内测构建 / 预发布），下载后按索引记录的 `sha256` 校验再执行 `dpkg -i`；索引不可用时退回旧的逐个探测。同时修掉旧探测的盲区——只探「当前版本号 + 20 个补丁号」，停在 4.4.53 的设备因此最多只能发现 4.4.73；实测一次检查由 26 个 HEAD 请求 / 约 5.7 s 降为 1 次 GET / 约 0.5 s
- ✨ **安装包自带身份信息**：deb 元数据新增 `X-Release-Class`、`X-Commit`（工作区不干净时带 `-dirty`）与 `X-Build-Time`，任何设备都能反查对应提交，正式版本与内测构建在包内即可区分
- 🔧 **构建与发布链路**：构建结束时自动校验产物（control 字段齐全、源码 / `uv.lock` / 已安装元数据三处版本一致、二进制内嵌版本串正确），不合格不进入上传；发布统一走 `scripts/release.sh`，任一步失败自动回滚本地提交与 tag；`make` 显式声明默认目标为 `all`（此前新增的守卫规则会让裸 `make` 空跑并返回成功）
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.77 行与更新内容小节（内测构建 · 不再支持），当前正式版本仍为 **4.4.72**
- 📄 命令行工具页与固件更新页改写 `fourier-grx update` 的版本来源、运行流程与示例输出，并说明新逻辑需先完成一次 `dpkg` 安装才生效。中英文同步

### v1.2.57 (2026-11-03)

**发布**

- 📦 `fourier-grx` **v4.4.76 内测构建（非正式发布）**：`fourier-grx-4.4.76-linux-arm64-cpu-m4l-blaze.deb`（2026-11-03 17:37 构建，分支 `m4-lfs`，`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.76`
- ✨ **站立到位判定增加静止确认**：站立与膝关节受限站立此前插值时间一走完就切入保持阶段，而实测位置仍滞后目标一个动态误差，切换瞬间这部分误差对应的支撑力矩被一并丢掉，表现为抽动。现在要求目标钉住后连续 0.2 s 满足「窗口内位置变化 ≤ 0.01 rad 且全部旋转关节 |速度| ≤ 0.05 rad/s」，中途动起来重开窗口，最长额外等 2.5 s 后超时放行并告警。静止确认完成前 `motion_ratio` 封顶 99.9%，`flag_task_finish` 同步顺延；`flag_settle_check = False` 或无位置反馈时退回纯时间判定。判据取「窗口内位置变化量」而非「与站立场的误差」，因为带载时 PD 稳态误差 `tau/kp` 恒不为零
- ✨ **步态起始位衔接时间减半**：前向行走与原地踏步从当前姿态切入步态起始位由 5.0 s 缩短为 2.5 s；参数按秒定义并按 `control_period` 折算，50 / 100 / 200 Hz 实际时长相同。继承同一控制模型的膝关节受限、助力调 PD / 调 dt、前馈与谐波系数变体同样生效
- 🔧 站立静止确认实现细节：`post_ramp_t` 与 `settle_t` 统一到 `self.dt` 单一时间基准；阶段推进改读 `flag_settled`，使该状态位不再是只写不读；注释中的示例时长与实际 `motion_to_stand_period`（5 s）对齐
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.76 行与更新内容小节（内测构建 · 不再支持），当前正式版本仍为 **4.4.72**
- 📄 站立任务说明补充静止确认与 99.9% 完成度封顶语义；站立 / 限膝站立 2 页记静止确认，前向行走 / 原地踏步 / 谐波系数 / 两个膝关节受限 5 页记衔接窗口缩短，共 14 个页面。中英文同步

### v1.2.56 (2026-11-03)

**发布**

- 📦 `fourier-grx` **v4.4.75 内测构建（非正式发布）**：`fourier-grx-4.4.75-linux-arm64-cpu-m4l-blaze.deb`（2026-11-03 16:29 构建，分支 `m4-lfs`，`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.75`
- ✨ **任务软件力矩保护增加 0.1 s 消抖**：站立、前向行走、原地踏步、膝关节受限变体与谐波系数前向行走此前「一超限即触发」，落地冲击等瞬时力矩尖峰可能误结束任务。本版要求连续超限 0.1 s 才触发，任一拍回落即清零；确认拍数按 `control_period` 折算（50/100/200 Hz 为 5/10/20 拍），实际窗口恒为 100 ms，与机器人侧 `joint_protection_debounce_period` 同口径。触发后的动作与 4.4.74 的标志锁存不变，机器人侧执行器过载保护不受影响
- 🔧 消抖计数改为类级属性并在任务激活时清零，覆写 `function_on_activate()` 且不调 `super()` 的任务也不会读到缺失属性
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.75 行与更新内容小节（内测构建 · 不再支持），当前正式版本仍为 **4.4.72**
- 🔧 站立任务页把过力矩标志误写的「置位过载标志 / overload flag」更正为过力矩保护标志（中英文共 6 处）；7 个任务页的触发条件由「超过限值立即退出」改为「持续超过 0.1 s」。中英文同步

### v1.2.55 (2026-11-03)

**发布**

- 📦 `fourier-grx` **v4.4.74 内测构建（非正式发布）**：`fourier-grx-4.4.74-linux-arm64-cpu-m4l-blaze.deb`（2026-11-03 15:21 构建，分支 `m4-lfs`，`X-Variant` 为 `linux-arm64-cpu-m4l-blaze`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.74`
- 🐛 **过力矩保护标志改为锁存**：此前站立 / 前向行走 / 原地踏步及其变体在任务退出时会清除 `flag_robot_torque_protection`，而保护判定的同一周期已切到空闲任务，标志实际只存在一个控制周期，50 Hz 上位机轮询有概率完全读不到这次事件。本版取消自动清除，标志保持置位直到上位机写入 `clear_flag_robot_torque_protection`，与过载 / 速度 / 位置三个保护的锁存行为一致；保护动作本身不变（仍立即暂停并切 `TASK_IDLE`），日志由 info 提升为 warning 并注明清除方式。详见 [User API 接口协议](/fourier-grx-M4/docs/reference/user#robotserver-接口协议-状态信息)
- 🔧 站立任务内联的过力矩判定与基类 `_check_torque_protection()` 完全重复，改为复用基类实现，行为等价
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.74 行与更新内容小节（内测构建 · 不再支持）；当前正式版本仍为 **4.4.72**。站立、前向行走、原地踏步、三个膝关节受限变体与谐波系数前向行走共 7 个任务页补充本版说明。中英文同步

### v1.2.54 (2026-11-03)

**文档调整**

- 📋 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx)版本表拆分为「发布性质」与「支持状态」两列：前者标注正式发布 / 内测构建，后者标注长期支持 / 不再支持，两列各自独立表达；正式发布行的版本号与发布性质加粗显示。
- ✅ **长期支持范围明确**：4.4.40、4.4.43、4.4.72 三个正式发布版本均保持长期支持（原先 4.4.40、4.4.43 被标为不再支持，已更正）；内测构建不纳入长期支持。
- 📄 各正式版本小节补充「发布性质 · 支持状态」标识，首页与预发布渠道说明同步补充长期支持口径。中英文同步

### v1.2.53 (2026-11-03)

**文档修正**

- 📋 **统一 Fourier-GRX 发布版本口径**：真正的正式发布版本仅有 **4.4.40、4.4.43、4.4.72**；此前文档中把其他 `blaze` 包描述为正式发布或 stable 的表述已修正为内测构建 / 非正式发布。
- ⚠️ **4.4.73 发布性质更正**：该包虽通过 `blaze` 目录交付，但不作为正式发布版本；当前正式版本仍为 **4.4.72**。
- 📄 [固件发布](/fourier-grx-M4/docs/release)与 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx)版本表现按「正式发布 / 内测构建」分类，历史更新日志、任务页和命令行说明已同步更正。中英文同步

### v1.2.52 (2026-11-02)

**发布**

- 📦 `fourier-grx` **v4.4.73 内测构建（非正式发布）**：`fourier-grx-4.4.73-linux-arm64-cpu-m4l-blaze.deb`（2026-11-02 17:37 构建，分支 `m4-lfs`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.73`
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.73 行与更新内容小节；4.4.73 为内测构建（非正式发布），4.4.72 仍为当前正式版本并保持长期支持。本版要点：M4L 任务下发 PD / 位置目标时显式清零速度 / 力矩指令，避免上一任务的残留值参与下一任务控制；前馈任务随后写入有效速度前馈，语义不变。高阻尼任务 component 分支此前遗漏清零，本版一并补齐。
- 📄 急停高阻尼任务中英文页补充本版更新说明。中英文同步

### v1.2.51 (2026-11-02)

**发布**

- 📦 预发布渠道更新为 `fourier-grx` **v4.4.73**：`fourier-grx-4.4.73-linux-arm64-cpu-m4l-prerelease.deb`（2026-11-02 17:26 构建，分支 `m4-lfs`），安装方式 `fourier-grx update 4.4.73-prerelease`
- 🐛 **任务切换时清除速度 / 力矩指令残留**：M4L 旋转与直线关节任务在下发 PD / 位置目标时显式写入 `velocity=0`、`effort=0`，避免上一任务遗留的速度或力矩前馈继续参与下一任务控制。覆盖站立、走路、原地踏步、助力、测试、边界往返、移动及急停高阻尼任务。
- 🔧 **前馈语义保持不变**：PD / POSITION 前馈任务仍会在任务输出后写入数值微分得到的速度前馈，并按保护速度限幅，不会被本项清零覆盖。
- 📄 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx)页「当前预发布」指向 4.4.73。中英文同步

## 2026 年 10 月

### v1.2.50 (2026-10-29)

**发布**

- 📦 `fourier-grx` **v4.4.72 正式发布**：`fourier-grx-4.4.72-linux-arm64-cpu-m4l-blaze.deb`（2026-10-29 17:28 构建，分支 `m4-lfs`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.72`
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.72 行与更新内容小节，4.4.71 转不再支持。本版要点：站立与限膝站立改用 medium 档 PD（P1：kp 350 / kd `[25×4]`；T1/T2：kp 500 / kd `[30×4]`）；P1 medium 档髋部阻尼 30 → 25，调步频助力任务及限膝变体同步生效。0.2 秒纯阻尼预热、其他任务的基线档与 hard 档均不变。
- 📄 站立、限膝站立、前向行走与原地踏步调步频助力及其限膝变体共 6 个任务页补充本版说明。中英文同步

### v1.2.49 (2026-10-29)

**发布**

- 📦 预发布渠道更新为 `fourier-grx` **v4.4.72**：`fourier-grx-4.4.72-linux-arm64-cpu-m4l-prerelease.deb`（2026-10-29 17:17 构建，分支 `m4-lfs`），安装方式 `fourier-grx update 4.4.72-prerelease`
- 🔧 **站立与限膝站立改用 medium 档 PD**：M4LP1 由基线 kp `[250×4]` / kd `[25×4]` 调为 kp `[350×4]` / kd `[25×4]`；M4LT1 / M4LT2 由 kp `[350×4]` / kd `[35,25,35,25]` 调为 kp `[500×4]` / kd `[30×4]`。0.2 秒纯阻尼预热不变，预热结束后恢复对应 medium 档；其他任务的基线档与 hard 档不变。
- 🔧 **M4LP1 的 medium 档髋部阻尼由 30 降为 25**：kd `[30,25,30,25]` → `[25×4]`，kp 保持 `[350×4]`。除上述站立任务外，前向行走与原地踏步的调步频助力任务及其限膝变体也同步生效。
- 📄 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx)页「当前预发布」指向 4.4.72。中英文同步

### v1.2.48 (2026-10-28)

**发布**

- 📦 `fourier-grx` **v4.4.71 内测构建（非正式发布）**：`fourier-grx-4.4.71-linux-arm64-cpu-m4l-blaze.deb`（2026-10-28 16:53 构建，分支 `m4-lfs`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.71`
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.71 行与更新内容小节，4.4.70 转不再支持。本版要点：**回退 v4.4.70 的整定**（hard 档 kp `[1000×4]` / kd `[60×4]`、步态平滑滤波截止 2.5 Hz、参考轨迹总延迟补偿 0.06 s、负载检测 PD 爬升下限 0.01，数值与 4.4.69 一致）；急停高阻尼任务（TID 4600，仅 M4LT2）日志区分触发成因；⚠️ 键盘行走默认速度维持 0.5 m/s 未随其他项回退。除这两项外源码与 4.4.69 逐文件一致。
- 📄 急停高阻尼任务页新增触发成因与日志文本对照，被动前向行走、被动原地踏步、助力前向行走（调 PD / 调 dt）与谐波系数前向走路任务页标注本版回退；保护机制、急停高阻尼与自动 / 手动校准 4 页的 8 处陈旧拍数表述改为按秒描述。中英文同步

### v1.2.47 (2026-10-28)

**发布**

- 📦 预发布渠道更新为 `fourier-grx` **v4.4.71**：`fourier-grx-4.4.71-linux-arm64-cpu-m4l-prerelease.deb`（2026-10-28 16:42 构建，分支 `m4-lfs`），安装方式 `fourier-grx update 4.4.71-prerelease`
- 🔧 **回退 v4.4.70 的整定，数值回到 v4.4.69**：hard 档 kp `[1000×4]` / kd `[60×4]`（T1/T2，P1 仍 500 / 45）、步态平滑滤波截止 8.0 → 2.5 Hz、参考轨迹总延迟补偿 0.03 → 0.06 s、负载检测 PD 爬升下限 0.1 → 0.01。已逐文件与 `v4.4.69` 比对，除下一条所述的速度项外**回退干净**。
- ⚠️ **键盘行走默认速度维持 0.5 m/s，本次未随其他项一并回退**：该值自 v4.4.70 起生效并随内测构建发布，若再改回 0.25 会让步频来回变化，故保持现状。需要慢速请用面板或上位机设置速度参数。
- ✨ **急停高阻尼任务的日志区分触发成因**（TID 4600，仅 M4LT2）：原先无论何因都打印 "Emergency stop detected"。现在按 `flag_emergent_stop` 与 `flag_host_heartbeat_timeout` 分别报告，同时成立时以 " and " 连接，均不成立时报告为手动进入。由于 `flag_emergent_stop` 由 ioboard 急停开关与全执行器通信超时**共用**，进一步借 `flag_all_actuator_timeout` 区分：通信超时成立时报告 "Emergency stop or all-actuator communication timeout"（两者可能同时发生，故据实并报而不断言单一原因），否则报告 "Emergency stop (ioboard button)"。与[该页触发源表](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)所列的三种触发源对齐。
- 🐛 **文档修正 8 处陈旧的拍数表述**：秒制化与 M4LT2 提频到 200 Hz 之后，「连续 5 个控制周期消抖」「连续超时 ≥ 50 个控制周期」「采样约 1 秒（50 个控制周期）」这三类说法只在 50 Hz 下成立（T2 现为 200 拍），已统一改为按秒描述并注明拍数由控制周期折算。涉及[保护机制](/fourier-grx-M4/docs/reference/protection)、急停高阻尼、自动 / 手动校准共 4 页（中英文各 4 页）。历史更新日志中的旧数值属当时事实，保持原样。
- 📄 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx)页「当前预发布」指向 4.4.71。中英文同步

### v1.2.46 (2026-10-28)

**发布**

- 📦 `fourier-grx` **v4.4.70 内测构建（非正式发布）**：`fourier-grx-4.4.70-linux-arm64-cpu-m4l-blaze.deb`（2026-10-28 13:34 构建，分支 `m4-lfs`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.70`
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.70 行与更新内容小节，4.4.69 转不再支持。本版要点：hard 档提至 kp `[1500×4]` / kd `[90×4]`（T1/T2，P1 不变；髋 ζ=0.77 空载、膝 ζ=1.37 过阻尼）；步态平滑滤波截止 2.5 → 8.0 Hz、参考轨迹总延迟补偿 0.06 → 0.03 s；负载检测 PD 爬升下限 0.01 → 0.1；⚠️ **键盘触发的行走默认速度 0.25 → 0.5 m/s（步长不变时步频翻倍）**；hard 刚度提高使 140 N·m 过力矩保护的触发阈值由约 8° 跟踪误差收紧到约 5.3°。
- 📄 被动前向行走、被动原地踏步、助力前向行走（调 PD / 调 dt）与谐波系数前向走路任务页补充本版说明，并按各任务实际适用范围分别措辞：助力任务仍全程使用 medium 档、hard 变更不适用；原地踏步与谐波走路不受键盘速度变更影响。中英文同步

### v1.2.45 (2026-10-28)

**发布**

- 📦 预发布渠道更新为 `fourier-grx` **v4.4.70**：`fourier-grx-4.4.70-linux-arm64-cpu-m4l-prerelease.deb`（2026-10-28 13:23 构建，分支 `m4-lfs`），安装方式 `fourier-grx update 4.4.70-prerelease`
- 🔧 **hard 档 PD 再整定**（M4LT1 / M4LT2，T2 继承 T1）：kp `[1000×4]` → `[1500,1500,1500,1500]`，kd `[60×4]` → `[90,90,90,90]`。按 CRBA 惯量核算：髋 ζ=0.77（空载）/ 0.64（载人），膝 ζ=1.37 / 1.28（过阻尼）；固有频率髋 4.11 Hz、膝 7.29 Hz。M4LP1 不变（hard 仍为 kp 500 / kd 45，实测确认不会被新默认值污染）。
  > ⚠️ 刚度提高后，触发 140 N·m 过力矩保护所需的位置跟踪误差由约 8° 降至约 **5.3°**，受较大外部阻力时更容易进入保护。
- 🔧 **步态轨迹整形随 200 Hz 重整定**（前向行走与原地踏步）：平滑滤波截止频率 2.5 → **8.0 Hz**，群延迟由约 59 ms（T1）/ 61 ms（T2）降到 15 ms / 17 ms，滤波近乎透明、指令跟随更紧；参考轨迹总延迟补偿相应由 0.06 s 减半为 **0.03 s**（补偿量本就以滤波群延迟为主，100 Hz 下折算 3 帧、200 Hz 下 6 帧）。
- 🔧 **负载检测的 PD 爬升下限** 0.01 → **0.1**：主体仍按时间常数 2.0 s 指数推进，尾段靠下限继续爬完，350 → 1500 全程约 8.7 s（T2）/ 10.1 s（T1）收敛到 hard；上限仍是剩余差距，不会超调。
- ⚠️ **行为变化：键盘触发的行走默认速度 0.25 → 0.5 m/s**。前向行走、助力前向行走（调 PD）、助力前向行走（调 dt）三处的键盘分支同步修改，伸膝限制各变体与谐波、前馈变体经继承一并生效。由于 `T_step = step_length / walk_velocity`，步长不变时**单步时长减半、步频翻倍**。此前 0.25 低于两个步态生成器自身的默认值 0.5，本次一并拉齐。
- 📄 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx)页「当前预发布」指向 4.4.70。中英文同步

### v1.2.44 (2026-10-26)

**发布**

- 📦 `fourier-grx` **v4.4.69 内测构建（非正式发布）**：`fourier-grx-4.4.69-linux-arm64-cpu-m4l-blaze.deb`（2026-10-26 18:07 构建，分支 `m4-lfs`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.69`
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.69 行与更新内容小节，4.4.68 转不再支持。本版要点：新增正弦轨迹与谐波系数前向走路的四个前馈变体（前馈家族 4 → 8 个）；⚠️ **旋转关节 TID 重排**——原 4110–4113 四个基础动作任务改到 4128–4131，4110–4113 由 PD + 前馈变体接手，同一编号对应的任务发生变化，上位机必须同步；web 任务分组改为逐段划分，避免走路 / 前馈任务被误归入校准。
- 📄 [任务列表](/fourier-grx-M4/docs/tasks)新增「v4.4.69 旋转关节任务编号变更」对照表；被动前向行走、被动原地踏步、谐波系数前向走路三个任务页的 TID 与更新日志同步；[运行类型](/fourier-grx-M4/docs/reference/run_type)与[用户数据接口](/fourier-grx-M4/docs/reference/user)中的编号引用一并更正。中英文同步

### v1.2.43 (2026-10-26)

**发布**

- 📦 预发布渠道更新为 `fourier-grx` **v4.4.69**：`fourier-grx-4.4.69-linux-arm64-cpu-m4l-prerelease.deb`（2026-10-26 17:56 构建，分支 `m4-lfs`），安装方式 `fourier-grx update 4.4.69-prerelease`
- ✨ **新增四个前馈任务**：正弦轨迹与谐波系数前向走路各补 POSITION / PD 两种前馈变体（TID 4124、4110、4127、4113），前馈家族由 4 个扩充到 8 个。`sin_wave` 任务原先写死的 `JointControlMode.PD` 提为类属性，POSITION 变体据此覆盖。
- ⚠️ **旋转关节 TID 重排（对外破坏性变更）**：原 4110–4113 四个基础动作任务（正弦轨迹 / 被动前向行走 / 被动原地踏步 / 谐波系数前向走路）改为 **4128–4131**，腾出的 4110–4113 交给对应的 PD + 前馈变体；POSITION 变体顺移到 4125 / 4126。**同一编号对应的任务变了**，上位机必须按[任务列表页的对照表](/fourier-grx-M4/docs/tasks)同步，否则升级后调用 4111 会拿到前馈变体而非被动前向行走。助力（4114–4119）与校准（4120–4123）编号不变。
- 🐛 **web 任务分组修正**：分组原按数值区间粗分（`<4114` 基础、`<4120` 助力、`<4200` 校准），编号重排后会让 8 个前馈任务与 4128–4131 四个走路任务全部显示为「旋转关节 · 校准」。已改为逐段划分。
- 🔧 同步清理编号重排后失效的 TID 注释与文档：谐波规划器说明 4113 → 4131、谐波前馈变体的 Zenoh 注册说明、菜单中含义反了的下标注释；`user.md` 中步态上报字段的适用任务列表补齐四个前馈变体，并把「量化到 20 ms 整帧」更正为随控制周期（M4LT2 200 Hz 下为 5 ms 一档）。
- 📄 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx)页「当前预发布」指向 4.4.69；[任务列表](/fourier-grx-M4/docs/tasks)、[运行类型](/fourier-grx-M4/docs/reference/run_type)、[用户数据接口](/fourier-grx-M4/docs/reference/user)及各任务页的 TID 同步更新（历史更新日志条目按当时编号保留）。中英文同步

### v1.2.42 (2026-10-26)

**文档**

- 🐛 修正 v4.4.68 说明中的一处不实描述：文档原写「原地踏步任务的参考轨迹总延迟补偿保持 0.12 s」，实际**前向行走与原地踏步两个任务都已收小为 0.06 s**（`fourier-grx` `8dda97da`）。
- 📋 说明差异缘由：该改动晚于 `v4.4.68` 的 tag 提交（tag 指向 `ac193cf1`，其中 mark_time 仍为 0.12 s），但**已包含在实际发布的 deb 二进制中**（run.bin 于 16:54 / 17:05 两次构建，均晚于该改动）。已发布的 4.4.68 安装包行为以本文档为准。
- 📄 中英文同步。

### v1.2.41 (2026-10-26)

**发布**

- 📦 `fourier-grx` **v4.4.68 内测构建（非正式发布）**：`fourier-grx-4.4.68-linux-arm64-cpu-m4l-blaze.deb`（2026-10-26 17:08 构建，分支 `m4-lfs`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.68`
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.68 行与更新内容小节，4.4.67 转不再支持。本版要点：M4LT2 控制频率提至 200 Hz（`control_period` 0.01 → 0.005，T1 保持 100 Hz、P1 保持 50 Hz）；hard 档整定为 kp `[1000×4]` / kd `[60×4]`、medium 档 kp 统一为 `[500×4]`；修复前馈任务（TID 4124–4127）速度前馈因调度路径从未生效；关节归零位置平均窗口改按秒定义；FSA v3 错误码按等级过滤上抛（⚠️ 行为变化：level 1 警告不再触发任务切 IDLE）
- 📄 被动前向行走 / 原地踏步任务页与前向行走 / 原地踏步助力调节（adjust_dt）任务页补充本版说明。中英文同步

### v1.2.40 (2026-10-26)

**发布**

- 📦 预发布渠道更新为 `fourier-grx` **v4.4.68**：`fourier-grx-4.4.68-linux-arm64-cpu-m4l-prerelease.deb`（2026-10-26 16:57 构建，分支 `m4-lfs`），安装方式 `fourier-grx update 4.4.68-prerelease`
- ✨ **M4LT2 控制频率提至 200 Hz**：各 config 的 `control_period` 由 `0.01` 改为 `0.005`（M4LT1 保持 100 Hz，M4LP1 保持 50 Hz）。提频后控制环延迟减半，允许更高的位置增益；保护消抖、急停确认、负载检测滤波与 PD 爬升、步态平滑滤波等时序机制均按秒定义，折算拍数后时长不变
- 🔧 **hard 档整定**（T1/T2）：kp `[800,1000,...]` → `[1000×4]`，kd `[80,50,...]` → `[60×4]`（髋 ζ=0.63 空载 / 0.52 载人，膝 ζ=1.12 / 1.04 过阻尼）；medium 档 kp 统一为 `[500×4]`（kd 保持 `[30×4]`）。M4LP1 不变
- 🐛 **前馈任务的速度前馈此前从未生效**：`TaskM4LRotaryJointVelocityFeedforwardMixin` 只在 `function_component` 中注入 `v_ff`，而这四个任务（TID 4124–4127）默认按 `STANDALONE` 方式调度，前馈从未被调用。已补 `function_standalone` 钩子
- 🐛 **关节归零位置平均窗口**改按秒定义（`position_sample_time = 1.0 s`）：原固定 50 拍，提频后平均时长会由 1.0 s 缩到 0.25 s，编码器噪声平均不足
- 🔧 前向行走与原地踏步任务的参考轨迹总延迟补偿均由 `0.12 s` 收小为 `0.06 s`（随控制周期折算帧索引）；同时删除 `forward_walk` / `mark_time` 中被后续赋值覆盖、修改后不生效的延迟补偿分项
- 🐛 fourier-core（内部仓库） `f09669e`：FSA v3 错误码解析改为**按错误等级过滤**，只把 `err_level ≥ 2`（警告且限制部分功能 / 错误）的条目作为故障上抛触发保护；普通警告（level 1）与信息级仅记录日志，错误字典未定义的常驻状态位默认不当作故障（⚠️ 行为变化：较 4.4.67，level 1 警告不再触发任务切 IDLE，误报减少）
- 📄 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx)页「当前预发布」指向 4.4.68。中英文同步

### v1.2.39 (2026-10-23)

**发布**

- 📦 `fourier-grx` **v4.4.67 内测构建（非正式发布）**：`fourier-grx-4.4.67-linux-arm64-cpu-m4l-blaze.deb`（2026-10-23 08:57 构建，分支 `m4-lfs`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.67`
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.67 行与更新内容小节，4.4.66 转不再支持。本版要点：FSA v3 清错接口实现（原为空操作）；v3 错误码解析恒返回 None 修复，M4LT2 执行器错误保护恢复生效（⚠️ 行为变化）
- 📄 中英文同步

### v1.2.38 (2026-10-23)

**发布**

- 📦 预发布渠道更新为 `fourier-grx` **v4.4.67**：`fourier-grx-4.4.67-linux-arm64-cpu-m4l-prerelease.deb`（2026-10-23 08:46 构建，分支 `m4-lfs`），安装方式 `fourier-grx update 4.4.67-prerelease`
- 🐛 本版内容（fourier-core `46854a6`）：**实现 FSA v3 清错接口**（原为空操作，现通过 Disable → Enable(NONE) 恢复故障状态）；**修复 v3 错误码解析恒返回 None**——执行器错误码恢复上传到机器人层，M4LT2 的执行器错误保护自此实际生效（⚠️ 行为变化：T2 上执行器报错现在会触发任务切 IDLE）；错误码仅在变化时解码打印，消除 500 Hz 订阅下的刷屏
- 📄 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx)页「当前预发布」指向 4.4.67。中英文同步

### v1.2.37 (2026-10-22)

**发布**

- 📦 `fourier-grx` **v4.4.66 内测构建（非正式发布）**：`fourier-grx-4.4.66-linux-arm64-cpu-m4l-blaze.deb`（2026-10-22 20:44 构建，分支 `m4-lfs`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.66`
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.66 行与更新内容小节，4.4.65 转不再支持。本版要点：新增 medium PD 档，助力调节任务由 hard 档改为全程 medium 档（⚠️ 行为变化，助力手感变软）；T1/T2 hard 档髋 kd 增至 80（ζ 0.94）
- 📄 助力调节任务页补充 medium 档说明。中英文同步

### v1.2.36 (2026-10-22)

**发布**

- 📦 预发布渠道更新为 `fourier-grx` **v4.4.66**：`fourier-grx-4.4.66-linux-arm64-cpu-m4l-prerelease.deb`（2026-10-22 20:32 构建，分支 `m4-lfs`），安装方式 `fourier-grx update 4.4.66-prerelease`
- ✨ 本版内容：**新增 medium PD 档，助力调节（assist_adjust_dt）前向行走 / 原地踏步任务由 hard 档改为全程 medium 档**——人主动、机器跟随调步频的助力场景下 hard 太硬与人较劲；medium 档 T1/T2 为 kp `[400,500,400,500]` / kd `[30×4]`，M4LP1 为 kp `[350×4]` / kd `[30,25,30,25]`，且不随负载检测爬升；**T1/T2 hard 档髋 kd 由 50 增至 80**，消除 hard 档欠阻尼（空载髋 ζ 0.47 → 0.94，载人 0.77）
- 📄 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx)页「当前预发布」指向 4.4.66。中英文同步

### v1.2.35 (2026-10-22)

**发布**

- 📦 `fourier-grx` **v4.4.65 内测构建（非正式发布）**：`fourier-grx-4.4.65-linux-arm64-cpu-m4l-blaze.deb`（2026-10-22 12:00 构建，分支 `m4-lfs`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.65`
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.65 行与更新内容小节，4.4.64 转不再支持。本版要点：新增前向行走 / 原地踏步前馈任务变体（TID 4124–4127，POSITION_FF / PD_FF）；hard 档 kp `[800,1000]` / kd `[40,50]`；POSITION 链路全层透传 velocity_ff
- 📄 [前向行走（被动）](/fourier-grx-M4/docs/tasks/forward_walk_passive)与[原地踏步（被动）](/fourier-grx-M4/docs/tasks/mark_time_passive)页补充新变体说明。中英文同步

### v1.2.34 (2026-10-22)

**发布**

- 📦 预发布渠道更新为 `fourier-grx` **v4.4.65**：`fourier-grx-4.4.65-linux-arm64-cpu-m4l-prerelease.deb`（2026-10-22 11:49 构建，分支 `m4-lfs`），安装方式 `fourier-grx update 4.4.65-prerelease`
- ✨ 本版内容：**新增前向行走 / 原地踏步的前馈任务变体（TID 4124–4127）**——速度前馈由实际下发目标数值微分生成并钳制到保护速度；POSITION_FF 变体走位置环 + v_ff（PID 参数集中在机型参数类，M4LP1 单独整定），PD_FF 变体保持 PD + v_ff（kd × 目标速度等效前馈力矩，注意 FSA v2 fast 协议无 velocity 字段，P1/T1 上前馈不生效、T2 生效）。配套：POSITION 链路全层透传 velocity_ff（fourier-core `ad7f1c0`）；**hard 档再整定为 kp `[800,1000]` / kd `[40,50]`**（膝 ζ=0.93；髋 ζ=0.47 偏欠阻尼，真机整定结果）；前向行走新增跟踪偏差统计（默认关闭）
- 📄 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx)页「当前预发布」指向 4.4.65。中英文同步

### v1.2.33 (2026-10-21)

**发布**

- 📦 `fourier-grx` **v4.4.64 内测构建（非正式发布）**：`fourier-grx-4.4.64-linux-arm64-cpu-m4l-blaze.deb`（2026-10-21 16:00 构建，分支 `m4-lfs`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.64`
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.64 行与更新内容小节，4.4.63 转不再支持。本版要点：直线 move_length / move_offset 零位移保护（修复 NaN 指令）；move_min / move_max 指令钳制 0.25 → 0.5 mm/拍
- 📄 中英文同步

### v1.2.32 (2026-10-21)

**发布**

- 📦 预发布渠道更新为 `fourier-grx` **v4.4.64**：`fourier-grx-4.4.64-linux-arm64-cpu-m4l-prerelease.deb`（2026-10-21 15:47 构建，分支 `m4-lfs`），安装方式 `fourier-grx update 4.4.64-prerelease`
- 🔧 本版内容：**直线 move_length / move_offset 任务零位移保护**——目标位移为零时 `motion_to_target_period = 0`，原实现会在扫掠阶段产生 NaN 位置指令，现判零后直接保持当前位置完成；**直线 move_min / move_max 的每拍指令变化钳制由 0.25 mm 放宽至 0.5 mm**，加快顶死限位后的力矩建立速度（注意该值按拍定义：P1 50 Hz 下等效 25 mm/s，T1/T2 100 Hz 下等效 50 mm/s）
- 📄 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx)页「当前预发布」指向 4.4.64。中英文同步

### v1.2.31 (2026-10-20)

**发布**

- 📦 `fourier-grx` **v4.4.63 内测构建（非正式发布）**：`fourier-grx-4.4.63-linux-arm64-cpu-m4l-blaze.deb`（2026-10-20 21:56 构建，分支 `m4-lfs`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.63`
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.63 行与更新内容小节，4.4.62 转不再支持。本版要点：步态平滑滤波按截止频率 2.5 Hz 折算、总延迟补偿按 0.12 s 物理时间折算，适配 T1/T2 的 100 Hz 控制周期（50 Hz 机型行为基本不变）
- 📄 中英文同步

### v1.2.30 (2026-10-20)

**发布**

- 📦 预发布渠道更新为 `fourier-grx` **v4.4.63**：`fourier-grx-4.4.63-linux-arm64-cpu-m4l-prerelease.deb`（2026-10-20 21:35 构建，分支 `m4-lfs`），安装方式 `fourier-grx update 4.4.63-prerelease`
- 🔧 本版内容：**步态轨迹平滑滤波与延迟补偿改为按物理量定义并随控制周期折算**——平滑滤波由硬编码 alpha=0.25 改为按截止频率 2.5 Hz 经一阶 EMA 折算（50 Hz 下等效 0.2696，与旧值接近；100 Hz 下频率响应一致）；总延迟补偿由硬编码 -6 帧改为按物理时间 0.12 s 折算（50 Hz 下仍为 -6 帧，100 Hz 下 -12 帧，物理时延不变）。适配 4.4.62 引入的 T1/T2 100 Hz 控制周期，50 Hz 机型行为基本不变
- 📄 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx)页「当前预发布」指向 4.4.63。中英文同步

### v1.2.29 (2026-10-20)

**发布**

- 📦 `fourier-grx` **v4.4.62 内测构建（非正式发布）**：`fourier-grx-4.4.62-linux-arm64-cpu-m4l-blaze.deb`（2026-10-20 20:38 构建，分支 `m4-lfs`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.62`
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.62 行与更新内容小节，4.4.61 转不再支持。本版要点：T1/T2 控制周期提升至 100 Hz（⚠️ 行为变化，前置适配已随本版一并发布）；hard 档髋 kp 增至 700；负载检测 PD 爬升修复取整停滞（kp/kd 现在能精确爬到 hard 档）；P1 不受影响
- 📄 中英文同步

### v1.2.28 (2026-10-20)

**发布**

- 📦 预发布渠道更新为 `fourier-grx` **v4.4.62**：`fourier-grx-4.4.62-linux-arm64-cpu-m4l-prerelease.deb`（2026-10-20 20:27 构建，分支 `m4-lfs`），安装方式 `fourier-grx update 4.4.62-prerelease`
- 🔧 本版内容：**M4LT1/T2 控制周期由 50 Hz 提升至 100 Hz**（`control_period: 0.02 → 0.01`；前置适配：标定类任务 dt 断链修复、保护消抖与负载检测机制改为按秒定义，100 Hz 下计时行为与 50 Hz 一致；server 的 400 Hz SDK 配置与通信循环 50 Hz 不变）；**hard 档髋 kp 由 500 增至 700**（kd 50 不变）；**负载检测 PD 爬升修复取整停滞**——原实现 kp 停在 450、kd 完全不动，现以 0.01 步进下限精确爬至 hard 档；T1/T2 基线 kd 改为左右对称 `[35,25,35,25]`。M4LP1 不受影响（控制周期仍 50 Hz，基线 250/25，hard 髋 kp 500 / kd 45）
- 📄 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx)页「当前预发布」指向 4.4.62。中英文同步

### v1.2.27 (2026-10-20)

**发布**

- 📦 `fourier-grx` **v4.4.61 内测构建（非正式发布）**：`fourier-grx-4.4.61-linux-arm64-cpu-m4l-blaze.deb`（2026-10-20 18:59 构建，分支 `m4-lfs`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.61`
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.61 行与更新内容小节，4.4.60 转不再支持。本版要点：T1/T2 旋转关节基线增益改为独立 medium 档（起步更软，⚠️ 行为变化）；hard 档髋 kd 增至 50；P1 不受影响
- 📄 中英文同步

### v1.2.26 (2026-10-20)

**发布**

- 📦 预发布渠道更新为 `fourier-grx` **v4.4.61**：`fourier-grx-4.4.61-linux-arm64-cpu-m4l-prerelease.deb`（2026-10-20 18:48 构建，分支 `m4-lfs`），安装方式 `fourier-grx update 4.4.61-prerelease`
- 🔧 本版内容：**M4LT1/T2 旋转关节基线增益改为独立 medium 档**（kp `[350×4]`、kd `[35,25,55,25]`，按真机左右腿分别整定），不再直接以 hard 档起步——空载起步更软、手感更柔顺；检测到负载后仍由自动调节向 hard 档爬升。hard 档髋 kd 由 45 增至 50（空载 ζ 0.67 → 0.75）。新增 `algo_rotary_pd_medium` 档位声明（当前未被任务映射引用）。M4LP1 不受影响（基线仍为 250/25，hard 髋 kd 45）
- 📄 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx)页「当前预发布」指向 4.4.61。中英文同步

### v1.2.25 (2026-10-20)

**发布**

- 📦 `fourier-grx` **v4.4.60 内测构建（非正式发布）**：`fourier-grx-4.4.60-linux-arm64-cpu-m4l-blaze.deb`（2026-10-20 17:13 构建，分支 `m4-lfs`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.60`
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.60 行与更新内容小节，4.4.59 转不再支持。本版要点：髋关节 hard 档 kd 由 30 增至 45，消除空载高频振动（ζ 0.45→0.67）；⚠️ 行为变化——T1 / T2 全部旋转关节任务的髋阻尼增大，动作手感更稳
- 📄 中英文同步

### v1.2.24 (2026-10-20)

**发布**

- 📦 预发布渠道更新为 `fourier-grx` **v4.4.60**：`fourier-grx-4.4.60-linux-arm64-cpu-m4l-prerelease.deb`（2026-10-20 16:43 构建，分支 `m4-lfs`），安装方式 `fourier-grx update 4.4.60-prerelease`
- 🔧 本版内容：**髋关节 hard 档 kd 由 30 增至 45**，消除空载高频振动。Pinocchio CRBA 分析显示髋关节等效惯量 2.25 kg·m²（约为膝的 3 倍），hard 档 kp=500 / kd=30 对应阻尼比 ζ=0.45（欠阻尼，相位裕度仅 19°）；kd=45 后 ζ=0.67，PM≈41°。膝关节 kd=30 不变（惯量 0.72 kg·m²，ζ=0.79 已达标）。M4LP1 基线（250/25）不受影响，M4LT1/T2 基线（hard 副本）自动跟随。稳态力矩不变（kp 未动），发热增量可忽略（正常行走 < 1 W）
- 📄 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx)页「当前预发布」指向 4.4.60。中英文同步

### v1.2.23 (2026-10-20)

**发布**

- 📦 `fourier-grx` **v4.4.59 内测构建（非正式发布）**：`fourier-grx-4.4.59-linux-arm64-cpu-m4l-blaze.deb`（2026-10-20 14:48 构建，分支 `m4-lfs`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.59`
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.59 行与更新内容小节，4.4.58 转不再支持。本版要点：修复直线关节自动校准电机不动与旋转标定扫掠位置保护误触发（均自 v4.4.49 起存在；**用 v4.4.49 ~ 4.4.58 做过直线关节自动校准的机器请升级后重新校准**）；其余与 4.4.58 相同
- 📄 [校准零点（直线关节）](/fourier-grx-M4/docs/tasks/calibrate_home_prismatic_joint)与[自动校准（旋转关节）](/fourier-grx-M4/docs/tasks/rotary_joint_auto_calibrate)页去掉「正式版待发布」标注并补发布页链接。中英文同步

### v1.2.22 (2026-10-20)

**发布**

- 📦 预发布渠道更新为 `fourier-grx` **v4.4.59**：`fourier-grx-4.4.59-linux-arm64-cpu-m4l-prerelease.deb`（2026-10-20 14:37 构建，分支 `m4-lfs`），安装方式 `fourier-grx update 4.4.59-prerelease`
- 🔧 本版内容：**修复直线关节自动校准电机不动**。v4.4.49 引入的任务层输出限位钳制（防步态生成器越界指令）破坏了标定扫掠任务「指令越过软件限位 ±0.2 m 以顶到机械硬限位」的设计——直线关节行程仅 0.098 m，目标被钳回后若关节已抵近限位，目标等于实测位置、电机完全不动，随后在纯速度判据下误报到位并直接归零。标定扫掠类任务（直线 MoveMin / MoveMax、旋转 BorderAndReturn）现豁免该钳制、恢复越界指令；旋转标定扫掠的位置保护边界由「激活时位置 ± 0.25 rad」放宽为「硬件限位 ± 裕量」，避免扫掠中途误触发位置保护而伺服下电；MoveMax 到位日志文案 min→max 修正；进度日志按 1% 步进限速（单次扫掠 6000 行 → 约 100 行）
- 📄 [校准零点（直线关节）](/fourier-grx-M4/docs/tasks/calibrate_home_prismatic_joint)与[自动校准（旋转关节）](/fourier-grx-M4/docs/tasks/rotary_joint_auto_calibrate)页更新日志同步，[Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx)页「当前预发布」指向 4.4.59。中英文同步

### v1.2.21 (2026-10-20)

**发布**

- 📦 `fourier-grx` **v4.4.58 内测构建（非正式发布）**：`fourier-grx-4.4.58-linux-arm64-cpu-m4l-blaze.deb`（2026-10-20 13:34 构建，分支 `m4-lfs`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.58`
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.58 行与更新内容小节，4.4.57 转不再支持。本版要点：直线关节到位判定的纯速度计时由 5 s 增至 25 s，消除校准行程末段在接触限位前约 3.5 mm 处的提前到位误判；其余功能与 4.4.57 相同
- 📄 [直线关节零点校准](/fourier-grx-M4/docs/tasks/calibrate_home_prismatic_joint)页去掉「正式版待发布」标注并补发布页链接。中英文同步

### v1.2.20 (2026-10-20)

**发布**

- 📦 预发布渠道更新为 `fourier-grx` **v4.4.58**：`fourier-grx-4.4.58-linux-arm64-cpu-m4l-prerelease.deb`（2026-10-20 13:23 构建，分支 `m4-lfs`），安装方式 `fourier-grx update 4.4.58-prerelease`
- 🔧 本版内容：**直线关节到位判定纯速度计时由 5 s 增至 25 s**。校准行程（120 s S 曲线）末段 r > 0.8295 的参考速度自然低于 0.001 m/s 判据门限且持续约 20.5 s，原 5 s 连续计时在关节尚未接触限位时即可能误判到位（最迟约在行程开始 + 104.5 s、距硬限位约 3.5 mm 处），污染零点标定；25 s 大于该末段窗口，自由跟踪全程不再触发，代价是力矩建立不足场景的兜底判定延迟变为接触后 + 25 s
- 📄 [直线关节零点校准](/fourier-grx-M4/docs/tasks/calibrate_home_prismatic_joint)页的到位判据表与更新日志同步，[Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx)页「当前预发布」指向 4.4.58。中英文同步

### v1.2.19 (2026-10-19)

**发布**

- 📦 `fourier-grx` **v4.4.57 内测构建（非正式发布）**：`fourier-grx-4.4.57-linux-arm64-cpu-m4l-blaze.deb`（2026-10-19 17:49 构建，分支 `m4-lfs`），安装方式 `fourier-grx update`（自动探测）或 `fourier-grx update 4.4.57`
- 📋 [固件版本表](/fourier-grx-M4/docs/release/fourier-grx)补 4.4.57 行与更新内容小节，4.4.54 转不再支持。本版要点：M4LP1 启动即崩溃缺陷修复（影响面 v4.4.52 ~ 4.4.56-prerelease，**P1 请直接升级 v4.4.57**）；谐波系数前向行走 4113 与规划器 4407 正式提供；旋转关节 PD hard 档 kp 统一为 `[500,500,500,500]`（T1 / T2 起步刚度下降，⚠️ 行为变化）
- ℹ️ v4.4.55 / v4.4.56 周期的功能随本版一并以内测构建发布，这两个版本号未单独发布正式版
- 📄 [谐波系数前向行走](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic)与[规划器](/fourier-grx-M4/docs/tasks/planner)页去掉「正式版待发布」标注并补发布页链接。中英文同步

### v1.2.18 (2026-10-19)

**发布**

- 📦 预发布渠道更新为 `fourier-grx` **v4.4.57**：`fourier-grx-4.4.57-linux-arm64-cpu-m4l-prerelease.deb`（2026-10-19 17:35 构建，分支 `m4-lfs`），安装方式 `fourier-grx update 4.4.57-prerelease`
- 🔧 本版内容：**旋转关节 PD hard 档 kp 统一为 500**。M4LP1 与 M4LT1/T2 参数类的 hard 档由 `[600,500,600,500]`（髋/膝区分）调整为 `[500,500,500,500]`，kd 维持 `[30,30,30,30]`。M4LT1 / M4LT2 的 rotary 基线增益是 hard 档副本，全部旋转关节任务（站立 / 前向行走 / 原地踏步 / 标定 / 测试）的起步增益随之由髋 600 · 膝 500 变为统一 500，动作手感变软；M4LP1 基线仍为 `[250×4]` 软起步，仅负载爬升终点统一为 500。assist_adjust_pd 类的 buttery / soft 柔顺插值手感不受影响
- 📄 [谐波系数前向行走](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic)、[规划器](/fourier-grx-M4/docs/tasks/planner) 与 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx) 页的版本标注同步更新。中英文同步

### v1.2.17 (2026-10-19)

**文档改进**

- 重写根目录 README，补充仓库定位、在线文档入口、文档导航、示例分类、目录结构与贡献说明
- 补齐中英文快速开始首页，按设备状态分流到现有安装、升级、烧录和机型流程，并说明安装后的使用路径
- 澄清本仓库 `demo/` 与外部 `Wiki-GRx-Deploy` 示例的来源和适用场景，修复中文示例总览的子页面导航配置
- 完善中英文贡献指南，补充问题反馈、双语同步、front matter 与提交前检查要求

### v1.2.16 (2026-10-16)

**发布与缺陷修正**

- 📦 预发布渠道更新为 `fourier-grx` **v4.4.56**：`fourier-grx-4.4.56-linux-arm64-cpu-m4l-prerelease.deb`（2026-10-16 12:35 构建，分支 `m4-lfs`），安装方式 `fourier-grx update 4.4.56-prerelease`
- 🐛 修正 M4LP1 控制线程启动即退出：关节保护的消抖计数器与门限原先在 `RobotM4L._init_actuator()` 里初始化，而 `RobotM4LP1` 整体覆盖了该方法且不调用 `super()`，导致 `flag_joint_over_load_protection_counter_threshold` 缺失，控制线程在第 1 个控制周期读该属性时抛 `AttributeError` 而终止。计数器改由基类构造统一初始化，机型覆盖 `_init_actuator()` 无法再绕过；限速与限位保护的计数器此前在同一风险面上（读取点被外层开关保护才未暴露），一并消除。M4LT1 / M4LT2 不覆盖该方法，不受影响
- ⚠️ **`4.4.55-prerelease` 请勿在 M4LP1 上安装**；该缺陷自 v4.4.52 起存在于 v4.4.52 ~ v4.4.55。P1 请使用 `4.4.56-prerelease` 及以上
- 📄 [谐波系数前向行走](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic)、[规划器](/fourier-grx-M4/docs/tasks/planner) 与 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx) 页的版本标注同步更新。中英文同步

### v1.2.15 (2026-10-16)

**发布**

- 📦 `fourier-grx` **v4.4.55 预发布包**已构建并上传预发布渠道：`fourier-grx-4.4.55-linux-arm64-cpu-m4l-prerelease.deb`（2026-10-16 11:35，构建分支 `m4-lfs`，`X-Variant` = `linux-arm64-cpu-m4l-prerelease`）
- ⬇️ 安装方式：`fourier-grx update 4.4.55-prerelease`，随后执行 `fourier-grx install` 完成部署。该包不会被 `fourier-grx update` 的无参自动探测发现，也不列入[固件版本表](/fourier-grx-M4/docs/release/fourier-grx)
- ✨ 本版内容：谐波系数前向行走任务 [TID 4113](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic) 与其[规划器 TID 4407](/fourier-grx-M4/docs/tasks/planner)，`rehab/server` 新增 5 个步态档位回显字段，规划器停用时的清零范围扩展至 `rehab.gait_*`
- ✅ 内测构建已随 **v4.4.57** 发布（2026-10-19），下载链接见[固件版本表](/fourier-grx-M4/docs/release/fourier-grx)（4.4.55 / 4.4.56 未单独发布正式版）

### v1.2.14 (2026-10-16)

**文档更新**

- ➕ [规划器](/fourier-grx-M4/docs/tasks/planner)页新增 **谐波系数前向行走规划器（TID 4407）**：4113 的只规划版本，面板三条档位（`param_1` 幅度 / `param_2` 伸膝限制 / `param_3` 步频）照常每个控制周期生效，但不向关节下发指令，供上位机在患者开始运动前预览 4 × 4 = 16 条曲线的关节包络与 6 档节奏；附完整上报字段表与 4 × 4 包络对照表。中英文同步
- 🔧 补充规划器页两处此前未记载的行为：规划器虽不驱动关节，每周期仍会并入关节位置保护包络（只放宽、不收窄，复位后恢复）；停用时清零范围已扩展至 `rehab.gait_*` 全部档位回显字段
- 📡 `rehab/server` 状态接口表中 5 个步态回显字段的发布方由「4113」改为「4113 / 4407」。中英文同步
- 🔧 修正 `rehab/server` 中 4 个参考轨迹数组字段的说明：补上数组顺序 **[左髋, 左膝, 右髋, 右膝]**（步态类任务长度均为 4，实测覆盖 4111 / 4112 / 4113 / 4116 / 4117 / 4301 / 4302 / 4401 / 4407 / 4501，全家族一致）；并把 `reference_joint_position_max/min` 的统计范围由「整段轨迹」更正为「循环段（不含起步与结束过渡段）」，与代码实际行为对齐。中英文同步
- ✅ 上述功能自 **v4.4.57** 起通过内测构建提供（2026-10-19；此前经 4.4.55 ~ 4.4.57 预发布包提供）

### v1.2.13 (2026-10-16)

**文档更新**

- ➕ 新增任务页 [谐波系数前向行走](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic)（TID 4113，M4L）：回放 Fourier 谐波系数步态曲线，**髋摆动幅度档**（`param_1`）、**伸膝限制档**（`param_2`）、**步频档**（`param_3`）三条正交通道；步频 22.9 ~ 49.2 步/分，对应技术要求 2.45 ~ 5.25 s/大步。中英文同步，并已加入任务总表与任务索引
- 📡 `rehab/server` 状态接口表补充 5 个步态回显字段：`gait_name`、`gait_amplitude_level`、`gait_knee_restriction_deg`、`gait_speed_level`、`gait_stride_time_s`（中英文同步）
- ⚠️ 该功能自 `fourier-grx` v4.4.55 起提供（本条目撰写时尚未定版本号，写作「大于 v4.4.54」，现确定为 v4.4.55，见 v1.2.15）；后续构建发布后需在 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx) 版本表补录下载链接

### v1.2.12 (2026-10-15)

**文档更新**

- 📦 `fourier-grx` v4.4.54 内测构建（非正式发布，详见 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx#4454) 发布页），v4.4.53 转为不再支持。本次为缺陷修复版本：膝关节受限任务 4301 / 4302 的力矩保护恢复生效、4303 / 4304 / 4305 的助力系数恢复可调、原地踏步 4112 支持面板暂停指令、`*_sdk.yaml` 补齐 `communication` 段使 SDK User API 的 UDP 通道可用
- 🔧 相应撤销 6 个任务页中的「本接口不生效」标注，并恢复 4112 页面被删除的「暂停运动标志位」参数行与接口映射行（中英文同步）

---

### v1.2.11 (2026-10-15)

**文档修正**

- 🔧 **命令行工具**：删除实际不存在的 `setup_conda`，更正为 `setup_uv` / `setup_uv_py310` 并补上 `web` 子命令；`fourier-grx update <variant>` 更正为 `update <version>` 与 `update <version>-<渠道>`（机型变体一律自动读取，不能作为参数传入）；新增「安装的两个层次」，说明 `sudo dpkg -i` 只更新 `/usr/share/fourier-grx/`、`fourier-grx install` 才把新版本部署到 `~/fourier-grx/`；补充 `fourier-grx web` 参数表（`--host` 是机器人 IP，`--bind` 才是 web 监听地址，默认 `0.0.0.0:8000`）
- 📦 [固件发布](/fourier-grx-M4/docs/release) 页 Fourier-GRX 最新版本由 4.4.43 更正为 **4.4.53**；[Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx#预发布渠道) 新增「预发布渠道」小节 —— `-prerelease` 只替换 `X-Variant` 末段的构建类型，机型段保留，因此自动探测不会发现预发布包；v4.4.52 未正式发布，不提供下载链接
- 🆕 [M4L 机器人](/fourier-grx-M4/docs/quickstart/m4l#局域网网页调试) 新增「局域网网页调试」一节：`fourier-grx web` 启动与自动发现、实时状态、任务下发、虚拟面板、运行日志，以及面板值锁存的安全提示
- 🔧 **固件更新**：补充 `fourier-grx update <版本>-prerelease` 用法；说明 `fourier-grx install` 会先备份 `~/fourier-grx` 为 `~/fourier-grx-bak` 并优先沿用旧配置，以及网络参数会被无条件重置为静态 IP
- 🔧 **运行模式**：补上 `B` 服务器模式（`server`），离线调试模式（`offline`）的编号由 `B` 更正为 `C`
- 🔧 **启动配置文件**：修正 `dynalink: enable`、`joystick_type`、`keyboard_type`、`robot: name`、通信周期等项的默认值与可选项，补充 `use_virtual_panel` / `use_virtual_user`
- 🔧 开发环境 FAQ：GLIBC 最低版本由 2.33 更正为 2.34
- 🗑️ 移除 M4 / M4L 快速开始页中没有内容的「视频教程」小节
- 🔗 下载链接体检：早于 4.4.40 的安装包（含 4.4.41）已从下载服务器移除（实测 404），[固件发布页](/fourier-grx-M4/docs/release/fourier-grx)中这 32 个版本的下载列改为「已下架」占位，版本行与更新内容保留可查；快速开始页中作为示例的 `wget` 版本号改用仍在线的 4.4.53
- 🐞 **任务文档事实校正**：TID 4112 声明的「暂停运动」接口 `grx.virtual_panel_command_pause` 实际从未被该任务读取，已从参数表与接口映射表移除；膝关节受限系列的力矩保护（4301 / 4302）与助力系数（4303 / 4304 / 4305）在当前固件中未接入算法调用，已在对应页面标注为「不生效」并给出替代任务；力矩保护触发后的行为由「暂停任务」更正为「立即退出并回到 `TASK_IDLE`」；为 12 篇步态任务页补上遗漏的 `rehab.step_frequency` 状态接口；`dsp_ratio` 在使用 vhip 步态生成器的任务页更正为「不生效」
- 🔧 **示例代码**：`demo/user`、`demo/developer` 的 conda 相关说明改用 `setup_uv` 与 `source $HOME/fourier-grx/.venv/bin/activate`；`demo_set_home.py`、`demo_test_joint.py` 发送的 TID 999 / 902 在 M4L 上没有注册任何任务，已补充说明与替代任务（4103 / 4203、4100 / 4200）；`demo/udp/demo_get_state.py` 改为持续排空接收队列（状态推送约 250 包/秒，收一包睡一次会一直打印数秒前的旧数据）；`config_M4L_T1_developer.yaml` 补齐 `fi_ioboard` 段，并更正 `log_level: "none"` 的含义（等同输出全部日志，而非静默）
- 🔧 **任务页更新日志的版本归属**：按「首个包含该变更的发布版本」校正 —— 膝关节受限系列 v4.2.5 → v4.2.6、站立姿态控制 v3.0.3 → v3.1.1、4103 / 4206 v4.1.18 → v4.1.19；伺服上电 / 下电 / 重启与清除故障在公开版本历史的最早版本 v2.0.5 中即已存在，相应条目不再标注「新增」版本
- 🌐 **中英文切换**：修复中文首页（位于站点根目录）上「EN」按钮指向当前页、英文首页的「中文」按钮指向不存在页面的问题

---

### v1.2.10 (2026-10-14)

**文档更新**

- 📦 `fourier-grx` v4.4.53 内测构建发布：补录发布说明与下载链接，v4.4.51 转为不再支持（详见 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx) 发布页）
- 📖 预发布渠道 `fourier-grx update <版本>-prerelease` 语法自 v4.4.53 起可用，更早版本需 `sudo dpkg -i` 手动安装
- ℹ️ v4.4.52 未正式发布，版本号由 4.4.51 直接进入 4.4.53

---

### v1.2.9 (2026-10-14)

**文档更新**

- 📖 **固件发布条目补齐**：补录 v4.4.49（内置网页调试上位机、升级保留配置）、v4.4.50（网页界面二级分组/中文参数标签/虚拟用户腿长下发）、v4.4.51（虚拟面板草稿模式）三个内测版本（均非正式发布）的中英文发布说明
- 🆕 **新增任务文档**：左腿 / 右腿旋转关节单独手动校准 `TASK_ROTARY_JOINT_MANUAL_CALIBRATE_LEFT_LEG`（4122）/ `TASK_ROTARY_JOINT_MANUAL_CALIBRATE_RIGHT_LEG`（4123），中英文任务索引与手动校准任务页同步更新；这两个任务自 v4.4.53 起提供
- ℹ️ **关于 v4.4.52 / v4.4.53**：这两个版本目前仅提供预发布构建（不在本页下载列表中）。预发布构建不会被 `fourier-grx update` 的自动探测发现，需显式安装：`fourier-grx update <版本>-prerelease`（例如 `fourier-grx update 4.4.53-prerelease`）。后续发布后将按本页惯例补录下载链接

---

### v1.2.8 (2026-10-10)

**文档更新**

- 📖 新增步态任务参数接口说明（对应 `fourier-grx` v4.4.48）：基座高度 base_height（`grx.virtual_panel_command_param_6`）、抬腿高度 step_height（`grx.virtual_panel_command_param_7`，仅前向行走类任务）、双支撑期占比 dsp_ratio（`grx.virtual_panel_command_param_8`，仅前向行走类任务且仅 DSP 步态生成器生效）；涉及前向行走、助力前向行走、膝限位前向行走、原地踏步、助力原地踏步等任务页面，中英文文档同步更新

---

### v1.2.7 (2026-10-10)

**新增功能**

- 📈 `rehab/server` 接口新增 `step_frequency` 字段：步态任务（前向行走/原地踏步系列）与轨迹规划（Planner）任务自动生成并实时上报步频（步/分钟），随步长/速度指令变化更新，任务退出自动清零，上位机可用于步频显示与训练量统计（详见 [User 接口](/fourier-grx-M4/docs/reference/user)）

**版本更新**

- 📦 `fourier-grx` 更新至 `4.4.47`（详见 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx) 发布页）

---

### v1.2.6 (2026-10-10)

**优化**

- ⚙️ 过力保护（over_load）加入 5 周期消抖：关节力矩连续 5 个控制周期（100 ms）超过阈值才触发失能，避免电流/力矩测量尖峰误触发；持续过力场景保持每 5 周期重复强制失能的安全语义

**版本更新**

- 📦 `fourier-grx` 更新至 `4.4.46`（详见 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx) 发布页）

---

### v1.2.5 (2026-10-10)

**优化**

- ⚙️ 速度保护阈值由 15 rad/s 标定为 **4.5 rad/s**（约 258°/s）：依据真机实测正常步态峰值约 3.5 rad/s、人工拉扯极限约 240~260°/s；旧值超过执行器物理速度上限，实际无法触发
- ⚙️ 位置保护裕量由 0.35 rad 标定为 **0.25 rad**（约 14.3°）：依据真机实测超出 15° 即为极限，覆盖最差跟踪偏差约 0.21 rad
- ⚙️ 位置保护边界与任务层目标位置均钳制到硬件限位，防止极端参数组合指令越界

**修复**

- 🐛 修复步态生成器 `atan2` 分支跳变导致关节猛甩的安全隐患：大步长+慢速停车过渡时关节实测速度可达 12.5 rad/s，现按帧序列 unwrap 消除跳变后降至 0.95 rad/s

**版本更新**

- 📦 `fourier-grx` 更新至 `4.4.45`（详见 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx) 发布页）

---

### v1.2.4 (2026-10-08)

**新增功能**

- 🛡️ 新增关节速度保护：持续监测 4 个旋转关节速度，连续 5 个控制周期超过阈值（默认 15 rad/s，可真机标定）时自动失能进入保护态
- 🛡️ 新增关节位置保护：关节位置大幅超出任务发布的合理运动范围（随任务与步态参数自动调整）时自动失能进入保护态
- 🔧 两种保护均置位独立标志位（`flag_robot_velocity_protection` / `flag_robot_position_protection`），并锁存保护态；上位机可通过 `clear_flag_robot_velocity_protection` / `clear_flag_robot_position_protection` 清错并恢复控制
- 📖 详见 [速度保护与位置保护](/fourier-grx-M4/docs/reference/protection) 文档

**修复**

- 🐛 修复过载保护（`flag_robot_over_load`）清错请求不生效的问题：此前上位机写入 `clear_flag_robot_over_load` 后，机器人侧标志位未被清除，下一通信周期即被重新置位

**版本更新**

- 📦 `fourier-grx` 更新至 `4.4.44`（详见 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx) 发布页）

---

## 2026 年 9 月

### v1.2.3 (2026-09-01)

**优化**

- ⚙️ 上位机心跳计时逻辑优化：心跳超时计时从**第一次收到** `host_heartbeat_counter` 时开始，在此之前不触发断连保护

**版本更新**

- 📦 `fourier-grx` 更新至 `4.4.43`（详见 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx) 发布页）

---

## 2026 年 8 月

### v1.2.2 (2026-08-28)

**新增功能**

- 🛡️ 新增上位机心跳与断连保护机制：
  - `comm` topic 新增可写字段 `host_heartbeat_counter`，上位机持续写入即可维持连接
  - 新增可读字段 `host_heartbeat_timeout`（默认 6.0 s）与 `host_heartbeat_connection_lost`
  - 超时未收到心跳时自动触发急停（常规机型进入 `TASK_SERVO_OFF`，M4LT2 进入高阻尼软制动）
  - HEX 协议的 `HEART_BEAT` 命令同样刷新心跳计时器
  - 详见 [通信接口](/fourier-grx-M4/docs/reference/communication) 文档

**版本更新**

- 📦 `fourier-grx` 更新至 `4.4.42`（详见 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx) 发布页）

---

### v1.2.1 (2026-08-12)

**版本更新**

- 📦 `fourier-grx` 更新至 `4.4.40`（详见 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx) 发布页）

---

### v1.2.0 (2026-08-07)

**文档更新**

- 📖 英文文档全面补齐与同步：
  - 任务文档全部页面与中文最新内容同步，并补译了缺失的英文页面
  - 英文 FAQ、常用操作（Usage Guide）对齐中文子页面结构（由单页合并改为索引 + 子页面）
  - 快速开始、固件发布、示例等页面同步中文近期改动
- 📖 固件发布页支持策略调整：[Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx) 仅最新版本标记为「支持中」，历史版本统一标记为「不再支持」（保留下载链接与更新内容供查阅）
- 📖 新增任务页面：[手动校准（旋转关节）](/fourier-grx-M4/docs/tasks/rotary_joint_manual_calibrate)（TID 4121）、[相对调节长度（直线关节）](/fourier-grx-M4/docs/tasks/move_offset_prismatic_joint)（TID 4207），任务索引顺序同步调整
- 📖 新增 [网络连接与远程登录](/fourier-grx-M4/docs/usage/network_connection) 指南：无路由器环境下共享网络、20260805 镜像自动静态 IP（`192.168.137.220`）、Web 终端（`:7681`）、SSH 登录凭据说明
- 📖 系统镜像更新至 20260805；[固件安装](/fourier-grx-M4/docs/quickstart/firmware_install) / [固件更新](/fourier-grx-M4/docs/quickstart/firmware_update) 页面补充网络共享 + SSH 登录说明
- 📖 修正 6 处任务文档与代码实现不一致的描述

**版本更新**

- 📦 `fourier-grx` 更新至 `4.4.39`（4.4.21 ~ 4.4.39 各版本更新内容详见 [Fourier-GRX 固件](/fourier-grx-M4/docs/release/fourier-grx) 发布页）
- 📦 `ioboard` 更新至 `1.0.0.3`（详见 [IO Board 固件](/fourier-grx-M4/docs/release/ioboard)）

---

## 2026 年 6 月

### v1.1.8 (2026-06-30)

**调整**

- 🔧 **Stand 任务 warm-up 时间缩短**：`STAGE_WARM_UP` 阻尼过渡时长由 `0.5 s` 调整为 `0.2 s`

**版本更新**

- 📦 `fourier-grx` 更新至 `4.4.20`

---

### v1.1.7 (2026-06-30)

**新增**

- ✨ **`fourier-grx update <version>` 直接安装指定版本**：变体自动从已安装包读取，无需手动指定。例：`fourier-grx update 4.4.14`

**改进**

- 🔧 **`fourier-grx update` 探测范围优化**：patch 探测扩大至 +20（miss=5）；次版本只探 minor+1；主版本只探 major+1.0.y，最坏请求数由 ~76 降至 ~36

**修复**

- 🐛 **`fourier-grx install` 失效**：修复插入新函数时意外删除 `if [ $# -eq 0 ]` 守卫行的问题

**版本更新**

- 📦 `fourier-grx` 更新至 `4.4.19`

---

### v1.1.6 (2026-06-30)

**修复**

- 🐛 **Stand 任务使能冲击（完整修复）**：`STAGE_INIT`、`STAGE_START`、`STAGE_WARM_UP` 三阶段均设 `kp=0`，确保从任意激活路径进入时都有完整的纯阻尼过渡。`STAGE_INIT` 补充 `output_joint_position = measured_position`，防止 PD 帧以零初始化的旧缓存为目标；`STAGE_WARM_UP` 持续 0.5 s，超时后以当前实测位置为插值起点进入运动阶段。日志添加 stage 前缀，便于现场调试

**版本更新**

- 📦 `fourier-grx` 更新至 `4.4.14`

---

### ~~v1.1.5 (2026-06-30)~~ *(已撤销)*

> `STAGE_WARM_UP` 放置位置不正确（基于对 FSM stage 管理的误解，`reset()` 不应主导 stage 切换）。已在 v1.1.6 中修正。

---

### ~~v1.1.4 (2026-06-29)~~ *(已撤销)*

> kp=0 仅持续一个 tick，不足以抑制冲击；且 `STAGE_INIT` 在第二次激活时不再触发。已在 v1.1.6 中完整修复。

---

### ~~v1.1.3 (2026-06-29)~~ *(已撤销)*

> v1.1.3 中对 `function_on_activate` 里预置执行器目标位置的修改经验证无效：`SERVO_ON` 通信帧仅发送使能指令，不携带位置数据，故该修改已在 v1.1.4 中回退。

---

## 2026 年 5 月

### v1.1.2 (2026-05-14)

**新增功能**

- 🔍 **固件版本检测标志位**：`DynalinkGRX` 新增 `flag_version_check_error`（`0` 正常 / `1` 异常）和 `version_check_error_info`（异常详情列表）字段，检测到 IOBoard / FSA / FSE 固件版本不匹配、无响应或查询异常时自动置位，通过 Dynalink `read_fields` 同步至上位机

**版本更新**

- 📦 `fourier-grx` 更新至 `4.4.6`

---

### v1.1.1 (2026-05-11)

**新增功能**

- ⚙️ **助力原地踏步（DT 模式）触发力配置接口**：新增 `assist_trigger_force_upper`（加速触发力）和 `assist_trigger_force_lower`（减速触发力）可配置参数，默认值分别为 `2.0 Nm` 和 `1.0 Nm`，通过上位机面板 `param_4`、`param_5` 设置。适用任务：TID 4119（助力原地踏步，调整 DT 参数）、TID 4306（膝关节受限助力原地踏步，调整 DT 参数）。详见 [助力原地踏步（DT）](/fourier-grx-M4/docs/tasks/mark_time_assist_adjust_dt) 和 [膝关节受限助力原地踏步（DT）](/fourier-grx-M4/docs/tasks/knee_restriction_mark_time_assist_adjust_dt)

**算法修正**

- 🔧 **助力触发力阈值改为绝对力矩值**：原公式 `G[i] + offset` 改为 `G[i] * 0.0 + offset`（G 分量清零）。经实际实验测试，加入重力项 `G[i]` 会导致系统不稳定，故将其清零，直接以配置值作为加减速触发阈值

**行为澄清**

- 📌 明确参数更新时机：所有任务参数（步高、踏步周期、助力比例、触发力等）仅在**任务触发时**读取一次，不支持运行时实时刷新；需重新触发任务方可生效

**文档更新**

- 📖 更新 [助力原地踏步（DT）](/fourier-grx-M4/docs/tasks/mark_time_assist_adjust_dt)：参数名由"助力触发力上/下限偏移"改为"助力触发力上/下限"，更新触发阈值说明，补充 G 项清零的实验依据
- 📖 更新 [膝关节受限助力原地踏步（DT）](/fourier-grx-M4/docs/tasks/knee_restriction_mark_time_assist_adjust_dt)：同上
- 📖 同步更新以上两个任务的英文文档

---

### v1.1.0

**新增功能**

- 🛡️ **M4LT2 急停高阻尼保护**：M4LT2 机型在硬件急停开关（ioboard）触发时，不再直接断电失能，而是自动切换到高阻尼保护任务（`TASK_ROTARY_JOINT_HIGH_DAMPING`，TID=4600）。关节保持上电，以 `kp=0`、`kd=80` 的纯阻尼 PD 模式控制旋转关节，防止肢体瞬间跌落，为操作者提供更安全的保护时间窗口。详见 [高阻尼保护任务说明](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)。

**文档更新**

- 📖 新增 [高阻尼保护任务页面](/fourier-grx-M4/docs/tasks/emergency_stop_high_damping)
- 📖 更新 [任务描述](/fourier-grx-M4/docs/tasks) 中的任务列表，新增 TID=4600
- 📖 更新 [M4L 快速开始](/fourier-grx-M4/docs/quickstart/m4l)，补充硬件急停按钮行为说明

---

## 2025 年 7 月

### v1.0.0 (2025-07-08)

**重要里程碑**

- 🎉 发布 Fourier-GRX-M4 SDK 文档第一个正式版本
- 💡 支持 M4 系列机器人开发
- 📖 完整的 API 文档和使用指南
- ✨ 新增常用操作页面
- 📚 优化文档结构和导航
- 🔍 改进搜索功能

**功能特性**

- ✅ 基础 API 接口
- ✅ 示例代码
- ✅ 开发指南
- ✅ 故障排除指南

**说明**

- 目前主要支持 M4 系列机器人
- 其他机型支持将陆续添加
