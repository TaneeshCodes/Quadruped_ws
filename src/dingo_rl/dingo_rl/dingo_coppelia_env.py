import os
import sys
import time
import zmq
import numpy as np
import gymnasium as gym
from gymnasium import spaces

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


class DingoCoppeliaEnv(gym.Env):
    """Gymnasium environment for training the Dingo quadruped in CoppeliaSim."""

    metadata = {'render_modes': ['human']}

    def __init__(self, action_scale=0.35, max_steps=500, fixed_cmd=None):
        super().__init__()

        self.action_scale = float(action_scale)
        self.max_steps = int(max_steps)
        self.fixed_cmd = fixed_cmd
        self.cmd = np.zeros(3, dtype=np.float32)  # [vx_cmd, vy_cmd, wz_cmd]

        # 12 normalized joint offsets around REST_ANGLES
        self.action_space = spaces.Box(
            low=-1.0, high=1.0, shape=(12,), dtype=np.float32
        )

        # Observation (47): roll, pitch (2) + base lin_vel (3) + base ang_vel (3)
        # + joint pos err (12) + joint vel (12) + prev_action (12) + cmd (3)
        self.observation_space = spaces.Box(
            low=-np.inf, high=np.inf, shape=(47,), dtype=np.float32
        )

        self._connect()
        self.substeps = 1

        self.step_count = 0
        self.prev_action = np.zeros(12, dtype=np.float32)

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
        raise RuntimeError(
            'Dingo base object not found in CoppeliaSim scene. '
            'Spawn dingo first before starting RL training.'
        )

    def _disable_self_collision(self):
        shapes = self.sim.getObjectsInTree(
            self.base_handle, self.sim.sceneobject_shape, 0
        )
        for s in shapes:
            if self.sim.getObjectInt32Param(s, self.sim.shapeintparam_respondable):
                self.sim.setObjectInt32Param(
                    s, self.sim.shapeintparam_respondable_mask, 0xFF00
                )

    def _get_obs_and_pose(self):
        pos = np.array(self.sim.getObjectPosition(self.base_handle, -1), dtype=np.float32)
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

        # Rotate world linear velocity into body yaw frame for forward/lateral speed
        yaw = float(ori[2])
        cy, sy = np.cos(yaw), np.sin(yaw)
        vx_body = cy * lin_vel[0] + sy * lin_vel[1]
        vy_body = -sy * lin_vel[0] + cy * lin_vel[1]
        body_vel = np.array([vx_body, vy_body, lin_vel[2]], dtype=np.float32)

        obs = np.concatenate([
            ori[:2],          # roll, pitch
            body_vel,         # vx, vy, vz in body frame
            ang_vel,          # wx, wy, wz
            q - REST_ANGLES,  # joint offsets from standing pose
            dq,               # joint velocities
            self.prev_action, # previous action
            self.cmd,         # [vx_cmd, vy_cmd, wz_cmd]
        ]).astype(np.float32)

        return obs, pos, ori, body_vel, ang_vel, dq

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)

        for attempt in range(2):
            try:
                if self.sim.getSimulationState() != self.sim.simulation_stopped:
                    self.sim.stopSimulation()
                    while self.sim.getSimulationState() != self.sim.simulation_stopped:
                        time.sleep(0.02)

                self.sim.setStepping(True)
                self.sim.setFloatParam(self.sim.floatparam_simulation_time_step, 0.02)
                dt = self.sim.getFloatParam(self.sim.floatparam_simulation_time_step)
                self.substeps = max(1, int(round(0.02 / max(dt, 1e-4))))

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

        if self.fixed_cmd is not None:
            self.cmd = np.asarray(self.fixed_cmd, dtype=np.float32)
        elif self.np_random.random() < 0.15:
            # Practice standing completely still
            self.cmd = np.zeros(3, dtype=np.float32)
        else:
            vx_c = self.np_random.uniform(-0.35, 0.35)
            vy_c = self.np_random.uniform(-0.20, 0.20)
            wz_c = self.np_random.uniform(-0.80, 0.80)
            self.cmd = np.array([vx_c, vy_c, wz_c], dtype=np.float32)

        obs, _, _, _, _, _ = self._get_obs_and_pose()
        return obs, {}

    def step(self, action):
        action = np.clip(np.asarray(action, dtype=np.float32), -1.0, 1.0)
        targets = REST_ANGLES + self.action_scale * action

        try:
            for h, q_tgt in zip(self.joint_handles, targets):
                self.sim.setJointTargetPosition(h, float(q_tgt))

            for _ in range(self.substeps):
                self.sim.step()

            self.step_count += 1
            obs, pos, ori, body_vel, ang_vel, dq = self._get_obs_and_pose()
        except zmq.error.ZMQError:
            self._connect()
            obs = np.zeros(47, dtype=np.float32)
            return obs, 0.0, False, True, {'x': 0.0, 'vx': 0.0, 'z': 0.215, 'zmq_reset': True}

        roll, pitch = float(ori[0]), float(ori[1])
        z = float(pos[2])
        vx, vy = float(body_vel[0]), float(body_vel[1])
        wz = float(ang_vel[2])

        vx_cmd, vy_cmd, wz_cmd = float(self.cmd[0]), float(self.cmd[1]), float(self.cmd[2])

        # Multi-directional velocity + yaw-rate tracking rewards
        lin_err2 = (vx - vx_cmd) ** 2 + (vy - vy_cmd) ** 2
        vel_reward = 2.0 * float(np.exp(-lin_err2 / 0.15))
        yaw_reward = 1.0 * float(np.exp(-((wz - wz_cmd) ** 2) / 0.30))
        upright_reward = 0.5 - 2.0 * (roll ** 2 + pitch ** 2)
        height_penalty = -5.0 * ((z - 0.215) ** 2)
        smooth_penalty = -0.03 * float(np.sum((action - self.prev_action) ** 2))
        vel_pen = -0.001 * float(np.sum(dq ** 2))

        reward = (
            vel_reward
            + yaw_reward
            + upright_reward
            + height_penalty
            + smooth_penalty
            + vel_pen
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
