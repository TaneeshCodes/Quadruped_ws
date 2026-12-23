import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    dingo_gazebo_share = get_package_share_directory('dingo_gazebo')

    headless = LaunchConfiguration('headless')
    paused = LaunchConfiguration('paused')
    x = LaunchConfiguration('x')
    y = LaunchConfiguration('y')
    z = LaunchConfiguration('z')
    use_joystick = LaunchConfiguration('use_joystick')
    use_keyboard = LaunchConfiguration('use_keyboard')

    gazebo_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(dingo_gazebo_share, 'launch', 'simulation.launch.py')
        ),
        launch_arguments={
            'headless': headless,
            'paused': paused,
            'x': x,
            'y': y,
            'z': z,
        }.items(),
    )

    dingo_driver = Node(
        package='dingo',
        executable='dingo_driver',
        name='dingo_driver',
        output='screen',
        parameters=[{
            'is_sim': True,
            'is_physical': False,
            'use_imu': False,
            'use_sim_time': True,
        }],
    )

    joy_node = Node(
        package='joy',
        executable='joy_node',
        name='joystick_node',
        output='screen',
        parameters=[{'autorepeat_rate': 30.0, 'use_sim_time': True}],
        condition=IfCondition(use_joystick),
    )

    keyboard_node = Node(
        package='dingo_input_interfacing',
        executable='keyboard_input',
        name='keyboard_input_listener',
        output='screen',
        condition=IfCondition(use_keyboard),
    )

    return LaunchDescription([
        DeclareLaunchArgument('headless', default_value='false'),
        DeclareLaunchArgument('paused', default_value='false'),
        DeclareLaunchArgument('x', default_value='0.0'),
        DeclareLaunchArgument('y', default_value='0.0'),
        DeclareLaunchArgument('z', default_value='0.25'),
        DeclareLaunchArgument('use_joystick', default_value='false'),
        DeclareLaunchArgument('use_keyboard', default_value='false'),
        gazebo_sim,
        dingo_driver,
        joy_node,
        keyboard_node,
    ])
