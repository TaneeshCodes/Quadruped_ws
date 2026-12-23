from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    is_sim = LaunchConfiguration('is_sim')
    is_physical = LaunchConfiguration('is_physical')
    use_joystick = LaunchConfiguration('use_joystick')
    use_keyboard = LaunchConfiguration('use_keyboard')
    use_imu = LaunchConfiguration('use_imu')

    return LaunchDescription([
        DeclareLaunchArgument('is_sim', default_value='false'),
        DeclareLaunchArgument('is_physical', default_value='true'),
        DeclareLaunchArgument('use_joystick', default_value='true'),
        DeclareLaunchArgument('use_keyboard', default_value='false'),
        DeclareLaunchArgument('use_imu', default_value='false'),

        Node(
            package='dingo_peripheral_interfacing',
            executable='dingo_lcd_interfacing.py',
            name='dingo_LCD_node',
            output='screen',
            condition=IfCondition(is_physical),
        ),

        Node(
            package='joy',
            executable='joy_node',
            name='joystick_node',
            output='screen',
            parameters=[{'autorepeat_rate': 30.0}],
            condition=IfCondition(use_joystick),
        ),

        Node(
            package='dingo_input_interfacing',
            executable='keyboard_input',
            name='keyboard_input_listener',
            output='screen',
            condition=IfCondition(use_keyboard),
        ),

        Node(
            package='dingo',
            executable='dingo_driver',
            name='dingo_driver',
            output='screen',
            parameters=[{
                'is_sim': is_sim,
                'is_physical': is_physical,
                'use_imu': use_imu,
                'use_sim_time': is_sim,
            }],
        ),
    ])
