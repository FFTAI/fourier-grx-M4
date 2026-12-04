---
layout: default
title: 常见问题
nav_order: 6
has_children: true
has_toc: true
---

# 常见问题解答（FAQ）

* TOC
{:toc}

本页按主题汇总常见问题，并链接到对应的处理页面。

## 问题分类导航

| 分类 | 问题 |
|------|------|
| 🔋 [硬件问题](/fourier-grx-M4/docs/faq/hardware) | [电池充不进去](/fourier-grx-M4/docs/faq/hardware#电池充电充不进去) |
| 📦 [安装问题](/fourier-grx-M4/docs/faq/install) | [安装中断](/fourier-grx-M4/docs/faq/install#安装过程中断) · [dpkg 前端锁被占用](/fourier-grx-M4/docs/faq/install#固件更新提示-dpkg-前端锁被占用) · [SSH 断开](/fourier-grx-M4/docs/faq/install#安装或更新时-ssh-突然断开) · [更新后仍运行旧版本](/fourier-grx-M4/docs/faq/install#更新显示成功但机器人仍运行旧版本) · [sudo 使用](/fourier-grx-M4/docs/faq/install#避免使用-sudo-运行-fourier-grx-管理命令) · [机型配置失败](/fourier-grx-M4/docs/faq/install#机型配置失败) · [无法解析域名](/fourier-grx-M4/docs/faq/install#下载固件无法解析域名) |
| 🚀 [初始化问题](/fourier-grx-M4/docs/faq/initialize) | [配置文件错误](/fourier-grx-M4/docs/faq/initialize#配置文件错误) · [启动报错速查](/fourier-grx-M4/docs/faq/initialize#启动报错速查) · [执行器自检失败](/fourier-grx-M4/docs/faq/initialize#执行器自检失败) |
| 🌐 [网络配置](/fourier-grx-M4/docs/faq/network) | [外网访问](/fourier-grx-M4/docs/faq/network#外网访问配置) · [WiFi 热点](/fourier-grx-M4/docs/faq/network#wifi-热点配置) · [上位机断连](/fourier-grx-M4/docs/faq/network#m4-上位机提示-device-disconnected) · [关闭 IPv6](/fourier-grx-M4/docs/faq/network#关闭-windows-上位机有线网-ipv6) |
| ⚡ [性能相关](/fourier-grx-M4/docs/faq/performance) | [控制频率说明](/fourier-grx-M4/docs/faq/performance#控制频率说明) · [超时警告](/fourier-grx-M4/docs/faq/performance#超时警告处理) · [偶发卡顿](/fourier-grx-M4/docs/faq/performance#运行过程中偶发卡顿) · [手柄休眠](/fourier-grx-M4/docs/faq/performance#手柄休眠问题) |
| 🛠️ [开发环境](/fourier-grx-M4/docs/faq/dev_env) | [通信问题](/fourier-grx-M4/docs/faq/dev_env#用户接口通信问题) · [依赖缺失](/fourier-grx-M4/docs/faq/dev_env#依赖问题) |
| 🔌 驱动安装 | [Windows 串口驱动安装](/fourier-grx-M4/docs/faq/serial_driver)（IO Board 烧录检测不到串口时） |
| 💿 系统烧录 | [识别不到设备 / 脚本无法加载 / 扫描不到设备](/fourier-grx-M4/docs/faq/flash_image) |

---

## 常见场景参考

| 场景 | 参考页面 |
|------|----------|
| 开发环境 | [开发环境问题](/fourier-grx-M4/docs/faq/dev_env)：推荐 Ubuntu 22.04 LTS，要求 glibc ≥ 2.34 |
| 网络管理 | [网络连接与远程登录](/fourier-grx-M4/docs/usage/network_connection)：静态 IP 与 DHCP 切换、SSH 登录 |
| 故障排查 | [程序运行日志](/fourier-grx-M4/docs/usage/run_log)：日志默认开启，位于 `~/fourier-grx/log/` |
| 校准流程 | [关节零位校准](/fourier-grx-M4/docs/usage/calibrate)：上电先执行 4210，按需再执行 4120 |

---

## 获取帮助

遇到未列出的问题，可通过以下渠道寻求支持：

- 📖 [参考文档](/fourier-grx-M4/docs/reference)
- 📋 [更新日志](/fourier-grx-M4/docs/changelog)
- 📧 技术支持：[xin.chen@fftai.com](mailto:xin.chen@fftai.com)
