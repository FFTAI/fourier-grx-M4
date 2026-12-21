---
layout: default
title: 程序运行日志
parent: 常用操作
nav_order: 5.3
---

# 程序运行日志

程序运行日志默认**开启**，记录位于 `$FOURIER_GRX_HOME/log/`（默认 `~/fourier-grx/log/`），文件名格式为 `<run_time>.log`（`run_time` 为启动时的 `date "+%Y_%m_%d_%H_%M_%S"`）。

如需关闭，修改启动脚本 `run.sh`（`~/fourier-grx/run.sh`）：

> ⚠️ 关闭后将无法记录程序活动，可能影响后续调试排查。

```bash
# 原始（保留日志）
stdbuf -oL "$FOURIER_GRX_HOME/run.bin" --config="${config_file_path}" \
| tee "$log_file_path"

# 修改后（丢弃日志）
stdbuf -oL "$FOURIER_GRX_HOME/run.bin" --config="${config_file_path}" \
| tee /dev/null
```
