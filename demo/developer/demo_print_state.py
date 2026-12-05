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

import numpy
from ischedule import run_loop, schedule

import fourier_grx.sdk.developer as fourier_grx

control_system = fourier_grx.ControlSystem()


def demo_task():
    # 设置机器人算法频率
    control_frequency = 1  # 机器人控制频率, 1Hz
    control_period = 1.0 / control_frequency  # 机器人控制周期

    # 切换为开发者模式，设置机器人数据更新频率
    control_system.developer_mode(servo_on=False, control_frequency=100)

    # 打印版本信息
    print(control_system.get_info())

    # 设置定时任务
    schedule(schedule_task, interval=control_period)

    run_loop()


def schedule_task():
    """
    Update and print state
    """

    """
    Robot States:
    - joint (in urdf):
      - position [rad or m]
      - velocity [rad/s or m/s]
      - torque [Nm]
    """
    state_dict = control_system.robot_control_loop_get_state()

    # --------------------------------------------------

    robot_number_of_joint = 2 + 2 + 2 + 2

    # parse state
    joint_position = state_dict.get("joint_position", [0] * robot_number_of_joint)
    joint_velocity = state_dict.get("joint_velocity", [0] * robot_number_of_joint)
    joint_effort = state_dict.get("joint_effort", [0] * robot_number_of_joint)

    # print state
    print("#################################################")
    print("joint_position = \n", numpy.round(joint_position, 3))
    print("joint_velocity = \n", numpy.round(joint_velocity, 3))
    print("joint_effort = \n", numpy.round(joint_effort, 3))

    # --------------------------------------------------


if __name__ == "__main__":
    demo_task()
