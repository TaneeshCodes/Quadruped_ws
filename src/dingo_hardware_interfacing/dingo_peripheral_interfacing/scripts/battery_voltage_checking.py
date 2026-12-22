#!/usr/bin/env python3

import signal
import subprocess
import sys
import time

import RPi.GPIO as GPIO
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64, Bool


def shutdown():
    GPIO.cleanup()
    print("BATTERY VOLTAGE TOO LOW. COMMENCING SHUTDOWN PROCESS")
    time.sleep(5)
    subprocess.run(["sudo", "shutdown", "-h", "now"])


class BatteryMonitor(Node):
    def __init__(self):
        super().__init__("battery_monitor")

        self.estop_pin = 5
        self.battery_pins = [6, 13, 19]

        GPIO.setmode(GPIO.BCM)
        GPIO.setup(self.estop_pin, GPIO.IN)
        for pin in self.battery_pins:
            GPIO.setup(pin, GPIO.IN)

        self.battery_pub = self.create_publisher(
            Float64, "/battery_percentage", 10
        )
        self.estop_pub = self.create_publisher(
            Bool, "/emergency_stop_status", 10
        )

        self.current_estop_bit = 0
        self.low_battery_detections = 0

        initial_estop = GPIO.input(self.estop_pin)
        self.current_estop_bit = initial_estop
        self.publish_estop(initial_estop)

        self.timer = self.create_timer(1.0 / 50.0, self.poll_gpio)

    def publish_estop(self, value):
        msg = Bool()
        msg.data = bool(value)
        self.estop_pub.publish(msg)

    def poll_gpio(self):
        try:
            estop_bit = GPIO.input(self.estop_pin)
            battery_bits = [GPIO.input(pin) for pin in self.battery_pins]

            print("estop:", estop_bit)
            print("bit1:", battery_bits[0])
            print("bit2:", battery_bits[1])
            print("bit3:", battery_bits[2])

            if estop_bit != self.current_estop_bit:
                self.current_estop_bit = estop_bit
                self.publish_estop(estop_bit)

            num = int("".join(str(bit) for bit in battery_bits), 2)
            value = num / 8.0 if num < 7 else 1.0

            msg = Float64()
            msg.data = value
            self.battery_pub.publish(msg)

            if value == 0.0:
                self.low_battery_detections += 1
                if self.low_battery_detections > 30:
                    # Automatic shutdown intentionally remains disabled.
                    print("Would shut down if activated")
            elif self.low_battery_detections > 0:
                self.low_battery_detections -= 1

        except Exception as exc:
            self.get_logger().error(f"GPIO polling error: {exc}")

    def destroy_node(self):
        try:
            GPIO.cleanup()
        finally:
            super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = BatteryMonitor()

    def handle_signal(signum, frame):
        rclpy.shutdown()

    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
