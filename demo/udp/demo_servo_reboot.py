"""
Copyright (c) 2024-2026 Fourier Intelligence Ltd.

SPDX-License-Identifier: MIT
See LICENSE-code in the repository root.

--------------------------------------------------
Demo code for rebooting robot actuators, using only the Python standard
library (socket), without the fourier_grx SDK.

Run this script by:
    python demo_servo_reboot.py                # auto-discover the robot
    python demo_servo_reboot.py --host 192.168.137.220
"""

import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fourier_udp_client import FourierUdpClient, TASK_SERVO_REBOOT


def demo_servo_reboot(host=None):
    client = FourierUdpClient(host=host)
    print(f"已连接到机器人 {client.server_addr[0]}:{client.server_addr[1]}")

    print(f"发送任务指令: TASK_SERVO_REBOOT ({TASK_SERVO_REBOOT})")
    client.send_task_command(TASK_SERVO_REBOOT)

    # 等待 1s（确保消息被发送）
    time.sleep(1)

    client.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UDP demo: servo reboot (纯 socket 实现)")
    parser.add_argument("--host", default=None, help="机器人 IP，缺省时自动发现")
    args = parser.parse_args()

    demo_servo_reboot(host=args.host)
