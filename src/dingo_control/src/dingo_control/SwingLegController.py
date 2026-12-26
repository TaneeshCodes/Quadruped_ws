import numpy as np
from transforms3d.euler import euler2mat

class SwingController:
    def __init__(self, config):
        self.config = config

    def raibert_touchdown_location(
        self, leg_index, command
    ):
        delta_p_2d = (
            self.config.alpha
            * self.config.stance_ticks
            * self.config.dt
            * command.horizontal_velocity
        )
        delta_p = np.array([delta_p_2d[0], delta_p_2d[1], 0])
        theta = (
            self.config.beta
            * self.config.stance_ticks
            * self.config.dt
            * command.yaw_rate
        )
        R = euler2mat(0, 0, theta)
        return R @ self.config.default_stance[:, leg_index] + delta_p


    def swing_height(self, swing_phase, triangular=False):
        if triangular:
            if swing_phase < 0.5:
                return swing_phase / 0.5 * self.config.z_clearance
            return self.config.z_clearance * (1.0 - (swing_phase - 0.5) / 0.5)
        # Smooth raised-cosine arc: zero vertical velocity at liftoff, apex, and touchdown
        return 0.5 * self.config.z_clearance * (1.0 - np.cos(2.0 * np.pi * swing_phase))


    def next_foot_location(
        self,
        swing_prop,
        leg_index,
        state,
        command,
    ):
        assert swing_prop >= 0 and swing_prop <= 1
        foot_location = state.foot_locations[:, leg_index]
        swing_height_ = self.swing_height(swing_prop)
        touchdown_location = self.raibert_touchdown_location(leg_index, command)
        time_left = self.config.dt * (
            self.config.swing_ticks * (1.0 - swing_prop) + 1.0
        )
        v = (touchdown_location - foot_location) / time_left * np.array([1, 1, 0])
        delta_foot_location = v * self.config.dt
        z_vector = np.array([0, 0, swing_height_ + command.height])
        return foot_location * np.array([1, 1, 0]) + z_vector + delta_foot_location
