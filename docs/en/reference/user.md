---
layout: default
title: User API
parent: Reference Guide
nav_order: 3.1
has_toc: true
nav_exclude: true
---

# User API

* TOC
{:toc}

The User API lets host-application developers build high-level control programs that exchange state and commands with the robot main control program over a UDP socket.

`key` is one of `comm`, `robot`, `task`, `grx`, or `rehab`: communication, robot state, tasks, the fourier-grx library and general robot data (primarily humanoid), and rehabilitation. With the UDP socket backend (`communication.type: "socket"`, set explicitly in the shipped Real M4L release/debug/sdk/offline/dev configs; `config_M4L_Zenoh_debug.yaml` omits `type` and falls back to Zenoh, while `*_server.yaml` / `*_client.yaml` omit the `communication` section entirely so the communication loop does not start), packets are msgpack `{"key": "<key>", "data": {...}}`; state data is published by the robot main control program (server), and command data is received by it (client). With `communication.type: "zenoh"`, the key expressions are `fourier-grx/dynalink_interface/{key}/server` (state) and `fourier-grx/dynalink_interface/{key}/client` (commands). See [Communication Interface](/fourier-grx-M4/docs/en/reference/communication) for the link and packet format.

**Prerequisite**: `fourier-grx` must run in developer mode; see [Run Modes](/fourier-grx-M4/docs/en/reference/run_type). For the UDP link, auto-discovery, and heartbeat, see [Communication Interface](/fourier-grx-M4/docs/en/reference/communication).

---

## State Information

### comm/server Interface Protocol (State Information)

| Key | Description | Type | Details |
|---|---|---|---|
| `flag_heart_beat` | Heartbeat flag | bool | 1: robot has started |
| `flag_ethernet_connect_status` | Host-to-robot Ethernet connection status | bool | 0: not connected, 1: connected |
| `host_heartbeat_timeout` | Host heartbeat timeout threshold | float | Unit: seconds; default 6.0 s |
| `host_heartbeat_connection_lost` | Host disconnect flag | bool | 0: connected, 1: disconnected after timeout (triggers an emergent stop) |

The `host_heartbeat_counter` timeout countdown starts at the first received heartbeat write; before any heartbeat arrives, disconnect protection does not trigger.

### robot/server Interface Protocol (State Information)

These are the complete `DynalinkRobot` protocol fields; fields marked "reserved field" are only initialized and not updated by the current code, so the server returns an empty array or 0.

#### Sensor Information

| Key | Description | Type | Details |
|---|---|---|---|
| `sensor_imus_quat_value` | IMU quaternion | array(float) | Concatenated quaternions [x, y, z, w] for each IMU |
| `sensor_imus_euler_angle_value` | IMU Euler angles | array(float) | Euler angles [roll, pitch, yaw] for each IMU, unit: radians |
| `sensor_imus_angular_velocity_value` | IMU angular velocity | array(float) | Angular velocity [x, y, z] for each IMU, unit: rad/s |
| `sensor_imus_linear_acceleration_value` | IMU linear acceleration | array(float) | Linear acceleration [x, y, z] for each IMU, unit: m/s² |

The M4L series currently has no IMU (`number_of_sensor_imu=0`), so these arrays are empty.

#### Actuator Flags

| Key | Description | Type | Details |
|---|---|---|---|
| `flag_actuator_installed` | Actuator installation status | array(bool) | Whether each actuator is installed; the current implementation initializes all configured actuators to 1 and does not update this at runtime |
| `flag_actuator_accessible` | Actuator accessibility status | array(bool) | Whether each actuator is accessible via communication; false when the actuator is offline or `comm_enable=false` |
| `flag_actuator_enables` | Actuator enable status | array(bool) | Whether each actuator is enabled |
| `flag_actuator_error` | Actuator error status | array(bool) | Whether each actuator has an error |
| `flag_actuator_timeout` | Actuator communication timeout | array(bool) | Whether each actuator is currently timing out |
| `actuator_timeout_count` | Consecutive timeout cycles | array(int) | Consecutive control cycles each actuator has timed out |

#### Actuator Measured Information

| Key | Description | Type | Details |
|---|---|---|---|
| `actuator_measured_control_mode` | Actuator control mode | array(int) | Reserved field; not populated in the current version (empty array) |
| `actuator_measured_position` | Actuator measured position | array(float) | Measured position, unit: radians or meters |
| `actuator_measured_velocity` | Actuator measured velocity | array(float) | Measured velocity, unit: rad/s or m/s |
| `actuator_measured_acceleration` | Actuator measured acceleration | array(float) | Reserved field; not populated in the current version (empty array) |
| `actuator_measured_effort` | Actuator measured torque | array(float) | Measured torque, unit: Nm |
| `actuator_measured_current` | Actuator measured current | array(float) | Measured current, unit: A |

#### Actuator Command Information

| Key | Description | Type | Details |
|---|---|---|---|
| `actuator_output_control_mode` | Actuator command control mode | array(int) | Reserved field; not populated in the current version (empty array) |
| `actuator_output_position` | Actuator command position | array(float) | Command position, unit: radians or meters |
| `actuator_output_velocity` | Actuator command velocity | array(float) | Command velocity, unit: rad/s or m/s |
| `actuator_output_acceleration` | Actuator command acceleration | array(float) | Reserved field; not populated in the current version (empty array) |
| `actuator_output_effort` | Actuator command torque | array(float) | Command torque, unit: Nm |
| `actuator_output_current` | Actuator command current | array(float) | Command current, unit: A |

#### Joint Status Words

| Key | Description | Type | Details |
|---|---|---|---|
| `joint_mode_of_operation` | Joint operation mode | array(int) | Current operation mode of each joint |
| `joint_control_word` | Joint control word | array(int) | Control word of each joint |
| `joint_status_word` | Joint status word | array(int) | Status word of each joint |

These fields are reserved and not populated in the current version (always empty arrays).

#### Joint Application-Layer Information

| Key | Description | Type | Details |
|---|---|---|---|
| `joint_application_position` | Joint application-layer target position | array(float) | Target joint position written by the application layer, unit: radians or meters |
| `joint_application_velocity` | Joint application-layer target velocity | array(float) | Target joint velocity written by the application layer, unit: rad/s or m/s |
| `joint_application_effort` | Joint application-layer target torque | array(float) | Target joint torque written by the application layer, unit: Nm |

#### Joint Measured Information

| Key | Description | Type | Details |
|---|---|---|---|
| `joint_measured_control_mode` | Joint measured control mode | array(int) | Reserved field; not populated in the current version (empty array) |
| `joint_measured_position` | Joint measured position | array(float) | Measured position, unit: radians |
| `joint_measured_velocity` | Joint measured velocity | array(float) | Measured velocity, unit: rad/s |
| `joint_measured_acceleration` | Joint measured acceleration | array(float) | Reserved field; not populated in the current version (empty array) |
| `joint_measured_effort` | Joint measured torque | array(float) | Measured torque, unit: Nm |
| `joint_measured_current` | Joint measured current | array(float) | Measured current, unit: A |

#### Joint Command Information

| Key | Description | Type | Details |
|---|---|---|---|
| `joint_output_control_mode` | Joint command control mode | array(int) | Reserved field; not populated in the current version (empty array) |
| `joint_output_position` | Joint command position | array(float) | Command position, unit: radians |
| `joint_output_velocity` | Joint command velocity | array(float) | Command velocity, unit: rad/s |
| `joint_output_acceleration` | Joint command acceleration | array(float) | Reserved field; not populated in the current version (empty array) |
| `joint_output_effort` | Joint command torque | array(float) | Command torque, unit: Nm |
| `joint_output_current` | Joint command current | array(float) | Command current, unit: A |

#### End-Effector Measured Information

| Key | Description | Type | Details |
|---|---|---|---|
| `end_effector_measured_position` | End-effector measured position | array(float) | Measured position, unit: meters |
| `end_effector_measured_velocity` | End-effector measured velocity | array(float) | Measured velocity, unit: m/s |
| `end_effector_measured_acceleration` | End-effector measured acceleration | array(float) | Measured acceleration, unit: m/s² |
| `end_effector_measured_effort` | End-effector measured torque | array(float) | Measured torque, unit: Nm |

M4L currently has no end effector and the communication loop does not write these fields, so they return empty arrays (reserved fields).

#### Robot Status Flags

| Key | Description | Type | Details |
|---|---|---|---|
| `flag_robot_self_check` | Robot self-check success flag | bool | 0: self-check failed, 1: self-check passed |
| `flag_robot_calibration` | Robot calibration complete flag | bool | 0: calibration failed, 1: calibration passed |
| `flag_robot_servo_on` | Robot servo enable flag | bool | 0: servo not enabled, 1: servo enabled |
| `flag_robot_emergent_stop` | Robot emergency stop flag | bool | 0: not e-stopped, 1: e-stopped |
| `flag_robot_fault` | Robot fault flag | bool | 0: no fault, 1: fault present (reserved field; never set by the current implementation, always 0) |
| `flag_robot_error` | Robot error flag | bool | 0: no error, 1: error present (M4L sets it to 1 when an actuator error is detected) |
| `flag_robot_pinched` | Robot pinch flag | bool | 0: not pinched, 1: pinched (reserved field; never set by the current implementation, always 0) |
| `flag_robot_over_load` | Robot overload flag | bool | 0: not overloaded, 1: overloaded (latched; triggered on M4L when a measured joint torque exceeds `joint_protect_effort` for 0.1 s continuously) |
| `flag_robot_torque_protection` | Robot torque protection flag | bool | 0: not triggered, 1: triggered (latched; triggered by task-level torque protection after 0.1 s continuously above the task limit) |
| `flag_robot_velocity_protection` | Robot velocity protection flag | bool | 0: not triggered, 1: triggered (latched) |
| `flag_robot_position_protection` | Robot position protection flag | bool | 0: not triggered, 1: triggered (latched) |
| `flag_robot_actuator_timeout` | Actuator communication timeout protection flag | bool | 0: not triggered, 1: latched |

See [Flag Latching and Clearing](#flag-latching-and-clearing) for the clear fields and preconditions of the protection flags.

#### Robot Basic Information

| Key | Description | Type | Details |
|---|---|---|---|
| `robot_name` | Robot name | string | Current robot model name |
| `robot_serial_number` | Robot serial number | int | Current robot serial number |
| `robot_work_space` | Robot workspace | int | Reserved field; not written by the current implementation (stays 0) |
| `robot_control_period` | Control period | float | Robot control period in seconds |

### task/server Interface Protocol (State Information)

#### Task State Information

| Key | Description | Type | Details |
|---|---|---|---|
| `flag_task_start` | Task start flag | bool | 0: task not started, 1: task started |
| `flag_task_running` | Task running flag | bool | 0: task not running, 1: task running |
| `flag_task_finish` | Task finish flag | bool | 0: task not finished, 1: task finished |
| `flag_task_pause` | Task pause flag | bool | 0: task not paused, 1: task paused |
| `robot_task_state` | Robot task state | int | Currently executing task state (TID); written by the control loop from `task_state` after algorithm execution (`TASK_IDLE`=1 when no task executes). Writes through `task/client` only request a switch and take effect after the task availability check |
| `robot_task_state_data` | Robot task state data | dict | Additional state data for the current task; content varies by task |

The trajectory playback tasks (4700–4704) additionally publish `trajectory_playlist`, `trajectory_playlist_count`, `trajectory_playlist_revision`, `trajectory_requested_index`, `trajectory_active_index`, `trajectory_active_file`, and `trajectory_playback_error` in `robot_task_state_data`; see [Joint Trajectory Playback](/fourier-grx-M4/docs/en/tasks/trajectory_playback). Other tasks report `{}` (cleared on task exit).

`flag_task_start`, `flag_task_finish`, and `flag_task_pause` are written by each task implementation (most M4L tasks set them in `function_on_exit` from the algorithm stage; `flag_task_pause` is published only by some gait / playback tasks); tasks that do not publish them leave them at 0.

#### Module State Information

The module / component state fields (`flag_component_*`, `robot_component_state`, `robot_component_state_data`) are reserved fields: the current code does not write them to Dynalink, so they stay 0 / an empty dict; module commands can still be sent through `task/client`.

| Key | Description | Type | Details |
|---|---|---|---|
| `flag_component_start` | Module start flag | bool | 0: module not started, 1: module started |
| `flag_component_in_process` | Module running flag | bool | 0: module not running, 1: module running |
| `flag_component_finish` | Module finish flag | bool | 0: module not finished, 1: module finished |
| `robot_component_state` | Robot module state | int | Current module state (MID) |
| `robot_component_state_data` | Robot module state data | dict | Additional state data for the current module; content varies by module |

### grx/server Interface Protocol (State Information)

| Key | Description | Type | Details |
|---|---|---|---|
| `fourier_core_version` | Core library version | string | Core library version number |
| `fourier_grx_version` | GRX library version | string | GRX library version number |
| `robot_error_codes` | Robot error codes | array(int) | Reserved field; not written by the current version and always an empty list (actuator errors are reported by `flag_actuator_error` in `robot/server`) |
| `robot_battery_percentage` | Battery percentage | float | Current battery level, range [0.0, 1.0]; 1.0 = fully charged |
| `robot_charging_level` | Battery level grade | int | Battery level grade, range 1–3; 3 is the highest |
| `robot_charging_state` | Battery charging state | float | 0.0: not charging, 1.0: charging |
| `flag_version_check_error` | Firmware version check flag | int | 0: all node versions normal; 1: version anomaly detected (mismatch, no response, or query failure) |
| `version_check_error_info` | Firmware version check error detail | array(string) | List of anomalous-node descriptions, each including node type, ID, and actual/expected version; empty list when all versions are normal |

Version checking covers IOBoard, FSA actuators, and FSE sensors. Observed actuator firmware/driver versions and query methods are in [Version Records](/fourier-grx-M4/docs/en/hardware/actuation/versions).

### rehab/server Interface Protocol (State Information)

For gait tasks (forward walk / mark time and their assist, knee-restriction and planner variants), `reference_joint_position` has length 4, ordered [hip_L, knee_L, hip_R, knee_R] in the URDF frame (hip flexion is negative); `reference_joint_velocity`, `reference_joint_position_max`, and `reference_joint_position_min` follow the same order.

`gait_name`, `gait_amplitude_level`, `gait_knee_restriction_deg`, `gait_speed_level`, and `gait_stride_time_s` are gait echo fields, mapped to the task families below; while none is active, `gait_name` is an empty string and the other four fields are 0.

| Task family | TIDs |
|---|---|
| Passive forward walking – harmonic fitting | 4131 |
| Feedforward variants | 4113 / 4127 |
| Assist variants | 4132 / 4133 |
| Gait planner | 4407–4409 |

| Key | Description | Type | Details |
|---|---|---|---|
| `reference_joint_position` | Joint reference position | array(float) | Target joint positions planned in the current control cycle, unit: radians; updated every control cycle, usable for host-side visualization or motion recording |
| `reference_joint_velocity` | Joint reference velocity | array(float) | Target joint velocities planned in the current control cycle, unit: rad/s; updated synchronously with `reference_joint_position` |
| `reference_joint_position_max` | Joint reference maximum position | array(float) | Maximum target position of each joint over the cyclic part of the current gait (start/end transitions excluded), unit: radians; the legs are in opposite phase and their envelopes may differ, so take the union of both legs for the joint's full range |
| `reference_joint_position_min` | Joint reference minimum position | array(float) | Minimum target position of each joint over the cyclic part, unit: radians |
| `motion_ratio` | Motion progress ratio | float | Completion ratio of the current task's motion, range [0, 1]; usable for progress display or multi-device synchronization |
| `assist_ratio` | Current assist ratio | float | Effective assist ratio of the current assist task, range [0, 1]. In manual mode it is the clamped host command; in DT automatic-assist mode it is the controller's current value adjusted from measured joint torque. PD tasks use it for gain interpolation; DT tasks map it to 50%–100% trajectory playback speed. It is not the patient's active-effort share. Zero for non-assist tasks. |
| `active_ratio` | Active-effort ratio | float | **Reserved field; the calculation is not implemented and the value is always 0. It must not be used to assess patient active participation.** Planned definition: accumulated active-effort time divided by accumulated valid training time, range [0, 1]. It is not a torque or mechanical-work contribution ratio. |
| `step_frequency` | Step frequency (cadence) | float | Cadence of the active gait task, unit: steps/min (= 60 / single-step period T_step); derived automatically from the current gait trajectory and updated in real time when step length / speed commands change; published by the forward-walk and mark-time task families and the trajectory Planner tasks; cleared to 0 on task exit and always 0 when no gait task is running |
| `gait_name` | Current gait key name | string | Coefficient-table key, formatted `m4_<suffix>_land_<N>`, directly traceable to the original `ys_gait_land_<N>` source table; not recommended for end-user display |
| `gait_amplitude_level` | Hip swing amplitude level | int | Amplitude level 1..4 (maps to `param_1`); with 0° knee restriction, hip span 30.1°→45.1°; levels were remapped in 4.4.97–4.4.98 |
| `gait_knee_restriction_deg` | Knee restriction level | float | Knee extension floor, in degrees: 0 / 5 / 10 / 15 (maps to `param_2` levels 1..4) |
| `gait_speed_level` | Cadence level | int | Cadence level 1..6 (maps to `param_3`); stride time 5.25→3.0 s |
| `gait_stride_time_s` | Actual stride time | float | Actual duration of one left-right cycle (stride = one left step + one right step), in seconds, quantised to whole control-period frames (20 ms steps at 50 Hz, 5 ms steps at the M4LT2 200 Hz rate; nominal level 1 at 5.25 s is executed as 5.24 s at 50 Hz); useful for verifying that the executed cadence matches the selected level |

---

## Command Information

### comm/client Interface Protocol (Command Information)

The host writes its heartbeat on this channel; see [Communication Interface - Heartbeat and Disconnect Protection](/fourier-grx-M4/docs/en/reference/communication#heartbeat-and-disconnect-protection).

| Key | Description | Type | Details |
|---|---|---|---|
| `host_heartbeat_counter` | Host heartbeat counter | int | Keep writing to maintain the connection; a fixed value or an incrementing counter both work |

The countdown starts at the first write of `host_heartbeat_counter`; no timeout is triggered before any heartbeat is received.

### robot/client Interface Protocol (Command Information)

| Key | Description | Type | Details |
|---|---|---|---|
| `clear_flag_robot_over_load` | Clear overload flag | bool | 0: do not clear, 1: clear |
| `clear_flag_robot_torque_protection` | Clear torque protection flag | bool | 0: do not clear, 1: clear |
| `clear_flag_robot_velocity_protection` | Clear velocity protection flag | bool | 0: do not clear, 1: clear |
| `clear_flag_robot_position_protection` | Clear position protection flag | bool | 0: do not clear, 1: clear |
| `clear_flag_robot_actuator_timeout` | Clear actuator communication timeout flag | bool | 0: do not clear, 1: clear |
| `clear_flag_robot_calibration` | Clear robot calibration flag (debug only) | bool | 0: do not clear, 1: clear; effective only with `debug.allow_clear_flag_calibration=true`, otherwise ignored |

> ⚠️ `clear_flag_robot_calibration` is only for debugging the uncalibrated state. **It clears only `flag_robot_calibration`; it does not change `Joint.home_position` or the per-leg calibration flags.** It neither recalibrates nor restores a zero point and must not be used as a normal fault-clearing operation.

### task/client Interface Protocol (Command Information)

Task and module commands are sent in two steps: write the command value, then write the update flag.

- Task command:
    1. Send `robot_task_command` with the task TID
    2. Send `flag_task_command_update` to confirm the task command update
- Module command:
    1. Send `robot_component_command` with the module MID
    2. Send `flag_component_command_update` to confirm the module command update

`robot_task_command_data` and `robot_component_command_data` are reserved fields: they are received but not forwarded to tasks or modules. Task parameters are sent through the virtual panel, virtual user, or other interfaces documented on each task page.

| Key | Description | Type | Details |
|---|---|---|---|
| `flag_task_command_update` | Task command request update flag | bool | 0: do not update, 1: update |
| `robot_task_command` | Task command | int | Robot task command (TID) |
| `robot_task_command_data` | Reserved task command data | dict | Received but not consumed |
| `flag_component_command_update` | Module command request update flag | bool | 0: do not update, 1: update |
| `robot_component_command` | Module command | int | Robot module command (MID) |
| `robot_component_command_data` | Reserved module command data | dict | Received but not consumed |

### grx/client Interface Protocol (Command Information)

High-level control inputs are encapsulated as virtual peripherals. Enable a peripheral by setting its configuration key to `True` in the `config_xxx.yaml` used at program startup:

| Virtual peripheral | Configuration key | Purpose |
|---|---|---|
| Virtual joystick | `peripheral/use_virtual_joystick` | Stick direction and button input |
| Virtual keyboard | `peripheral/use_virtual_keyboard` | Key input |
| Virtual mouse | `peripheral/use_virtual_mouse` | Reserved protocol fields; the current `fourier_core` config parser drops this key, so it cannot be enabled through the startup config |
| Virtual teleoperation | `peripheral/use_virtual_teleoperation` | Head pose, both handle poses, and button input (current M4L tasks do not read this virtual peripheral) |
| Virtual user | `peripheral/use_virtual_user` | User limb lengths and knee restrictions |
| Virtual panel | `peripheral/use_virtual_panel` | General parameters, switches, and picker input |

A task may enable several virtual peripherals; input data is a single shared set, so the peripherals overwrite each other and a higher-priority peripheral wins. Priorities are described on each task page. Virtual peripheral fields are latched on the server: only keys present in a write are updated, and omitted fields or task switches do not clear them automatically.

#### Virtual Joystick

| Key | Description | Type | Details |
|---|---|---|---|
| `virtual_joystick_button_up` | Virtual joystick up button state | int | 0: not pressed, 1: pressed |
| `virtual_joystick_button_down` | Virtual joystick down button state | int | 0: not pressed, 1: pressed |
| `virtual_joystick_button_left` | Virtual joystick left button state | int | 0: not pressed, 1: pressed |
| `virtual_joystick_button_right` | Virtual joystick right button state | int | 0: not pressed, 1: pressed |
| `virtual_joystick_button_l1` | Virtual joystick L1 button state | int | 0: not pressed, 1: pressed |
| `virtual_joystick_button_l2` | Virtual joystick L2 button state | int | 0: not pressed, 1: pressed |
| `virtual_joystick_button_r1` | Virtual joystick R1 button state | int | 0: not pressed, 1: pressed |
| `virtual_joystick_button_r2` | Virtual joystick R2 button state | int | 0: not pressed, 1: pressed |
| `virtual_joystick_axis_left` | Virtual joystick left stick state | array(float, float) | Stick value range: [-1, 1] |
| `virtual_joystick_axis_right` | Virtual joystick right stick state | array(float, float) | Stick value range: [-1, 1] |

#### Virtual Keyboard

| Key | Description | Type | Details |
|---|---|---|---|
| `virtual_keyboard_key_up` | Virtual keyboard up key state | int | 0: not pressed, 1: pressed |
| `virtual_keyboard_key_down` | Virtual keyboard down key state | int | 0: not pressed, 1: pressed |
| `virtual_keyboard_key_left` | Virtual keyboard left key state | int | 0: not pressed, 1: pressed |
| `virtual_keyboard_key_right` | Virtual keyboard right key state | int | 0: not pressed, 1: pressed |
| `virtual_keyboard_key_enter` | Virtual keyboard Enter key state | int | 0: not pressed, 1: pressed |
| `virtual_keyboard_key_esc` | Virtual keyboard ESC key state | int | 0: not pressed, 1: pressed |
| `virtual_keyboard_key_f1` | Virtual keyboard F1 key state | int | 0: not pressed, 1: pressed |
| `virtual_keyboard_key_f2` | Virtual keyboard F2 key state | int | 0: not pressed, 1: pressed |
| `virtual_keyboard_key_f3` | Virtual keyboard F3 key state | int | 0: not pressed, 1: pressed |
| `virtual_keyboard_key_f4` | Virtual keyboard F4 key state | int | 0: not pressed, 1: pressed |
| `virtual_keyboard_key_q` | Virtual keyboard Q key state | int | 0: not pressed, 1: pressed |
| `virtual_keyboard_key_w` | Virtual keyboard W key state | int | 0: not pressed, 1: pressed |
| `virtual_keyboard_key_e` | Virtual keyboard E key state | int | 0: not pressed, 1: pressed |
| `virtual_keyboard_key_a` | Virtual keyboard A key state | int | 0: not pressed, 1: pressed |
| `virtual_keyboard_key_s` | Virtual keyboard S key state | int | 0: not pressed, 1: pressed |
| `virtual_keyboard_key_d` | Virtual keyboard D key state | int | 0: not pressed, 1: pressed |

#### Virtual Mouse

| Key | Description | Type | Details |
|---|---|---|---|
| `virtual_mouse_button_left` | Virtual mouse left button state | int | 0: not pressed, 1: pressed |
| `virtual_mouse_button_right` | Virtual mouse right button state | int | 0: not pressed, 1: pressed |
| `virtual_mouse_button_middle` | Virtual mouse middle button state | int | 0: not pressed, 1: pressed |
| `virtual_mouse_axis` | Virtual mouse coordinate state | array(float, float) | Mouse coordinates in [x, y] format |

> ⚠️ The current config parser does not retain `peripheral/use_virtual_mouse`, so this peripheral cannot be enabled through the startup config in the current version; the fields remain in the protocol.

#### Virtual Teleoperation

| Key | Description | Type | Details |
|---|---|---|---|
| `virtual_teleoperation_head_pose` | Virtual teleoperation head pose | array(float, float, float) | Head pose [roll, pitch, yaw], unit: radians |
| `virtual_teleoperation_left_handle_pose` | Virtual teleoperation left handle pose | array(float, float, float, float, float, float, float) | Left handle pose [x, y, z, qw, qx, qy, qz] |
| `virtual_teleoperation_right_handle_pose` | Virtual teleoperation right handle pose | array(float, float, float, float, float, float, float) | Right handle pose [x, y, z, qw, qx, qy, qz] |
| `virtual_teleoperation_button_left` | Virtual teleoperation left handle button | int | 0: not pressed, 1: pressed |
| `virtual_teleoperation_button_right` | Virtual teleoperation right handle button | int | 0: not pressed, 1: pressed |

> ℹ️ Current M4L tasks do not read the virtual teleoperation peripheral; the teleoperation subprocess (`teleoperation.enable`) can write these fields.

#### Virtual User

| Key | Description | Type | Details |
|---|---|---|---|
| `virtual_user_upper_leg_length_left` | Left upper leg length | float | Unit: meters, default: 0.5 |
| `virtual_user_upper_leg_length_right` | Right upper leg length | float | Unit: meters, default: 0.5 |
| `virtual_user_lower_leg_length_left` | Left lower leg length | float | Unit: meters, default: 0.5 |
| `virtual_user_lower_leg_length_right` | Right lower leg length | float | Unit: meters, default: 0.5 |
| `virtual_user_upper_arm_length_left` | Left upper arm length | float | Unit: meters, default: 0.5 |
| `virtual_user_upper_arm_length_right` | Right upper arm length | float | Unit: meters, default: 0.5 |
| `virtual_user_lower_arm_length_left` | Left lower arm length | float | Unit: meters, default: 0.5 |
| `virtual_user_lower_arm_length_right` | Right lower arm length | float | Unit: meters, default: 0.5 |
| `virtual_user_knee_restriction_left` | Left knee joint restriction | float | Unit: radians, default: 0.0 |
| `virtual_user_knee_restriction_right` | Right knee joint restriction | float | Unit: radians, default: 0.0 |

#### Virtual Panel

| Key | Description | Type | Details |
|---|---|---|---|
| `virtual_panel_command_param_1` | Panel command parameter 1 | float | Panel command parameter 1; meaning defined by task |
| `virtual_panel_command_param_2` | Panel command parameter 2 | float | Panel command parameter 2; meaning defined by task |
| `virtual_panel_command_param_3` | Panel command parameter 3 | float | Panel command parameter 3; meaning defined by task |
| `virtual_panel_command_param_4` | Panel command parameter 4 | float | Panel command parameter 4; meaning defined by task |
| `virtual_panel_command_param_5` | Panel command parameter 5 | float | Panel command parameter 5; meaning defined by task |
| `virtual_panel_command_param_6` | Panel command parameter 6 | float | Panel command parameter 6; meaning defined by task |
| `virtual_panel_command_param_7` | Panel command parameter 7 | float | Panel command parameter 7; meaning defined by task |
| `virtual_panel_command_param_8` | Panel command parameter 8 | float | Panel command parameter 8; meaning defined by task |
| `virtual_panel_command_param_9` | Panel command parameter 9 | float | Panel command parameter 9; meaning defined by task |
| `virtual_panel_command_switch_1` | Panel command switch 1 | bool | 0: off, 1: on; meaning defined by task |
| `virtual_panel_command_switch_2` | Panel command switch 2 | bool | 0: off, 1: on; meaning defined by task |
| `virtual_panel_command_switch_3` | Panel command switch 3 | bool | 0: off, 1: on; meaning defined by task |
| `virtual_panel_command_switch_4` | Panel command switch 4 | bool | 0: off, 1: on; meaning defined by task |
| `virtual_panel_command_switch_5` | Panel command switch 5 | bool | 0: off, 1: on; meaning defined by task |
| `virtual_panel_command_picker_1` | Panel command picker 1 | int | Panel picker 1; meaning defined by task |
| `virtual_panel_command_picker_2` | Panel command picker 2 | int | Panel picker 2; meaning defined by task |
| `virtual_panel_command_picker_3` | Panel command picker 3 | int | Panel picker 3; meaning defined by task |
| `virtual_panel_command_start` | Panel command start flag | bool | 0: do not start, 1: start; meaning defined by task |
| `virtual_panel_command_stop` | Panel command stop flag | bool | 0: do not stop, 1: stop; meaning defined by task |
| `virtual_panel_command_pause` | Panel command pause flag | bool | 0: do not pause, 1: pause; meaning defined by task |

> ℹ️ Numeric fields start at 0.0, except `virtual_panel_command_param_8`, which starts at -1.0 (unset sentinel); panel fields are also latched, and omitted fields do not clear them.

### rehab/client Interface Protocol (Command Information)

> ℹ️ **This interface is not yet open.** The `rehab/client` command channel is not implemented in the current version. Do not send commands to this topic.

---

## Flag Latching and Clearing

Protection flags are latched: once triggered they stay set, and task exit does not clear them. To release a latch, write the matching `clear_flag_*` on `robot/client`; writing 1 requests the clear, and the server resets the request bit to 0 after handling it. Thresholds and protection actions for velocity, position, and actuator timeout are described in [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection); task-level torque limits are documented on each task page.

| Flag | Set condition | Clear field | Clear precondition |
|---|---|---|---|
| `flag_robot_over_load` | Overload protection triggered | `clear_flag_robot_over_load` | — |
| `flag_robot_torque_protection` | Task-level torque protection: limit exceeded continuously for 0.1 s | `clear_flag_robot_torque_protection` | — |
| `flag_robot_velocity_protection` | Velocity protection triggered | `clear_flag_robot_velocity_protection` | — |
| `flag_robot_position_protection` | Position protection triggered | `clear_flag_robot_position_protection` | — |
| `flag_robot_actuator_timeout` | Any actuator timing out continuously for 0.2 s triggers the same protection task as an emergency stop (high damping on M4LT2, `TASK_SERVO_OFF` on M4LT1/P1); the flag latches when only some actuators time out, while all actuators timing out at once for ≥ 1.0 s follows the e-stop / total power-loss path and does not latch | `clear_flag_robot_actuator_timeout` or the clear-fault task (TID 34) | Actuators have recovered; the clear is rejected while any actuator is still timing out |

Compatibility: as of `fourier-grx` v4.4.74, `flag_robot_torque_protection` is no longer cleared automatically on task exit, matching the other protection flags.

---

## Related Interfaces

- [Communication Interface](/fourier-grx-M4/docs/en/reference/communication): UDP link, auto-discovery, heartbeat and disconnect protection
- [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection): protection thresholds, trigger behavior, and clearing procedure
- [Task List](/fourier-grx-M4/docs/en/tasks): task TID and module MID mapping
- [Joint Trajectory Playback](/fourier-grx-M4/docs/en/tasks/trajectory_playback): trajectory playback fields in `robot_task_state_data`
- [Run Modes](/fourier-grx-M4/docs/en/reference/run_type): developer mode configuration
