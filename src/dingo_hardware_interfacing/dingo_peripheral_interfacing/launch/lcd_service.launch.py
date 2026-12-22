from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    mock_display = LaunchConfiguration("mock_display")

    return LaunchDescription([
        DeclareLaunchArgument(
            "mock_display",
            default_value="false",
            description="Run with mock LCD instead of Raspberry Pi SPI hardware",
        ),
        Node(
            package="dingo_peripheral_interfacing",
            executable="dingo_lcd_interfacing.py",
            name="dingo_LCD_node",
            output="screen",
            parameters=[{"mock_display": mock_display}],
        ),
    ])
