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
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='rob_st_pub',
            parameters=[{
                'robot_description': robot_description
            }],
            remappings=[
                ('joint_states', 'joint_space_joint_states')
            ],
            output='screen'
        )
    ])
