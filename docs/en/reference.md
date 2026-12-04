---
layout: default
title: Reference Guide
nav_order: 3
has_children: true
has_toc: true
nav_exclude: true
---

# Reference Guide

This section consolidates the core reference documentation for the Fourier-GRX-M4 SDK. It is recommended to consult the relevant pages based on your development level and troubleshooting needs.

## Interface Reference

- [Communication Interface](/fourier-grx-M4/docs/en/reference/communication): Explains the underlying User API communication mechanism (UDP socket, auto-discovery, topics, and data direction).
- [User API](/fourier-grx-M4/docs/en/reference/user): For high-level application development, communicating with the robot over the network.
- [Developer API](/fourier-grx-M4/docs/en/reference/developer): For low-level control development, calling the Python SDK library directly.

## Runtime & Tasks

- [Runtime Architecture](/fourier-grx-M4/docs/en/reference/runtime_architecture): Processes, threads, control loops, communication paths, and data flow.
- [Task Lifecycle and Switching](/fourier-grx-M4/docs/en/reference/task_lifecycle): Task registration, activation, switching, modules, and safety overrides.

## Robot & Configuration

- [Joint Sequence](/fourier-grx-M4/docs/en/reference/joint_sequence): Joint order, indices, and data field descriptions.
- [Resource Files](/fourier-grx-M4/docs/en/reference/resource_file): Resource directory and related file descriptions.
- [Startup Configuration File](/fourier-grx-M4/docs/en/reference/config_file): `run.sh`, `run_type`, and configuration file field descriptions.
- [Run Modes](/fourier-grx-M4/docs/en/reference/run_type): Release mode, debug mode, developer mode, and other run mode descriptions.

## Tools & Troubleshooting

- [Command-Line Tool](/fourier-grx-M4/docs/en/reference/command_line_tool): Complete `fourier-grx` subcommand descriptions.
- [Actuator Error Codes](/fourier-grx-M4/docs/en/reference/actuator_error_code): Common error codes and how to handle them.
- [Velocity & Position Protection](/fourier-grx-M4/docs/en/reference/protection): Trigger conditions, protection behavior, and clear/recovery flow for joint over-speed, out-of-range, and actuator communication timeout protections.
