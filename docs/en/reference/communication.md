---
layout: default
title: Communication Interface
parent: Reference Guide
nav_order: 3.0
has_toc: true
nav_exclude: true
---

# Communication Interface

* TOC
{:toc}

This page describes the communication mechanism used by the Fourier-GRX-M4 SDK User API, including the underlying protocol, auto-discovery flow, data model, and configuration options.

---

## Architecture Overview

Communication follows a **server / client** model:

```text
┌───────────────────────────────────┐       LAN (UDP)          ┌───────────────────────────────────┐
│        Robot Main Board           │  ─── State Data ────►    │       User Computer (SDK)          │
│        (SyncServer)               │  ◄── Control Cmds ────   │      (SyncClientSocket)            │
│                                   │                          │                                   │
│  • Broadcasts own IP:Port (9527)  │                          │  • Listens for broadcast,          │
│  • Publishes robot state (50 Hz)  │                          │    auto-discovers server           │
│  • Receives control commands      │                          │  • Receives state, sends commands  │
└───────────────────────────────────┘                          └───────────────────────────────────┘
```

- **Server**: `fourier-grx` runs on the robot's main board, starts `SyncServerSocket`, continuously pushes robot state to known clients, and receives control commands from them.
- **Client**: On the user's computer (or any host on the same LAN), instantiate `SyncClientSocket` via the Fourier-GRX-M4 SDK to exchange data bidirectionally.

---

## Transport Layer

| Property            | Value                              |
|---------------------|------------------------------------|
| Network protocol    | UDP (connectionless, low-latency)  |
| Serialization       | [msgpack](https://msgpack.org/)    |
| Data port           | `5566` (server listens)            |
| Auto-discovery port | `9527` (broadcast port)            |
| Max packet size     | 65,507 bytes (UDP theoretical max) |
| Default period      | 20 ms (50 Hz) in bundled configs, configurable; falls back to 1.0 s when absent |

> ℹ️ **Note**: UDP does not guarantee packet ordering or delivery. On a wired LAN with sufficient bandwidth, packet loss is typically negligible.

---

## Auto-Discovery Flow

After startup, the server broadcasts a msgpack packet containing its `IP` and `Port` approximately **once per second** in a background thread. When no explicit `host` is configured, it sends to each non-loopback IPv4 interface's subnet broadcast address; when `host` is explicit, it sends to `255.255.255.255:9527`.

The client binds to a random local port and starts a background thread listening on broadcast port `9527`. As soon as the first broadcast packet is received, discovery is complete; all subsequent data is exchanged on the data port `5566`. Discovery only provides the address; the client must also send at least one UDP packet to the server's data port (for example `publish(key="comm", value={})` or a heartbeat) before the server adds that client address to its state-push list.

```text
Server                          Client
  │                               │
  │── broadcast {host, port} ────►│  (every ~1 s, port 9527)
  │                               │  server discovered
  │◄────── control cmds (UDP 5566)│
  │──────► state data  (UDP 5566)─│
  │                               │
```

If the robot's IP is known and fixed, you can skip auto-discovery by passing `server_host` and `server_port` directly:

```python
from fourier_grx.process.sync.fi_sync_client_socket import SyncClientSocket

client = SyncClientSocket(
    server_host="192.168.1.100",
    server_port=5566,
    auto_discover=False,
)
```

---

## Topics and Data Direction

Communication is organized into 5 topic keys:

| Topic Key | Direction           | Description                                      |
|-----------|---------------------|--------------------------------------------------|
| `comm`    | Bidirectional       | Communication status and heartbeat               |
| `robot`   | Bidirectional       | Robot motion state and protection-flag clear commands |
| `task`    | Bidirectional       | Task state and task control commands             |
| `grx`     | Bidirectional       | fourier-grx generic robot data (mainly humanoid) |
| `rehab`   | Server → Client     | Rehabilitation robot-specific data (client → server channel not open yet) |

**Data direction notes**:
- **Server → Client**: Current robot state, serialized via `read_to_dict()` / deserialized via `read_from_dict()`.
- **Client → Server**: Control commands, serialized via `write_to_dict()` / deserialized via `write_from_dict()`.

For per-topic field details, see the [User API Reference](/fourier-grx-M4/docs/en/reference/user).

---

## Heartbeat and Disconnect Protection

The `comm` topic includes a host heartbeat detection mechanism that automatically protects the robot when communication between the controller and the host is lost.

### How It Works

1. **Host continuously writes the heartbeat field**

   The client must write the `host_heartbeat_counter` field to the server's `comm` topic every communication cycle:

   ```python
   client.publish(key="comm", value={"host_heartbeat_counter": 1})
   ```

   - The controller treats each received `host_heartbeat_counter` write as a valid heartbeat and refreshes its internal timer.
   - The timeout countdown starts at the first heartbeat write; before any heartbeat is received, disconnect protection does not trigger.
   - Writing a fixed value (e.g., always `1`) is sufficient; an incrementing counter makes it easier to verify that fresh data is arriving.
   - Use an explicit `publish(key="comm", value=...)` call; a bulk `publish()` without arguments strips `host_heartbeat_counter` from the `comm` payload and cannot replace an external heartbeat.

2. **Controller detects timeout**

   - The read-only field `host_heartbeat_timeout` is the timeout threshold, defaulting to **6.0 s**.
   - If no new `host_heartbeat_counter` write is received within `host_heartbeat_timeout`, the controller judges the host as disconnected.
   - On disconnect, `host_heartbeat_connection_lost` is set to `SET` and an emergent stop is triggered:
     - Standard robots: task switches to `TASK_SERVO_OFF`.
     - M4LT2: task switches to the high-damping task for soft braking.

3. **Legacy HEX channel**

   The legacy `process/comm` threads are not enabled in the shipped M4L configs: they start inside the sync subprocess only when `sync.enable: true` and `comm.enable: true`, and also require the matching `comm.use_*` switch. In the current code the UDP HEX thread (port 4197) only logs received bytes and does not parse them, and the TCP HEX thread (port 4196) does not decode frames into `CommManagerV3Communication.HEART_BEAT` either. HEX ports therefore cannot refresh the `host_heartbeat_counter` timeout timer; send external heartbeats through the `comm` topic.

### Related Fields

| Field | Direction | Description |
|-------|-----------|-------------|
| `host_heartbeat_counter` | Client → Server | Heartbeat counter; keep writing to maintain connection |
| `host_heartbeat_timeout` | Server → Client | Timeout threshold in seconds; default 6.0 s |
| `host_heartbeat_connection_lost` | Server → Client | Disconnect flag; `SET` means timeout occurred |
| `flag_ethernet_connect_status` | Server → Client | Ethernet connection status; set to `SET` on heartbeat |

---

## Configuration Parameters

In the `fourier-grx` configuration file (typically under `~/fourier-grx/config/m4l/`), two blocks control communication behavior:

```yaml
# Controls whether SyncServer starts and the communication period
communication:
  enable: true        # true = start the communication server
  type: "socket"      # backend type; standard M4L uses "socket"
  period: 0.02        # publish period in seconds (0.02 s = 50 Hz in shipped configs)

# The internal sync subprocess is not required for User API communication
sync:
  enable: false       # keep disabled unless internal synchronization is required
  period: 0.02        # subprocess publish period in seconds
```

> ⚠️ **Note**: The `SyncClientSocket` UDP communication described on this page requires `dynalink.enable=true`, `communication.enable=true`, and `communication.type: "socket"`; it does not require `sync.enable`. The shipped Real M4L release / debug / sdk (and offline / dev) configs enable communication and disable sync; the `*_server.yaml` / `*_client.yaml` configs have no `communication` section, so the communication loop does not start. For all sync client backends (socket / zenoh), a bulk `publish()` without arguments strips `host_heartbeat_counter` from `comm`; only an explicit `publish(key="comm", value={"host_heartbeat_counter": ...})` sends a heartbeat, so internal sync cannot replace an external heartbeat. `comm.enable=true` takes effect only when `sync.enable=true` (`process_comm` is called by the sync subprocess), and the shipped configs provide no `comm` section.

### Auto discovery (socket)

- The server sends one discovery packet per non-loopback IPv4 interface to that subnet's broadcast address. The payload `host` is the real interface address, so a hostname resolving to `127.0.1.1` is never advertised to remote clients.
- The client prefers the UDP datagram source address for connecting back. It checks the payload only when the source is unavailable or loopback, and rejects every `127.*` candidate.
- With no usable non-loopback IPv4 interface, auto discovery is disabled and the warning is logged once per state transition.
- `communication.type` currently accepts only `"socket"` and `"zenoh"` (when absent, `SyncServer` / `SyncClient` default to Zenoh). The shipped Real M4L release/debug/sdk/offline (and T2 dev) configs set `"socket"` explicitly; `config_M4L_Zenoh_debug.yaml` omits `type` and falls back to Zenoh; the `*_server.yaml` / `*_client.yaml` configs have no `communication` section at all, so `communication.enable` falls back to false and the communication loop does not start. The unused ZMQ backend was removed in `fourier-grx` v4.4.92.

---

## Network Recommendations

| Recommendation                               | Details                                                  |
|----------------------------------------------|----------------------------------------------------------|
| Use a wired Ethernet connection              | Most stable, lowest latency                              |
| Avoid using both wired and wireless adapters | Dual NICs can cause routing conflicts that affect discovery and data delivery |
| Ensure robot and computer are on the same subnet | Broadcast packets do not cross routers; cross-subnet auto-discovery will fail |
| Disable firewall or open the required ports  | UDP 5566 (data), UDP 9527 (broadcast)                    |
