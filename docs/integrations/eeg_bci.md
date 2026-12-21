---
layout: default
title: 脑电 / BCI 联合使用示例
parent: 设备集成
nav_order: 5.71
has_toc: true
---

# 脑电 / BCI 联合使用示例

* TOC
{:toc}

本页给出两条脑电 / BCI 联合使用路径，并在下文分别标明代码归属和前提：

1. **M4 上位机 EEG 接入模式**：脑电设备作为 TCP Server，M4 上位机作为 TCP Client；协议与实现属于独立交付的 M4 上位机（m4-electron），不在 `fourier-grx` 或本仓库中；适合已经交付 M4 上位机的现场。
2. **自定义 BCI 解码器 → User API**：Python 解码器通过 UDP 与 `fourier-grx` 的 User API 通信（需开发者模式和对应虚拟外设）；适合研究 / 算法验证。

> ⚠️ **重要边界**
>
> - 本页是研究和工程集成示例，**不是**注册医疗功能，也不构成诊断、治疗或疗效声明；
> - 当前仓库和 `fourier-grx` 不包含第 2 节的 M4 上位机 EEG 客户端实现，也不包含脑电采集、伪迹处理或分类算法；第 3 节的 User API 通道由 `fourier-grx` 提供；
> - 用于患者前，必须完成伦理审批、知情同意、风险评估和机构规定的临床验证；
> - 脑电信号不稳定、解码置信度不足或设备断连时，应默认停止机器人，而不是继续执行最后一次命令；
> - 硬件急停必须独立于脑电软件和上位机。

## 1. 两条路径怎么选

| 路径 | 适用场景 | 优点 | 限制 |
|------|----------|------|------|
| M4 上位机 EEG 模式（独立上位机，不属于 `fourier-grx`） | 现场已有 m4-electron，脑电团队只负责 TCP 服务端 | 协议由上位机内置；训练流程与阈值控制由上位机执行 | 需要现场版本启用“外部设备连接”；字段、重连、界面与记录能力由现场上位机版本决定 |
| 自定义 BCI → User API（`fourier-grx`） | 研究算法、需要自定义解码和实验协议 | 灵活，可直接记录、替换解码器 | 需要开发者模式和对应虚拟外设；需要自己处理连接、心跳、任务、安全和日志 |

如果目标是“让脑电设备配合现有 M4 训练流程”，优先路径 1；如果目标是“验证一个新的 BCI 解码器”，使用路径 2，并先在机器人悬空 / 空载条件下跑通。

> ℹ️ 路径 1 的协议和界面由 M4 上位机单独交付；本仓库只记录其协议以便对接，不包含其实现。路径 2 的接口属于 `fourier-grx`，按第 3.1 节前提配置。

## 2. 路径一：M4 上位机 EEG TCP 协议

> ℹ️ **代码归属与前提**：本节描述的是**独立交付的 M4 上位机（m4-electron）**内置的“外部设备连接 / 脑电接入模式”。该协议和界面不在 `fourier-grx` 仓库，也不在 `fourier-grx` 的 Python SDK 中；字段、默认地址、重连和阈值逻辑随现场交付的上位机版本变化，**以现场版本为准**。`fourier-grx` 只负责机器人控制，并通过 User API 接收上位机下发的任务和虚拟外设命令。

M4 上位机在“脑电接入模式”下主动连接脑电设备。脑电侧需要实现 **TCP Server**。

### 2.1 网络与编码

| 项 | 示例值 | 说明 |
|----|--------|------|
| 脑电设备 IP | `192.168.31.122` | 以现场配置为准 |
| 脑电监听端口 | `7070` | 以现场配置为准 |
| 传输层 | TCP | 长连接 |
| 应用层 | NDJSON | 每行一个 JSON，`\n` 结尾，UTF-8 |
| 心跳 | M4 每 3 s 发 `ping` | 脑电立即回 `pong` |
| 断连判定 | 10 s 未收到 `pong` | M4 自动重连（默认每 3 s 重试，最多 10 次，之后报错） |

> ℹ️ 部分 M4 上位机版本默认隐藏“外部设备连接”入口，需要在 `feature-config.json` 中启用 `showExternalDeviceConnection`，或由现场交付版本提供。该配置属于 M4 上位机，不是 `fourier-grx` 的配置项；具体以现场版本为准。

### 2.2 消息类型

| 方向 | `type` | 作用 |
|------|--------|------|
| M4 → 脑电 | `ping` | 心跳 |
| 脑电 → M4 | `pong` | 心跳回复 |
| M4 → 脑电 | `command` + `cmd: start` | 训练开始，携带 `user_id` |
| M4 → 脑电 | `command` + `cmd: stop` | 训练停止，连接保持 |
| 脑电 → M4 | `eeg_stream` | 2 Hz 推送 `value`（0–100） |
| 脑电 → M4 | `threshold_update` | 行走 / 站立阈值 |

### 2.3 典型时序

```text
M4 上位机                                脑电设备（TCP Server）
    │                                          │
    │──── TCP connect ────────────────────────→│
    │──── ping ───────────────────────────────→│
    │←─── pong ────────────────────────────────│
    │──── {"cmd":"start","user_id":"U10086"} ─→│
    │←─── threshold_update ────────────────────│  立即回当前阈值
    │←─── eeg_stream {"value":45} ─────────────│  每 500 ms
    │←─── eeg_stream {"value":52} ─────────────│
    │←─── threshold_update（用户修改阈值）──────│
    │──── {"cmd":"stop"} ─────────────────────→│  停止推流，连接保持
    │──── ping / pong ────────────────────────→│
    │──── TCP disconnect ─────────────────────→│
```

### 2.4 消息示例

```json
{"type":"command","cmd":"start","user_id":"U10086","ts":1745123456789}
{"type":"command","cmd":"stop","ts":1745123456789}
{"type":"eeg_stream","ts":1745123456789,"value":73}
{"type":"threshold_update","ts":1745123456789,"walk_threshold":65,"stand_threshold":40}
```

### 2.5 控制映射

以下阈值控制实现在 M4 上位机中，不是 `fourier-grx` 的功能：只有阈值控制已启用、训练处于活动状态且已收到 `walk_threshold` / `stand_threshold` 时，上位机才会按阈值决定行走或暂停，再通过自身的控制流程向机器人下发任务和虚拟面板命令。

- `value > walk_threshold`：触发行走流程；
- `value < stand_threshold`：触发暂停流程，停止行走并回到站立；
- 阈值范围 `[0, 100]`，超出范围会被上位机截断；
- 脑电侧收到 `start` 后应先发送一次 `threshold_update`（否则上位机没有阈值，不会执行阈值控制），再按约 500 ms（2 Hz）间隔推送 `eeg_stream`；这是上位机内置 mock EEG 的参考行为，上位机不强制推流频率；
- 上位机发送 `stop` 后保持 TCP 连接与心跳，脑电侧可停止推流。

这只是 M4 上位机的控制策略，不应直接解释为“脑电值等于运动意图强度”，`fourier-grx` 也不感知脑电值。阈值应由治疗师 / 研究人员结合受试者和任务设置，并保留人工停止权。

### 2.6 脑电侧实现检查表

- [ ] TCP Server 监听 `7070`，同一时间只接受一个有效连接；
- [ ] 每条消息一行 JSON，UTF-8，以 `\n` 结尾；
- [ ] 建议所有消息携带 Unix 毫秒时间戳 `ts`（缺失时上位机使用本机时间）；
- [ ] 及时回复 `pong`（上位机默认每 3 s 发送 `ping`，10 s 未收到 `pong` 判定超时）；
- [ ] 收到 `start` 后立即发送一次阈值，再开始 2 Hz 推流；
- [ ] 收到 `stop` 后停止推流，不主动断开；
- [ ] 不发送超出 `[0, 100]` 的值；
- [ ] 断线后恢复监听，等待下一次连接；
- [ ] 记录原始脑电、解码结果、阈值和发送日志，便于离线对齐。

## 3. 路径二：自定义 BCI → User API（`fourier-grx`）

### 3.1 架构

**代码归属与前提**：本路径使用 `fourier-grx` 提供的 User API（`SyncClientSocket`，见[通信接口](/fourier-grx-M4/docs/reference/communication)和 [User 接口](/fourier-grx-M4/docs/reference/user)），不涉及 M4 上位机或第 2 节的 EEG TCP 协议。运行前需要：

- `fourier-grx` 以开发者模式（`sdk` 配置，见[运行模式](/fourier-grx-M4/docs/reference/run_type)）运行，并开启 `dynalink.enable: true`、`communication.enable: true`、`communication.type: "socket"`（随包 release / debug / sdk 配置已开启通信）；
- 在启动配置中启用要使用的虚拟外设，例如 `peripheral.use_virtual_panel: true`（随包 release / sdk 配置已启用虚拟面板和虚拟用户；debug 配置默认使用键盘，未启用虚拟面板）；
- 客户端与机器人处于同一网段以接收 UDP 自动发现广播（端口 9527），或在构造 `SyncClientSocket` 时显式指定 `server_host` / `server_port`；
- 若开始向 `comm` 写入 `host_heartbeat_counter`，必须持续发送（默认 6 s 超时触发断连保护）。

```text
脑电帽 / 放大器
      │
      ▼
采集与解码进程（LSL / BrainFlow / 厂商 SDK）
      │  运动想象 / SSVEP / 其他特征
      ▼
命令映射器（置信度、去抖、限速、超时）
      │  高层命令
      ▼
User API（fourier-grx SDK：SyncClientSocket，UDP 5566）
      │
      ▼
fourier-grx：任务 / 虚拟面板 / 虚拟摇杆
      │
      ▼
M4L 机器人
```

反馈可以回到屏幕、声音或触觉设备。反馈延迟和延迟抖动本身会影响 BCI 表现，应在实验设计中记录。

### 3.2 推荐映射

| BCI 输出 | 推荐机器人命令 | 不推荐 |
|----------|----------------|--------|
| 开始 / 停止 | `task` topic 切换任务（任务指令无 ACK，重发只降低丢包风险） | 直接写关节力矩 |
| 助力增加 / 减少 | `grx` 虚拟面板参数（按各任务页的 `param_*` 映射，需开启 `peripheral.use_virtual_panel`） | 直接改 PD 增益数组 |
| 步长 / 行走速度（行走任务） | `grx` 虚拟面板 `param_1` / `param_2`（具体映射按任务页，需开启 `peripheral.use_virtual_panel`） | 直接写关节位置 |
| 急停 | `TASK_SERVO_OFF`（软件失能，TID 36）+ 硬件急停 | 只停止解码器 |

原则：BCI 只做“高层意图 → 高层命令”，底层轨迹、保护和限幅仍由 `fourier-grx` 负责。

> ℹ️ 上表的 `grx` 虚拟面板字段需先开启 `peripheral.use_virtual_panel`。虚拟摇杆轴在行走任务中映射为步长 / 行走速度；行走任务没有转向命令，且摇杆的 `button_axis_left` 等按钮字段未通过 User API 开放，不能仅靠 `grx` 虚拟摇杆启停行走任务。M4LT2 的硬件急停会自动切换到高阻尼任务（TID 4600），与 `TASK_SERVO_OFF` 是不同路径。

### 3.3 最小 Python 骨架

以下代码只示意连接、心跳、任务和虚拟面板，依赖 `fourier-grx` 的 SDK（`fourier_grx.sdk.user`、`SyncClientSocket`）以及已启用的虚拟面板外设（见 3.1 节前提），不能直接用于患者。实际运行请以本仓库 `demo/user/` 中已验证的脚本为基础。

```python
import threading
import time

import fourier_grx.sdk.user as fourier_grx
from fourier_grx.process.sync.fi_sync_client_socket import SyncClientSocket

client = SyncClientSocket()
while not client.server_discovered():
    time.sleep(0.1)

# 心跳：开启后必须持续发送；默认 6 s 超时会触发保护
def heartbeat():
    counter = 0
    while True:
        client.publish(key="comm", value={"host_heartbeat_counter": counter})
        counter += 1
        time.sleep(0.5)

threading.Thread(target=heartbeat, daemon=True).start()

# 先切到 IDLE：若目标行走任务已被 pause 锁存，切走会触发 deactivate 并复位。
# 任务与面板命令都没有 ACK；有限重发和等待只降低丢包/乱序风险，不能保证绝对送达。
for _ in range(5):
    client.publish(key="task", value={
        "robot_task_command": fourier_grx.TaskCommand.TASK_IDLE,
        "flag_task_command_update": True,
    })
    time.sleep(0.02)
time.sleep(0.2)  # 等待 deactivate 完成，并吸收延迟到达的 IDLE 包

# 服务端只更新收到的字段，stop / pause 不会自动清零；
# pause 在任务运行期间读到 True 即会锁存，只有重新进入任务才复位。
for _ in range(5):
    client.publish(key="grx", value={
        "virtual_panel_command_start": False,
        "virtual_panel_command_stop": False,
        "virtual_panel_command_pause": False,
    })
    time.sleep(0.02)
time.sleep(0.1)  # 等待 peripheral 同步，并吸收延迟到达的清零包

# 启动行走任务；TASK_WALK 为 SDK 常量（对应 TID 965），其他任务 TID 以当前机型任务表为准
client.publish(key="task", value={
    "robot_task_command": fourier_grx.TaskCommand.TASK_WALK,
    "flag_task_command_update": True,
})
time.sleep(1)

# start 是启动触发，不是需要持续保持的电平：启动后置 False 不会停止，
# 停止行走要发送 stop。这里给出很小的步长和速度，先做低速验证。
client.publish(key="grx", value={
    "virtual_panel_command_param_1": 0.20,
    "virtual_panel_command_param_2": 0.20,
    "virtual_panel_command_start": True,
    "virtual_panel_command_stop": False,
    "virtual_panel_command_pause": False,
})

try:
    while True:
        time.sleep(0.1)
        # 在这里读取 decoder 输出，做置信度判断、去抖和限速
except KeyboardInterrupt:
    client.publish(key="grx", value={
        "virtual_panel_command_start": False,
        "virtual_panel_command_stop": True,
    })
    client.publish(key="task", value={
        "robot_task_command": fourier_grx.TaskCommand.TASK_SERVO_OFF,
        "flag_task_command_update": True,
    })
    client.close()
```

> ⚠️ 这段代码省略了置信度过滤、命令超时、速率限制、状态检查和异常恢复，不能当作生产代码。实际示例请参考本仓库 `demo/user/demo_virtual_panel.py` 和 `demo/user/demo_heartbeat.py`。

### 3.4 必须实现的安全机制

- **置信度阈值**：低于阈值不产生命令；
- **连续确认**：连续 N 个解码窗口一致才触发；
- **命令超时**：超过 T 秒没有新命令，自动停止 / 回到站立；
- **速率限制**：助力、速度、方向变化有限幅；
- **死手开关**：操作者必须持续按住或持续给出有效信号；
- **硬件急停**：独立于 BCI、上位机和网络；
- **状态门控**：只有在已校准、已站立、无保护、无故障时才接受 BCI 命令；
- **双人操作**：治疗师 / 工程师可随时接管；
- **日志**：记录原始信号、解码结果、发送命令、机器人状态和急停事件。

## 4. 时序、同步与数据记录

脑电采样率通常远高于机器人的控制与通信周期。建议：

- 在采集端记录每个解码窗口的开始 / 结束时间；
- 在机器人侧记录任务命令、状态包和 `ts`；
- 用同一台机器或同一时间源对齐，至少记录时钟偏差；
- 在屏幕 / 声音反馈上打标记，便于离线对齐；
- 统计端到端延迟：采集 → 解码 → 发送 → 机器人执行；
- 统计丢包、乱序、重连和命令拒绝次数；
- 不要把 2 Hz 的 `eeg_stream` 当成原始脑电采样率。

## 5. 验证流程

建议按以下顺序逐级验证：

1. **离线解码**：用录制数据验证分类器和阈值；
2. **假设备**：用 mock EEG / mock robot 验证协议、心跳和断连；
3. **机器人悬空 / 空载**：只观察任务切换和状态，不让人承重；
4. **低助力、短时、有人支撑**：在治疗师控制下验证；
5. **逐步增加复杂度**：只在前一步稳定后继续。

每一级都应记录：成功率、误触发率、延迟、重连次数、停止原因和受试者主观负担。

## 6. 故障排查

| 现象 | 优先检查 |
|------|----------|
| M4 上位机连不上脑电 | IP / 端口、TCP Server 是否监听、防火墙、是否只允许一个连接 |
| 连接后没有数据 | 是否收到 `start`、是否发送 `threshold_update`（阈值控制需要）、是否持续推送 `eeg_stream`；核对现场上位机版本 |
| 频繁断连 | `pong` 是否在 10 s 内、网络是否丢包、JSON 行是否完整；重连默认 3 s 间隔、上限 10 次 |
| 机器人不响应 BCI | 心跳、任务是否注册、是否被保护 / 急停覆盖、是否在开发者模式（`sdk` 配置）并启用对应虚拟外设 |
| 机器人动作与意图不一致 | 阈值、去抖、命令映射、虚拟面板锁存、任务是否已切换 |
| 记录端缺少 `rehab` 数据 | 当前任务是否写入该字段（并非所有任务发布步态字段）、是否在正确任务、与机器人连接是否正常 |

## 相关页面

- [通信接口](/fourier-grx-M4/docs/reference/communication)
- [User 接口](/fourier-grx-M4/docs/reference/user)
- [运行时架构](/fourier-grx-M4/docs/reference/runtime_architecture)
- [任务生命周期与切换](/fourier-grx-M4/docs/reference/task_lifecycle)
- [示例代码](/fourier-grx-M4/docs/examples)
