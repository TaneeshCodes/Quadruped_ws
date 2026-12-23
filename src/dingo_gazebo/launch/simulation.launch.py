import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    AppendEnvironmentVariable,
    DeclareLaunchArgument,
    ExecuteProcess,
    IncludeLaunchDescription,
    RegisterEventHandler,
)
from launch.conditions import IfCondition, UnlessCondition
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PythonExpression
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    dingo_description_share = get_package_share_directory('dingo_description')
    dingo_gazebo_share = get_package_share_directory('dingo_gazebo')
    ros_gz_sim_share = get_package_share_directory('ros_gz_sim')

    default_world = os.path.join(dingo_gazebo_share, 'launch', 'world', 'normal.world')
    urdf_file = os.path.join(dingo_description_share, 'urdf', 'dingo_sim.urdf.xacro')

    world = LaunchConfiguration('world')
    headless = LaunchConfiguration('headless')
    paused = LaunchConfiguration('paused')
    spawn_x = LaunchConfiguration('x')
    spawn_y = LaunchConfiguration('y')
    spawn_z = LaunchConfiguration('z')

    robot_description = ParameterValue(
        Command(['xacro ', urdf_file]),
        value_type=str,
    )

    set_gz_resource_path = AppendEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=os.path.dirname(dingo_description_share),
    )

    run_flag = PythonExpression(["'' if '", paused, "' == 'true' else '-r '"])

    gz_sim_gui = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ros_gz_sim_share, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': [run_flag, world]}.items(),
        condition=UnlessCondition(headless),
    )

    gz_sim_headless = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ros_gz_sim_share, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': ['-s ', run_flag, world]}.items(),
        condition=IfCondition(headless),
    )

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': True,
        }],
    )

    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        output='screen',
        arguments=[
            '-topic', 'robot_description',
            '-name', 'dingo',
            '-x', spawn_x,
            '-y', spawn_y,
            '-z', spawn_z,
        ],
    )

    gz_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='gz_bridge',
        output='screen',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/imu@sensor_msgs/msg/Imu[gz.msgs.IMU',
        ],
    )

    joint_state_broadcaster_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster', '--controller-manager', '/controller_manager'],
        output='screen',
    )

    dingo_position_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['dingo_position_controller', '--controller-manager', '/controller_manager'],
        output='screen',
    )

    delay_joint_state_broadcaster = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=spawn_entity,
            on_exit=[joint_state_broadcaster_spawner],
        )
    )

    delay_position_controller = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=joint_state_broadcaster_spawner,
            on_exit=[dingo_position_controller_spawner],
        )
    )

    reset_upright_pose = ExecuteProcess(
        cmd=[
            'bash', '-c',
            [
                'sleep 2.5 && gz service -s /world/default/set_pose '
                '--reqtype gz.msgs.Pose --reptype gz.msgs.Boolean --timeout 2000 '
                '--req \'name: "dingo", position: {x: ', spawn_x,
                ', y: ', spawn_y,
                ', z: ', spawn_z,
                '}, orientation: {x: 0.0, y: 0.0, z: 0.0, w: 1.0}\'',
            ],
        ],
        output='screen',
    )

    delay_reset_upright_pose = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=dingo_position_controller_spawner,
            on_exit=[reset_upright_pose],
        )
    )

    return LaunchDescription([
        DeclareLaunchArgument('world', default_value=default_world),
        DeclareLaunchArgument('headless', default_value='false'),
        DeclareLaunchArgument('paused', default_value='false'),
        DeclareLaunchArgument('x', default_value='0.0'),
        DeclareLaunchArgument('y', default_value='0.0'),
        DeclareLaunchArgument('z', default_value='0.25'),
        set_gz_resource_path,
        gz_sim_gui,
        gz_sim_headless,
        robot_state_publisher,
        spawn_entity,
        gz_bridge,
        delay_joint_state_broadcaster,
        delay_position_controller,
        delay_reset_upright_pose,
    ])
