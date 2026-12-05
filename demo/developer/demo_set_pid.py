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
    # 控制参数如不需修改，则只需要发送一次即可
    joint_target_control_mode = numpy.array([
        # left leg (rotary joint)
        fourier_grx.JointControlMode.PD, fourier_grx.JointControlMode.PD,
        # right leg (rotary joint)
        fourier_grx.JointControlMode.PD, fourier_grx.JointControlMode.PD,
        # left leg (prismatic joint)
        fourier_grx.JointControlMode.PD, fourier_grx.JointControlMode.PD,
        # right leg (prismatic joint)
        fourier_grx.JointControlMode.PD, fourier_grx.JointControlMode.PD,
    ])
    joint_target_kp = numpy.array([
        # left leg (rotary joint)
        200.0, 200.0,
        # right leg (rotary joint)
        200.0, 200.0,
        # left leg (prismatic joint)
        10.0, 10.0,
        # right leg (prismatic joint)
        10.0, 10.0,
    ])
    joint_target_kd = numpy.array([
        # left leg (rotary joint)
        20.0, 20.0,
        # right leg (rotary joint)
        20.0, 20.0,
        # left leg (prismatic joint)
        1.0, 1.0,
        # right leg (prismatic joint)
        1.0, 1.0,
    ])

    """
    control:
    - control_mode
    - pd_control_kp
    - pd_control_kd
    """
    control_dict = {
        "control_mode": joint_target_control_mode,
        "pd_control_kp": joint_target_kp,
        "pd_control_kd": joint_target_kd,
    }

    # 输出控制
    control_system.robot_control_loop_set_control(control_dict=control_dict)


if __name__ == "__main__":
    main()
