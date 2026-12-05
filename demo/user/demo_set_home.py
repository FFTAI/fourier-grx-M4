"""
Copyright (c) 2024-2026 Fourier Intelligence Ltd.

SPDX-License-Identifier: MIT
See LICENSE-code in the repository root.

--------------------------------------------------
Demo code for set home of the robot

⚠️ 在 M4L 上此示例不会真正执行任何动作：
   SDK 常量 fourier_grx.TaskCommand.TASK_SET_HOME 对应 TID 999，
   M4L 没有注册该任务，机器人会打印
   "Task command value 999 is not supported." 并保持原任务不变。
   M4L 请改用以下专项任务（把下方 message 中的任务值替换即可）：
   - 4103 TASK_ROTARY_JOINT_SET_HOME   设置旋转关节（髋/膝）当前位置为零点
   - 4203 TASK_PRISMATIC_JOINT_SET_HOME 设置直线关节（腿长）零点
   详见文档《任务描述 - 设置零点》。

Run this script by:
    python demo_xxx.py

"""

import time

from fourier_grx.process.sync.fi_sync_client_socket import SyncClientSocket

import fourier_grx.sdk.user as fourier_grx


def demo_task():
    # 初始化 socket 客户端（自动发现机器人）
    client = SyncClientSocket()

    # 等待自动发现服务端
    print("等待连接到机器人...")
    while not client.server_discovered():
        time.sleep(0.1)

    print(f"已连接到机器人 {client.server_host}:{client.server_port}")

    # 构建消息
    message = {
        "robot_task_command": fourier_grx.TaskCommand.TASK_SET_HOME,
        "flag_task_command_update": True,
    }

    print("发送消息:", message)

    # 发布消息到 task topic
    client.publish(key="task", value=message)

    # 等待 1s（确保消息被发送）
    time.sleep(1)

    client.close()


if __name__ == "__main__":
    demo_task()
