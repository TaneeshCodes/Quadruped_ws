import os
import sys

import rclpy
from rclpy.node import Node
from pynput import keyboard
from sensor_msgs.msg import Joy


class KeyboardNode(Node):
    """ROS 2 node that translates keyboard input into sensor_msgs/Joy messages."""

    def __init__(self):
        super().__init__('keyboard_input_listener')
        self.speed_multiplier = 1.0
        self.joystick_message_pub = self.create_publisher(Joy, 'joy', 10)

        self.current_joy_message = Joy()
        self.current_joy_message.axes = [0.0] * 8
        self.current_joy_message.buttons = [0] * 11

        self.keyboard_listener = keyboard.Listener(
            on_press=self.on_press,
            on_release=self.on_release,
        )
        self.keyboard_listener.start()

        self.timer = self.create_timer(1.0 / 30.0, self.publish_current_command)
        self.get_logger().info('Keyboard input listener started (publishing on /joy).')

    def on_press(self, key):
        if hasattr(key, 'char'):
            key = key.char
        msg = self.current_joy_message

        if key == keyboard.Key.shift:
            self.speed_multiplier = 2.0
        elif key in ('w', 'W'):
            msg.axes[1] = 0.5 * self.speed_multiplier
        elif key in ('s', 'S'):
            msg.axes[1] = -0.5 * self.speed_multiplier
        elif key in ('a', 'A'):
            msg.axes[0] = 0.5 * self.speed_multiplier
        elif key in ('d', 'D'):
            msg.axes[0] = -0.5 * self.speed_multiplier
        elif key == '1':
            msg.buttons[5] = 1
        elif key == '2':
            msg.buttons[0] = 1
        elif key == keyboard.Key.backspace:
            msg.buttons[4] = 1
        elif key == keyboard.Key.up:
            msg.axes[4] = 0.5 * self.speed_multiplier
        elif key == keyboard.Key.down:
            msg.axes[4] = -0.5 * self.speed_multiplier
        elif key == keyboard.Key.left:
            msg.axes[3] = 0.5 * self.speed_multiplier
        elif key == keyboard.Key.right:
            msg.axes[3] = -0.5 * self.speed_multiplier
        elif key == '0':
            msg.axes[7] = 1.0
        elif key == '9':
            msg.axes[7] = -1.0
        elif key == '8':
            msg.axes[6] = 1.0
        elif key == '7':
            msg.axes[6] = -1.0

    def on_release(self, key):
        if hasattr(key, 'char'):
            key = key.char
        msg = self.current_joy_message

        if key == keyboard.Key.shift:
            self.speed_multiplier = 1.0
        elif key in ('w', 'W', 's', 'S'):
            msg.axes[1] = 0.0
        elif key in ('a', 'A', 'd', 'D'):
            msg.axes[0] = 0.0
        elif key == '1':
            msg.buttons[5] = 0
        elif key == '2':
            msg.buttons[0] = 0
        elif key == keyboard.Key.backspace:
            msg.buttons[4] = 0
        elif key in (keyboard.Key.up, keyboard.Key.down):
            msg.axes[4] = 0.0
        elif key in (keyboard.Key.left, keyboard.Key.right):
            msg.axes[3] = 0.0
        elif key in ('0', '9'):
            msg.axes[7] = 0.0
        elif key in ('8', '7'):
            msg.axes[6] = 0.0

    def publish_current_command(self):
        self.current_joy_message.header.stamp = self.get_clock().now().to_msg()
        self.joystick_message_pub.publish(self.current_joy_message)

    def destroy_node(self):
        self.keyboard_listener.stop()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)

    if not os.getenv('DISPLAY'):
        node = Node('keyboard_input_listener')
        node.get_logger().fatal(
            'No DISPLAY environment variable set. '
            'The keyboard node requires a connected display.'
        )
        node.destroy_node()
        rclpy.shutdown()
        sys.exit(1)

    node = KeyboardNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
