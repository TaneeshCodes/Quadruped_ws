from dingo_control.Gaits import GaitController
from dingo_control.StanceController import StanceController
from dingo_control.SwingLegController import SwingController
from dingo_utilities.Utilities import clipped_first_order_filter
from dingo_control.State import BehaviorState

from dingo_interfaces.msg import TaskSpace, JointSpace, Angle
from geometry_msgs.msg import Point

import numpy as np
from transforms3d.euler import euler2mat
from math import degrees


class Controller:
    """Controller and planner object."""

    def __init__(self, node, config, inverse_kinematics):
        self.node = node
        self.config = config

        self.task_space_pub = node.create_publisher(
            TaskSpace,
            'task_space_goals',
            10
        )

        self.joint_space_pub = node.create_publisher(
            JointSpace,
            'joint_space_goals',
            10
        )

        self.smoothed_yaw = 0.0
        self.inverse_kinematics = inverse_kinematics

        self.contact_modes = np.zeros(4)

        self.gait_controller = GaitController(self.config)
        self.swing_controller = SwingController(self.config)
        self.stance_controller = StanceController(self.config)

        self.hop_transition_mapping = {
            BehaviorState.REST: BehaviorState.HOP,
            BehaviorState.HOP: BehaviorState.FINISHHOP,
            BehaviorState.FINISHHOP: BehaviorState.REST,
            BehaviorState.TROT: BehaviorState.HOP
        }

        self.trot_transition_mapping = {
            BehaviorState.REST: BehaviorState.TROT,
            BehaviorState.TROT: BehaviorState.REST,
            BehaviorState.HOP: BehaviorState.TROT,
            BehaviorState.FINISHHOP: BehaviorState.TROT
        }

        self.activate_transition_mapping = {
            BehaviorState.DEACTIVATED: BehaviorState.REST,
            BehaviorState.REST: BehaviorState.DEACTIVATED
        }

    def step_gait(self, state, command):
        """Calculate desired foot locations for the next timestep."""

        contact_modes = self.gait_controller.contacts(state.ticks)
        new_foot_locations = np.zeros((3, 4))

        for leg_index in range(4):
            contact_mode = contact_modes[leg_index]
            foot_location = state.foot_locations[:, leg_index]

            if contact_mode == 1:
                new_location = self.stance_controller.next_foot_location(
                    leg_index, state, command
                )
            else:
                swing_proportion = (
                    self.gait_controller.subphase_ticks(state.ticks)
                    / self.config.swing_ticks
                )

                new_location = self.swing_controller.next_foot_location(
                    swing_proportion,
                    leg_index,
                    state,
                    command
                )

            new_foot_locations[:, leg_index] = new_location

        return new_foot_locations, contact_modes

    def publish_task_space_command(self, rotated_foot_locations):
        msg = TaskSpace()

        msg.fr_foot = Point(
            x=float(rotated_foot_locations[0, 0] - self.config.LEG_ORIGINS[0, 0]),
            y=float(rotated_foot_locations[1, 0] - self.config.LEG_ORIGINS[1, 0]),
            z=float(rotated_foot_locations[2, 0] - self.config.LEG_ORIGINS[2, 0])
        )

        msg.fl_foot = Point(
            x=float(rotated_foot_locations[0, 1] - self.config.LEG_ORIGINS[0, 1]),
            y=float(rotated_foot_locations[1, 1] - self.config.LEG_ORIGINS[1, 1]),
            z=float(rotated_foot_locations[2, 1] - self.config.LEG_ORIGINS[2, 1])
        )

        msg.rr_foot = Point(
            x=float(rotated_foot_locations[0, 2] - self.config.LEG_ORIGINS[0, 2]),
            y=float(rotated_foot_locations[1, 2] - self.config.LEG_ORIGINS[1, 2]),
            z=float(rotated_foot_locations[2, 2] - self.config.LEG_ORIGINS[2, 2])
        )

        msg.rl_foot = Point(
            x=float(rotated_foot_locations[0, 3] - self.config.LEG_ORIGINS[0, 3]),
            y=float(rotated_foot_locations[1, 3] - self.config.LEG_ORIGINS[1, 3]),
            z=float(rotated_foot_locations[2, 3] - self.config.LEG_ORIGINS[2, 3])
        )

        msg.header.stamp = self.node.get_clock().now().to_msg()
        self.task_space_pub.publish(msg)

    def publish_joint_space_command(self, angle_matrix):
        msg = JointSpace()

        msg.fr_foot = Angle(
            theta1=float(degrees(angle_matrix[0, 0])),
            theta2=float(degrees(angle_matrix[1, 0])),
            theta3=float(degrees(angle_matrix[2, 0]))
        )

        msg.fl_foot = Angle(
            theta1=float(degrees(angle_matrix[0, 1])),
            theta2=float(degrees(angle_matrix[1, 1])),
            theta3=float(degrees(angle_matrix[2, 1]))
        )

        msg.rr_foot = Angle(
            theta1=float(degrees(angle_matrix[0, 2])),
            theta2=float(degrees(angle_matrix[1, 2])),
            theta3=float(degrees(angle_matrix[2, 2]))
        )

        msg.rl_foot = Angle(
            theta1=float(degrees(angle_matrix[0, 3])),
            theta2=float(degrees(angle_matrix[1, 3])),
            theta3=float(degrees(angle_matrix[2, 3]))
        )

        msg.header.stamp = self.node.get_clock().now().to_msg()
        self.joint_space_pub.publish(msg)

    def run(self, state, command):
        """Advance the controller by one timestep."""

        previous_state = state.behavior_state

        # Update operating state based on command.
        if command.joystick_control_event:
            state.behavior_state = self.activate_transition_mapping[
                state.behavior_state
            ]
        elif command.trot_event:
            state.behavior_state = self.trot_transition_mapping[
                state.behavior_state
            ]
        elif command.hop_event:
            state.behavior_state = self.hop_transition_mapping[
                state.behavior_state
            ]
        elif (
            state.behavior_state == BehaviorState.REST
            and (
                np.linalg.norm(command.horizontal_velocity) > 0.05
                or abs(command.yaw_rate) > 0.05
            )
        ):
            state.behavior_state = BehaviorState.TROT
        elif (
            state.behavior_state == BehaviorState.TROT
            and np.linalg.norm(command.horizontal_velocity) <= 0.05
            and abs(command.yaw_rate) <= 0.05
        ):
            state.behavior_state = BehaviorState.REST

        if previous_state != state.behavior_state:
            self.node.get_logger().info(
                'State changed from %s to %s'
                % (str(previous_state), str(state.behavior_state))
            )

        if state.behavior_state == BehaviorState.TROT:
            state.foot_locations, contact_modes = self.step_gait(
                state,
                command
            )

            # Apply desired body rotation.
            rotated_foot_locations = (
                euler2mat(command.roll, command.pitch, 0.0)
                @ state.foot_locations
            )

            # Compensate for measured body tilt.
            yaw, pitch, roll = state.euler_orientation

            correction_factor = 0.8
            max_tilt = 0.4

            roll_compensation = correction_factor * np.clip(
                roll, -max_tilt, max_tilt
            )

            pitch_compensation = correction_factor * np.clip(
                pitch, -max_tilt, max_tilt
            )

            rmat = euler2mat(
                roll_compensation,
                pitch_compensation,
                0
            )

            rotated_foot_locations = rmat.T @ rotated_foot_locations

            state.joint_angles = self.inverse_kinematics(
                rotated_foot_locations,
                self.config
            )

            state.rotated_foot_locations = rotated_foot_locations

        elif state.behavior_state == BehaviorState.REST:
            yaw_proportion = command.yaw_rate / self.config.max_yaw_rate

            self.smoothed_yaw += (
                self.config.dt
                * clipped_first_order_filter(
                    self.smoothed_yaw,
                    yaw_proportion * -self.config.max_stance_yaw,
                    self.config.max_stance_yaw_rate,
                    self.config.yaw_time_constant
                )
            )

            state.foot_locations = (
                self.config.default_stance
                + np.array([0, 0, command.height])[:, np.newaxis]
            )

            # Apply commanded body rotation.
            rotated_foot_locations = (
                euler2mat(
                    command.roll,
                    command.pitch,
                    self.smoothed_yaw
                )
                @ state.foot_locations
            )

            # Apply IMU stabilization.
            rotated_foot_locations = self.stabilise_with_IMU(
                rotated_foot_locations,
                state.euler_orientation
            )

            state.joint_angles = self.inverse_kinematics(
                rotated_foot_locations,
                self.config
            )

            state.rotated_foot_locations = rotated_foot_locations

        state.ticks += 1
        state.pitch = command.pitch
        state.roll = command.roll
        state.height = command.height

    def set_pose_to_default(self, state):
        state.foot_locations = (
            self.config.default_stance
            + np.array([0, 0, self.config.default_z_ref])[:, np.newaxis]
        )

        print(state.foot_locations)

        state.joint_angles = self.inverse_kinematics(
            state.foot_locations,
            self.config
        )

        return state.joint_angles

    def stabilise_with_IMU(self, foot_locations, orientation):
        """Apply IMU Euler orientation to stabilize foot locations."""

        yaw, pitch, roll = orientation

        correction_factor = 0.5
        max_tilt = 0.4

        roll_compensation = correction_factor * np.clip(
            -roll, -max_tilt, max_tilt
        )

        pitch_compensation = correction_factor * np.clip(
            -pitch, -max_tilt, max_tilt
        )

        rmat = euler2mat(
            roll_compensation,
            pitch_compensation,
            0
        )

        rotated_foot_locations = rmat.T @ foot_locations
        return rotated_foot_locations
