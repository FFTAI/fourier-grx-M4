---
layout: default
title: 程序开机自启动
parent: 常用操作
nav_order: 5.2
---

# 程序开机自启动

```bash
fourier-grx enable_service   # 开启开机自启动
fourier-grx disable_service  # 关闭开机自启动
```

- 实现方式：向当前登录用户的 crontab 添加或删除 `@reboot $FOURIER_GRX_HOME/run.sh`，并确保 `run.sh` 可执行。请以登录用户执行（不要加 `sudo`，否则条目会写入 root 的 crontab）。
- `run.sh` 中 `auto_start=0` 时即使存在 crontab 条目也不会启动控制程序；随包默认 `auto_start=1`。
- 若机器人配置为手柄遥控模式，开启自启动后请确保手柄在开机前已连接并处于唤醒状态。
