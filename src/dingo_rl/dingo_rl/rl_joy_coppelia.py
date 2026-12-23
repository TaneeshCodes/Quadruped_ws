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


class RLJoyCoppeliaNode(Node):
    """Runs a trained PPO policy in CoppeliaSim gated by the Xbox Left Joystick."""

    def __init__(self, model_path, action_scale=0.35, speed_scale=0.65):
        super().__init__('rl_joy_coppelia')

        self.action_scale = float(action_scale)
        self.speed_scale = float(speed_scale)
        self.model = PPO.load(model_path)
        self.get_logger().info(f'Loaded PPO policy: {model_path}')

        self.client = RemoteAPIClient()
        try:
            self.client.socket.setsockopt(zmq.RCVTIMEO, 10000)
        except Exception:
            pass
        self.sim = self.client.require('sim')

        self.base_handle = self._find_base_handle()
        self.joint_handles = [self.sim.getObject('/' + j) for j in JOINT_ORDER]
        dt = self.sim.getFloatParam(self.sim.floatparam_simulation_time_step)
        self.substeps = max(1, int(round(0.02 / max(dt, 1e-4))))
        self._reset_robot()

        self.walking = False
        self.cmd = np.zeros(3, dtype=np.float32)  # [vx_cmd, vy_cmd, wz_cmd]
        self.prev_reset_btn = 0
        self.prev_action = np.zeros(12, dtype=np.float32)
        self.obs_dim = int(self.model.observation_space.shape[0])

        self.joy_sub = self.create_subscription(Joy, '/joy', self._joy_cb, 10)
        self.timer = self.create_timer(1.0 / 50.0, self._tick)

        self.get_logger().info(
            'Ready! Use Left Stick (fwd/back/strafe) and Right Stick (turn), press A to reset pose.'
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

        self.prev_action = np.zeros(12, dtype=np.float32)
        self.sim.startSimulation()
        for _ in range(3):
            self.sim.step()

    def _joy_cb(self, msg):
        vx = float(msg.axes[1]) * 0.35 * self.speed_scale if len(msg.axes) > 1 else 0.0
        vy = float(msg.axes[0]) * 0.20 * self.speed_scale if len(msg.axes) > 0 else 0.0
        wz = float(msg.axes[3]) * 0.80 * self.speed_scale if len(msg.axes) > 3 else 0.0

        self.cmd = np.array([vx, vy, wz], dtype=np.float32)
        was_walking = self.walking
        self.walking = bool(np.linalg.norm(self.cmd) > 0.03)
        if self.walking != was_walking:
            self.get_logger().info(
                'RL Walking: ON' if self.walking else 'RL Walking: OFF (Standing)'
            )

        if len(msg.buttons) > 0:
            reset_btn = int(msg.buttons[0])
            if reset_btn == 1 and self.prev_reset_btn == 0:
                self.get_logger().info('Resetting Dingo pose...')
                self._reset_robot()
            self.prev_reset_btn = reset_btn

    def _get_obs(self):
        ori = np.array(self.sim.getObjectOrientation(self.base_handle, -1), dtype=np.float32)
        lin_vel, ang_vel = self.sim.getObjectVelocity(self.base_handle)
        lin_vel = np.array(lin_vel, dtype=np.float32)
        ang_vel = np.array(ang_vel, dtype=np.float32)

        q = np.array(
            [self.sim.getJointPosition(h) for h in self.joint_handles],
            dtype=np.float32,
        )
        dq = np.array(
            [self.sim.getJointVelocity(h) for h in self.joint_handles],
            dtype=np.float32,
        )

        yaw = float(ori[2])
        cy, sy = np.cos(yaw), np.sin(yaw)
        vx_body = cy * lin_vel[0] + sy * lin_vel[1]
        vy_body = -sy * lin_vel[0] + cy * lin_vel[1]
        body_vel = np.array([vx_body, vy_body, lin_vel[2]], dtype=np.float32)

        base_obs = np.concatenate([
            ori[:2],
            body_vel,
            ang_vel,
            q - REST_ANGLES,
            dq,
            self.prev_action,
        ]).astype(np.float32)
        if self.obs_dim >= 47:
            return np.concatenate([base_obs, self.cmd]).astype(np.float32)
        return base_obs

    def _tick(self):
        try:
            if self.walking:
                obs = self._get_obs()
                action, _ = self.model.predict(obs, deterministic=True)
                action = np.clip(np.asarray(action, dtype=np.float32), -1.0, 1.0)
                targets = REST_ANGLES + self.action_scale * action
                self.prev_action = action
            else:
                self.prev_action = np.zeros(12, dtype=np.float32)
                targets = REST_ANGLES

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
    default_model = (
        '/home/arc/dingo_ws/src/dingo_rl/models/dingo_ppo_omni.zip'
    )
    parser = argparse.ArgumentParser(description='Control Dingo RL policy with Xbox Joystick')
    parser.add_argument('--model', type=str, default=default_model)
    parser.add_argument('--speed-scale', type=float, default=1.0)
    args, unknown = parser.parse_known_args()

    rclpy.init(args=unknown)
    node = RLJoyCoppeliaNode(args.model, speed_scale=args.speed_scale)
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
