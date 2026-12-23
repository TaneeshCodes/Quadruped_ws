import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    use_joystick = LaunchConfiguration('use_joystick')
    use_keyboard = LaunchConfiguration('use_keyboard')

    rl_site_packages = '/home/arc/dingo_ws/.rl_venv/lib/python3.12/site-packages'
    existing_py = os.environ.get('PYTHONPATH', '')
    merged_py = f'{rl_site_packages}:{existing_py}' if existing_py else rl_site_packages

    return LaunchDescription([
        DeclareLaunchArgument('use_joystick', default_value='true'),
        DeclareLaunchArgument('use_keyboard', default_value='false'),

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
                'is_sim': True,
                'is_physical': False,
                'use_imu': False,
            }],
        ),

        ExecuteProcess(
            cmd=[
                'python3',
                '/home/arc/dingo_ws/src/dingo_rl/dingo_rl/coppelia_ros2_bridge.py',
            ],
            additional_env={'PYTHONPATH': merged_py},
            output='screen',
        ),
    ])
