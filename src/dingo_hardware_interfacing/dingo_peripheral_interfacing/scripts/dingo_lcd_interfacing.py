#!/usr/bin/env python3

import os
import socket
import time

import rclpy
from rclpy.node import Node
from ament_index_python.packages import get_package_share_directory
from dingo_interfaces.msg import ElectricalMeasurements

from PIL import Image, ImageDraw, ImageFont


class MockLCD:
    width = 172
    height = 320

    def Init(self):
        pass

    def clear(self):
        pass

    def ShowImage(self, image):
        if image.size != (self.width, self.height):
            raise ValueError(f"Unexpected mock display image size: {image.size}")

    def module_exit(self):
        pass


class DingoDisplayNode(Node):
    def __init__(self):
        super().__init__("dingo_display_node")

        self.RST = 27
        self.DC = 25
        self.BL = 18
        self.bus = 0
        self.device = 0

        self.ssid = ""
        self.ipAddress = ""
        self.battery_percentage = 0.7

        self.package_share = get_package_share_directory(
            "dingo_peripheral_interfacing"
        )
        self.battery_image_path = os.path.join(
            self.package_share, "lib", "emptybatterystatus_white.png"
        )

        self.declare_parameter("mock_display", False)
        self.mock_display = self.get_parameter("mock_display").value

        if self.mock_display:
            self.disp = MockLCD()
            self.get_logger().warning("Using mock LCD; no SPI/GPIO hardware")
        else:
            import LCD_1inch47
            self.disp = LCD_1inch47.LCD_1inch47()

        self.disp.Init()
        self.disp.clear()

        self.battery_subscription = self.create_subscription(
            ElectricalMeasurements,
            "/electrical_measurements",
            self.update_battery_percentage,
            10,
        )

        # Refresh LCD at 5 Hz; drawing the full screen at 50 Hz is unnecessary.
        self.timer = self.create_timer(0.2, self.update_display)

        self.get_logger().info("Dingo LCD display node initialized")

    def update_battery_percentage(self, message):
        max_voltage = 16.8
        min_voltage = 14.0

        voltage = max(
            min(message.battery_voltage_level, max_voltage),
            min_voltage,
        )

        self.battery_percentage = (
            voltage - min_voltage
        ) / (max_voltage - min_voltage)

    def update_network_info(self):
        try:
            self.ssid = os.popen("iwgetid -r").read().strip() or "N/A"
        except Exception as exc:
            self.get_logger().warning(f"Unable to read Wi-Fi SSID: {exc}")
            self.ssid = "N/A"

        try:
            hostname = socket.gethostname()
            self.ipAddress = socket.gethostbyname(hostname)
        except Exception as exc:
            self.get_logger().warning(f"Unable to resolve IP address: {exc}")
            self.ipAddress = "-:-:-:-"

    def update_display(self):
        try:
            image = Image.new(
                "RGB", (self.disp.height, self.disp.width), "black"
            )
            draw = ImageDraw.Draw(image)

            font_path_02 = "/usr/share/fonts/truetype/Font02.ttf"
            font_path_01 = "/usr/share/fonts/truetype/Font01.ttf"

            try:
                font_small = ImageFont.truetype(font_path_02, 20)
                font_normal = ImageFont.truetype(font_path_02, 25)
                font_large = ImageFont.truetype(font_path_02, 60)
            except OSError:
                self.get_logger().warning(
                    "LCD font files unavailable; using Pillow default font"
                )
                font_small = ImageFont.load_default()
                font_normal = ImageFont.load_default()
                font_large = ImageFont.load_default()

            draw.text(
                (20, 110), "SSID: " + self.ssid,
                fill="WHITE", font=font_normal
            )
            draw.text(
                (20, 135), "IP: " + self.ipAddress,
                fill="WHITE", font=font_normal
            )

            current_time = time.strftime("%I:%M:%S%p")
            draw.text(
                (220, 0), current_time,
                fill="WHITE", font=font_small
            )

            battery_status = Image.open(self.battery_image_path).convert("RGBA")
            battery_draw = ImageDraw.Draw(battery_status)

            if self.battery_percentage <= 0.20:
                battery_fill = "RED"
            elif self.battery_percentage <= 0.60:
                battery_fill = "#d49b00"
            else:
                battery_fill = "#09ab00"

            battery_draw.rounded_rectangle(
                [
                    (42, 92),
                    (42 + (153 * self.battery_percentage), 170),
                ],
                8,
                fill=battery_fill,
            )

            battery_draw.text(
                (68, 95),
                str(int(self.battery_percentage * 100)) + "%",
                fill="WHITE",
                font=font_large,
            )

            scale = 0.8
            resized_battery = battery_status.resize(
                (
                    int(battery_status.size[0] * scale),
                    int(battery_status.size[1] * scale),
                )
            )

            image.paste(
                resized_battery,
                (62, -40),
                resized_battery,
            )

            image = image.rotate(0)
            image = image.transpose(Image.Transpose.ROTATE_270)
            self.disp.ShowImage(image)

            self.update_network_info()

        except Exception as exc:
            self.get_logger().error(f"LCD update failed: {exc}")

    def destroy_node(self):
        try:
            self.disp.clear()
            self.disp.module_exit()
        except Exception as exc:
            self.get_logger().warning(f"LCD cleanup issue: {exc}")

        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = DingoDisplayNode()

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
