import os
import sys
import time
import zmq
import numpy as np
import gymnasium as gym
from gymnasium import spaces

from dingo_control.Config import Configuration
from dingo_control.Controller import Controller
from dingo_control.Command import Command
from dingo_control.Kinematics import four_legs_inverse_kinematics
from dingo_control.State import State, BehaviorState
from bno085_sim import SimulatedBNO085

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


class _DummyPublisher:
    def publish(self, _msg):
        pass


class _DummyLogger:
    def info(self, _msg):
        pass


class _DummyNode:
    def create_publisher(self, *_args, **_kwargs):
        return _DummyPublisher()

    def get_clock(self):
        class _Clock:
            def now(self):
                class _Time:
                    def to_msg(self):
                        return None
                return _Time()
        return _Clock()

    def get_logger(self):
        return _DummyLogger()


def joint_matrix_to_flat(joint_angles):
    """Convert (3, 4) matrix [FR, FL, RR, RL] x [theta1..3] to flat 12-vector."""
    return np.array([
        float(joint_angles[row, col])
        for col in range(4)
        for row in range(3)
    ], dtype=np.float32)


class DingoResidualCoppeliaEnv(gym.Env):
    """Residual RL on top of Dingo's analytical IK/trot Controller in CoppeliaSim."""

    metadata = {'render_modes': ['human']}

    def __init__(
        self,
        residual_scale=0.05,
        max_steps=500,
        fixed_cmd=None,
        vx_range=(-0.30, 0.30),
    ):
        super().__init__()

        self.residual_scale = float(residual_scale)
        self.max_steps = int(max_steps)
        self.fixed_cmd = fixed_cmd
        self.vx_range = tuple(float(x) for x in vx_range)
        self.cmd = np.zeros(3, dtype=np.float32)  # [vx_cmd, vy_cmd, wz_cmd]

        self.action_space = spaces.Box(
            low=-1.0, high=1.0, shape=(12,), dtype=np.float32
        )
        self.observation_space = spaces.Box(
            low=-np.inf, high=np.inf, shape=(47,), dtype=np.float32
        )

        self.config = Configuration()
        self.dummy_node = _DummyNode()
        self.controller = Controller(
            self.dummy_node, self.config, four_legs_inverse_kinematics
        )
        self.state = State()
        self.state.foot_locations = (
            self.config.default_stance
            + np.array([0.0, 0.0, self.state.height])[:, np.newaxis]
        )

        self._connect()
        dt = self.sim.getFloatParam(self.sim.floatparam_simulation_time_step)
        self.substeps = max(1, int(round(0.02 / max(dt, 1e-4))))

        self.imu = SimulatedBNO085(dt=0.02, add_noise=True, use_latency=True)
        self.step_count = 0
        self.prev_action = np.zeros(12, dtype=np.float32)
        self.last_q_base = REST_ANGLES.copy()

    def _connect(self):
        last_err = None
        for _ in range(5):
            try:
                self.client = RemoteAPIClient()
                try:
                    self.client.socket.setsockopt(zmq.RCVTIMEO, 30000)
                except Exception:
                    pass
                self.sim = self.client.require('sim')
                self.base_handle = self._find_base_handle()
                self.joint_handles = [self.sim.getObject('/' + j) for j in JOINT_ORDER]
                self._disable_self_collision()
                return
            except Exception as exc:
                last_err = exc
                time.sleep(2.0)
        raise last_err

    def _find_base_handle(self):
        for candidate in ('/base_link_respondable', '/base_link', '/dingo'):
            h = self.sim.getObject(candidate, {'noError': True})
            if h != -1:
                return h
        raise RuntimeError('Dingo not found in CoppeliaSim scene.')

    def _disable_self_collision(self):
        shapes = self.sim.getObjectsInTree(
            self.base_handle, self.sim.sceneobject_shape, 0
        )
        for s in shapes:
            if self.sim.getObjectInt32Param(s, self.sim.shapeintparam_respondable):
                self.sim.setObjectInt32Param(
                    s, self.sim.shapeintparam_respondable_mask, 0xFF00
                )

    def _get_body_euler(self):
        m = self.sim.getObjectMatrix(self.base_handle, -1)
        pitch = -float(np.arcsin(np.clip(m[8], -1.0, 1.0)))
        roll = float(np.arctan2(m[9], m[10]))
        yaw = float(np.arctan2(m[4], m[0]))
        return np.array([yaw, pitch, roll], dtype=np.float32)

    def _step_base_controller(self, euler_ypr):
        self.state.euler_orientation = euler_ypr
        command = Command()
        command.horizontal_velocity = np.array([self.cmd[0], self.cmd[1]])
        command.yaw_rate = float(self.cmd[2])
        command.height = -0.20

        moving = np.linalg.norm(command.horizontal_velocity) > 0.03 or abs(command.yaw_rate) > 0.03
        self.state.behavior_state = BehaviorState.TROT if moving else BehaviorState.REST
        self.controller.run(self.state, command)
        return joint_matrix_to_flat(self.state.joint_angles)

    def _get_obs_and_pose(self):
        pos = np.array(self.sim.getObjectPosition(self.base_handle, -1), dtype=np.float32)
        euler_ypr, gyro_b, lin_accel_b, body_vel = self.imu.read(
            self.sim, self.base_handle, self.np_random
        )

        q = np.array([self.sim.getJointPosition(h) for h in self.joint_handles], dtype=np.float32)
        dq = np.array([self.sim.getJointVelocity(h) for h in self.joint_handles], dtype=np.float32)

        obs = np.concatenate([
            np.array([euler_ypr[2], euler_ypr[1]], dtype=np.float32),  # roll, pitch (BNO085)
            lin_accel_b,                                               # ax, ay, az (BNO085)
            gyro_b,                                                    # wx, wy, wz (BNO085)
            q - self.last_q_base,
            dq,
            self.prev_action,
            self.cmd,
        ]).astype(np.float32)

        return obs, pos, euler_ypr, body_vel, gyro_b, dq

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)

        self.state = State()
        self.state.foot_locations = (
            self.config.default_stance
            + np.array([0.0, 0.0, self.state.height])[:, np.newaxis]
        )
        if self.fixed_cmd is not None:
            self.cmd = np.asarray(self.fixed_cmd, dtype=np.float32)
        elif self.np_random.random() < 0.10:
            self.cmd = np.zeros(3, dtype=np.float32)
        else:
            vx_c = self.np_random.uniform(self.vx_range[0], self.vx_range[1])
            vy_c = self.np_random.uniform(-0.15, 0.15)
            wz_c = self.np_random.uniform(-0.70, 0.70)
            self.cmd = np.array([vx_c, vy_c, wz_c], dtype=np.float32)

        for attempt in range(2):
            try:
                if self.sim.getSimulationState() != self.sim.simulation_stopped:
                    self.sim.stopSimulation()
                    while self.sim.getSimulationState() != self.sim.simulation_stopped:
                        time.sleep(0.02)

                self.sim.setStepping(True)
                self.sim.setObjectPosition(self.base_handle, -1, [0.0, 0.0, 0.25])
                self.sim.setObjectOrientation(self.base_handle, -1, [0.0, 0.0, 0.0])

                for h, q in zip(self.joint_handles, REST_ANGLES):
                    self.sim.setObjectInt32Param(
                        h, self.sim.jointintparam_dynctrlmode, self.sim.jointdynctrl_position
                    )
                    self.sim.setJointPosition(h, float(q))
                    self.sim.setJointTargetPosition(h, float(q))

                self.sim.startSimulation()
                for _ in range(3):
                    self.sim.step()
                break
            except zmq.error.ZMQError:
                if attempt == 1:
                    raise
                self._connect()

        self.step_count = 0
        self.prev_action = np.zeros(12, dtype=np.float32)
        self.last_q_base = REST_ANGLES.copy()
        self.imu.reset(self.np_random)
        obs, _, _, _, _, _ = self._get_obs_and_pose()
        return obs, {}

    def step(self, action):
        action = np.clip(np.asarray(action, dtype=np.float32), -1.0, 1.0)
        try:
            euler_ypr = self._get_body_euler()
            q_base = self._step_base_controller(euler_ypr)
            self.last_q_base = q_base
            targets = q_base + self.residual_scale * action

            for h, q_tgt in zip(self.joint_handles, targets):
                self.sim.setJointTargetPosition(h, float(q_tgt))

            for _ in range(self.substeps):
                self.sim.step()

            self.step_count += 1
            obs, pos, euler_ypr, body_vel, ang_vel, dq = self._get_obs_and_pose()
        except zmq.error.ZMQError:
            self._connect()
            obs = np.zeros(47, dtype=np.float32)
            return obs, 0.0, False, True, {'x': 0.0, 'vx': 0.0, 'z': 0.215, 'zmq_reset': True}

        roll, pitch = float(euler_ypr[2]), float(euler_ypr[1])
        z = float(pos[2])
        vx, vy = float(body_vel[0]), float(body_vel[1])
        wz = float(ang_vel[2])

        vx_cmd, vy_cmd, wz_cmd = float(self.cmd[0]), float(self.cmd[1]), float(self.cmd[2])

        lin_err2 = (vx - vx_cmd) ** 2 + (vy - vy_cmd) ** 2
        vel_reward = 2.0 * float(np.exp(-lin_err2 / 0.15))
        yaw_reward = 1.0 * float(np.exp(-((wz - wz_cmd) ** 2) / 0.30))
        upright_reward = 0.5 - 2.0 * (roll ** 2 + pitch ** 2)
        height_penalty = -5.0 * ((z - 0.215) ** 2)
        residual_pen = -0.08 * float(np.sum(action ** 2))
        smooth_penalty = -0.10 * float(np.sum((action - self.prev_action) ** 2))

        reward = (
            vel_reward
            + yaw_reward
            + upright_reward
            + height_penalty
            + residual_pen
            + smooth_penalty
        )

        terminated = bool(z < 0.11 or abs(roll) > 0.7 or abs(pitch) > 0.7)
        if terminated:
            reward -= 10.0

        truncated = bool(self.step_count >= self.max_steps)
        self.prev_action = action

        info = {'x': float(pos[0]), 'vx': vx, 'z': z}
        return obs, float(reward), terminated, truncated, info

    def close(self):
        try:
            if self.sim.getSimulationState() != self.sim.simulation_stopped:
                self.sim.stopSimulation()
            self.sim.setStepping(False)
        except Exception:
            pass
