---
layout: default
title: Robot Data Recording
parent: Usage Guide
nav_order: 5.4
has_toc: true
nav_exclude: true
---

# Robot Data Recording

* TOC
{:toc}

Robot data recording (joint positions, velocities, torques, IMU, etc.) is **disabled by default**. To enable it:

## Step 1: Create a recording configuration file

Copy your current config file (for example `config_M4L_T1_sdk.yaml`) and name it `config_M4L_T1_record.yaml`. The shipped M4L configurations already include a `record` section (default `enable: false`, `path: "~/fourier-grx/record/m4l"`); change it to enable recording and set the type and period as needed:

```yaml
record:
  enable: true
  path: "~/fourier-grx/record/m4l"
  # type: "zenoh"   # "socket" or "zenoh"; defaults to "zenoh"
  # period: 0.02    # sampling period (s); defaults to 1.0
```

`record` also requires `dynalink.enable: true` (already enabled in the shipped configs).

## Step 2: Switch the startup mode

Open `~/fourier-grx/run.sh` (located under `$FOURIER_GRX_HOME`, default `~/fourier-grx`) and set `run_type` to `record`:

```bash
run_type="record"
```

> ℹ️ `record` is not a built-in run type — it only borrows the file naming rule `config_<model>_<version>_<run_type>.yaml` to point at the file created in the previous step. `record` does not appear in the `fourier-grx config` run-type list, so to enter recording mode again you have to edit `run.sh` directly.

## Step 3: Start

```bash
fourier-grx start
```

> ℹ️ To restore normal mode: change `run_type` back to its original value, or use `fourier-grx config` to switch the config file.

## Data Format Reference

On startup the recording process first creates `record_<YYYY_MM_DD_HH_MM_SS>.log` under `record.path`, then checks the file count: if there are more than 5 files, it deletes the oldest one in filename order. In normal continuous use at most 5 files (including the newly created one) are kept; if 5 files existed before startup, the new file triggers a deletion. Recorded files are comma-separated `.log` files (UTF-8 encoding) that can be analyzed with Excel or other tools.

| Field | Description |
|-------|-------------|
| `Timestamp` | Timestamp |
| `imu_quat_{i}` | IMU quaternion component i |
| `imu_euler_{i}` | IMU Euler angle component i |
| `imu_ang_vel_{i}` | IMU angular velocity component i |
| `imu_lin_acc_{i}` | IMU linear acceleration component i |
| `jm_pos_{i}` | Measured position of joint i |
| `jm_vel_{i}` | Measured velocity of joint i |
| `jm_tor_{i}` | Measured torque of joint i |
| `jm_cur_{i}` | Measured current of joint i |
| `jt_pos_{i}` | Target position of joint i |
| `jt_vel_{i}` | Target velocity of joint i |
| `jt_tor_{i}` | Target torque of joint i |

For joint index mapping, see the [Joint Sequence](/fourier-grx-M4/docs/en/reference/joint_sequence) documentation.

## Implementation Notes and Limitations

- The main program starts the recording process when `record.enable` is true. `record.period` only sets the write sampling period (default 1.0 s); the shipped Real-backend release / debug configurations set 0.02 s, while the sdk configurations do not set it.
- `record.type` selects the recording client: `"zenoh"` (the default when unset) uses `RecordClientZenoh`, which subscribes to Zenoh topics `fourier-grx/dynalink_interface/<topic>/server`; `"socket"` uses `RecordClientSocket`. The server is likewise selected by `communication.type`: `"zenoh"` (the default when unset) uses `SyncServerZenoh`, and `"socket"` uses `SyncServerSocket`.
- **Current limitation**: the shipped Real M4L configurations set `communication.type: "socket"` but leave `record.type` unset, so the default recording client is `RecordClientZenoh`. The server is then `SyncServerSocket`, which pushes state only over UDP sockets and never publishes on Zenoh, so the recording process receives no state data. Even if `record.type: "socket"` is set explicitly to use `RecordClientSocket`, that client does not send a registration packet, while `SyncServerSocket` pushes state only to clients that have sent at least one packet, so it also receives no data. In both paths the new `.log` file stays without data rows. Before relying on on-site recording, confirm whether the target version fixes this limitation. The M4LZenoh configuration does not set `communication.type` (so it defaults to Zenoh) and is consistent with the default `record.type`; both use Zenoh.
