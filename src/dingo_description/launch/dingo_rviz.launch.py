from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, Command, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():

    robot_file = LaunchConfiguration('robot')

    default_robot = PathJoinSubstitution([
        FindPackageShare('dingo_description'),
        'urdf',
        'dingo.urdf'
    ])

    rviz_config = PathJoinSubstitution([
        FindPackageShare('dingo_description'),
        'launch',
        'dingo_rviz.rviz'
    ])

    robot_description = ParameterValue(
        Command([
            'xacro ',
            robot_file,
            ' effort_limit:=10'
        ]),
        value_type=str
    )

    return LaunchDescription([

        DeclareLaunchArgument(
            'robot',
            default_value=default_robot
        ),

        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            name='joint_state_publisher_gui',
            output='screen'
        ),

        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            parameters=[{
                'robot_description': robot_description,
                'publish_frequency': 1000.0
            }],
            output='screen'
        ),

        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz',
            arguments=['-d', rviz_config],
            output='screen'
        )
    ])
