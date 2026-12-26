import argparse
import os
import sys
import time
import zmq
import numpy as np

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import Joy
from stable_baselines3 import PPO

from dingo_control.Config import Configuration
from dingo_control.Controller import Controller
from dingo_control.Command import Command
from dingo_control.Kinematics import four_legs_inverse_kinematics
from dingo_control.State import State, BehaviorState
from bno085_sim import SimulatedBNO085
from stairs_helper import ensure_stairs

DEFAULT_ZMQ_CLIENT_PATH = os.path.expanduser(
    '~/Downloads/CoppeliaSim_Edu_V4_11_0_rev2_Ubuntu24_04/programming/zmqRemoteApi/clients/python/src'
)
if os.path.isdir(DEFAULT_ZMQ_CLIENT_PATH) and DEFAULT_ZMQ_CLIENT_PATH not in sys.path:
    sys.path.insert(0, DEFAULT_ZMQ_CLIENT_PATH)

from coppeliasim_zmqremoteapi_client import RemoteAPIClient


JOINT_ORDER = [
    'FR_theta1', 'FR_theta2', 'FR_theta3',
    'FL_theta1', 'FL_theta2', 'FL_theta3',
    'RR_theta1', 'RR_theta2', 'RR_theta3',
    'RL_theta1', 'RL_theta2', 'RL_theta3',
]

REST_ANGLES = np.array([
    0.0, 0.9282, -0.2813,
    0.0, 0.9282, -0.2813,
    0.0, 0.7257, -0.3407,
    0.0, 0.7257, -0.3407,
], dtype=np.float32)


def joint_matrix_to_flat(joint_angles):
    return np.array([
        float(joint_angles[row, col])
        for col in range(4)
        for row in range(3)
    ], dtype=np.float32)


class ResidualRLJoyCoppeliaNode(Node):
    """Combines Dingo's analytical IK/trot Controller with Residual RL in CoppeliaSim."""

    def __init__(self, model_path, residual_scale=0.05, stairs=False):
        super().__init__('residual_rl_joy_coppelia')

        self.residual_scale = float(residual_scale)
        self.model = None
        if model_path and os.path.isfile(model_path):
            self.model = PPO.load(model_path)
            self.get_logger().info(f'Loaded Residual PPO policy: {model_path}')
        else:
            self.get_logger().warning(
                f'Residual model not found at {model_path}; running base analytical gait only.'
            )

        self.config = Configuration()
        if stairs:
            self.config.z_clearance = 0.065
        self.controller = Controller(self, self.config, four_legs_inverse_kinematics)
        self.state = State()
        self.state.foot_locations = (
            self.config.default_stance
            + np.array([0.0, 0.0, self.state.height])[:, np.newaxis]
        )

        self.client = RemoteAPIClient()
        try:
            self.client.socket.setsockopt(zmq.RCVTIMEO, 10000)
        except Exception:
            pass
        self.sim = self.client.require('sim')

        self.stairs = bool(stairs)
        self.base_handle = self._find_base_handle()
        self.joint_handles = [self.sim.getObject('/' + j) for j in JOINT_ORDER]
        self.imu = SimulatedBNO085(dt=0.02, add_noise=False, use_latency=False)
        self.act_dim = int(self.model.action_space.shape[0]) if self.model is not None else 12
        self.prev_action = np.zeros(self.act_dim, dtype=np.float32)
        self.filtered_action = np.zeros(self.act_dim, dtype=np.float32)
        self._reset_robot()
        dt = self.sim.getFloatParam(self.sim.floatparam_simulation_time_step)
        self.substeps = max(1, int(round(0.02 / max(dt, 1e-4))))
        self.get_logger().info(f'CoppeliaSim sim_dt={dt:.4f}s, substeps={self.substeps}')

        self.target_cmd = np.zeros(3, dtype=np.float32)
        self.smoothed_cmd = np.zeros(3, dtype=np.float32)
        self.target_yaw = None
        self.prev_reset_btn = 0

        self.joy_sub = self.create_subscription(Joy, '/joy', self._joy_cb, 10)
        self.timer = self.create_timer(1.0 / 50.0, self._tick)

        self.get_logger().info(
            'Combined Analytical + Residual RL active! '
            'Left Stick: fwd/back/strafe, Right Stick: turn, A: reset pose.'
        )

    def _find_base_handle(self):
        for candidate in ('/base_link_respondable', '/base_link', '/dingo'):
            h = self.sim.getObject(candidate, {'noError': True})
            if h != -1:
                return h
        raise RuntimeError('Dingo not found in CoppeliaSim scene.')

    def _reset_robot(self):
        if self.sim.getSimulationState() != self.sim.simulation_stopped:
            self.sim.stopSimulation()
            while self.sim.getSimulationState() != self.sim.simulation_stopped:
                time.sleep(0.02)

        self.sim.setStepping(True)
        self.sim.setFloatParam(self.sim.floatparam_simulation_time_step, 0.02)
        if self.stairs:
            ensure_stairs(self.sim)
        shapes = self.sim.getObjectsInTree(
            self.base_handle, self.sim.sceneobject_shape, 0
        )
        for s in shapes:
            if self.sim.getObjectInt32Param(s, self.sim.shapeintparam_respondable):
                self.sim.setObjectInt32Param(
                    s, self.sim.shapeintparam_respondable_mask, 0xFF00
                )

        self.sim.setObjectPosition(self.base_handle, -1, [0.0, 0.0, 0.25])
        self.sim.setObjectOrientation(self.base_handle, -1, [0.0, 0.0, 0.0])

        for h, q in zip(self.joint_handles, REST_ANGLES):
            self.sim.setObjectInt32Param(
                h, self.sim.jointintparam_dynctrlmode, self.sim.jointdynctrl_position
            )
            self.sim.setJointPosition(h, float(q))
            self.sim.setJointTargetPosition(h, float(q))

        self.state = State()
        self.state.foot_locations = (
            self.config.default_stance
            + np.array([0.0, 0.0, self.state.height])[:, np.newaxis]
        )
        self.prev_action = np.zeros(self.act_dim, dtype=np.float32)
        self.filtered_action = np.zeros(self.act_dim, dtype=np.float32)
        self.target_yaw = None
        self.imu.reset()
        self.sim.startSimulation()
        for _ in range(3):
            self.sim.step()

    def _joy_cb(self, msg):
        raw_vx = float(msg.axes[1]) if len(msg.axes) > 1 and abs(msg.axes[1]) > 0.08 else 0.0
        vx = raw_vx * 0.35
        vy = 0.0
        raw_wz = float(msg.axes[3]) if len(msg.axes) > 3 and abs(msg.axes[3]) > 0.08 else 0.0
        wz = raw_wz * 1.00
        self.target_cmd = np.array([vx, vy, wz], dtype=np.float32)

        if len(msg.buttons) > 0:
            reset_btn = int(msg.buttons[0])
            if reset_btn == 1 and self.prev_reset_btn == 0:
                self.get_logger().info('Resetting Dingo pose...')
                self._reset_robot()
            self.prev_reset_btn = reset_btn

    def _get_body_euler(self):
        m = self.sim.getObjectMatrix(self.base_handle, -1)
        pitch = -float(np.arcsin(np.clip(m[8], -1.0, 1.0)))
        roll = float(np.arctan2(m[9], m[10]))
        yaw = float(np.arctan2(m[4], m[0]))
        return np.array([yaw, pitch, roll], dtype=np.float32)

    def _tick(self):
        try:
            dt = 0.02
            max_step = np.array([1.5 * dt, 1.5 * dt, 3.0 * dt], dtype=np.float32)
            diff = self.target_cmd - self.smoothed_cmd
            self.smoothed_cmd = self.smoothed_cmd + np.clip(diff, -max_step, max_step)

            euler_ypr, gyro_b, lin_accel_b, _ = self.imu.read(self.sim, self.base_handle)
            # Keep base analytical gait free of 50 Hz tilt-feedback shaking;
            # BNO085 IMU still feeds the RL observation below.
            self.state.euler_orientation = np.array([0.0, 0.0, 0.0])

            command = Command()
            command.horizontal_velocity = np.array([self.smoothed_cmd[0], self.smoothed_cmd[1]])

            # BNO085 heading hold: keep walking straight when not turning
            cur_yaw = float(euler_ypr[0])
            if abs(self.smoothed_cmd[2]) > 0.03:
                self.target_yaw = cur_yaw
                command.yaw_rate = float(self.smoothed_cmd[2])
            elif np.linalg.norm(command.horizontal_velocity) > 0.05:
                if self.target_yaw is None:
                    self.target_yaw = cur_yaw
                yaw_err = float(np.arctan2(np.sin(self.target_yaw - cur_yaw), np.cos(self.target_yaw - cur_yaw)))
                command.yaw_rate = float(np.clip(1.2 * yaw_err - 0.3 * float(gyro_b[2]), -0.5, 0.5))
            else:
                self.target_yaw = cur_yaw
                command.yaw_rate = 0.0

            command.height = -0.20

            moving = (
                np.linalg.norm(command.horizontal_velocity) > 0.05
                or abs(command.yaw_rate) > 0.05
            )
            if self.model is not None and moving:
                q = np.array([self.sim.getJointPosition(h) for h in self.joint_handles], dtype=np.float32)
                dq = np.array([self.sim.getJointVelocity(h) for h in self.joint_handles], dtype=np.float32)

                obs = np.concatenate([
                    np.array([euler_ypr[2], euler_ypr[1]], dtype=np.float32),
                    lin_accel_b,
                    gyro_b,
                    q - self.last_q_base if hasattr(self, 'last_q_base') else q - REST_ANGLES,
                    dq,
                    self.prev_action,
                    self.smoothed_cmd,
                ]).astype(np.float32)

                action, _ = self.model.predict(obs, deterministic=True)
                action = np.clip(np.asarray(action, dtype=np.float32), -1.0, 1.0)
                self.prev_action = action
                self.filtered_action = 0.5 * action + 0.5 * self.filtered_action

                if self.act_dim >= 14:
                    command.pitch = float(np.clip(0.25 * self.filtered_action[12], -0.30, 0.30))
                    command.height = float(np.clip(-0.19 + 0.04 * self.filtered_action[13], -0.24, -0.14))

                self.controller.run(self.state, command)
                q_base = joint_matrix_to_flat(self.state.joint_angles)
                self.last_q_base = q_base
                targets = q_base + self.residual_scale * self.filtered_action[:12]
            else:
                self.controller.run(self.state, command)
                q_base = joint_matrix_to_flat(self.state.joint_angles)
                self.last_q_base = q_base
                self.prev_action = np.zeros(self.act_dim, dtype=np.float32)
                self.filtered_action = np.zeros(self.act_dim, dtype=np.float32)
                targets = q_base

            for h, q_tgt in zip(self.joint_handles, targets):
                self.sim.setJointTargetPosition(h, float(q_tgt))
            for _ in range(self.substeps):
                self.sim.step()
        except zmq.error.ZMQError as exc:
            self.get_logger().warning(f'ZMQ warning: {exc}')

    def destroy_node(self):
        try:
            if self.sim.getSimulationState() != self.sim.simulation_stopped:
                self.sim.stopSimulation()
            self.sim.setStepping(False)
        except Exception:
            pass
        super().destroy_node()


def main():
    default_model = '/home/arc/dingo_ws/src/dingo_rl/models/dingo_ppo_residual.zip'
    parser = argparse.ArgumentParser(description='Combined Analytical + Residual RL Xbox control')
    parser.add_argument('--model', type=str, default=default_model)
    parser.add_argument('--residual-scale', type=float, default=0.05)
    parser.add_argument('--stairs', nargs='?', const='true', default='false')
    args, unknown = parser.parse_known_args()

    use_stairs = str(args.stairs).lower() in ('1', 'true', 'yes')
    rclpy.init(args=unknown)
    node = ResidualRLJoyCoppeliaNode(
        args.model, residual_scale=args.residual_scale, stairs=use_stairs
    )
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
