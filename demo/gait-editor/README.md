# 步态轨迹编辑器（M4 / M4L）

一个纯前端的离线步态轨迹编辑与数据导出工具。它用单调三次插值（PCHIP）编辑各关节的相位曲线，提供腾空/落地双窗口侧视运动学动画，并导出 CSV / JSON 采样数据。

- **不连接真机，不发送网络请求，不依赖构建步骤。**
- 不引入外部 CDN、字体、图片或第三方库，所有脚本和样式均为本地文件。
- 直接打开 `index.html` 即可使用，支持通过 `file://` 本地打开。
- 支持亮色 / 暗色主题切换，动画和曲线编辑器会同步换色。
- 目标浏览器：现代 Chromium、Firefox、Safari。

## 打开方式

直接双击或在浏览器中打开本目录下的 `index.html`：

```text
demo/gait-editor/index.html
```

页面通过相对路径加载 `style.css`、`core.js`、`editor.js`、`animation.js`、`app.js`，因此请保持这些文件与 `index.html` 位于同一目录。无需启动本地服务器，也无需安装依赖。

## 界面与操作

初始状态为 **M4 / 前向行走 / 4 s / 循环开启 / 200 Hz / 大腿 0.5 m / 小腿 0.5 m / 1×**。

### 主题

- 右上角的主题按钮可在亮色和暗色之间切换。
- 偏好保存在 `localStorage` 的 `grx-theme` 键中，与文档站共用；刷新页面后保持上次选择。
- 侧视 Canvas 动画、曲线泳道、状态栏、输入控件和按钮都会同步换色。
- 未保存偏好时，首次加载按系统的 `prefers-color-scheme` 选择亮色或暗色。

### 模型与预设

- **机器人型号**：M4 或 M4L，两者都导出 4 个旋转关节（左/右髋、左/右膝）。
- **步态预设**：前向行走（forward，正常步态均值曲线）、谐波步态（harmonic）、DSP-HL 步态（dsp_hl）、原地踏步（mark_time）或站立（stand）。
- **大腿长度（m）/ 小腿长度（m）**：默认各为 0.5，范围各为 0.2–1.5。两段可独立设置；只影响侧视动画，不改变曲线、CSV 中的关节角或关节顺序。
- 面板底部会显示两段之和及各自长度，例如 `动画腿长 1.000 m（大腿 0.500 / 小腿 0.500）`。
- 切换型号会按“该型号 + 当前预设”新建一份默认状态，周期重置为 4 s、循环开启，播放暂停且相位归零；当前大腿/小腿长度会原样保留。
- 切换预设只替换曲线，保留当前周期时长、循环开关和两段腿长，播放暂停且相位归零。
- 型号切换和预设切换都会覆盖当前曲线编辑，建议先保存项目。

### 轨迹编辑

每个关节一条轨迹泳道：

- 拖动控制点：纵向调整关节值，横向调整相位。
- 纵轴默认自适应到参考带与当前曲线的范围（四周留 40% 余量），参考带会占据大部分泳道高度，纵向拖动精度也更高；点击卡片右上的 `纵轴自适应` 可切回完整关节行程，此时会显示关节限位虚线。
- 拖动受当前纵轴范围、关节上下限、`[0, 1]` 相位范围和相邻点最小相位间隔限制。
- 循环开启时拖动首点或末点，会同时设置两端为同一值，保证循环接缝连续。
- 双击空白区域添加控制点；双击控制点删除；每条曲线至少保留 2 个点。
- 曲线用 PCHIP 在 200 个相位位置绘制，端点之外按端点值保持。
- 编辑后立即更新校验状态和侧视动画；导出前会再次校验。

#### 正常步态参考带

- 每条泳道曲线背后的浅紫色区域是正常成人自由行走的 **均值 ± 1 SD** 参考带，用来对照轨迹形状，不是目标值，也不是 M4 / M4L 的推荐步态或关节限位。
- 数据重绘自 Perry & Burnfield (2010) 的正常步态图，按 2.5% 步态周期采样；髋、膝分别使用各自的数据，左腿取当前相位，右腿相位偏移 50%。
- 导出帧中髋关节屈曲为负、膝关节屈曲为正，参考带已按该符号换算；髋带因此位于零线下方。默认的前向行走曲线也由同一条均值曲线生成，相位 0 对应参考图的着地时刻，因此均值曲线位于参考带中央。
- 卡片右上角的 `参考带 ±1 SD` 按钮可显示 / 隐藏；开关只影响显示，不写入项目文件，也不影响导出。
- 泳道高度桌面为 190px（移动端 150px），配合自适应纵轴可看清参考带细节并提高拖动精度。
- 参考数据来源与注意事项见文档 [`docs/examples/gait_editor.md`](../../docs/examples/gait_editor.md#正常步态参考曲线)。

### 动画窗口

- **左侧 · 腾空行走**：根节点高度固定在 `z = 0`，地面固定在当前总腿长下方；当前关节曲线下脚可能离开地面，用于观察纯关节空间轨迹。
- **右侧 · 落地行走**：每帧根据左右脚相对髋部的最低点平移整个机器人，使最低脚接触地面；根节点高度随姿态变化，HUD 会显示 `根高 x.xxx m`。
- 两个窗口共享同一套曲线、相位、播放状态、大腿/小腿长度和亮/暗主题。
- 落地模式只做运动学根节点高度调整，不是动力学平衡、接触力或足端锁定模型；另一只脚仍可能悬空。

### 播放与时间

- **播放 / 暂停**：按钮或空格键。
- **重置**：按钮或 `R` 键；暂停播放、相位回到 0，不修改曲线。
- **播放速度**：0.25× / 0.5× / 1× / 2×。
- **周期时长**：0.1–60 s；输入会实时生效，失焦时把输入框归一到合法值。
- **循环播放**：开启后播放到相位 1 会回到 0；关闭后非循环播放到相位 1 自动停止。
- **当前时间**显示为 `当前秒数 / 周期秒数 · 相位百分比`，例如 `2.00 s / 4.00 s · 相位 50%`。
- 空格键在输入框、下拉框、文本域获得焦点时不会触发播放切换。

### 导出频率与采样

- **导出频率**：1–1000 Hz，默认 200 Hz。
- 频率只影响采样帧数、校验状态和导出文件，不改变曲线，也不改变动画的刷新帧率。
- 面板中的 `采样帧数` 会实时显示当前时长、循环开关和频率下的帧数。

### 状态与提示

- **绿色**：校验通过。
- **琥珀色**：校验通过但存在警告（目前主要是循环首尾值不一致）。
- **红色**：存在校验错误，此时禁止导出。
- 导出、保存项目、加载项目的结果会通过页面底部 toast 提示，不使用 `alert()`。

## 模型、关节与单位

M4 与 M4L 都只包含旋转关节。编辑器中的当前值、控制点提示和限位提示使用角度（°）；内部曲线、CSV 和 JSON 导出仍使用弧度（`rad`）。关节数组顺序就是 CSV 列顺序和 JSON `joints` 数组顺序（SDK 导出顺序）。

> 下表中的大腿/小腿是机型标称几何；动画实际长度由面板中的“大腿长度（m）”和“小腿长度（m）”分别控制，默认各 0.5 m。脚长保持机型标称值。

### M4

几何参数（m）：大腿 `0.30504`，小腿 `0.30147`，脚 `0.12`，髋部视觉宽度参数 `0.075`。

| key | SDK 关节名 | 中文名 | 类型 | 范围 |
| --- | --- | --- | --- | --- |
| `left_hip` | `left_hip_pitch_joint` | 左髋 | rotary / rad | −1.57 – 1.57 |
| `left_knee` | `left_knee_pitch_joint` | 左膝 | rotary / rad | −1.57 – 1.57 |
| `right_hip` | `right_hip_pitch_joint` | 右髋 | rotary / rad | −1.57 – 1.57 |
| `right_knee` | `right_knee_pitch_joint` | 右膝 | rotary / rad | −1.57 – 1.57 |

### M4L

几何参数（m）：大腿 `0.42911`，小腿 `0.54`，脚 `0.14`，髋部视觉宽度参数 `0.08`。

| key | SDK 关节名 | 中文名 | 类型 | 范围 |
| --- | --- | --- | --- | --- |
| `left_hip` | `left_hip_pitch_joint` | 左髋 | rotary / rad | −1.57 – 0.698 |
| `left_knee` | `left_knee_pitch_joint` | 左膝 | rotary / rad | 0 – 1.919 |
| `right_hip` | `right_hip_pitch_joint` | 右髋 | rotary / rad | −1.57 – 0.698 |
| `right_knee` | `right_knee_pitch_joint` | 右膝 | rotary / rad | 0 – 1.919 |

M4L 与 M4 导出相同的四个关节 key 和 SDK 关节名（`left_hip` / `left_knee` / `right_hip` / `right_knee`），但各关节的 `min` / `max` 限位按型号不同（见上表）。表中的几何值是机型标称值，动画腿长由面板设置决定。

### 预设

步态预设默认给每个关节 **15 个控制点**，方便拖动细调；站立预设保持 2 个平直控制点。

- **forward（前向行走）**：使用正常成人自由行走的均值曲线（Perry & Burnfield 2010，见 [`docs/examples/gait_editor.md`](../../docs/examples/gait_editor.md#正常步态参考曲线)），每 1/14 周期采样一个点。髋屈曲在导出帧中为负、膝屈曲为正，曲线已按该符号换算；相位 0 对应参考图的着地时刻；左腿取当前相位，右腿相位偏移 50%。它是编辑器默认预设，也是参考带的中心线。
- **harmonic（谐波步态）**：使用 `fourier-grx` 当前默认 Harmonic 步态 `M4_GAIT_X4_HARMONIC['m4_x4_land_2']`，在 15 个相位上采样得到左右髋 / 膝曲线；左右腿使用系数表中的独立曲线。M4L 也使用同一组髋 / 膝曲线。
- **dsp_hl（DSP-HL 步态）**：使用 `AlgorithmGaitGeneratorDSPHighLift` 按生产前向行走默认参数生成：步长 0.5 m、步速 0.5 m/s、`step_height` 0.10 m、髋后摆比例 `(1.0, 0.62)`、`dsp_ratio=0.2`、`dsp_com_ratio=0.8`、`swing_blend=0.3`、实际抬脚峰值 0.10 m、`lift_peak_phase=0.42`、`lift_shape=4.0`、大腿/小腿各 0.5 m。取一个完整左右周期（20 ms 采样，123 帧，约 2.47 s）在 15 个相位上采样；M4 和 M4L 共用这组曲线，周期时长仍由面板决定。
- **mark_time（原地踏步）**：使用 `AlgorithmGaitGeneratorVHIP.generate_mark_gait()` 生成一个完整左右周期，参数为 `step_height=0.1 m`、`walk_period=1.0 s`，并按机型使用对应腿长：M4 为大腿 `0.30504 m` / 小腿 `0.30147 m`，M4L 为大腿 `0.42911 m` / 小腿 `0.54 m`；同样采样为 15 个控制点，左右腿交替摆动。
- **stand（站立）**：所有关节保持默认值 0，膝关节为 0.05 rad。

> 15 点采样是对原始连续轨迹的可编辑近似。harmonic 预设按当前 `m4_x4_land_2` 检查，膝角峰值附近与 10 阶解析谐波的最大偏差约 2.4°，髋角约 0.6°；其余关节误差更小。forward 预设的 15 点 PCHIP 相对 2.5% 参考采样的最大偏差约 1.5°（膝）/ 0.6°（髋）。
>
> ℹ️ 这些曲线来自当前 `fourier-grx` 的算法数据/生成器，用于离线编辑和动画预览；它们不代表针对某位患者的临床处方。导出前请按机型、标定和实际关节限位核对。

## 坐标与符号约定

侧视运动学中：

- `x` 指向机器人前方，`z` 向上；**左右髋关节在侧视图中共用同一个髋部连接点**（`x = 0`），两条腿从该点分别绘制，动画中用单个髋关节标记表示。
- 腾空模式下髋部连接点固定在 `z = 0`，地面位于 `z = -(当前大腿 + 小腿长度)`；落地模式下地面固定在 `z = 0`，整个机器人上下平移，使最低脚接触地面。
- `geometry.legOffset` 仅用于骨盆的视觉宽度，不再把左右髋关节分开。
- **髋关节值为正时，大腿绕向下垂线向后摆（负 x 方向）**。
- **膝关节值为正时，小腿相对大腿向后屈曲**；小腿方向角为 `-(hip + knee)`。
- 脚掌从踝关节沿正 x 方向延伸 `geometry.foot`。
- M4 与 M4L 共用同一套髋/膝符号约定。

这些约定只用于可视化和姿态示意；真正控制真机前仍需按机器人 SDK 和实机标定确认符号与单位。

## 采样与导出

### 采样规则

设周期时长为 `duration`（秒），导出频率为 `f`（Hz），`round` 为四舍五入：

- **循环模式**：
  - 帧数 `N = max(2, round(duration × f))`
  - 相位 `phase = k / N`，时间 `time = k / f`（`k = 0 … N−1`）
  - 不包含重复的终点帧，`actualDuration = N / f`
- **非循环模式**：
  - 帧数 `N = max(2, round(duration × f) + 1)`
  - 相位 `phase = k / (N − 1)`，时间 `time = duration × k / (N − 1)`
  - 同时包含相位 0 与相位 1 的端点，`actualDuration = duration`

默认 `4 s × 200 Hz` 的循环导出为 800 帧，非循环导出为 801 帧。采样帧数超过 200000 会被视为校验错误并阻止导出。实际导出前会对每条曲线做 PCHIP 求值；CSV 中时间与关节值格式化为 6 位小数，JSON 中保留数值。

### CSV

文件名：`gait-<model>-<freq>hz.csv`，例如 `gait-m4-200hz.csv`。

- 表头：`time_s,<关节名 1>,<关节名 2>,...`，关节名使用 SDK 名称，顺序与模型关节顺序一致。
- 所有数值保留 6 位小数。
- 使用 `\n` 换行，无额外表头注释。
- CSV 只包含时间和关节角，不包含腿长；大腿/小腿长度只影响动画和 JSON 元数据。

示例（M4，截断）：

```csv
time_s,left_hip_pitch_joint,left_knee_pitch_joint,right_hip_pitch_joint,right_knee_pitch_joint
0.000000,-0.349394,0.226818,0.127438,0.378552
0.005000,-0.347743,0.228383,0.124986,0.386575
0.010000,-0.346083,0.229894,0.122532,0.394561
```

### JSON

文件名：`gait-<model>-<freq>hz.json`，例如 `gait-m4l-200hz.json`。

结构如下（`joints` 与 `samples` 示例已截断）：

```json
{
  "format": "fourier-grx-gait",
  "version": 1,
  "model": { "id": "m4l", "name": "M4L" },
  "frequency_hz": 200,
  "duration_s": 4,
  "actual_duration_s": 4,
  "loop": true,
  "sample_count": 800,
  "leg_length_m": 1.0,
  "leg_segments_m": {
    "thigh": 0.5,
    "shank": 0.5,
    "foot": 0.14
  },
  "units": { "rotary": "rad" },
  "joints": [
    {
      "key": "left_hip",
      "name": "left_hip_pitch_joint",
      "label": "左髋",
      "kind": "rotary",
      "unit": "rad",
      "min": -1.57,
      "max": 0.698
    }
  ],
  "samples": [
    {
      "time_s": 0,
      "phase": 0,
      "positions": { "left_hip": -0.349394, "left_knee": 0.226818 }
    }
  ]
}
```

说明：

- `joints` 与模型关节顺序一致；`positions` 的键是关节 `key`。
- `samples` 长度等于 `sample_count`。
- `duration_s` 是用户设置的周期，`actual_duration_s` 在循环模式下可能因取整与 `N / f` 略有差异。
- `leg_length_m` 是大腿/小腿之和；`leg_segments_m` 记录两段设置值和保持标称的脚长。它们不改变 `positions` 中的关节角。

导出成功时，toast 会显示实际帧数；校验失败时只在状态栏和 toast 中显示错误，不会生成文件。

## 与 fourier-grx 轨迹回放任务兼容

导出的 JSON 是 `fourier-grx-gait` v1 规范格式（`format: "fourier-grx-gait"`、`version: 1`），CSV 是只包含时间和关节值的简化导出。M4 与 M4L 都导出相同的四个旋转关节 key 和 SDK 关节名（左/右髋、左/右膝），但两者的关节限位（`min` / `max`）不同。编辑器中的 M4 型号用于离线编辑、导出和通用加载器读取；当前 `fourier-grx` 只提供 M4L 机器人实现。

> ⚠️ 轨迹回放任务位于 fourier-grx `m4-lfs` 分支：M4L 的 TID 4700（PD）、4701（PD + 速度前馈）、4702（助力 PD）、4703（助力 DT）和 4704（规划器，只预览参考轨迹、不驱动关节）；没有 M4 回放任务。推荐使用 `model.id` 为 `m4l` 的 JSON（`model.id` 为 `m4` 会被拒绝；缺少 `model` 的 JSON、CSV 和 NPZ 会被接受，但会记录一次型号元数据缺失警告）。M4L 文件可复制到 `~/fourier-grx/resource/m4l/trajectory/`。目录内可以放多个文件，先按格式优先级（JSON → NPZ → CSV）、再按文件名排序；任务运行中修改 `virtual_panel_command_picker_1`（0 开始）即可切换，不需要退出任务。上位机可从 `task/server` 的 `robot_task_state_data` 读取 `trajectory_playlist`（每项含 `index` / `file` / `suffix`）、`trajectory_playlist_count`、`trajectory_playlist_revision`、`trajectory_requested_index`、`trajectory_active_index`、`trajectory_active_file` 和 `trajectory_playback_error`。

### 通过 SFTP 部署到 M4L 控制器

推荐使用 SFTP 预置导出文件，控制进程不需要增加上传接口。目标目录为
`~/fourier-grx/resource/m4l/trajectory/`：

```text
sftp <user>@<controller>
cd fourier-grx/resource/m4l/trajectory
put gait-m4l-200hz.json 04-new-gait.json.part
rename 04-new-gait.json.part 04-new-gait.json
```

`.part` 不会进入播放列表；上传完成后再 `rename`，可避免任务读到未写完的文件。
任务在下一次激活或 picker 改成另一个有效索引时重新扫描目录；重复写相同 picker、
只重发同一 TID、停止后改 picker 都不会重扫。覆盖同名文件前应先切出轨迹任务，
不要覆盖当前 `trajectory_active_file`。

建议先用 4704 规划器预检：确认 `trajectory_active_file` 正确、没有
`trajectory_playback_error`，并核对 `rehab.reference_joint_position_max/min`；
通过后再切 4700（或 4701–4703），从低倍速、空载开始。新增或删除文件会改变后续
索引，上位机应按文件名识别轨迹。详细步骤见[文档站的部署说明](../../docs/examples/gait_editor.md)。

- **M4 JSON 的用途**：M4 JSON 可以被通用加载器 `fourier_grx.tool.fi_trajectory.load_trajectory` 读取（加载器允许 `model.id` 为 `m4`，并按文件中的 `joints[].min/max` 校验样本），但当前 M4L 回放任务不接受它；不要把它当作现有回放任务的输入。
- **CSV 的型号歧义**：CSV 不包含 `model`、`loop`、`kind` 等元数据。M4 与 M4L CSV 的列名和四个关节列完全相同，任务无法区分二者，会把 M4 CSV 当作 M4L 轨迹按 M4L 限位回放。需要明确型号或循环播放时请使用 JSON，不要把 M4 CSV 放进 M4L 轨迹目录。
- **助力模式**：4702 用 `virtual_panel_command_param_3`（0 为 buttery 档、1 为 soft 档）插值 PD 增益，在任务激活、同一 TID 重启或切换步态时生效；4703 用同一参数把回放速度缩放到 0.5–1.0×，`virtual_panel_command_switch_2` 开启基于髋力矩与 Pinocchio 重力的自动助力（开启时 `param_3` 不覆盖自动比例），PD 固定为 medium 档。
- **前馈限制**：4701 的速度前馈只在 T2 的 FSA v3 生效；P1/T1 的 FSA v2 fast 帧没有速度字段，前馈会被丢弃。
- **只控制四个旋转关节**：四个任务都不驱动 M4L 的直线关节（腿长调节），直线关节保持上一任务留下的状态，切换前请确认处于安全位置。停止是本次激活的终态：释放 `virtual_panel_command_stop` 后仍保持当前位置，期间改 picker 不会重新开始；继续或换步态需重新下发同一 TID 或切出后重新进入任务。
- **规划器 4704**：使用同一轨迹目录与 picker，`param_1` 控制回放速度、`param_2` 控制进入轨迹的过渡时长；只通过 `dynalink_rehab.reference_joint_position/velocity`、`reference_joint_position_max/min` 和 `motion_ratio` 上报参考轨迹，不使能执行器、不写关节目标，也不执行跟踪误差中止和任务级力矩保护。
- **关节集合**：两个型号都只导出四个旋转关节；JSON 的 `units` 为 `{ "rotary": "rad" }`，CSV 为 `time_s + 4 个关节列`。JSON 仍保留 `leg_length_m` / `leg_segments_m` 作为动画元数据。
- **循环**：JSON 中 `loop: true` 时任务循环播放，直到手动停止；CSV 不携带循环信息，按单次播放处理。
- **关节字段**：`joints[].kind` 对读取方是可选的；本编辑器导出的 v1 文件中每个关节都带 `kind: "rotary"` 和 `unit: "rad"`。`joints[].name` 是 SDK 关节名，`samples[].positions` 的键是 `joints[].key`，两者不要混用。
- **版本演进**：`version: 1` 内只新增可选字段，读取方应忽略未知字段；删除字段、改变字段含义或关节顺序语义时必须提升 `version`。

## 校验规则

导出前调用核心校验，错误会阻止导出：

- 模型缺失或未知。
- 缺少某关节曲线，或曲线控制点少于 2 个。
- 控制点相位或数值不是有限数。
- 相位不在 `[0, 1]`，或未按相位升序排列。
- 关节值超出该关节的 `[min, max]`。
- 周期时长或导出频率无效。
- 采样帧数超过 200000。

警告不会阻止导出：

- 循环开启时，某条曲线首尾值相差超过 `1e-6`，提示循环接缝不连续。

状态栏会同时显示“采样 N 帧”，颜色和文案随错误/警告/通过状态变化。

## 项目保存与加载

### 保存

点击“保存项目”会下载：

```text
gait-project-<model>.json
```

内容结构：

```json
{
  "format": "fourier-grx-gait-project",
  "version": 1,
  "state": {
    "model": "m4",
    "preset": "forward",
    "duration": 4,
    "loop": true,
    "thighLength": 0.5,
    "shankLength": 0.5,
    "curves": {
      "left_hip": [{ "p": 0, "v": -0.349394 }, { "p": 1, "v": -0.349394 }]
    }
  }
}
```

项目文件保存曲线、型号、预设、周期时长、循环开关和大腿/小腿长度；**不保存导出频率**。

### 加载

点击“载入项目”选择项目 JSON。加载器会：

- 校验 `format` 为 `fourier-grx-gait-project`、`version` 为 1。
- 要求型号存在，且该型号的每个关节都有至少 2 个有效控制点。
- 将相位限制到 `[0, 1]`，关节值限制到关节范围，时长限制到 `0.1–60 s`，大腿/小腿长度各限制到 `0.2–1.5 m`。
- 按相位排序；相位重复的点会合并并保留后一个；合并后不足 2 点的曲线会被拒绝。
- 非法或缺失的预设回退到 `forward`；缺失的 `loop` 回退为 `true`。
- 缺失的 `thighLength` / `shankLength` 使用默认值 `0.5 m`。
- 不属于当前型号关节的额外曲线会被忽略，不会导入或迁移。
- 加载成功后暂停播放、相位归零，并同步型号、预设、时长、循环开关和两段腿长。

加载失败只显示 toast，不修改当前编辑内容。加载会覆盖当前状态，建议先保存。

## 文件结构

```text
demo/gait-editor/
├── index.html     页面结构与脚本加载顺序
├── style.css      深色主题与响应式布局
├── core.js        window.GaitCore：模型、预设、PCHIP、采样、CSV/JSON、校验、姿态
├── editor.js      window.GaitEditor：SVG 轨迹泳道与可拖拽控制点
├── animation.js   window.GaitAnimation：Canvas 双模式侧视步态动画（腾空/落地）
├── app.js         window.GaitApp：界面编排、播放、导出、项目保存/加载
└── README.md
```

脚本必须按 `core.js` → `editor.js` → `animation.js` → `app.js` 的顺序加载，且不使用 ES Module，以便通过 `file://` 直接运行。核心和界面之间只通过全局对象 `GaitCore`、`GaitEditor`、`GaitAnimation` 和 `GaitApp` 协作，没有网络请求。

## 如何新增模型或预设

### 新增模型

在 `core.js` 的 `MODELS` 中加入一项。每个关节需要 `key`、`name`（SDK 关节名）、`label`、`group`（`left` / `right`）、`kind`（目前为 `rotary`）、`unit`（`rad`）、`min`、`max`、`color`、`defaultValue`：

```js
MODELS.my_robot = {
  id: "my_robot",
  name: "My Robot",
  geometry: { thigh: 0.4, shank: 0.4, foot: 0.12, legOffset: 0.08 },
  joints: [
    {
      key: "left_hip",
      name: "left_hip_pitch_joint",
      label: "左髋",
      group: "left",
      kind: "rotary",
      unit: "rad",
      min: -1.57,
      max: 1.57,
      color: "#5b8cff",
      defaultValue: 0
    }
    // ...
  ]
};
```

- `GaitCore.modelList()` 会自动列出新模型，页面下拉框会自动填充。
- `forward` / `mark_time` / `stand` 预设会遍历模型关节生成曲线；未被专门命名的关节使用 `defaultValue` 的平直曲线，站立预设中名称以 `knee` 结尾的关节使用 0.05 rad。
- 侧视姿态只识别 `left_hip`、`left_knee`、`right_hip`、`right_knee` 四个旋转关节 key；新增其他关节时需要同步扩展 `computePose`（以及动画的绘制逻辑）。
- `geometry.legOffset` 只参与骨盆的视觉宽度，侧视动画中左右髋关节始终共用同一个连接点。
- 关节颜色会用于编辑器泳道和动画；亮色主题下编辑器会使用对应的深色变体。

### 新增预设

1. 在 `core.js` 的 `presetList()` 中加一项：`{ id: "my_preset", name: "我的预设" }`。
2. 在 `createState(modelId, presetId)` 中为该预设生成 `curves`，返回完整的状态对象。
3. 在 `forwardCurves` / `markTimeCurves` / `standCurves` 之外新增曲线生成函数（可复用 `curveFromValues`、`flatCurve`）。

页面预设下拉框由 `GaitCore.presetList()` 自动填充，切换逻辑会自动保留当前时长、循环开关和两段腿长。

## 限制与说明

- **不连接真机**：本工具不会读取或下发机器人状态，也不调用 SDK；动画和导出数据仅用于离线设计与核对。
- 动画是二维矢状面运动学示意，不包含动力学、接触力、平衡、碰撞、关节耦合或真实控制器行为，不能替代实机测试。
- 落地模式通过平移根节点让最低脚贴地，不锁定支撑脚水平位置，也不保证另一只脚不穿地或整机平衡；它用于对比关节轨迹，不是步态控制器。
- 曲线使用单调三次（PCHIP）插值，不能切换为线性/样条等其他插值方式；端点外按端点值保持。
- 关节值受模型上下限约束；曲线独立编辑，不提供逆运动学或足端轨迹到关节角的自动求解。
- 导出频率只影响采样与文件，不影响动画的 `requestAnimationFrame` 刷新率。
- 大腿/小腿长度只影响侧视动画和 JSON 元数据，不改变关节曲线、CSV 或 `positions` 中的关节角。
- 动画躯干比例固定为机型标称值；分别改变大腿或小腿会改变腿身比例，并自动缩放画布以适配。
- 脚长保持机型标称值，不随大腿/小腿长度缩放。
- 主题偏好只保存在浏览器 `localStorage`，不写入导出的数据或工程文件。
- 没有撤销/重做功能；型号切换、预设切换和项目加载都会直接覆盖当前曲线，请及时保存项目。
- 项目格式版本为 1；版本不匹配、格式字段错误或曲线结构不完整的文件会被拒绝。
- 200000 帧的校验上限在当前界面允许的 60 s × 1000 Hz 范围内通常不会触发，但核心仍会阻止超限导出。
- 页面所有资源均为本地文件；如果移动 `index.html` 或拆分目录，请同步保留脚本和样式文件的相对路径。
