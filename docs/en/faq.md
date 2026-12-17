---
layout: default
title: FAQ
nav_order: 6
has_children: true
has_toc: true
nav_exclude: true
---

# Frequently Asked Questions (FAQ)

* TOC
{:toc}

This page groups the FAQ by topic and links to the page that covers each issue.

## Category Navigation

| Category | Questions |
|----------|-----------|
| 🔋 [Hardware Issues](/fourier-grx-M4/docs/en/faq/hardware) | [Battery not charging](/fourier-grx-M4/docs/en/faq/hardware#battery-not-charging) |
| 📦 [Installation Issues](/fourier-grx-M4/docs/en/faq/install) | [Installation interrupted](/fourier-grx-M4/docs/en/faq/install#installation-interrupted) · [Network/environment failed](/fourier-grx-M4/docs/en/faq/install#network-or-system-environment-preparation-failed-during-installation) · [Download/checksum/version failed](/fourier-grx-M4/docs/en/faq/install#update-package-download-verification-or-version-selection-failed) · [Release index unavailable](/fourier-grx-M4/docs/en/faq/install#firmware-update-reports-the-release-index-is-unavailable-and-falls-back-to-probing) · [dpkg lock](/fourier-grx-M4/docs/en/faq/install#firmware-update-reports-that-the-dpkg-frontend-lock-is-held) · [SSH disconnects](/fourier-grx-M4/docs/en/faq/install#ssh-disconnects-during-installation-or-update) · [Config/old config](/fourier-grx-M4/docs/en/faq/install#configuration-combination-missing-or-old-configuration-unusable) · [Still runs old version](/fourier-grx-M4/docs/en/faq/install#update-succeeds-but-the-robot-still-runs-the-old-version) · [Using sudo](/fourier-grx-M4/docs/en/faq/install#avoid-running-fourier-grx-management-commands-with-sudo) · [Model config failure](/fourier-grx-M4/docs/en/faq/install#robot-model-configuration-failure) · [DNS failure](/fourier-grx-M4/docs/en/faq/install#domain-name-resolution-fails-when-downloading-firmware) |
| 🚀 [Initialization Issues](/fourier-grx-M4/docs/en/faq/initialize) | [Config file error](/fourier-grx-M4/docs/en/faq/initialize#configuration-file-error) · [Startup error quick reference](/fourier-grx-M4/docs/en/faq/initialize#startup-error-quick-reference) · [Exit codes/config validation](/fourier-grx-M4/docs/en/faq/initialize#pre-launch-exit-codes-and-configuration-validation-errors) · [Actuator self-check failure](/fourier-grx-M4/docs/en/faq/initialize#actuator-self-check-failure) · [Firmware mismatch/no response](/fourier-grx-M4/docs/en/faq/initialize#firmware-version-mismatch-or-node-no-response) |
| 🛡️ [Runtime and Protection Issues](/fourier-grx-M4/docs/en/faq/runtime) | [Actuator error](/fourier-grx-M4/docs/en/faq/runtime#actuator-error-and-return-to-idle) · [Torque/velocity/position protection](/fourier-grx-M4/docs/en/faq/runtime#torque-velocity-or-position-protection-triggered) · [Communication timeout](/fourier-grx-M4/docs/en/faq/runtime#actuator-communication-timeout-protection) · [Program crash](/fourier-grx-M4/docs/en/faq/runtime#program-exits-immediately-after-startup-or-crashes) · [Web cannot start](/fourier-grx-M4/docs/en/faq/runtime#fourier-grx-web-cannot-start-or-the-browser-cannot-open-it) · [Auto-start/uninstall](/fourier-grx-M4/docs/en/faq/runtime#auto-start-not-working-or-still-attempted-after-uninstall) |
| 🌐 [Network Configuration](/fourier-grx-M4/docs/en/faq/network) | [External network access](/fourier-grx-M4/docs/en/faq/network#external-network-access) · [WiFi hotspot](/fourier-grx-M4/docs/en/faq/network#wifi-hotspot-configuration) · [M4 host disconnection](/fourier-grx-M4/docs/en/faq/network#m4-host-displays-device-disconnected) · [Disable IPv6](/fourier-grx-M4/docs/en/faq/network#disable-ipv6-on-the-windows-hosts-wired-adapter) |
| ⚡ [Performance](/fourier-grx-M4/docs/en/faq/performance) | [Control frequency](/fourier-grx-M4/docs/en/faq/performance#control-frequency) · [Timeout warning](/fourier-grx-M4/docs/en/faq/performance#timeout-warning) · [Occasional stutter](/fourier-grx-M4/docs/en/faq/performance#occasional-stutter-during-operation) · [Gamepad sleep](/fourier-grx-M4/docs/en/faq/performance#gamepad-sleep-issue) |
| 🛠️ [Development Environment](/fourier-grx-M4/docs/en/faq/dev_env) | [Communication issue](/fourier-grx-M4/docs/en/faq/dev_env#user-api-communication-issue) · [Missing dependency](/fourier-grx-M4/docs/en/faq/dev_env#dependency-issue) · [`setup_uv` failure](/fourier-grx-M4/docs/en/faq/dev_env) |
| 🔌 Driver Installation | [Windows Serial Driver Installation](/fourier-grx-M4/docs/en/faq/serial_driver) (when no serial port is detected during IO Board flashing) |
| 💿 System Flashing | [Device not detected / script cannot be loaded / device not found by scanner](/fourier-grx-M4/docs/en/faq/flash_image) |

---

## Common Scenarios

| Scenario | Reference |
|----------|-----------|
| Development environment | [Development Environment Issues](/fourier-grx-M4/docs/en/faq/dev_env): Ubuntu 22.04 LTS recommended; glibc ≥ 2.34 required |
| Network management | [Network Connection and Remote Login](/fourier-grx-M4/docs/en/usage/network_connection): switching between static IP and DHCP, SSH login |
| Troubleshooting | [Program Run Logging](/fourier-grx-M4/docs/en/usage/run_log): logging is enabled by default; files are under `~/fourier-grx/log/` |
| Runtime errors and protection | [Runtime and Protection Issues](/fourier-grx-M4/docs/en/faq/runtime): actuator errors, protection triggers, communication timeout, program crashes and auto-start |
| Calibration | [Joint Zero Calibration](/fourier-grx-M4/docs/en/usage/calibrate): run 4210 first after power-on, then 4120 when needed |

---

## Getting Help

If you encounter an issue not listed here, you can get support through the following channels:

- 📖 [Reference Guide](/fourier-grx-M4/docs/en/reference)
- 📋 [Changelog](/fourier-grx-M4/docs/en/changelog)
- 📧 Technical support: [xin.chen@fftai.com](mailto:xin.chen@fftai.com)
