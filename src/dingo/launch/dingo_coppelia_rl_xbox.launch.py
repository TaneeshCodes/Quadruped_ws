from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    model = LaunchConfiguration('model')

    return LaunchDescription([
        DeclareLaunchArgument(
            'model',
            default_value='/home/arc/dingo_ws/src/dingo_rl/models/checkpoints/dingo_ppo_65000_steps.zip',
        ),

        Node(
            package='joy',
            executable='joy_node',
            name='joystick_node',
            output='screen',
            parameters=[{'autorepeat_rate': 30.0}],
        ),

        ExecuteProcess(
            cmd=[
                '/home/arc/dingo_ws/.rl_venv/bin/python',
                '/home/arc/dingo_ws/src/dingo_rl/dingo_rl/rl_joy_coppelia.py',
                '--model',
                model,
            ],
            output='screen',
        ),
    ])
