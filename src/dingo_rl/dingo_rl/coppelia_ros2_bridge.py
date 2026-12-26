import os
import sys
import time
import zmq
import numpy as np

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from geometry_msgs.msg import Vector3
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64MultiArray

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

# CoppeliaSim simURDF.import ignores axis="0 0 -1" on FR_theta1/RR_theta1,
# so negate those two joints at the sim boundary to match Kinematics.py.
JOINT_SIGNS = [
    -1.0, 1.0, 1.0,
    1.0, 1.0, 1.0,
    -1.0, 1.0, 1.0,
    1.0, 1.0, 1.0,
]

REST_ANGLES = [
    0.0, 0.9282, -0.2813,
    0.0, 0.9282, -0.2813,
    0.0, 0.7257, -0.3407,
    0.0, 0.7257, -0.3407,
]


class CoppeliaROS2Bridge(Node):
    """Bridges ROS 2 /dingo_position_controller/commands to CoppeliaSim joints."""

    def __init__(self):
        super().__init__('coppelia_ros2_bridge')

        self.client = RemoteAPIClient()
        try:
            self.client.socket.setsockopt(zmq.RCVTIMEO, 10000)
        except Exception:
            pass
        self.sim = self.client.require('sim')

        self.base_handle = self._find_base_handle()
        self.joint_handles = [self.sim.getObject('/' + j) for j in JOINT_ORDER]
        self._init_robot_in_scene()
        dt = self.sim.getFloatParam(self.sim.floatparam_simulation_time_step)
        self.substeps = max(1, int(round(0.02 / max(dt, 1e-4))))
        self.get_logger().info(f'CoppeliaSim sim_dt={dt:.4f}s, substeps={self.substeps}')

        self.latest_cmd = list(REST_ANGLES)
        self.prev_cmd = list(REST_ANGLES)
        self.cmd_sub = self.create_subscription(
            Float64MultiArray,
            '/dingo_position_controller/commands',
            self._cmd_callback,
            1,
        )
        self.joint_pub = self.create_publisher(JointState, '/joint_states', 10)
        self.imu_pub = self.create_publisher(Vector3, '/sim_imu_euler', 10)

        self.get_logger().info(
            'CoppeliaSim ROS 2 bridge active (1:1 lock-stepped to /dingo_position_controller/commands)'
        )

    def _find_base_handle(self):
        for candidate in ('/base_link_respondable', '/base_link', '/dingo'):
            h = self.sim.getObject(candidate, {'noError': True})
            if h != -1:
                return h
        raise RuntimeError('Dingo not found in CoppeliaSim scene.')

    def _init_robot_in_scene(self):
        if self.sim.getSimulationState() != self.sim.simulation_stopped:
            self.sim.stopSimulation()
            while self.sim.getSimulationState() != self.sim.simulation_stopped:
                time.sleep(0.02)

        self.sim.setStepping(True)
        self.sim.setFloatParam(self.sim.floatparam_simulation_time_step, 0.02)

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

        for h, q, s in zip(self.joint_handles, REST_ANGLES, JOINT_SIGNS):
            self.sim.setObjectInt32Param(
                h, self.sim.jointintparam_dynctrlmode, self.sim.jointdynctrl_position
            )
            self.sim.setJointPosition(h, s * q)
            self.sim.setJointTargetPosition(h, s * q)

        self.sim.startSimulation()
        for _ in range(3):
            self.sim.step()

    def _cmd_callback(self, msg):
        if len(msg.data) == 12:
            self.latest_cmd = [float(x) for x in msg.data]
            self._step_sim()

    def _step_sim(self):
        try:
            n_sub = max(1, self.substeps)
            for s in range(1, n_sub + 1):
                alpha = s / float(n_sub)
                for h, q0, q1, sgn in zip(self.joint_handles, self.prev_cmd, self.latest_cmd, JOINT_SIGNS):
                    self.sim.setJointTargetPosition(h, sgn * (q0 + alpha * (q1 - q0)))
                self.sim.step()
            self.prev_cmd = list(self.latest_cmd)

            # Extract body-frame roll, pitch, yaw from 3x4 transform matrix (row-major)
            m = self.sim.getObjectMatrix(self.base_handle, -1)
            pitch = -float(np.arcsin(np.clip(m[8], -1.0, 1.0)))
            roll = float(np.arctan2(m[9], m[10]))
            yaw = float(np.arctan2(m[4], m[0]))
            imu_msg = Vector3(x=yaw, y=pitch, z=roll)
            self.imu_pub.publish(imu_msg)

            js = JointState()
            js.header.stamp = self.get_clock().now().to_msg()
            js.header.frame_id = 'base_link'
            js.name = list(JOINT_ORDER)
            js.position = [sgn * float(self.sim.getJointPosition(h)) for h, sgn in zip(self.joint_handles, JOINT_SIGNS)]
            js.velocity = [sgn * float(self.sim.getJointVelocity(h)) for h, sgn in zip(self.joint_handles, JOINT_SIGNS)]
            self.joint_pub.publish(js)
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


def main(args=None):
    rclpy.init(args=args)
    node = CoppeliaROS2Bridge()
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
