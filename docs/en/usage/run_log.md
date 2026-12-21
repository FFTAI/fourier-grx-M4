---
layout: default
title: Program Run Logging
parent: Usage Guide
nav_order: 5.3
nav_exclude: true
---

# Program Run Logging

Program run logging is **enabled by default** and writes to `$FOURIER_GRX_HOME/log/` (default `~/fourier-grx/log/`), with the file named `<run_time>.log` (`run_time` is the startup `date "+%Y_%m_%d_%H_%M_%S"`).

To disable it, modify the startup script `run.sh` (`~/fourier-grx/run.sh`):

> ⚠️ Once disabled, program activity will no longer be recorded, which may hinder later debugging and troubleshooting.

```bash
# Original (logging enabled)
stdbuf -oL "$FOURIER_GRX_HOME/run.bin" --config="${config_file_path}" \
| tee "$log_file_path"

# Modified (logging disabled)
stdbuf -oL "$FOURIER_GRX_HOME/run.bin" --config="${config_file_path}" \
| tee /dev/null
```
