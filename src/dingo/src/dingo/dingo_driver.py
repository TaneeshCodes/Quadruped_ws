import sys
import signal
import numpy as np

import rclpy
from rclpy.node import Node

from std_msgs.msg import Float64, Bool
from dingo_interfaces.msg import JointSpace, TaskSpace

from dingo_control.Controller import Controller
from dingo_input_interfacing.InputInterface import InputInterface
from dingo_control.State import State, BehaviorState
from dingo_control.Kinematics import four_legs_inverse_kinematics
from dingo_control.Config import Configuration


class DingoDriver(Node):

    def __init__(self):
        super().__init__('dingo_driver')

        self.declare_parameter('is_sim', False)
        self.declare_parameter('is_physical', False)
        self.declare_parameter('use_imu', False)

        self.is_sim = bool(self.get_parameter('is_sim').value)
        self.is_physical = bool(self.get_parameter('is_physical').value)
        self.use_imu = bool(self.get_parameter('use_imu').value)

        self.message_rate = 50
        self.external_commands_enabled = False
        self.manual_control = True
        self.estop_warned = False

        self.config = Configuration()
        self.state = State()

        self.joint_command_sub = self.create_subscription(
            JointSpace,
            '/joint_space_cmd',
            self.run_joint_space_command,
            10
        )

        self.task_command_sub = self.create_subscription(
            TaskSpace,
            '/task_space_cmd',
            self.run_task_space_command,
            10
        )

        self.estop_status_sub = self.create_subscription(
            Bool,
            '/emergency_stop_status',
            self.update_emergency_stop_status,
            10
        )

        self.sim_publisher_array = []

        if self.is_sim:
            sim_topics = [
                '/dingo_controller/FR_theta1/command',
                '/dingo_controller/FR_theta2/command',
                '/dingo_controller/FR_theta3/command',
                '/dingo_controller/FL_theta1/command',
                '/dingo_controller/FL_theta2/command',
                '/dingo_controller/FL_theta3/command',
                '/dingo_controller/RR_theta1/command',
                '/dingo_controller/RR_theta2/command',
                '/dingo_controller/RR_theta3/command',
                '/dingo_controller/RL_theta1/command',
                '/dingo_controller/RL_theta2/command',
                '/dingo_controller/RL_theta3/command'
            ]

            for topic in sim_topics:
                self.sim_publisher_array.append(
                    self.create_publisher(Float64, topic, 10)
                )

        self.hardware_interface = None
        self.imu = None

        if self.is_physical:
            from dingo_servo_interfacing.HardwareInterface import HardwareInterface
            from dingo_control.Config import Leg_linkage

            linkage = Leg_linkage(self.config)
            self.hardware_interface = HardwareInterface(linkage)

            if self.use_imu:
                from dingo_peripheral_interfacing.IMU import IMU
                self.imu = IMU()

        elif self.use_imu:
            self.get_logger().warning(
                'use_imu requested without physical hardware; IMU disabled.'
            )
            self.use_imu = False

        self.controller = Controller(
            self,
            self.config,
            four_legs_inverse_kinematics
        )

        self.input_interface = InputInterface(self, self.config)

        self.get_logger().info(
            f'Dingo initialized: sim={self.is_sim}, '
            f'physical={self.is_physical}, imu={self.use_imu}'
        )

        self.get_logger().info(
            f'Gait parameters: overlap={self.config.overlap_time:.2f}, '
            f'swing={self.config.swing_time:.2f}, '
            f'clearance={self.config.z_clearance:.2f}'
        )

        self.timer = self.create_timer(
            1.0 / self.message_rate,
            self.control_tick
        )

    def control_tick(self):
        if self.state.currently_estopped:
            if not self.estop_warned:
                self.get_logger().warning(
                    'Emergency stop active. Control outputs inhibited.'
                )
                self.estop_warned = True
            return

        self.estop_warned = False

        command = self.input_interface.get_command(
            self.state,
            self.message_rate
        )

        if self.manual_control:
            if command.joystick_control_event:
                self.manual_control = False
                self.external_commands_enabled = True
                self.get_logger().info(
                    'Manual control deactivated. Accepting external commands.'
                )
                return

            self.state.euler_orientation = (
                self.imu.read_orientation()
                if self.use_imu and self.imu is not None
                else np.array([0.0, 0.0, 0.0])
            )

            self.controller.run(self.state, command)
            self.publish_outputs()
            return

        # External-command mode: joystick event returns control to manual.
        if command.joystick_control_event:
            self.external_commands_enabled = False
            self.manual_control = True
            self.state.behavior_state = BehaviorState.REST

            self.get_logger().info(
                'External control deactivated. Returning to manual control.'
            )

            self.controller.run(self.state, command)
            self.publish_outputs()

    def publish_outputs(self):
        self.controller.publish_joint_space_command(
            self.state.joint_angles
        )

        self.controller.publish_task_space_command(
            self.state.rotated_foot_locations
        )

        if self.is_sim:
            self.publish_joints_to_sim(self.state.joint_angles)

        if self.is_physical and self.hardware_interface is not None:
            self.hardware_interface.set_actuator_postions(
                self.state.joint_angles
            )

    def update_emergency_stop_status(self, msg):
        self.state.currently_estopped = int(bool(msg.data))


    def run_task_space_command(self, msg):
        if not self.external_commands_enabled:
            return

        if self.state.currently_estopped:
            self.get_logger().error(
                'Task-space command rejected: emergency stop active.'
            )
            return

        # Internal matrix order: FR, FL, RR, RL.
        feet = [msg.fr_foot, msg.fl_foot, msg.rr_foot, msg.rl_foot]
        foot_locations = np.zeros((3, 4))

        for col, point in enumerate(feet):
            foot_locations[:, col] = [
                point.x,
                point.y,
                point.z
            ]

        # Controller publishes foot positions relative to leg origins.
        foot_locations += self.config.LEG_ORIGINS

        joint_angles = self.controller.inverse_kinematics(
            foot_locations,
            self.config
        )

        self.state.joint_angles = joint_angles
        self.state.rotated_foot_locations = foot_locations

        self.apply_external_joint_output(joint_angles)

    def run_joint_space_command(self, msg):
        if not self.external_commands_enabled:
            return

        if self.state.currently_estopped:
            self.get_logger().error(
                'Joint-space command rejected: emergency stop active.'
            )
            return

        # Message fields are named FL, FR, RL, RR.
        # Internal matrix columns remain FR, FL, RR, RL.
        feet = [msg.fr_foot, msg.fl_foot, msg.rr_foot, msg.rl_foot]

        joint_angles = np.zeros((3, 4))

        for col, angle in enumerate(feet):
            joint_angles[:, col] = np.radians([
                angle.theta1,
                angle.theta2,
                angle.theta3
            ])

        self.state.joint_angles = joint_angles
        self.apply_external_joint_output(joint_angles)

    def apply_external_joint_output(self, joint_angles):
        if self.is_sim:
            self.publish_joints_to_sim(joint_angles)

        if self.is_physical and self.hardware_interface is not None:
            self.hardware_interface.set_actuator_postions(
                joint_angles
            )

    def publish_joints_to_sim(self, joint_angles):
        index = 0

        for col in range(joint_angles.shape[1]):
            for row in range(joint_angles.shape[0]):
                msg = Float64()
                msg.data = float(joint_angles[row, col])
                self.sim_publisher_array[index].publish(msg)
                index += 1


def main(args=None):
    rclpy.init(args=args)
    node = DingoDriver()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()