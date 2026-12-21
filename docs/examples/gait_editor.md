---
layout: default
title: 步态轨迹编辑器
parent: 示例代码
nav_order: 2.4
has_toc: false
---

# 步态轨迹编辑器

本页说明离线步态轨迹编辑器的编辑、导出与部署流程，面向设计或核对步态轨迹的开发者。

[打开步态轨迹编辑器](/fourier-grx-M4/demo/gait-editor/){: .btn .btn-purple}

## 用途与打开方式

编辑器在浏览器中离线运行，用于拖动关节曲线、预览外骨骼步态动画，并按指定频率导出 CSV 或 JSON；使用它不需要安装 `fourier_grx` SDK。

- 在线地址：`https://fftai.github.io/fourier-grx-M4/demo/gait-editor/`
- 本地源码：`demo/gait-editor/`
- 本地打开：直接打开 `demo/gait-editor/index.html`，或在本仓库根目录执行 `python3 -m http.server` 后访问对应路径。
- 浏览器：较新的 Chrome、Edge、Firefox 或 Safari。

## 编辑与预览

| 项目 | 说明 |
|---|---|
| 机型与关节 | M4 或 M4L；两者都编辑并导出四个旋转关节：左/右髋、左/右膝。 |
| 轨迹编辑 | 拖动控制点调整关节值与相位；双击空白处添加点，双击控制点删除；每条曲线至少保留 2 个点，按单调三次（PCHIP）插值。 |
| 动画窗口 | 左右两个二维侧视窗口：左侧腾空行走（根节点高度固定），右侧落地行走（根节点随最低脚自适应）；左右髋共用同一髋部连接点。 |
| 动画腿长 | 大腿、小腿各 0.2–1.5 m（默认 0.5 m），可独立设置；只影响动画与 JSON 元数据（`leg_length_m` / `leg_segments_m`），不改变关节角。 |
| 播放与时间 | 播放 / 暂停、循环、0.25× / 0.5× / 1× / 2× 速度、相位拖动；周期 0.1–60 s。 |
| 预设 | 前向行走、谐波步态（M4 Harmonic 轨迹）、DSP-HL 步态（DSP 高抬腿）、原地踏步、站立；站立每个关节为 2 个控制点，其余预设每关节默认 15 个控制点。 |
| 单位 | 当前值、控制点提示和限位提示使用角度（°）；内部曲线与导出使用弧度（`rad`）。 |
| 参考带 | 每条泳道背景显示正常步态均值 ± 1 SD 浅紫参考带，卡片右上角按钮显示 / 隐藏。 |
| 纵轴 | 默认自适应参考带与曲线范围，参考带占据大部分泳道高度；可切回完整关节行程查看限位虚线。泳道高度桌面 190 px、移动端 150 px。 |
| 工程与主题 | 保存 / 载入工程文件（含大腿 / 小腿长度）；亮色 / 暗色主题切换。 |

## 导出

导出前执行页面校验：红色错误会阻止导出；琥珀色警告（循环首尾值不一致）不阻止导出。

| 项目 | 说明 |
|---|---|
| 格式 | JSON（`fourier-grx-gait` v1，规范格式）或 CSV（仅时间和关节值的简化导出）。 |
| 频率 | 1–1000 Hz，默认 200 Hz；只影响采样帧数与文件，不改变曲线或动画刷新。 |
| 关节与单位 | 固定四个旋转关节，顺序为左髋、左膝、右髋、右膝；JSON `units` 为 `{ "rotary": "rad" }`，CSV 为 `time_s` + 4 个关节列。 |
| 文件名 | `gait-<model>-<freq>hz.json` / `.csv`，例如 `gait-m4l-200hz.json`。 |
| `model.id` | M4 为 `m4`，M4L 为 `m4l`。M4L 回放任务接受 `model.id` 为 `m4l` 的 JSON、拒绝 `m4`；缺少 `model` 的 JSON、NPZ 与 CSV 会被接受，但记录一次型号元数据缺失警告。 |
| 限位 | `joints[]` 写入各关节 `min` / `max`：M4 四个关节均为 ±1.57 rad；M4L 髋为 −1.57–0.698 rad、膝为 0–1.919 rad。超出限位的曲线会被校验阻止导出。 |
| 循环 | JSON 的 `loop` 来自循环开关；CSV 不携带循环信息，按单次播放。 |
| 型号歧义 | CSV 不含 `model`、`loop` 等元数据，M4 与 M4L 列名相同；M4L 回放任务会把 M4 CSV 按 M4L 限位回放。不要把 M4 CSV 放入 M4L 轨迹目录；需要型号或循环信息时使用 JSON。 |

M4 JSON 可被通用加载器 `fourier_grx.tool.fi_trajectory.load_trajectory` 读取（允许 `model.id` 为 `m4`，并按文件中的 `joints[].min/max` 校验样本），但不能用于当前 M4L 回放任务。编辑器中的 M4 型号仅用于离线编辑、导出与通用加载器读取；当前 `fourier-grx` 只提供 M4L 机器人实现。

JSON 的 `joints[].name` 为 SDK 关节名，`samples[].positions` 的键为 `joints[].key`；v1 导出的每个关节都带 `kind: "rotary"` 与 `unit: "rad"`。

完整字段、采样与校验说明见[步态编辑器 README](https://github.com/FFTAI/fourier-grx-M4/blob/main/demo/gait-editor/README.md)。

## 部署到 M4L 控制器

M4L 轨迹回放任务（TID 4700–4704）位于 fourier-grx `m4-lfs` 分支，支持 M4L，没有 M4 回放任务。任务从控制器本地目录读取导出文件；任务参数、播放列表、助力模式与 4704 规划器见[关节轨迹回放](/fourier-grx-M4/docs/tasks/trajectory_playback)。

### 通过 SFTP 部署到 M4L 控制器

推荐使用 SFTP 上传导出文件，控制进程不需要增加上传接口。目标目录为 `~/fourier-grx/resource/m4l/trajectory/`；控制器需开启 SSH/SFTP，上传账号应对该目录有写权限，控制进程应有读权限：

```text
sftp <user>@<controller>
cd fourier-grx/resource/m4l/trajectory
put gait-m4l-200hz.json 04-new-gait.json.part
rename 04-new-gait.json.part 04-new-gait.json
```

先上传为 `.part` 再改名，可避免任务读到未写完的文件；`.part` 不会进入播放列表，`rename` 是同一目录内的原子替换。文件名应唯一，建议使用 ASCII 和数字前缀控制排序。

1. 重扫：任务未激活时，下次进入轨迹回放任务会重新扫描目录；任务运行中，切换到另一个有效 picker 索引会触发重扫。覆盖同名文件前先退出轨迹任务，不要覆盖当前 `trajectory_active_file` 指向的文件。
2. 4704 预检：先按安全流程失能、保留支撑，再激活 4704；读取 `trajectory_playlist` 找到新文件索引并设置 picker；确认 `trajectory_active_file` 正确、没有 `trajectory_playback_error`，并核对 `rehab.reference_joint_position_max/min`。

预检通过后执行 4700（或 4701–4703）；首次从低倍速、空载开始，出现异常立即 `stop`，需要急停时切 `TASK_SERVO_OFF`。

新增或删除文件会改变后续索引，上位机应按文件名识别轨迹，并在每次重扫后重新读取播放列表。完整目录规则与任务行为见[关节轨迹回放](/fourier-grx-M4/docs/tasks/trajectory_playback)。

## 正常步态参考曲线

下面两张图给出正常成人自由行走时，髋、膝关节在矢状面内的角度变化（均值 ± 1 标准差），可作为拖动控制点、检查轨迹形状时的参考。横轴为 0–100% 步态周期，约 0–62% 为站立相（Stance），62–100% 为摆动相（Swing）；纵轴正值表示屈曲。图中细竖线为 Perry 步态分期的边界（2%、12%、31%、50%、62%、75%、87%）。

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

`DSP-HL 步态` 预设由 `AlgorithmGaitGeneratorDSPHighLift` 生成，使用生产前向行走默认参数：步长 0.5 m、步速 0.5 m/s、`step_height` 0.10 m、双支撑期占比 0.2、髋后摆比例 `(1.0, 0.62)`、实际抬脚峰值 0.10 m，大腿/小腿各 0.5 m。截取一个完整左右周期；使用 URDF 关节符号（髋正值 = 后伸，膝正值 = 屈曲），M4 与 M4L 共用同一组曲线。

> **图片来源**：曲线按 Perry, J., & Burnfield, J. M. (2010). *Gait Analysis: Normal and Pathological Function* (2nd ed.). Slack Incorporated 中的正常步态数据重绘：膝关节为 Figure 5-2，髋关节为第 6 章 “Sagittal plane hip motion (thigh relative to pelvis)” 图。均值 ± 1 标准差；数据经 Fernando, M. E. (2017). *The gait features & plantar pressures of people with diabetic peripheral neuropathy & plantar foot ulcers* (PhD thesis, James Cook University) 附录图 3–4（pp. 272–273）数字化，DOI: [10.4225/28/5afa67f2b90fa](https://doi.org/10.4225/28/5afa67f2b90fa)。本页图为重绘示意图，不是原书扫描图。
>
> 这两张参考图及参考带数据来自第三方文献，不纳入本仓库的 CC BY-NC-SA 4.0 授权；授权与再分发限制见 [NOTICE.md](https://github.com/FFTAI/fourier-grx-M4/blob/main/NOTICE.md)。

## 限制

- 编辑器是纯前端离线工具，不连接真机、不调用 SDK、不访问后端接口；导出数据可用于离线分析、核对或导入流程。
- 动画是二维矢状面运动学示意，不含动力学、接触力、平衡、碰撞或真实控制器行为，不能替代实机测试。
- 参考曲线与导出数据不代表 M4/M4L 的关节限位或推荐步态；在实际控制前按 SDK 关节顺序、符号、机型限位与实机标定核对。
- 不支持撤销 / 重做；切换型号、预设或载入工程会覆盖当前曲线，操作前先保存工程。
