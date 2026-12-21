---
layout: default
title: 通信接口
parent: 参考指南
nav_order: 3.0
has_toc: true
---

# 通信接口

* TOC
{:toc}

本页介绍 Fourier-GRX-M4 SDK 中 User 接口的通信机制，包括底层协议、自动发现流程、数据模型与配置方法。

---

## 架构概览

通信采用 **服务端 / 客户端** 模式：

```text
┌───────────────────────────────────┐       局域网 (UDP)       ┌───────────────────────────────────┐
│           机器人主控板              │  ──── 状态数据 ────►     │         用户计算机（SDK）            │
│        (SyncServer)               │  ◄─── 控制指令 ────      │        (SyncClientSocket)          │
│                                   │                         │                                   │
│  • 广播自身 IP:Port（端口 9527）    │                         │  • 监听广播，自动发现服务端            │
│  • 发布机器人状态数据（50 Hz）      │                         │  • 接收状态，发送指令                 │
└───────────────────────────────────┘                         └───────────────────────────────────┘
```

- **服务端**：`fourier-grx` 运行于机器人主控板，启动 `SyncServerSocket`，持续向已知客户端推送机器人状态，并接收客户端发来的控制指令。
- **客户端**：在用户计算机（或同局域网的任意主机）上通过 Fourier-GRX-M4 SDK 实例化 `SyncClientSocket`，完成双向数据交换。

---

## 传输层

| 属性         | 值                                |
|------------|----------------------------------|
| 网络协议       | UDP（无连接，低延迟）                     |
| 序列化格式      | [msgpack](https://msgpack.org/)  |
| 数据端口       | `5566`（服务端监听）                    |
| 自动发现端口     | `9527`（广播端口）                     |
| 最大包大小      | 65 507 字节（UDP 理论上限）              |
| 默认通信周期     | 20 ms（50 Hz），随包配置显式设置，可通过配置文件调整；字段缺省时回退 1.0 s |

> ℹ️ **说明**：UDP 不保证数据包的送达顺序或可靠性。在带宽充足的有线局域网中，丢包率通常可忽略不计。

---

## 自动发现流程

服务端启动后，会在后台线程中以约 **1 秒/次** 的频率向局域网广播地址发送包含自身 `IP` 和 `Port` 的 msgpack 数据包。未显式指定 `host` 时，服务端对每个非环回 IPv4 网卡向其子网广播地址发送；显式指定 `host` 时向 `255.255.255.255:9527` 发送。

客户端在绑定本地随机端口后，启动后台线程监听广播端口 `9527`，收到第一个广播包后即完成发现，随后所有数据均通过数据端口 `5566` 收发。发现广播只提供地址；客户端还需要向服务端数据端口发送至少一个 UDP 报文（例如 `publish(key="comm", value={})` 或心跳），服务端才会把该客户端地址加入状态推送列表。

```text
服务端                          客户端
  │                               │
  │── 广播 {host, port} ─────────►│  (每 1 秒，端口 9527)
  │                               │  发现服务端
  │◄─────── 控制指令 (UDP 5566) ───│
  │──────── 状态数据 (UDP 5566) ──►│
  │                               │
```

如果机器人 IP 已知且固定，也可在实例化客户端时直接指定 `server_host` 和 `server_port`，跳过自动发现步骤：

```python
from fourier_grx.process.sync.fi_sync_client_socket import SyncClientSocket

client = SyncClientSocket(
    server_host="192.168.1.100",
    server_port=5566,
    auto_discover=False,
)
```

---

## 主题（Topic）与数据方向

通信内容按主题键（topic key）区分，共 5 个主题：

| 主题键    | 方向                | 说明                         |
|--------|-------------------|----------------------------|
| `comm` | 双向                | 通信状态与心跳信息                  |
| `robot` | 双向                | 机器人运动状态与保护标志清除指令            |
| `task` | 双向                | 任务状态与任务控制指令                |
| `grx`  | 双向                | fourier-grx 通用机器人（主要为人形）数据  |
| `rehab` | 服务端 → 客户端        | 康复机器人专用数据（客户端 → 服务端通道暂未开放） |

**数据方向说明**：
- **服务端 → 客户端**：机器人当前状态，通过 `read_to_dict()` / `read_from_dict()` 序列化/反序列化。
- **客户端 → 服务端**：控制指令，通过 `write_to_dict()` / `write_from_dict()` 序列化/反序列化。

各主题下的具体字段请参见 [User 接口参考](/fourier-grx-M4/docs/reference/user)。

---

## 心跳与断连保护

`comm` topic 内置上位机心跳检测机制，用于在控制器与上位机通信中断时自动保护机器人。

### 工作机制

1. **上位机持续写入心跳字段**

   客户端需在每个通信周期向服务端的 `comm` topic 写入 `host_heartbeat_counter` 字段：

   ```python
   client.publish(key="comm", value={"host_heartbeat_counter": 1})
   ```

   - 控制器收到该字段即视为一次有效心跳，刷新内部计时器。
   - 超时计时从首次收到心跳写入开始；从未收到心跳时不会触发断连保护。
   - 写固定值（如始终写 `1`）即可生效；写递增计数器更便于排查是否收到新数据。
   - 必须使用显式 `publish(key="comm", value=...)`；无参批量 `publish()` 会把 `host_heartbeat_counter` 从 `comm` 数据中剔除，无法代替外部心跳。

2. **控制器检测超时**

   - 可读字段 `host_heartbeat_timeout` 为超时阈值，默认 **6.0 秒**。
   - 若超过 `host_heartbeat_timeout` 未收到新的 `host_heartbeat_counter` 写入，控制器将判定上位机断连。
   - 断连时 `host_heartbeat_connection_lost` 置为 `SET`，同时触发急停：
     - 常规机型：任务切换为 `TASK_SERVO_OFF`。
     - M4LT2：任务切换为高阻尼任务，提供软制动。

3. **旧版 HEX 通道**

   当前随包 M4L 配置未启用旧版 `process/comm` 通信线程：该线程仅在 `sync.enable: true` 且 `comm.enable: true` 时随同步子进程启动，还需要对应的 `comm.use_*` 开关。当前代码中 UDP HEX 线程（端口 4197）只记录收到的数据、不解析协议，TCP HEX 线程（端口 4196）也没有将帧解码到 `CommManagerV3Communication.HEART_BEAT`；因此不能通过 HEX 端口刷新 `host_heartbeat_counter` 的超时计时器，外部心跳应通过 `comm` topic 发送。

### 相关字段

| 字段 | 方向 | 说明 |
|------|------|------|
| `host_heartbeat_counter` | 客户端 → 服务端 | 心跳计数器，持续写入即可维持连接 |
| `host_heartbeat_timeout` | 服务端 → 客户端 | 超时阈值（秒），默认 6.0 s |
| `host_heartbeat_connection_lost` | 服务端 → 客户端 | 断连标志，`SET` 表示已超时断连 |
| `flag_ethernet_connect_status` | 服务端 → 客户端 | 以太网连接状态，收到心跳时置 `SET` |

---

## 配置文件参数

在 `fourier-grx` 配置文件（通常位于 `~/fourier-grx/config/m4l/`）中，以下两个配置块控制通信行为：

```yaml
# 控制 SyncServer 是否启动及通信周期
communication:
  enable: true        # true = 启动通信服务端
  type: "socket"      # 通信后端类型，M4L 标准使用 "socket"
  period: 0.02        # 通信发布周期（秒），随包配置为 0.02 s（50 Hz）

# 内部同步子进程不是 User API 通信的前置条件
sync:
  enable: false       # 无内部同步需求时保持关闭
  period: 0.02        # 子进程发布周期（秒）
```

> ⚠️ **注意**：本页所述 `SyncClientSocket` UDP 通信需要 `dynalink.enable=true`、`communication.enable=true` 和 `communication.type: "socket"`，不要求开启 `sync.enable`。随包 Real M4L 的 release / debug / sdk（以及 offline / dev）配置均开启通信并关闭 sync；`*_server.yaml` / `*_client.yaml` 配置无 `communication` 段，通信循环不启动。所有 sync 客户端后端（socket / zenoh）的无参批量 `publish()` 都会剔除 `comm` 的 `host_heartbeat_counter`；只有显式 `publish(key="comm", value={"host_heartbeat_counter": ...})` 才会发送心跳，因此不能用内部 sync 代替外部心跳。`comm.enable=true` 仅在 `sync.enable=true` 时才会生效（`process_comm` 由同步子进程调用），且当前随包配置未提供 `comm` 段。

### 自动发现（socket）

- 服务端对每个非环回 IPv4 网卡，向其子网广播地址发送一条发现信息，载荷中的 `host` 是该网卡的真实地址。不会再把 hostname 可能解析出的 `127.0.1.1` 广播给远端。
- 客户端优先使用 UDP 数据报的源地址作为回连地址；源地址不可用或为环回地址时才检查载荷，并拒绝所有 `127.*` 候选。
- 没有可用非环回 IPv4 网卡时自动发现停用，警告只在进入该状态时记录一次。
- `communication.type` 当前只支持 `"socket"` 和 `"zenoh"`（缺失时 `SyncServer` / `SyncClient` 默认按 Zenoh 选择）。随包 Real M4L 的 release/debug/sdk/offline（及 T2 dev）配置显式设为 `"socket"`；`config_M4L_Zenoh_debug.yaml` 省略 `type`，按 Zenoh 选择；`*_server.yaml` / `*_client.yaml` 完全不含 `communication` 段，`communication.enable` 回退 false，通信循环不启动。自 `fourier-grx` v4.4.92 起未使用的 ZMQ 后端已移除。

---

## 网络建议

| 建议              | 说明                        |
|-----------------|---------------------------|
| 使用有线以太网连接       | 最稳定，延迟最低                  |
| 避免同时使用有线和无线网卡   | 双网卡可能导致路由冲突，影响自动发现和数据传输   |
| 确保机器人与用户计算机在同一子网 | 广播包不跨越路由器，跨子网无法自动发现       |
| 关闭防火墙或开放相应端口    | UDP 5566（数据）、UDP 9527（广播） |
