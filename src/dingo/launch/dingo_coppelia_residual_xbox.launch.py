from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    model = LaunchConfiguration('model')
    stairs = LaunchConfiguration('stairs')
    residual_scale = LaunchConfiguration('residual_scale')

    return LaunchDescription([
        DeclareLaunchArgument(
            'model',
            default_value='/home/arc/dingo_ws/src/dingo_rl/models/dingo_ppo_residual.zip',
        ),
        DeclareLaunchArgument('stairs', default_value='false'),
        DeclareLaunchArgument('residual_scale', default_value='0.05'),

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
                '/home/arc/dingo_ws/src/dingo_rl/dingo_rl/residual_rl_joy_coppelia.py',
                '--model',
                model,
                '--stairs',
                stairs,
                '--residual-scale',
                residual_scale,
            ],
            output='screen',
        ),
    ])
