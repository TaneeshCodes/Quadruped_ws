#!/usr/bin/env python3

import time
import numpy as np
import board
import adafruit_bno055
import math as m


class IMU:
    def __init__(self):
        self.i2c = board.I2C()
        self.sensor = adafruit_bno055.BNO055_I2C(self.i2c)
        self.last_euler = np.array([0, 0, 0])
        self.start_time = time.time()

    def read_orientation(self):
        """Read BNO055 Euler orientation and return adjusted angles."""
        try:
            yaw, pitch, roll = self.sensor.euler

            yaw = m.radians(360 - yaw)
            pitch = m.radians(-pitch)
            roll = m.radians(roll - 30)

            self.last_euler = [yaw, pitch, roll]

        except Exception:
            self.last_euler = np.array([0, 0, 0])

        return self.last_euler
