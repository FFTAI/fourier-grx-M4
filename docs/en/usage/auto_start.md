---
layout: default
title: Auto-Start on Boot
parent: Usage Guide
nav_order: 5.2
nav_exclude: true
---

# Auto-Start on Boot

```bash
fourier-grx enable_service   # Enable auto-start on boot
fourier-grx disable_service  # Disable auto-start on boot
```

- Implementation: adds or removes `@reboot $FOURIER_GRX_HOME/run.sh` in the current user's crontab and makes `run.sh` executable. Run as the logged-in user (do not use `sudo`, otherwise the entry is written to root's crontab).
- If `auto_start=0` in `run.sh`, the control program does not start even when the crontab entry exists; the shipped default is `auto_start=1`.
- If the robot is configured for gamepad control mode, after enabling auto-start make sure the gamepad is connected and awake before powering on.
