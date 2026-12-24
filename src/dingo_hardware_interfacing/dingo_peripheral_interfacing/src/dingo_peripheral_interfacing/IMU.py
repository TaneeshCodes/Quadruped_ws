#!/usr/bin/env python3

import math as m
import time
import numpy as np


def _quat_to_euler(qx, qy, qz, qw):
    """Convert quaternion (x, y, z, w) to (yaw, pitch, roll) in radians."""
    sinr_cosp = 2.0 * (qw * qx + qy * qz)
    cosr_cosp = 1.0 - 2.0 * (qx * qx + qy * qy)
    roll = m.atan2(sinr_cosp, cosr_cosp)

    sinp = 2.0 * (qw * qy - qz * qx)
    sinp = max(-1.0, min(1.0, sinp))
    pitch = m.asin(sinp)

    siny_cosp = 2.0 * (qw * qz + qx * qy)
    cosy_cosp = 1.0 - 2.0 * (qy * qy + qz * qz)
    yaw = m.atan2(siny_cosp, cosy_cosp)
    return yaw, pitch, roll


class IMU:
    """Hardware IMU interface supporting Adafruit BNO085 (default) and BNO055."""

    def __init__(self, sensor_type='bno085', address=0x4A):
        import board

        self.i2c = board.I2C()
        self.sensor_type = sensor_type.lower()
        self.last_euler = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        self.last_gyro = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        self.last_lin_accel = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        self.start_time = time.time()

        if self.sensor_type == 'bno085':
            from adafruit_bno08x import (
                BNO_REPORT_GYROSCOPE,
                BNO_REPORT_LINEAR_ACCELERATION,
                BNO_REPORT_ROTATION_VECTOR,
            )
            from adafruit_bno08x.i2c import BNO08X_I2C

            self.sensor = BNO08X_I2C(self.i2c, address=address)
            self.sensor.enable_feature(BNO_REPORT_ROTATION_VECTOR)
            self.sensor.enable_feature(BNO_REPORT_GYROSCOPE)
            self.sensor.enable_feature(BNO_REPORT_LINEAR_ACCELERATION)
        else:
            import adafruit_bno055

            self.sensor = adafruit_bno055.BNO055_I2C(self.i2c)

    def read_orientation(self):
        """Read Euler orientation [yaw, pitch, roll] in radians."""
        if self.sensor_type == 'bno085':
            try:
                qx, qy, qz, qw = self.sensor.quaternion
                yaw, pitch, roll = _quat_to_euler(qx, qy, qz, qw)
                self.last_euler = np.array([yaw, pitch, roll], dtype=np.float32)
            except Exception:
                pass
            return self.last_euler

        try:
            yaw, pitch, roll = self.sensor.euler
            yaw = m.radians(360 - yaw)
            pitch = m.radians(-pitch)
            roll = m.radians(roll - 30)
            self.last_euler = np.array([yaw, pitch, roll], dtype=np.float32)
        except Exception:
            pass
        return self.last_euler

    def read_imu(self):
        """Read full BNO085 state: (euler_ypr, gyro_xyz, lin_accel_xyz)."""
        euler = self.read_orientation()
        if self.sensor_type == 'bno085':
            try:
                gx, gy, gz = self.sensor.gyro
                self.last_gyro = np.array([gx, gy, gz], dtype=np.float32)
            except Exception:
                pass
            try:
                ax, ay, az = self.sensor.linear_acceleration
                self.last_lin_accel = np.array([ax, ay, az], dtype=np.float32)
            except Exception:
                pass
        return euler, self.last_gyro, self.last_lin_accel
