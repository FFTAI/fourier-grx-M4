"""
Copyright (c) 2024-2026 Fourier Intelligence Ltd.

SPDX-License-Identifier: MIT
See LICENSE-code in the repository root.

--------------------------------------------------

Demo code for Fourier robots

Run this script by:
    python demo_xxx.py --config=config_xxx.yaml
    - config_xxx.yaml is the configuration file for the Fourier robots

"""

import time

import fourier_grx.sdk.developer as fourier_grx

control_system = fourier_grx.ControlSystem()


def main():
    # 切换为开发者模式
    control_system.developer_mode(servo_on=False)

    # 打印版本信息
    print(control_system.get_info())

    # 算法任务
    algorithm()


def algorithm():
    control_system.robot_control_set_task_command(
        task_command=fourier_grx.TaskCommand.TASK_SERVO_REBOOT
    )

    # 保持进程存活一会儿，确保指令被控制循环取走
    # （执行器真正完成重启需要更长时间，可另开终端观察机器人日志输出）
    time.sleep(1)


if __name__ == "__main__":
    main()
