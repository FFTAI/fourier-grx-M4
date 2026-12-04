---
layout: default
title: 步态生成算法对比
parent: 任务描述
nav_order: 4.35
has_toc: true
---

# 步态生成算法对比

* TOC
{:toc}

## 用途与范围

本页比较 M4L（P1 / T1 / T2）SDK 当前提供的五类步态生成方案——VHIP、FHIP、DSP、高抬腿 DSP 与谐波系数，供选择运动任务、调整步态参数、开发上位机轨迹预览或阅读 `fourier-grx` 步态源码的开发者与临床技术人员使用。

本页是算法专题，不对应任务值（TID），也不注册模块，不能作为运动任务下发。生成器在任务启动前由任务类型或 `gait_generator_type` 确定。

- **输出**：左右髋 / 膝参考位置与速度；质心与足端轨迹（DSP / VHIP / FHIP / 高抬腿 DSP）；摆动相、支撑相标志（几何生成器）；单步周期、总帧数与起步 / 循环 / 收尾时间边界。
- **上报**：任务层输出 `rehab.reference_joint_position`、`rehab.reference_joint_velocity`、`rehab.reference_joint_position_max/min` 与 `rehab.step_frequency`。
- **参考值边界**：生成器不直接输出执行器电流；以上均为参考轨迹，实际关节位置、速度与力矩由执行器反馈单独测量，不能混用。

## 五种方案对比

| 方案 | 轨迹的主要来源 | 质心垂直轨迹 | 双支撑处理 | 足高控制方式 | 当前主要用途 |
|---|---|---|---|---|---|
| VHIP | LIPM + 参数化足端 + 在线逆运动学 | 由腿长到支撑点距离的几何关系计算 | 无独立 DSP 段 | 输入 `step_height` 直接生成足端曲线 | 原地踏步；开发者显式选择的前向配置 |
| FHIP | LIPM 水平运动 + 参数化垂直运动 + 在线逆运动学 | 二次抛物线 | 无独立 DSP 段 | 与 VHIP 相同 | 开发者可选的前向 / 踏步生成器 |
| DSP | SSP 的 LIPM + DSP 的 Hermite 转移 + 在线逆运动学 | SSP 几何高度，DSP 连续 Hermite 有效距离 | 显式分配 `T_dsp` | `step_height` + 平滑摆动脚速度剖面 | 被动前向行走及其膝限版本 |
| 高抬腿 DSP | 普通 DSP 输出后的二次补偿 | 继承 DSP | 继承 DSP | 正运动学评估后按实际离地目标二次逆解 | 需要更大摆动脚间隙的前向行走 |
| 谐波系数 | 预存 Fourier 系数直接重建关节曲线 | 不计算质心 | 隐含在参考曲线中，不能在线调比例 | 已固化在系数曲线中 | 固定形状、可调节奏的重复步态 |

## 方案细节

参数默认值与范围以对应任务页为准，本节只列生成器直接使用的输入。公式中 `S_g` 为内部步长，`v` 为步速，`h` 为基座高度，`ω=sqrt(g/h)`，`τ=t/T_step` 为归一化步内相位，`L_thigh`、`L_shank` 为大腿、小腿长度。

### VHIP

| 项 | 内容 |
|---|---|
| 输入 | 前向配置：步长 `S_g`、步速 `v`、大腿 / 小腿长度、基座高度 `h`（`param_6`）、抬脚高度 `h_lift`（`param_7` / `step_height`）。原地踏步：`param_1` 抬腿高度、`param_2` 步行周期，周期由输入直接给定，不由步长除以步速得到。 |
| 轨迹 | 水平方向为 LIPM，垂直高度由腿长与支撑点距离的几何关系确定，因此质心在步态中点较高、接近换腿边界时较低；摆动脚垂直轨迹为半余弦、水平轨迹默认线性推进，再经两连杆逆运动学得到髋 / 膝角。原地踏步固定质心水平位置与基座高度，不形成持续前进位移，摆动脚水平改为正弦往返。 |
| 限制 | 无独立双支撑段；足端与质心为简化几何模型，不代表实测人体质心或足端。 |

```text
# 前向配置
T_step = S_g / v
ω = sqrt(g / h)
x(t) = −(S_g/2)·cosh(ωt) + (x_dot0/ω)·sinh(ωt)
x_dot0 = (ω·S_g/2)·coth(ω·T_step/2)
z(x) = sqrt((L_thigh + L_shank)² − x²)

# 摆动脚
垂直：z = h_lift·(1 − cos(2πτ)) / 2
原地踏步水平：x = L_max·sin(πτ)
```

### FHIP

| 项 | 内容 |
|---|---|
| 输入 | 与 VHIP 相同的步长、步速、腿长、基座高度与抬脚高度输入；垂直轨迹由 `h_min`、`h_max` 参数化。通过 `gait_generator_type="fhip"` 选择前向或原地踏步生成器。 |
| 轨迹 | 水平方向沿用 LIPM；垂直方向为二次抛物线，端点回到 `h_min`、中点达到 `h_max`。`h_min` 由总腿长和内部步长近似计算，并附加小幅高度裕量。 |
| 限制 | “固定髋”不表示质心高度恒定；水平方向仍为 LIPM，与 VHIP 的差别只在垂直轨迹的构造方式，不是两套水平动力学模型。临床或上位机对比时，不应假设其垂直轨迹与默认 VHIP 任务一致。 |

```text
τ = t / T_step
z(τ) = h_min + 4·(h_max − h_min)·τ·(1 − τ)
```

### DSP

| 项 | 内容 |
|---|---|
| 输入 | 步长 `S_g`、步速 `v`、腿长、基座高度（`param_6`）、抬脚高度、双支撑占比 `r_dsp`（`param_8`，默认 0.2，范围 0.0–0.3）；`r_com`（内部 `dsp_com_ratio`，默认 0.8）控制 DSP 中段重心转移快慢，`swing_blend=0.3` 为摆动脚加减速比例。 |
| 轨迹 | 在 VHIP 类模型基础上，每步拆为单支撑期 SSP 与双支撑期 DSP。SSP 中摆动脚完成迈步，质心按 LIPM 从 `−a` 移到 `+a`，足端水平方向为平滑梯形速度剖面（离地、落地速度均为零），垂直方向为半余弦。DSP 中双脚保持落地位置，质心经三次 Hermite 样条从 `+a` 移到 `+a+d`，端点位置与速度同相邻 SSP 衔接。高度由腿长几何计算，有效距离及其斜率在 SSP / DSP 接缝处连续。 |
| 限制 | `r_dsp` 只改变参考模型中的时间分配，不等于实际人体双支撑比例已被识别，也不自动保证整机平衡。 |

```text
T_step = S_g / v
T_dsp = r_dsp·T_step
T_ssp = T_step − T_dsp
K = r_com·T_dsp·ω·coth(ω·T_ssp/2)
d = K·S_g / (2 + K)
a = (S_g − d) / 2
```

### 高抬腿 DSP

| 项 | 内容 |
|---|---|
| 输入 | 普通 DSP 的全部输入；补偿目标 `param_3` / `H_lift`（默认 0.10 m，范围 0.05–0.25 m），补偿前原始足端抬升 `param_7` / `step_height`；Beta 抬升窗由 `lift_shape=4.0`、`lift_peak_phase=0.42` 控制，`lift_shape=0` 退回 smootherstep；`lift_height_mode` 默认 `"actual"`（按实际高度反解），可设 `"peak"`（保留原始 IK 目标语义）；角加速度默认仅作诊断，可显式设置 `lift_acc_limit` 硬上限。 |
| 轨迹 | 在普通 DSP 输出之后增加一次几何处理：正运动学由当前髋膝角计算踝相对髋的位置，以两脚中较低者为地面参考，得到原轨迹的实际离地间隙；构造只抬不压的目标窗；保持摆动脚水平位置 `x` 不变、仅修改高度 `z`，重新求解摆动侧髋 / 膝角；髋膝角限制在机械行程内并做零相位平滑；重新差分速度并计算实际足高诊断值，再反解写入 IK 的原始目标，使实际高度达到目标。普通任务不修改支撑腿轨迹，膝受限版本对双腿保持共同膝角下限。 |
| 限制 | 接近直腿或关节行程边界时目标可能不可达，`H_lift` 不是实际足高保证值；TID 4135 仅增加执行阶段速度前馈，不改变上述生成过程。 |

```text
clearance = smooth_max(base_clearance, H_lift·w(s))    # w(s)：Beta 抬升窗
平滑：二项式核 0.10×T_step → 高斯 sigma = 0.08×T_step
反解：二分法，使平滑后稳态实际峰值进入 param_3 的 ±5 mm 容差
```

### 谐波系数

| 项 | 内容 |
|---|---|
| 输入 | `param_1` 髋幅度档（1–4）、`param_2` 伸膝限制档（1–4，对应膝伸直底线 0 / 5 / 10 / 15°）、`param_3` 步频档（1–6）；4 个髋幅度档 × 4 个伸膝限制档组成 16 组系数，曲线形状在启动前选定。 |
| 轨迹 | 预存 Fourier 系数按相位直接重建四个关节角，不经质心、足端或逆运动学；每个关节有独立系数，左右腿相位关系已包含在系数中，系数表在生成前已完成 URDF 符号、零位与弧度转换。步频档给出目标大步时间 `T_stride`，量化为整帧后按帧求相位、差分得速度；站立姿态与循环第 0 帧之间用三次 Hermite 过渡，循环窗包含完整左右周期，保证回跳相位连续；经髋 / 膝行程限幅后进入通用起步、循环、收尾与 PD 流程。 |
| 限制 | 步长、步速、腿长、基座高度、抬脚高度与双支撑占比不参与曲线生成；不按患者实时表现修改 Fourier 系数。 |

```text
q(φ) = a0 + Σ[k=1..K](a_k·cos(2πkφ) + b_k·sin(2πkφ))，K = 10，φ ∈ [0,1)
N = round(T_stride / Δt)，实际周期 = N·Δt
φ = (n mod N) / N
```

## 任务映射

各任务的面板参数、默认值与限幅见对应任务页，本节只列入口与 TID。

| 生成方案 | 对应任务或入口 |
|---|---|
| VHIP | [被动原地踏步](/fourier-grx-M4/docs/tasks/mark_time_passive)（4130）及其[助力 PD](/fourier-grx-M4/docs/tasks/mark_time_assist_adjust_pd) / [dt](/fourier-grx-M4/docs/tasks/mark_time_assist_adjust_dt)、[膝限](/fourier-grx-M4/docs/tasks/knee_restriction_mark_time_passive) 变体；前向控制模型也可显式选择 |
| FHIP | 开发者控制模型的 `gait_generator_type="fhip"`；无独立公开 TID |
| DSP | [被动前向行走](/fourier-grx-M4/docs/tasks/forward_walk_passive)（4129）、[助力前向行走（PD 模式）](/fourier-grx-M4/docs/tasks/forward_walk_assist_adjust_pd)（4116）、[助力前向行走（dt 模式）](/fourier-grx-M4/docs/tasks/forward_walk_assist_adjust_dt)（4118）及[对应膝限任务](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_passive)（4301 / 4303 / 4305） |
| 高抬腿 DSP | [被动前向行走 高抬腿](/fourier-grx-M4/docs/tasks/forward_walk_high_lift)（4134–4137）、[被动前向行走 高抬腿（膝受限）](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_high_lift)（4307–4309） |
| 谐波系数 | [被动前向行走 谐波拟合](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic)（4131）、[助力 PD](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_pd)（4132）、[助力 dt](/fourier-grx-M4/docs/tasks/rotary_joint_forward_walk_harmonic_assist_adjust_dt)（4133）、膝受限 [PD](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_harmonic_assist_adjust_pd)（4310）/ [dt](/fourier-grx-M4/docs/tasks/knee_restriction_forward_walk_harmonic_assist_adjust_dt)（4311） |
| 多方案预览 | [规划器](/fourier-grx-M4/docs/tasks/planner)（4401–4412、4501–4511） |

## 限制与适用边界

生成方案只决定参考轨迹。下列功能改变执行效果，但不改变所选方案；比较两个任务时不能只看“VHIP 还是 DSP”，还要同时确认 PD 档位、是否开启自动助力、是否启用力矩保护以及机型协议。

| 功能 | 作用位置 | 对参考轨迹的影响 | 对控制输出的影响 |
|---|---|---|---|
| 被动任务负载检测 | 循环段正机械功率积分 | 不改变几何或谐波曲线 | 前向阈值为 P1 50 J、T1 / T2 30 J，踏步阈值三机型均为 70 J；超过后 PD 向 hard 爬升 |
| PD 助力 | 启动阶段 Kp/Kd 插值（`param_4` 助力系数） | 不改变轨迹形状 | `Kp=100+100r`、`Kd=10+10r`；改变误差纠偏强度，关闭自动负载爬升 |
| dt 助力 | 循环段轨迹时钟（`param_4` 回放速度） | 不改变角度包络，实际周期约为 `T_base/v_play` | `v_play=0.5+0.5r`；PD 固定 medium；自动模式只改变后续播放速度 |
| 膝关节受限 | 生成前的共同参数（用户腿长、左右伸膝限制）与生成后的膝角裁剪 | `θ=max(θ_left,θ_right)` 用于双膝，并影响几何基座高度 | 不直接限制实测关节，也不作为独立机械限位 |
| 速度前馈 | 执行阶段 | 不改变基本曲线生成逻辑 | 协议帧是否携带速度字段取决于 FSA v2/v3；固件语义与实际效果待确认 |

训练方案的选择由工程参数与训练目标共同约束，并由医生 / 治疗师根据患者活动范围、负重能力、疲劳与疼痛反应确认；流程、监护与停止标准见[治疗师使用指南](/fourier-grx-M4/docs/rehab/therapist_guide)。下表是选择起点，不是固定处方。

| 训练或工程需求 | 优先方案 | 说明 |
|---|---|---|
| 明确调整双支撑期 | DSP | 时序含义清晰；比例不等于平衡保障，仍需外部支撑。 |
| 原地踏步或原地 PD / dt 助力 | VHIP | 参数直观，任务映射直接；PD 调刚度，dt 调节奏。 |
| 普通前向 PD / dt 助力 | DSP（默认） | 仍可显式选择其他生成器；PD 调刚度，dt 调节奏。 |
| 比较不同质心垂直模型 | FHIP 与 VHIP | 适合开发评估；启用前需空载验证。 |
| 普通 DSP 实际足部间隙不足 | 高抬腿 DSP | 直接补偿最终关节轨迹；从保守目标开始，观察实际间隙与支撑侧稳定性。 |
| 固定形状、可重复的关节曲线 | 谐波系数 | 便于跨次重复；不能按腿长或实时表现在线个性化。 |
| 左右膝伸展限制不同 | 对应膝限任务 + 所选生成器 | 当前取较大受限输入用于双腿，需确认另一侧可耐受。 |

- 先用[规划器](/fourier-grx-M4/docs/tasks/planner)或空载流程检查参考关节包络，再从保守参数与完整外部保护开始；预览通过不代表患者可以耐受。
- 不要把 `reference_joint_*` 当作患者实际步态，也不要把步频、双支撑占比或助力系数直接当作独立步行能力、主动肌力或疗效指标。
- 任何生成器都不识别疼痛、痉挛或跌倒风险；出现异常力矩、疼痛、抵抗、足部触碰、左右不稳定或疲劳时，应停止并重新评估。
- 更换生成方案时，应同时重新核对 PD 档位、力矩保护、速度前馈协议和机型差异，不能只复制上一方案的步态参数。

> 临床建议仅供专业人员参考，不替代医生 / 治疗师评估、产品说明书及医疗机构安全规范。

## 失败与异常处理

| 情况 | 系统行为 | 恢复方式 |
|---|---|---|
| 高抬腿目标 `param_3` 不可达（接近直腿或关节行程边界） | 轨迹在可达范围内生成，实际峰值低于目标 | 降低 `param_3` 或 `param_7`；膝限任务同时检查共同膝限 |
| 面板参数越界 | 由对应任务页的默认值、限幅或保持当前值规则处理 | 修正参数；轨迹参数在下次起步生效 |
| 运行中请求切换生成器 | 不支持；模块接口不提供生成器切换 | 停止任务，按目标生成器重新下发任务 |

## 相关页面

- [任务描述](/fourier-grx-M4/docs/tasks)：全部 TID、分类与版本兼容性。
- [训练任务的机型参数差异](/fourier-grx-M4/docs/hardware/task_parameters)：负载阈值、执行器协议与控制周期。
- [治疗师使用指南](/fourier-grx-M4/docs/rehab/therapist_guide)：训练流程、监护与停止标准。

## 实现原理

五类方案分为几何生成与谐波回放两条路线；高抬腿 DSP 在普通 DSP 输出后追加一次几何补偿：

```text
几何生成（VHIP / FHIP / DSP）
  参数输入 → 质心与足端轨迹 → 两连杆逆运动学 → URDF 坐标转换
  → 膝限 / 缩放 / 平滑 → 位置差分求速度 → 起步、循环、收尾状态机 → PD 控制

高抬腿 DSP
  普通 DSP 全部输出 → 正运动学评估实际足高 → 摆动相二次逆解
  → 零相位平滑 → 速度重算 → 通用执行状态机

谐波系数
  预存 Fourier 系数 → 按相位重建关节曲线 → 周期量化与起停拼接
  → 关节限幅 → 通用执行状态机
```

几何生成器共用二维两连杆逆运动学。若足端相对质心的位移为 `dx, dz`：

```text
d = sqrt(dx² + dz²)，限制在腿可达范围内
q_knee = π − acos((L_thigh² + L_shank² − d²) / (2·L_thigh·L_shank))
髋角由 atan2(dz, dx) 与另一组余弦定理共同求得
几何角 → URDF 方向 / 零位 / 弧度 → 参考速度
```

生成器之外的三层执行逻辑：

| 层 | 职责 |
|---|---|
| 播放状态机 | 启动前保持实测位置；启动后先进入步态首帧，再执行起步、循环与收尾；停止通常在循环边界处理。 |
| 反馈控制 | 位置目标经一阶平滑与行程限幅后交给 PD；助力、负载与前馈的作用点见[限制与适用边界](#限制与适用边界)。 |
| 安全与上报 | 力矩保护读取实测力矩，参考包络来自生成轨迹，跟踪误差为参考与实测之差；三者描述的对象不同。 |

对应源码位于 `fourier-grx` 仓库的 `src/fourier_grx/algorithm/m4l/`：

- `fi_algorithm_gait_generator_vhip.py`
- `fi_algorithm_gait_generator_fhip.py`
- `fi_algorithm_gait_generator_dsp.py`
- `fi_algorithm_gait_generator_dsp_high_lift.py`
- `fi_algorithm_gait_generator_harmonic.py`

> 兼容性：普通前向助力任务及其膝限版本自 `fourier-grx` v4.4.86 起默认使用 DSP，此前为 VHIP；版本历史见[更新日志](/fourier-grx-M4/docs/changelog)。
