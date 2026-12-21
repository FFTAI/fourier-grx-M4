---
layout: default
title: EEG / BCI Integration Example
parent: Device Integration
nav_order: 5.71
has_toc: true
nav_exclude: true
---

# EEG / BCI Integration Example

* TOC
{:toc}

This page describes two EEG / BCI integration paths and states the code ownership and preconditions for each:

1. **M4 upper-computer EEG mode**: the EEG device acts as a TCP server and the M4 upper computer connects as a TCP client. The protocol and implementation belong to the separately delivered M4 upper computer (m4-electron), not to `fourier-grx` or this repository.
2. **Custom BCI decoder → User API**: a Python decoder communicates with the `fourier-grx` User API over UDP (requires developer mode and the corresponding virtual peripherals).

> ⚠️ **Important boundaries**
>
> - This is a research / engineering example, **not** a registered medical feature or a claim of efficacy.
> - This repository and `fourier-grx` do not include the M4 upper-computer EEG client described in section 2, nor EEG acquisition, artifact rejection, or classification algorithms; the User API channel in section 3 is provided by `fourier-grx`.
> - Before patient use, complete ethics approval, informed consent, risk assessment, and institutional validation.
> - When the EEG signal is unstable or decoder confidence is low, stop the robot rather than repeating the last command.
> - The hardware emergency stop must be independent of the BCI software and upper computer.

## 1. Which path?

| Path | Use case | Advantages | Limits |
|------|----------|------------|--------|
| M4 upper-computer EEG mode (separate upper computer, not part of `fourier-grx`) | Existing m4-electron deployment; EEG team only implements TCP server | Protocol built into the upper computer; training flow and threshold control run in the upper computer | Requires the external-device entry to be enabled; fields, reconnects, UI, and recording capabilities depend on the deployed upper-computer version |
| Custom BCI → User API (`fourier-grx`) | Research algorithms, custom decoding, experimental protocols | Flexible; can record and replace the decoder | Requires developer mode and the corresponding virtual peripherals; you must handle connection, heartbeat, tasks, safety, and logging |

> ℹ️ The path 1 protocol and UI are delivered with the M4 upper computer; this repository only documents the protocol for integration and does not contain its implementation. The path 2 interface belongs to `fourier-grx`; configure it according to the preconditions in section 3.1.

## 2. Path 1: M4 upper-computer EEG TCP protocol

> ℹ️ **Code ownership and preconditions**: this section describes the "External Device Connection / EEG mode" built into the **separately delivered M4 upper computer (m4-electron)**. That protocol and UI are not in the `fourier-grx` repository or the `fourier-grx` Python SDK; fields, default addresses, reconnects, and threshold logic vary by the deployed upper-computer version and are **governed by the site version**. `fourier-grx` only controls the robot and receives task and virtual-peripheral commands from the upper computer through the User API.

### 2.1 Network and encoding

| Item | Example | Notes |
|------|---------|-------|
| EEG device IP | `192.168.31.122` | Use the site configuration |
| EEG listen port | `7070` | Use the site configuration |
| Transport | TCP | Long-lived connection |
| Encoding | NDJSON | One JSON object per line, UTF-8, `\n` terminated |
| Heartbeat | M4 sends `ping` every 3 s | EEG replies `pong` immediately |
| Disconnect | No `pong` for 10 s | M4 reconnects (by default every 3 s, up to 10 attempts, then reports an error) |

> ℹ️ Some M4 upper-computer builds hide “External Device Connection” by default. Enable `showExternalDeviceConnection` in `feature-config.json` or use the build delivered for the site. That configuration belongs to the M4 upper computer, not to `fourier-grx`; use the site version as the reference.

### 2.2 Messages

| Direction | `type` | Purpose |
|-----------|--------|---------|
| M4 → EEG | `ping` | Heartbeat |
| EEG → M4 | `pong` | Heartbeat reply |
| M4 → EEG | `command` + `cmd: start` | Training start with `user_id` |
| M4 → EEG | `command` + `cmd: stop` | Training stop; connection stays open |
| EEG → M4 | `eeg_stream` | 2 Hz `value` in [0, 100] |
| EEG → M4 | `threshold_update` | Walk / stand thresholds |

### 2.3 Sequence

```text
M4 upper computer                         EEG device (TCP server)
    │                                          │
    │──── TCP connect ────────────────────────→│
    │──── ping ───────────────────────────────→│
    │←─── pong ────────────────────────────────│
    │──── {"cmd":"start","user_id":"U10086"} ─→│
    │←─── threshold_update ────────────────────│  immediate
    │←─── eeg_stream {"value":45} ─────────────│  every 500 ms
    │←─── eeg_stream {"value":52} ─────────────│
    │←─── threshold_update (changed) ──────────│
    │──── {"cmd":"stop"} ─────────────────────→│  stop stream, keep TCP
    │──── ping / pong ────────────────────────→│
    │──── TCP disconnect ─────────────────────→│
```

### 2.4 Message examples

```json
{"type":"command","cmd":"start","user_id":"U10086","ts":1745123456789}
{"type":"command","cmd":"stop","ts":1745123456789}
{"type":"eeg_stream","ts":1745123456789,"value":73}
{"type":"threshold_update","ts":1745123456789,"walk_threshold":65,"stand_threshold":40}
```

### 2.5 Control mapping

The following threshold control is implemented in the M4 upper computer, not in `fourier-grx`: only when threshold control is enabled, training is active, and `walk_threshold` / `stand_threshold` have been received does the upper computer decide to walk or pause from the threshold, then send task and virtual-panel commands to the robot through its own control flow.

- `value > walk_threshold`: start the walking flow;
- `value < stand_threshold`: trigger the pause flow, stop walking and return to standing;
- thresholds are in [0, 100]; out-of-range values are clipped by the upper computer;
- after receiving `start`, the EEG side should send `threshold_update` once (otherwise the upper computer has no thresholds and does not execute threshold control), then stream `eeg_stream` about every 500 ms (2 Hz); this matches the upper computer's built-in mock EEG and is not a stream-rate requirement;
- after the upper computer sends `stop`, it keeps the TCP connection and heartbeat; the EEG side may stop streaming.

This is an M4 upper-computer control policy. It does not mean the EEG value equals movement intent strength, and `fourier-grx` does not see the EEG value. Therapists / researchers must set thresholds for the individual and retain manual stop authority.

### 2.6 EEG-side checklist

- [ ] TCP server on the configured port; one active connection;
- [ ] one JSON object per line, UTF-8, `\n` terminated;
- [ ] include `ts` in Unix milliseconds on every message (recommended; the upper computer uses local time if it is missing);
- [ ] reply `pong` promptly (the upper computer sends `ping` every 3 s by default and treats 10 s without `pong` as a timeout);
- [ ] after `start`, send threshold once, then 2 Hz stream;
- [ ] after `stop`, stop streaming without disconnecting;
- [ ] keep values in [0, 100];
- [ ] after disconnect, resume listening;
- [ ] log raw EEG, decoder output, thresholds, and send events.

## 3. Path 2: custom BCI → User API (`fourier-grx`)

### 3.1 Architecture

**Code ownership and preconditions**: this path uses the User API provided by `fourier-grx` (`SyncClientSocket`; see [Communication Interface](/fourier-grx-M4/docs/en/reference/communication) and [User API](/fourier-grx-M4/docs/en/reference/user)) and does not involve the M4 upper computer or the EEG TCP protocol in section 2. Before running it:

- run `fourier-grx` in developer mode (the `sdk` configuration; see [Run Type](/fourier-grx-M4/docs/en/reference/run_type)) with `dynalink.enable: true`, `communication.enable: true`, and `communication.type: "socket"` (the shipped release / debug / sdk configurations already enable communication);
- enable the virtual peripherals to be used in the startup configuration, for example `peripheral.use_virtual_panel: true` (the shipped release / sdk configurations enable the virtual panel and virtual user; the debug configuration uses the keyboard and does not enable the virtual panel);
- place the client and robot on the same subnet to receive UDP auto-discovery broadcasts (port 9527), or pass `server_host` / `server_port` explicitly when constructing `SyncClientSocket`;
- if you start writing `host_heartbeat_counter` to `comm`, keep sending it; the default 6 s timeout triggers disconnect protection.

```text
EEG cap / amplifier
      │
      ▼
acquisition + decoder (LSL / BrainFlow / vendor SDK)
      │  motor imagery / SSVEP / other features
      ▼
command mapper (confidence, debounce, rate limit, timeout)
      │  high-level commands
      ▼
User API (fourier-grx SDK: SyncClientSocket, UDP 5566)
      │
      ▼
fourier-grx: task / virtual panel / virtual joystick
      │
      ▼
M4L robot
```

Feedback may be visual, auditory, or haptic. Feedback latency and jitter affect BCI performance and should be recorded.

### 3.2 Recommended mapping

| BCI output | Recommended command | Avoid |
|------------|---------------------|-------|
| Start / stop | `task` topic task switch (task commands have no ACK; repeats only reduce packet-loss risk) | Direct joint torque |
| Assist up / down | `grx` virtual-panel parameters (mapped per each task page's `param_*`; requires `peripheral.use_virtual_panel`) | Writing PD gain arrays |
| Step length / walking speed (walking tasks) | `grx` virtual-panel `param_1` / `param_2` (see each task page; requires `peripheral.use_virtual_panel`) | Direct joint position |
| Emergency stop | `TASK_SERVO_OFF` (manual servo-off, TID 36) + hardware e-stop | Stopping only the decoder |

BCI should map intent to high-level commands; trajectory generation, limits, and protection remain in `fourier-grx`.

> ℹ️ The `grx` virtual-panel fields above require `peripheral.use_virtual_panel`. Virtual-joystick axes map to step length / walking speed in walking tasks; walking tasks have no turning command, and virtual-joystick buttons such as `button_axis_left` are not exposed through the User API, so the `grx` virtual joystick alone cannot start or stop walking. The M4LT2 hardware emergency stop automatically switches to the high-damping task (TID 4600), which is a different path from `TASK_SERVO_OFF`.

### 3.3 Minimal Python skeleton

This skeleton only illustrates connection, heartbeat, tasks, and the virtual panel. It depends on the `fourier-grx` SDK (`fourier_grx.sdk.user`, `SyncClientSocket`) and an enabled virtual-panel peripheral (see the preconditions in section 3.1), and must not be used directly on patients. For validated starting points, use this repository's `demo/user/` scripts.

```python
import threading
import time

import fourier_grx.sdk.user as fourier_grx
from fourier_grx.process.sync.fi_sync_client_socket import SyncClientSocket

client = SyncClientSocket()
while not client.server_discovered():
    time.sleep(0.1)

def heartbeat():
    counter = 0
    while True:
        client.publish(key="comm", value={"host_heartbeat_counter": counter})
        counter += 1
        time.sleep(0.5)

threading.Thread(target=heartbeat, daemon=True).start()

# Switch to IDLE first: if the walk task is pause-latched, leaving it triggers
# deactivate and resets the latch. Task and panel commands have no ACK; finite
# repeats and waits only reduce packet-loss/reordering risk, not eliminate it.
for _ in range(5):
    client.publish(key="task", value={
        "robot_task_command": fourier_grx.TaskCommand.TASK_IDLE,
        "flag_task_command_update": True,
    })
    time.sleep(0.02)
time.sleep(0.2)  # let deactivate finish and absorb delayed IDLE packets

# The server only applies received fields; stop / pause do not auto-clear.
# pause is latched whenever it is observed True while the task runs; only
# re-entering the task resets it.
for _ in range(5):
    client.publish(key="grx", value={
        "virtual_panel_command_start": False,
        "virtual_panel_command_stop": False,
        "virtual_panel_command_pause": False,
    })
    time.sleep(0.02)
time.sleep(0.1)  # let the peripheral sync and absorb delayed clear packets

# TASK_WALK is an SDK constant (TID 965); other task TIDs follow the current model's task table.
client.publish(key="task", value={
    "robot_task_command": fourier_grx.TaskCommand.TASK_WALK,
    "flag_task_command_update": True,
})
time.sleep(1)

# `start` is a start trigger, not a held level: setting it False after start does not stop;
# use stop to stop walking. Keep the first trial slow.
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
        # Read decoder output; apply confidence, debounce, and rate limits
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

> ⚠️ This skeleton omits confidence filtering, command timeout, rate limiting, state checks, and recovery. It is not production code. Use this repository's `demo/user/demo_virtual_panel.py` and `demo/user/demo_heartbeat.py` as validated starting points.

### 3.4 Required safety mechanisms

- confidence threshold;
- N consecutive consistent windows;
- command timeout / automatic stop;
- rate limiting for assist, speed, and direction;
- dead-man switch;
- independent hardware emergency stop;
- state gating: calibrated, standing, no protection, no fault;
- two-person operation with therapist/engineer takeover;
- logging of raw signal, decoder output, commands, robot state, and e-stop events.

## 4. Timing, synchronization, and logging

- record the start/end of each decoding window;
- record task commands, state packets, and `ts` on the robot side;
- align clocks or log clock offset;
- mark visual/auditory feedback events for offline alignment;
- measure end-to-end latency: acquisition → decoding → send → robot;
- count packet loss, reordering, reconnects, and rejected commands;
- do not treat the 2 Hz `eeg_stream` as the raw EEG sample rate.

## 5. Validation sequence

1. Offline decoding with recorded data;
2. Mock EEG / mock robot for protocol, heartbeat, and disconnect;
3. Robot suspended / no load; observe task switching only;
4. Low assist, short duration, supervised;
5. Increase complexity only after the previous step is stable.

Record success rate, false-trigger rate, latency, reconnects, stop reasons, and subjective workload.

## 6. Troubleshooting

| Symptom | Check first |
|---------|-------------|
| Upper computer cannot connect | IP/port, TCP server listening, firewall, single connection |
| No data after connect | `start` received, `threshold_update` sent (needed for threshold control), continuous `eeg_stream`; check the deployed upper-computer version |
| Frequent disconnects | `pong` within 10 s, packet loss, complete JSON lines; reconnects default to 3 s intervals with a maximum of 10 attempts |
| Robot ignores BCI | heartbeat, task registration, protection/e-stop override, developer mode (`sdk` configuration), and the required virtual peripherals enabled |
| Motion does not match intent | thresholds, debounce, mapping, virtual-panel latching, task switched |
| Record receiver missing `rehab` data | whether the current task writes the field (not every task publishes gait fields), correct task, and robot connection |

## Related pages

- [Communication Interface](/fourier-grx-M4/docs/en/reference/communication)
- [User API](/fourier-grx-M4/docs/en/reference/user)
- [Runtime Architecture](/fourier-grx-M4/docs/en/reference/runtime_architecture)
- [Task Lifecycle and Switching](/fourier-grx-M4/docs/en/reference/task_lifecycle)
- [Examples](/fourier-grx-M4/docs/en/examples)
