---
layout: default
title: Fourier-M4 固件
parent: 固件发布
nav_order: 2
has_toc: true
---

# Fourier-M4 固件

> ⚠️ **已废弃**：`fourier-m4` 是 `fourier-grx` 的前置版本程序（简称「旧版」），已停止积极维护，2.0.6 与 2.0.5 均不再提供支持。设备若支持新版 `fourier-grx`，建议改用 `fourier-grx`：首次安装参见 [固件安装](/fourier-grx-M4/docs/quickstart/firmware_install)，升级版本参见 [固件更新](/fourier-grx-M4/docs/quickstart/firmware_update)。

本页按时间倒序列出 `fourier-m4` 的历史发布。每条记录依次给出发布日期与发布性质、用户可见变化、安装与兼容性，以及发布包下载链接；条目内容以当时发布记录为准，仅统一呈现格式，构建元数据（sha256、提交号、分支、测试数）不在本页维护。

* TOC
{:toc}

## 版本列表

| 发布日期 | 版本 | 下载 | 更新内容 | 支持状态 |
|----------|------|------|----------|----------|
| 2025-07-22 | 2.0.6 | [⬇ 下载](https://fourier-m4-1302548221.cos.ap-shanghai.myqcloud.com/fourier-m4-2.0.6.deb) | [详情](#206) | ❌ 已停止 |
| 2025-06-09 | 2.0.5 | [⬇ 下载](https://fourier-m4-1302548221.cos.ap-shanghai.myqcloud.com/fourier-m4-2.0.5.deb) | [详情](#205) | ❌ 已停止 |

## 安装方法

```bash
# 安装 fourier-m4-xxx.deb 文件，安装完后系统中会提供 fourier-m4 程序工具
sudo dpkg -i fourier-m4-xxx.deb  # xxx 为具体版本号

# 安装 fourier-m4 完整内容
fourier-m4 install
```

### 支持型号

| 机器人型号 | 机器人版本 | 适配的机器人型号                                       |
|-------|-------|------------------------------------------------|
| M4L   | V2    | M4 8电机版本 傅利叶智能自研执行器V1版本，使用 RK3399 嵌入式板卡        |
| M4L   | V3    | M4 8电机版本 傅利叶智能自研执行器V1版本，使用 RK3588 嵌入式板卡（鲁班猫板卡） |

---

## 更新内容

### 2.0.6

> 📅 2025-07-22 &nbsp;·&nbsp; 发布性质：**历史版本（已停止支持）**

**用户可见变化**

- 🐛 **修复**：站立状态下放下设备无法触发力量保护的问题
- 🔧 **修改**：M4LV3 控制周期由 `0.03s` 修正为 `0.025s`（提速约 1/6），踏步速度相应提升；稳定性风险待进一步验证

⚠️ **已知限制**

- 行走过程中无力量保护（历史版本未实现，需求尚未确认）
- 位置保护在向后运动时无法触发（问题难以修复，出现频率待确认）

**安装 / 兼容性**：执行 `sudo dpkg -i fourier-m4-2.0.6.deb` 后运行 `fourier-m4 install`（见[安装方法](#安装方法)）；支持 M4L V2（RK3399）与 M4L V3（RK3588，鲁班猫板卡），均为 M4 8 电机版本、傅利叶智能自研执行器 V1 版本。

**发布包**：[⬇ 下载 fourier-m4-2.0.6.deb](https://fourier-m4-1302548221.cos.ap-shanghai.myqcloud.com/fourier-m4-2.0.6.deb)

---

### 2.0.5

> 📅 2025-06-09 &nbsp;·&nbsp; 发布性质：**历史版本（已停止支持）**

**用户可见变化**

- 🐛 **修复**：原地踏步助力模式下容易误触发助力运动的问题

**安装 / 兼容性**：执行 `sudo dpkg -i fourier-m4-2.0.5.deb` 后运行 `fourier-m4 install`（见[安装方法](#安装方法)）；支持 M4L V2（RK3399）与 M4L V3（RK3588，鲁班猫板卡），均为 M4 8 电机版本、傅利叶智能自研执行器 V1 版本。

**发布包**：[⬇ 下载 fourier-m4-2.0.5.deb](https://fourier-m4-1302548221.cos.ap-shanghai.myqcloud.com/fourier-m4-2.0.5.deb)
