"""
Copyright (c) 2024-2026 Fourier Intelligence Ltd.

SPDX-License-Identifier: MIT
See LICENSE-code in the repository root.

--------------------------------------------------
Demo code for walk control of the robot, using only the Python standard
library (socket), without the fourier_grx SDK.

所需 fourier-grx 配置（示例片段）：

communication:
  enable: true
  period: 0.02
  type: "socket"

peripheral:
  use_virtual_panel: true

注意：
- 执行行走前请确保机器人已使能（servo on）并处于安全环境
- 虚拟面板 start 为启动触发，启动后置 False 不会停止；停止请使用 stop
- 服务端只更新收到的字段，stop / pause 不会自动清零；本示例会在启动任务前显式清零
- 本示例运行期间会发送上位机心跳；示例退出后心跳停止，
  约 6 秒后控制器会按设计触发断连保护（常规机型 SERVO_OFF，
  M4LT2 高阻尼软制动）

Run this script by:
    python demo_walk.py                # auto-discover the robot
    python demo_walk.py --host 192.168.137.220
"""

import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fourier_udp_client import (
    FourierUdpClient,
    HeartbeatSender,
    TASK_ROTARY_JOINT_FORWARD_WALK,
)

TASK_IDLE = 1             # TaskMenuRobotBase.TASK_IDLE; fourier_udp_client does not export it
WALK_DURATION = 5.0       # seconds
STEP_LENGTH = 0.20        # meters; valid range [0.20, 0.80]
WALK_SPEED = 0.20         # meters/second; valid range [0.10, 1.20]


def stop_walk(client, heartbeat):
    """Request a normal stop and wait for fresh walking-task feedback."""
    failures = 0
    for attempt in range(5):
        if attempt:
            time.sleep(0.02)
        try:
            client.publish("grx", {
                "virtual_panel_command_start": False,
                "virtual_panel_command_stop": True,
            })
        except OSError as error:
            failures += 1
            last_error = error
    if failures:
        print(f"停止指令发送失败 {failures}/5 次，最近错误：{last_error}", file=sys.stderr)

    # Waiting for feedback must not extend the disconnect watchdog window.
    heartbeat.stop()
    # The socket has accumulated telemetry during WALK_DURATION. Require an
    # empty receive queue before accepting any finish flag, even on retries.
    deadline = time.monotonic() + 3.0
    drained = False
    while failures < 5 and (remaining := deadline - time.monotonic()) > 0:
        try:
            packet = client.receive(timeout=min(remaining, 0.1 if drained else 0.001))
        except OSError as error:
            print(f"状态接收失败：{error}", file=sys.stderr)
            break
        if packet is None:
            drained = True
            continue
        key, data = packet
        if (drained and key == "task" and isinstance(data, dict)
                and data.get("robot_task_state") == TASK_ROTARY_JOINT_FORWARD_WALK
                and data.get("flag_task_finish") == 1):
            print("控制器已上报行走任务结束")
            return

    raise RuntimeError("未确认行走任务结束，请立即检查机器人状态！")


def demo_walk(host=None):
    client = FourierUdpClient(host=host)
    print(f"已连接到机器人 {client.server_addr[0]}:{client.server_addr[1]}")

    try:
        with HeartbeatSender(client) as heartbeat:
            # 0. 先切到 IDLE。若行走任务正处于暂停锁存状态，切走会触发
            #    deactivate 并复位 pause 标志。任务与面板命令都没有 ACK，
            #    有限重发和等待只降低丢包/乱序风险，不能保证绝对送达。
            print(f"发送任务指令: TASK_IDLE ({TASK_IDLE})")
            for _ in range(5):
                client.send_task_command(TASK_IDLE)
                time.sleep(0.02)
            # 等待 deactivate 完成，并给可能延迟到达的 IDLE 包留出处理时间
            time.sleep(0.2)

            # 1. 清除面板状态。服务端只按收到的字段更新，stop / pause 不会自动清零；
            #    pause 在任务运行期间读到 True 即会锁存，只有重新进入任务才复位。
            for _ in range(5):
                client.publish("grx", {
                    "virtual_panel_command_start": False,
                    "virtual_panel_command_stop": False,
                    "virtual_panel_command_pause": False,
                })
                time.sleep(0.02)
            # 等待 peripheral 同步，并吸收可能延迟到达的清零包
            time.sleep(0.1)

            # 2. 启动行走任务
            print(f"发送任务指令: TASK_ROTARY_JOINT_FORWARD_WALK ({TASK_ROTARY_JOINT_FORWARD_WALK})")
            client.send_task_command(TASK_ROTARY_JOINT_FORWARD_WALK)
            time.sleep(1)

            try:
                client.publish("grx", {
                    "virtual_panel_command_param_1": STEP_LENGTH,
                    "virtual_panel_command_param_2": WALK_SPEED,
                    "virtual_panel_command_start": True,
                    # 启动前已清零；这里再声明一次 stop / pause，
                    # 避免清除帧丢失后残留的 stop 让行走在第一步后停止
                    "virtual_panel_command_stop": False,
                    "virtual_panel_command_pause": False,
                })
                print(f"开始行走：步长 {STEP_LENGTH:.2f} m，速度 {WALK_SPEED:.2f} m/s")
                time.sleep(WALK_DURATION)
            finally:
                stop_walk(client, heartbeat)
    finally:
        client.close()
        print("心跳已停止，控制器从最后收到的心跳起计时，默认 6 秒后触发断连保护。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UDP demo: timed walk control (纯 socket 实现)")
    parser.add_argument("--host", default=None, help="机器人 IP，缺省时自动发现")
    args = parser.parse_args()

    demo_walk(host=args.host)
