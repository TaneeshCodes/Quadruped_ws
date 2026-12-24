import numpy as np


class SimulatedBNO085:
    """Models an Adafruit BNO085 IMU in CoppeliaSim for sim-to-real RL training.

    Outputs body-frame:
      - Euler orientation [yaw, pitch, roll] (from Rotation Vector)
      - Angular velocity [wx, wy, wz] (from Gyroscope)
      - Linear acceleration [ax, ay, az] (from Linear Acceleration, gravity removed)
    with realistic BNO085 noise, per-episode bias, and optional 1-step latency.
    """

    def __init__(self, dt=0.02, add_noise=True, use_latency=True):
        self.dt = float(dt)
        self.add_noise = bool(add_noise)
        self.use_latency = bool(use_latency)

        self.prev_body_vel = np.zeros(3, dtype=np.float32)
        self.ori_bias = np.zeros(3, dtype=np.float32)
        self.gyro_bias = np.zeros(3, dtype=np.float32)
        self.accel_bias = np.zeros(3, dtype=np.float32)

        self._delayed_reading = None

    def reset(self, rng=None):
        self.prev_body_vel = np.zeros(3, dtype=np.float32)
        self._delayed_reading = None
        if self.add_noise and rng is not None:
            self.ori_bias = rng.uniform(-0.02, 0.02, size=3).astype(np.float32)
            self.gyro_bias = rng.uniform(-0.01, 0.01, size=3).astype(np.float32)
            self.accel_bias = rng.uniform(-0.05, 0.05, size=3).astype(np.float32)
        else:
            self.ori_bias = np.zeros(3, dtype=np.float32)
            self.gyro_bias = np.zeros(3, dtype=np.float32)
            self.accel_bias = np.zeros(3, dtype=np.float32)

    def read(self, sim, base_handle, rng=None):
        m = sim.getObjectMatrix(base_handle, -1)
        R = np.array([
            [m[0], m[1], m[2]],
            [m[4], m[5], m[6]],
            [m[8], m[9], m[10]],
        ], dtype=np.float32)

        pitch = -float(np.arcsin(np.clip(R[2, 0], -1.0, 1.0)))
        roll = float(np.arctan2(R[2, 1], R[2, 2]))
        yaw = float(np.arctan2(R[1, 0], R[0, 0]))
        euler_ypr = np.array([yaw, pitch, roll], dtype=np.float32)

        lin_vel_w, ang_vel_w = sim.getObjectVelocity(base_handle)
        lin_vel_b = R.T @ np.array(lin_vel_w, dtype=np.float32)
        gyro_b = R.T @ np.array(ang_vel_w, dtype=np.float32)

        lin_accel_b = (lin_vel_b - self.prev_body_vel) / max(self.dt, 1e-4)
        self.prev_body_vel = lin_vel_b.copy()

        if self.add_noise and rng is not None:
            euler_ypr = euler_ypr + self.ori_bias + rng.normal(0.0, 0.005, size=3).astype(np.float32)
            gyro_b = gyro_b + self.gyro_bias + rng.normal(0.0, 0.015, size=3).astype(np.float32)
            lin_accel_b = lin_accel_b + self.accel_bias + rng.normal(0.0, 0.15, size=3).astype(np.float32)

        current = (euler_ypr, gyro_b, lin_accel_b, lin_vel_b)
        if not self.use_latency:
            return current

        if self._delayed_reading is None:
            self._delayed_reading = current
            return current

        out = self._delayed_reading
        self._delayed_reading = current
        return out
