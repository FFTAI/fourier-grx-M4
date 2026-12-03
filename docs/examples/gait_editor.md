---
layout: default
title: 步态轨迹编辑器
parent: 示例代码
nav_order: 2.4
has_toc: false
---

# 步态轨迹编辑器

一个纯前端的离线步态轨迹编辑工具，用于手动拖动关节曲线、预览外骨骼步态动画，并按指定频率导出关节角度数据。

[打开步态轨迹编辑器](/fourier-grx-M4/demo/gait-editor/){: .btn .btn-purple}

## 功能

- 支持 M4 和 M4L，两者都导出四个旋转关节（左/右髋、左/右膝）。
- 拖动控制点编辑各关节轨迹，双击空白处添加点，双击控制点删除。
- 双窗口二维侧视动画：左侧腾空行走（根节点高度固定），右侧落地行走（根节点随最低脚自适应）；左右髋关节共用同一个髋部连接点。
- 可分别设置动画大腿/小腿长度（默认各 0.5 m，范围各 0.2–1.5 m），只影响动画和 JSON 元数据。
- 播放 / 暂停、循环、速度调节和相位拖动。
- 预设包括前向行走（正常步态均值曲线）、谐波步态（M4 Harmonic 轨迹）、DSP-HL 步态（DSP 高抬腿）、原地踏步和站立；除站立外默认每个关节 15 个控制点，站立为 2 个。
- 编辑器中的关节当前值、控制点提示和限位提示使用角度（°）；内部曲线与 CSV / JSON 导出仍使用弧度（`rad`）。
- 轨迹泳道背景提供正常步态“均值 ± 1 SD”浅紫参考带，可对照拖动轨迹，也可用卡片右上角的按钮显示 / 隐藏。
- 纵轴默认自适应到参考带与曲线范围，参考带占据大部分泳道高度；可切换回完整关节行程查看限位。泳道高度桌面 190px、移动端 150px。
- 按 1–1000 Hz 导出 CSV 或 JSON，默认 200 Hz；所有关节均为旋转关节，导出单位为 `rad`。
- 支持保存 / 载入编辑器工程文件（含大腿/小腿长度），以及亮色 / 暗色主题切换。

## 使用说明

页面直接在浏览器中运行，不需要安装 `fourier_grx` SDK，也不需要连接机器人。建议使用较新的 Chrome、Edge、Firefox 或 Safari。

- 在线地址：`https://fftai.github.io/fourier-grx-M4/demo/gait-editor/`
- 本地源码：`demo/gait-editor/`
- 本地打开方式：直接打开 `demo/gait-editor/index.html`，或在本仓库根目录执行 `python3 -m http.server` 后访问对应路径。

## 正常步态参考曲线

步态编辑器控制左右髋、左右膝四个旋转关节。下面两张图给出正常成人自由行走时，髋、膝关节在矢状面内的角度变化（均值 ± 1 标准差），可作为拖动控制点、检查轨迹形状时的参考。横轴为 0–100% 步态周期，约 0–62% 为站立相（Stance），62–100% 为摆动相（Swing）；纵轴正值表示屈曲。图中细竖线为 Perry 步态分期的边界（2%、12%、31%、50%、62%、75%、87%）。

<div class="grx-gait-ref-grid">
  <figure class="grx-gait-ref">
    <img src="/fourier-grx-M4/assets/images/gait-editor/normal-hip-sagittal.png" alt="正常步态髋关节矢状面运动曲线（均值 ± 1 标准差）" loading="lazy" decoding="async">
    <figcaption><em>图 1：髋关节矢状面运动（大腿相对骨盆）。着地时约屈曲 30°，站立末期接近中立位，摆动中后期达到约 31° 屈曲。</em></figcaption>
  </figure>
  <figure class="grx-gait-ref">
    <img src="/fourier-grx-M4/assets/images/gait-editor/normal-knee-sagittal.png" alt="正常步态膝关节矢状面运动曲线（均值 ± 1 标准差）" loading="lazy" decoding="async">
    <figcaption><em>图 2：膝关节矢状面运动。着地时约屈曲 5°，承重反应期出现约 17° 的屈曲波，站立中期回落到约 10°，摆动初期达到约 60° 屈曲，终末摆动回到约 5°。</em></figcaption>
  </figure>
</div>

编辑器的每条轨迹泳道也内置了这两条参考带的浅紫色填充，直接叠加在当前编辑曲线背后：左腿取当前相位，右腿相位偏移 50%，因此同一条参考带会自动对应左右腿的交替步态。参考带按 2.5% 步态周期采样；导出帧中髋屈曲为负、膝屈曲为正，髋带已取反到零线下方，膝带保持屈曲为正。默认的“前向行走”预设就是由这两条均值曲线（深紫线）在 15 个相位上采样生成的，相位 0 对应参考图的着地时刻，因此均值曲线位于参考带中央。参考带只是形状参考，不会改变曲线或导出数据；卡片右上角的 `参考带 ±1 SD` 按钮只控制显示，不影响导出。

`DSP-HL 步态` 预设由 `AlgorithmGaitGeneratorDSPHighLift` 生成，使用生产前向行走默认参数：步长 0.5 m、步速 0.5 m/s、`step_height` 0.10 m、双支撑期占比 0.2、髋后摆比例 `(1.0, 0.62)`、实际抬脚峰值 0.10 m，大腿/小腿各 0.5 m。截取一个完整左右周期后采样为 15 个控制点；使用 URDF 关节符号（髋正值 = 后伸，膝正值 = 屈曲），M4 与 M4L 共用同一组曲线。

> **图片来源**：曲线按 Perry, J., & Burnfield, J. M. (2010). *Gait Analysis: Normal and Pathological Function* (2nd ed.). Slack Incorporated 中的正常步态数据重绘：膝关节为 Figure 5-2，髋关节为第 6 章 “Sagittal plane hip motion (thigh relative to pelvis)” 图。均值 ± 1 标准差；数据经 Fernando, M. E. (2017). *The gait features & plantar pressures of people with diabetic peripheral neuropathy & plantar foot ulcers* (PhD thesis, James Cook University) 附录图 3–4（pp. 272–273）数字化，DOI: [10.4225/28/5afa67f2b90fa](https://doi.org/10.4225/28/5afa67f2b90fa)。本页图为重绘示意图，不是原书扫描图。
>
> ⚠️ 参考曲线描述正常人体步行，不代表 M4/M4L 的关节限位或推荐步态。导出前仍需按 SDK 关节顺序、符号和机型限位核对。

## 与 fourier-grx 轨迹回放任务兼容

导出的 JSON 使用 `fourier-grx-gait` v1 规范格式，CSV 是只含时间和关节值的简化导出。M4 与 M4L 都导出相同的四个旋转关节 key 和 SDK 关节名（左/右髋、左/右膝），但两者的关节限位（`min` / `max`）不同。

> ⚠️ 轨迹回放任务位于 fourier-grx `m4-lfs` 分支：M4L 的 TID 4700（PD）、4701（PD + 速度前馈）、4702（助力 PD）、4703（助力 DT）和 4704（规划器，只预览参考轨迹、不驱动关节）；没有 M4 回放任务。推荐使用 `model.id` 为 `m4l` 的 JSON（`model.id` 为 `m4` 会被拒绝；缺少 `model` 的 JSON、CSV 和 NPZ 会被接受，但会记录一次型号元数据缺失警告）。M4L 文件可复制到 `~/fourier-grx/resource/m4l/trajectory/`。目录内可以放多个文件，先按格式优先级（JSON → NPZ → CSV）、再按文件名排序；任务运行中修改 `virtual_panel_command_picker_1`（0 开始）即可切换，不需要退出任务。上位机可从 `task/server` 的 `robot_task_state_data` 读取 `trajectory_playlist`（每项含 `index` / `file` / `suffix`）、`trajectory_playlist_count`、`trajectory_playlist_revision`、`trajectory_requested_index`、`trajectory_active_index`、`trajectory_active_file` 和 `trajectory_playback_error`。完整任务说明见[关节轨迹回放](/fourier-grx-M4/docs/tasks/trajectory_playback)。

### 通过 SFTP 部署到 M4L 控制器

推荐使用 SFTP 上传导出文件，控制进程不需要增加上传接口。目标目录为
`~/fourier-grx/resource/m4l/trajectory/`。控制器需开启 SSH/SFTP，上传账号应对该目录
有写权限，控制进程应有读权限：

```text
sftp <user>@<controller>
cd fourier-grx/resource/m4l/trajectory
put gait-m4l-200hz.json 04-new-gait.json.part
rename 04-new-gait.json.part 04-new-gait.json
```

先传成 `.part` 再改名，可以避免任务读到未写完的文件；`.part` 不会进入播放列表，
`rename` 是同一目录内的原子替换。文件名应唯一，建议使用 ASCII 和数字前缀控制排序。

上传后的生效与验证顺序：

1. 任务未激活时，下次进入 4700–4704 会重新扫描；任务运行中需改成另一个有效 picker
   才会重扫。重复写相同 picker、只重发同一 TID、停止后改 picker 都不会重扫。
2. 覆盖同名文件时先切到 IDLE 等其他任务，再替换并重新进入；不要覆盖当前
   `trajectory_active_file` 指向的文件。
3. 先按安全流程失能并保留支撑，激活 4704 预检：读取 `trajectory_playlist` 找到
   新文件索引并设置 picker，确认 `trajectory_active_file` 正确、没有
   `trajectory_playback_error`，并核对 `rehab.reference_joint_position_max/min`。
4. 预检通过后再切 4700（或 4701–4703），首次从低倍速、空载开始；出现异常立即
   `stop`，需要急停时切 `TASK_SERVO_OFF`。

新增或删除文件会改变后续索引，上位机应按文件名识别轨迹，并在每次重扫后重新读取
播放列表。完整目录规则见[关节轨迹回放](/fourier-grx-M4/docs/tasks/trajectory_playback)。

- M4 JSON 可以被通用加载器 `fourier_grx.tool.fi_trajectory.load_trajectory` 读取（加载器允许 `model.id` 为 `m4`），但不能用于当前 M4L 回放任务。
- CSV 不携带 `model`、`loop`、`kind` 等元数据。M4 与 M4L CSV 的列名完全相同，任务无法区分，会把 M4 CSV 当作 M4L 轨迹按 M4L 限位回放。需要型号或循环信息时请使用 JSON，不要把 M4 CSV 放进 M4L 轨迹目录。
- 助力模式：4702 用 `virtual_panel_command_param_3`（0 为 buttery 档、1 为 soft 档）插值 PD 增益，在任务激活、同一 TID 重启或切换步态时生效；4703 用同一参数把回放速度缩放到 0.5–1.0×，`virtual_panel_command_switch_2` 开启基于髋力矩与 Pinocchio 重力的自动助力（开启时 `param_3` 不覆盖自动比例），PD 固定为 medium 档。
- 4701 的速度前馈在 P1/T1 的 FSA v2 fast PD 帧中没有速度字段，会在协议层被丢弃；T2 的 FSA v3 PD 帧可携带 `v_radps`，但固件语义与实际效果待确认。
- 四个任务都不驱动 M4L 的直线关节（腿长调节），直线关节保持上一任务留下的状态，切换前请确认处于安全位置。停止是本次激活的终态：释放 `virtual_panel_command_stop` 后仍保持当前位置，期间改 picker 不会重新开始；继续或换步态需重新下发同一 TID 或切出后重新进入任务。
- 规划器 4704：使用同一轨迹目录与 picker，`param_1` 控制回放速度、`param_2` 控制进入轨迹的过渡时长；只通过 `dynalink_rehab.reference_joint_position/velocity`、`reference_joint_position_max/min` 和 `motion_ratio` 上报参考轨迹，不使能执行器、不写关节目标，也不执行跟踪误差中止和任务级力矩保护。
- 两个型号都只导出四个旋转关节：JSON 的 `units` 为 `{ "rotary": "rad" }`，CSV 为 `time_s + 4 个关节列`。JSON 保留 `leg_length_m` / `leg_segments_m` 作为动画元数据。
- JSON 的 `loop: true` 会循环播放到手动停止；CSV 不携带循环信息，按单次播放。
- `joints[].kind` 对读取方是可选的；v1 导出中每个关节都带 `kind: "rotary"` 和 `unit: "rad"`。`joints[].name` 是 SDK 关节名，`samples[].positions` 的键是 `joints[].key`。

完整字段、采样与校验说明见[步态编辑器 README](https://github.com/FFTAI/fourier-grx-M4/blob/main/demo/gait-editor/README.md)。

> ℹ️ 当前工具是离线轨迹设计工具，不会向真机下发指令。导出数据用于后续分析或导入流程，真正控制机器人前仍需按 SDK、机型配置和实机标定确认关节顺序、符号与限位。
