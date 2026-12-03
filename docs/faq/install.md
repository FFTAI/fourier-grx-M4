---
layout: default
title: 安装问题
parent: 常见问题
nav_order: 6.2
---

# 安装问题

## 安装过程中断

**现象**：安装程序因意外或误操作退出。

**解决方案**：直接重新运行安装程序，旧有安装内容会自动清理。

## 固件更新提示 dpkg 前端锁被占用

**现象**：执行 `fourier-grx update` 后，安装包已下载并通过校验，但安装阶段报错并退出：

```text
dpkg: 错误: dpkg 前端锁 已被另一个 pid 为 7310 的进程加锁
错误：安装失败 / Error: Installation failed
```

其中 PID 仅为示例，实际数值可能不同。该错误表示 dpkg 前端锁正被另一个进程占用。

**解决方案**：

1. 保存其他工作，确认没有正在进行的系统更新或软件安装。
2. 执行 `sudo reboot` 重启系统。
3. 重启后重新登录，再次执行 `fourier-grx update`，选择刚才要安装的版本。

> 注意：不要手动删除 `/var/lib/dpkg/lock-frontend` 等 dpkg 锁文件，以免损坏软件包管理状态。

## 机型配置失败

**现象**：安装时提示输入数字配置机型，输入后报配置错误并退出。

**解决方案**：

1. 确认输入符合提示：机器人型号、副版本用**数字编号**，主版本与运行模式还可用 **A/B/C 字母**；不要输入选项名称文本
2. 重启安装程序后重新配置

## 下载固件无法解析域名

**现象**：在 LubanCAT 上执行 `wget` 等下载命令时，提示 `域名解析出现暂时性错误` 或 `无法解析主机地址`，无法访问外网。

**解决方案**：

1. 确认镜像烧录的是 [20260805_ubuntu-22.04-desktop-arm64-lubancat-4.img.xz](https://fourier-grx-1302548221.cos.ap-shanghai.myqcloud.com/grx/20260805_ubuntu-22.04-desktop-arm64-lubancat-4.img.xz)
2. 执行 `ifconfig`，确认 IP 地址为 `192.168.137.xxx` 网段
3. 尝试 `ping www.baidu.com`。如果 ping 不通，说明上位机没有成功共享网络给 LubanCAT，需要重启上位机的网络共享，具体配置步骤见 [网络连接与远程登录](/fourier-grx-M4/docs/usage/network_connection)
4. 如果仍无法解析，在 Windows 上位机连接 LubanCAT 的有线网卡上关闭 IPv6，操作方法见 [关闭 Windows 上位机有线网 IPv6](/fourier-grx-M4/docs/faq/network#关闭-windows-上位机有线网-ipv6)
5. 如果以上步骤仍无法访问，尝试整机重启
