---
layout: default
title: 关节轨迹回放
parent: 任务描述
nav_order: 4.36
has_toc: true
---

# 关节轨迹回放

* TOC
{:toc}

本页说明关节轨迹回放任务（TID 4700–4704）的参数、接口与运行时行为，面向通过上位机或面板下发任务指令的开发者。任务从控制器本地目录读取步态编辑器导出的轨迹文件，4700–4703 按 PD 位置控制回放四个旋转关节，4704 只上报参考轨迹、不驱动关节。

## 任务信息

| 任务 | 任务值 (TID) | 控制方式 |
|---|---|---|
| 轨迹回放（PD） | **4700** | PD |
| 轨迹回放（PD + 速度前馈） | **4701** | PD + 速度前馈 |
| 轨迹回放（助力 PD） | **4702** | 助力（PD 模式） |
| 轨迹回放（助力 DT） | **4703** | 助力（dt 模式） |
| 轨迹回放（规划器） | **4704** | 规划预览 |

适用机型：M4L（P1 / T1 / T2）。

- 轨迹目录为 `~/fourier-grx/resource/m4l/trajectory/`，文件格式见[轨迹文件](#轨迹文件)。
- 轨迹只包含四个旋转关节 `[左髋, 左膝, 右髋, 右膝]`，角度单位为 rad，关节顺序与 URDF 帧一致（髋前屈为负）。
- 直线关节（腿长调节）不参与回放，不接收新的控制指令，保持上一任务留下的状态；进入任务前须确认其处于安全位置。
- 4701–4703 复用 4700 的轨迹文件与播放列表，差异在执行阶段；4704 为规划预览，差异见下文「规划器预览（4704）」。
- 轨迹文件的导出与预览见[步态轨迹编辑器](/fourier-grx-M4/docs/examples/gait_editor)，资源目录约定见[资源文件](/fourier-grx-M4/docs/reference/resource_file)。

> ⚠️ **注意**：回放轨迹来自外部文件，任务不会猜测或修正文件中的动作意图。首次使用、更换轨迹或更换患者前，应在设备空载、患者离机、关节活动空间无遮挡的条件下低倍速验证；确认轨迹方向、幅度与支撑方式后再用于训练。

## 任务参数

| 参数 | 类型 | 默认值 | 范围 | 说明 |
|---|---|---|---|---|
| `param_1` | `float` | 1.0 | 0.1–2.0 | 回放速度倍率。还会被轨迹安全速度上限限制，见[安全行为](#安全行为)。 |
| `param_2` | `float` | 2.0 s | 0.5–5.0 s | 从当前姿态进入轨迹起点的过渡时长。在任务激活、同一 TID 重启或切换步态时生效；过渡进行中修改不影响当前过渡。实际过渡时长可能因起点到轨迹首帧的距离较大而被延长，使五次多项式的峰值速度不超过关节保护速度的 80%。 |
| `param_3` | `float` | 0 | [0.0, 1.0] | 助力比例。仅 4702 / 4703 使用（PD 档位插值 / 速度缩放），4700 / 4701 / 4704 忽略。 |
| `param_9` | `float` | 未启用 | — | 任务级力矩保护阈值，需配合 `switch_1`；仅 4700–4703，4704 规划器不执行。阈值必须为有限且 > 0 的数值；0、负值或非有限值即使打开 `switch_1` 也不启用保护。 |
| `switch_1` | `bool` | 关 | true / false | 任务级力矩保护使能；仅 4700–4703。 |
| `switch_2` | `bool` | 关 | true / false | 助力 DT 自动调节开关；仅 4703，逻辑见[助力模式](#助力模式)。 |
| `picker_1` | `int` | 0 | 0 起 | 播放列表索引；运行中修改即切换，见[播放列表与切换](#播放列表与切换)。 |

### 轨迹文件

推荐直接使用步态轨迹编辑器导出的 `fourier-grx-gait` v1 JSON。CSV 和 NPZ 仍然支持，但只作为简化 / 内部格式。

| 格式 | 要求 | 循环 |
|---|---|---|
| JSON（推荐） | `format` 为 `fourier-grx-gait`、`version` 为 `1`；`model.id` 为 `m4l`（缺少 `model` 时接受并告警）；`joints` 必须恰好是四个旋转关节；`samples[].time_s` 严格递增，`positions` 以关节 `key` 索引，单位 rad | 由 `loop` 字段决定 |
| CSV | 表头有且只有一个 `time_s`（也兼容 `time` / `t` / `timestamp`）列，其余四列为四个旋转关节，名称或 `q0..q3` 顺序必须正确；无表头时按「时间 + 4 个关节列」解析并按 M4L 关节名处理 | 只播放一次 |
| NPZ | `time` (N,)、`position` (N, 4)，可选 `velocity` 和 `joint_names`；`position` 单位 rad | 只播放一次 |

关节顺序必须恰好是 `[left_hip_pitch_joint, left_knee_pitch_joint, right_hip_pitch_joint, right_knee_pitch_joint]` 或 `[q0, q1, q2, q3]`。其他关节数量、名称或顺序的文件会被拒绝。

JSON 的 `model.id` 为 `m4` 时会被本任务拒绝；缺少 `model` 的 JSON、CSV 和 NPZ 会被接受，但任务会记录一次型号元数据缺失警告。`loop: true` 时回放到轨迹末尾后回到起点继续播放，直到停止；`loop: false` 时播放一次后停在最后一帧。CSV / NPZ 没有循环字段，按单次播放处理。

> 轨迹目录、JSON 字段与 CSV / NPZ 示例的完整说明见[步态轨迹编辑器](/fourier-grx-M4/docs/examples/gait_editor)。目录内自带三条 M4L 参考轨迹（站立、40% 前向、标准前向），真机建议按 `01` → `02`（0.3–0.5×）→ `03`（0.2–0.3×）的顺序低倍速验证。

文件部署推荐使用 SFTP：先上传为 `*.part`，再在同一目录 `rename` 为正式文件名；`.part` 不进入播放列表。任务在下一次激活时，或任务运行中 picker 索引变化时重新扫描。完整上传、4704 预检和执行流程见[通过 SFTP 部署到 M4L 控制器](/fourier-grx-M4/docs/examples/gait_editor#通过-sftp-部署到-m4l-控制器)。

### 播放列表与切换

任务激活时，以及任务运行中 picker 索引变化时，重新扫描目录，按 JSON → NPZ → CSV、再按文件名排序生成播放列表。

- `virtual_panel_command_picker_1` 选择列表索引（从 0 开始）；运行中修改即切换，不需要退出任务。
- 运行中增删文件不会立即刷新播放列表；需切出 / 重新进入任务，或切换到另一个不同的索引触发重扫（越界索引也会重扫并上报错误；切回当前生效索引只取消待加载，不触发加载）。停止后修改 picker 不会触发重扫。
- 索引基于扫描时的目录排序；运行中增删文件会改变后续索引映射，建议在任务激活前整理好目录。
- picker 只选择当前文件，任务不会按目录顺序自动播放；连续换步态时由上位机逐次修改索引。
- 重复写入当前索引不会重启当前文件；重新开始同一文件需重新下发同一 TID，或切出后重新进入任务。

## 接口信息

### 指令接口

| 功能 | 接口 |
|---|---|
| 播放列表索引 | `grx.virtual_panel_command_picker_1` |
| 回放速度倍率 | `grx.virtual_panel_command_param_1` |
| 过渡时长 | `grx.virtual_panel_command_param_2` |
| 助力比例（4702 / 4703） | `grx.virtual_panel_command_param_3` |
| 自动助力开关（4703） | `grx.virtual_panel_command_switch_2` |
| 暂停 / 停止 | `grx.virtual_panel_command_pause` / `grx.virtual_panel_command_stop` |
| 任务级力矩保护（4700–4703） | `grx.virtual_panel_command_param_9` / `grx.virtual_panel_command_switch_1` |

### 状态接口

| 接口字段 | 说明 |
|---|---|
| `task.robot_task_state_data.trajectory_playlist` | 当前可选文件列表；每项含 `index` / `file` / `suffix`，`index` 即写入 `picker_1` 的值。 |
| `task.robot_task_state_data.trajectory_playlist_revision` | 目录快照 revision；每次重扫时按文件名、后缀、大小与 mtime 计算，任一变化后更新，可用于判断是否需要刷新 UI。 |
| `task.robot_task_state_data.trajectory_requested_index` | 上位机最近请求的索引，可能正在加载或加载失败。 |
| `task.robot_task_state_data.trajectory_active_index` / `trajectory_active_file` | 当前实际生效的步态；加载失败时保留上一条已生效步态。 |
| `task.robot_task_state_data.trajectory_playback_error` | 加载或运行错误；成功切换后该 key 被移除，停止或取消加载不会清除。 |
| `rehab.reference_joint_position` / `rehab.reference_joint_velocity` | 参考轨迹位置与速度。 |
| `rehab.reference_joint_position_max` / `rehab.reference_joint_position_min` | 参考轨迹包络，顺序为 `[左髋, 左膝, 右髋, 右膝]`。 |
| `rehab.motion_ratio` | 回放进度。 |

## 当前行为与限制

### 播放

任务激活后自动开始回放，不需要额外发送 `start`。在轨迹首次安装前或加载失败且尚无生效轨迹时，任务以进入后锁存的实测位置作为安全保持目标（测量值非有限时保留上一个有限目标）。

- 启动、同一 TID 重启或切换步态时，任务按 `param_2` 从当前实测姿态平滑过渡到轨迹起点；轨迹起点与当前姿态不一致时不会跳变。重复发送同一 TID 会从当前实测姿态重新过渡，不会跳回旧起点。
- 运行中修改 picker 后，任务在后台加载新文件；加载期间当前步态继续播放。加载成功后从当前姿态按 `param_2` 过渡到新轨迹。
- 选择无效或加载失败时，已有生效步态则继续播放并上报错误；尚无生效步态时保持锁存的安全位置；不会自动改播第 0 个文件。
- 4701 在 4700 的基础上注入参考速度前馈。P1 / T1 的 FSA v2 fast PD 帧没有速度字段，前馈在协议层被丢弃，不进入执行器；T2 的 FSA v3 PD 帧可携带 `v_radps`，固件语义与实际效果待确认。

### 暂停与停止

暂停和停止都是状态量，由 `grx.virtual_panel_command_pause` / `grx.virtual_panel_command_stop` 保持。

- 暂停保持为 `True` 时任务停住；释放后自动继续。
- 停止保持为 `True` 时任务结束。停止对本次激活是终态：释放停止后仍保持当前位置，期间修改 picker 不会重新开始播放。
- 需要继续或换步态时，重新下发同一 TID（从当前姿态重新过渡），或切出后重新进入任务。

### 助力模式

4702 / 4703 复用 4700 的轨迹文件、picker 切换、暂停 / 停止和保护逻辑，仅在执行阶段改变 PD 增益或回放速度。

- **4702 助力 PD**：`param_3=0` 使用 buttery 档（低刚度），`param_3=1` 使用 soft 档，中间值线性插值。增益只在任务激活、同一 TID 重启或切换步态时应用；回放过程中修改 `param_3` 不会立即改变增益，需要重新下发 TID 或切换任务。
- **4703 助力 DT**：回放速度 = `param_1 × (0.5 + 0.5 × param_3)`，即助力比例 0 时为请求速度的一半、1 时为请求速度；PD 固定使用 medium 档。`switch_2=true` 时，在回放段且对应髋参考速度为负、Pinocchio 重力项 > 0 时比较髋关节实测力矩与重力项，自动在 0–1 范围内微调助力比例（实测力矩超过重力项 + 2.0 Nm 时按 +1.0/s 增加，低于重力项时按 -0.5/s 减小；时间归一化，50 Hz 下等效每个控制周期 +0.02 / -0.01），从而改变下一周期的播放速度。自动调节开启期间 `param_3` 不再覆盖当前比例；关闭自动调节或重力模型不可用时，`param_3` 重新作为手动比例生效。

### 规划器预览（4704）

4704 复用本页的轨迹目录、播放列表、后台加载、文件校验与暂停 / 停止语义，差异如下：

- 激活时不使能执行器，也不向机器人关节写目标；执行器状态由进入任务前的任务决定。使用前按安全流程失能并保留支撑，激活 / 停用流程见[规划器](/fourier-grx-M4/docs/tasks/planner)。
- 模型照常按控制周期推进，`function_on_exit` 通过 `dynalink_rehab` 上报 `reference_joint_position` / `reference_joint_velocity`、`reference_joint_position_max` / `reference_joint_position_min` 和 `motion_ratio`；包络顺序为 `[左髋, 左膝, 右髋, 右膝]`。
- `param_1` 控制回放速度，`param_2` 控制从当前姿态进入轨迹起点的过渡时长；picker 切换和 `trajectory_*` 状态字段与 4700 相同。
- 不执行跟踪误差中止和任务级力矩保护；轨迹位置 / 速度 / 文件校验仍然生效，位置保护包络仍会按轨迹范围只扩不缩地并入。
- 不区分 PD / PD_FF / 助力模式，只预览文件本身的参考轨迹与时序；需要预览助力 DT 的速度变化时，可按 `param_1 × (0.5 + 0.5 × param_3)` 在上位机侧换算。

### 安全行为

- 文件校验：JSON 的 `model.id` 存在但不等于 `m4l`、关节数量 / 名称 / 顺序不符合四关节旋转布局、轨迹位置超出硬件限位、时间戳不单调或缺少对应关节列的文件会被拒绝，不会执行。
- 速度限幅：轨迹速度超过关节保护阈值的 80% 时，任务按比例降低可用回放速度（`param_1` 会被限幅）；只有安全速度低于 0.1× 时才拒绝该文件。
- 跟踪误差中止：4700–4703 的过渡段和回放段跟踪误差超过 0.30 rad 并持续 0.5 s，任务会中止并保持锁存位置；4704 不执行跟踪中止，只继续上报参考轨迹。
- 任务级力矩保护：4700–4703 可由 `switch_1` 启用、`param_9` 设阈值；4704 不执行。
- 底层保护：关节位置 / 速度 / 力矩保护仍由底层控制循环负责，轨迹文件不能绕过这些保护。

### 康复使用建议

- 本任务回放预先录制的关节轨迹，不生成实时步态；患者主动参与、支撑能力和疲劳状态不会改变轨迹本身。治疗师应持续观察患者代偿、支撑侧稳定性和主观感受。
- 首次使用、更换轨迹或更换患者时，从低倍速、短时长开始，确认轨迹幅度与患者关节活动范围匹配，再逐步提高倍速或延长训练时间。
- 出现疼痛、异常阻力、支撑侧不稳或跟踪误差中止时，应立即停止，排查轨迹文件、关节限位、机械阻力与患者状态，不要通过反复重启任务强行完成训练。
- 助力模式只改变 PD 增益或回放速度，不代表患者主动用力程度；训练记录中的 `assist_ratio` 不能作为患者主动参与度的临床指标。

训练流程、监护与停止标准见[治疗师使用指南](/fourier-grx-M4/docs/rehab/therapist_guide)。

## 失败与异常处理

| 情况 | 系统行为 | 恢复 |
|---|---|---|
| 文件校验失败 | 已有生效步态时继续播放当前步态，尚无生效步态时保持锁存的安全位置；记录 `trajectory_playback_error`，不执行该文件且不自动重试 | 修正文件后改 picker 索引重新加载，或切出后重新进入任务（重新激活）；重发同一 TID 不会重新加载文件 |
| 文件缺失或加载失败 | 已有生效步态时保留当前步态继续播放，尚无生效步态时保持锁存的安全位置；上报 `trajectory_playback_error`；不改播第 0 个文件 | 修正文件后改 picker 索引重新加载，或切出后重新进入任务（重新激活）；重发同一 TID 不会重新加载文件 |
| 跟踪误差中止（4700–4703） | 中止并保持锁存位置，上报 `trajectory_playback_error`；不自动重试 | 排查后改 picker 重新加载，或重新下发同一 TID 从当前姿态继续 |

## 相关任务

- [任务描述](/fourier-grx-M4/docs/tasks)：全部任务编号与分类。
- [规划器](/fourier-grx-M4/docs/tasks/planner)：4704 的规划预览与规划器任务表。
- [步态轨迹编辑器](/fourier-grx-M4/docs/examples/gait_editor)：轨迹导出、预览、JSON 字段与 SFTP 部署。
- [资源文件](/fourier-grx-M4/docs/reference/resource_file)：`trajectory/` 目录约定。
- [速度保护与位置保护](/fourier-grx-M4/docs/reference/protection)：保护阈值、锁存与清错。
- [治疗师使用指南](/fourier-grx-M4/docs/rehab/therapist_guide)：训练流程、监护与停止标准。
- [User 接口](/fourier-grx-M4/docs/reference/user#任务状态信息)：`robot_task_state_data` 与 `rehab` 字段。

> 兼容性：4700–4704 自 `fourier-grx` v4.4.96 起提供；版本历史见[更新日志](/fourier-grx-M4/docs/changelog)。
