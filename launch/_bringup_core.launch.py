"""Internal Gazebo + Nav2 + optional RViz — include from mentorpi_nav2.launch.py only."""

import os
import sys
from pathlib import Path

from ament_index_python.packages import get_package_prefix
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable, TimerAction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PythonExpression
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

sys.path.insert(0, str(Path(__file__).resolve().parent))
from launch_defaults import (  # noqa: E402
    DEFAULT_INITIAL_X,
    DEFAULT_INITIAL_Y,
    DEFAULT_INITIAL_YAW,
    DEFAULT_SPAWN_Z,
    MACHINE_TYPE,
    NAV2_START_DELAY_S,
    ROBOT_SPAWN_DELAY_S,
    default_map_yaml,
    default_nav2_params_sim,
    default_rviz_config,
    default_world_sdf,
)


def generate_launch_description():
    nav2_prefix = get_package_prefix('mentorpi_nav2')
    mentorpi_gazebo_share = get_package_share_directory('mentorpi_gazebo')
    mentorpi_prefix = get_package_prefix('mentorpi_gazebo')
    ros_gz_share = get_package_share_directory('ros_gz_sim')
    bringup_share = get_package_share_directory('nav2_bringup')

    compat_lib = os.path.join(nav2_prefix, 'lib', 'libmentorpi_fastcdr_compat.so')
    existing_preload = os.environ.get('LD_PRELOAD', '')
    preload = compat_lib if not existing_preload else f'{compat_lib}:{existing_preload}'

    start_gazebo = LaunchConfiguration('start_gazebo')
    start_nav2 = LaunchConfiguration('start_nav2')
    start_rviz = LaunchConfiguration('start_rviz')
    use_sim_time = LaunchConfiguration('use_sim_time')
    world_file = LaunchConfiguration('world')
    map_yaml = LaunchConfiguration('map')
    params_file = LaunchConfiguration('params_file')

    xacro_file = os.path.join(mentorpi_gazebo_share, 'urdf', 'mentorpi_a1_gazebo.xacro')
    resource_paths = ':'.join([
        os.path.join(nav2_prefix, 'share'),
        os.path.join(mentorpi_prefix, 'share'),
        os.environ.get('GZ_SIM_RESOURCE_PATH', '/opt/ros/jazzy/share'),
    ])

    robot_description = ParameterValue(
        Command(['xacro ', xacro_file]),
        value_type=str,
    )

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ros_gz_share, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': ['-r ', world_file]}.items(),
        condition=IfCondition(start_gazebo),
    )

    gazebo_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='gazebo_bridge',
        output='screen',
        condition=IfCondition(start_gazebo),
        arguments=[
            '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
            '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
            '/model/mentorpi_a1/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
            '/scan_raw@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan',
            '/camera/image_raw@sensor_msgs/msg/Image[gz.msgs.Image',
            '/camera/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo',
        ],
        remappings=[('/model/mentorpi_a1/tf', '/tf')],
    )

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        condition=IfCondition(start_gazebo),
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': use_sim_time,
        }],
    )

    spawn_robot = TimerAction(
        period=ROBOT_SPAWN_DELAY_S,
        condition=IfCondition(start_gazebo),
        actions=[
            Node(
                package='ros_gz_sim',
                executable='create',
                name='spawn_mentorpi_a1',
                output='screen',
                arguments=[
                    '-topic', '/robot_description',
                    '-name', 'mentorpi_a1',
                    '-x', str(DEFAULT_INITIAL_X),
                    '-y', str(DEFAULT_INITIAL_Y),
                    '-z', str(DEFAULT_SPAWN_Z),
                    '-Y', str(DEFAULT_INITIAL_YAW),
                ],
            )
        ],
    )

    nav2_launch_args = {
        'map': map_yaml,
        'use_sim_time': use_sim_time,
        'params_file': params_file,
        'autostart': 'true',
        'use_composition': 'True',
        'slam': 'False',
    }

    nav2_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(bringup_share, 'launch', 'bringup_launch.py')
        ),
        launch_arguments=nav2_launch_args.items(),
    )

    nav2_after_gazebo = TimerAction(
        period=NAV2_START_DELAY_S,
        condition=IfCondition(PythonExpression([
            "'", start_nav2, "' == 'true' and '", start_gazebo, "' == 'true'",
        ])),
        actions=[nav2_launch],
    )

    nav2_immediate = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(bringup_share, 'launch', 'bringup_launch.py')
        ),
        condition=IfCondition(PythonExpression([
            "'", start_nav2, "' == 'true' and '", start_gazebo, "' == 'false'",
        ])),
        launch_arguments=nav2_launch_args.items(),
    )

    rviz = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(bringup_share, 'launch', 'rviz_launch.py')
        ),
        condition=IfCondition(start_rviz),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'rviz_config': default_rviz_config(),
        }.items(),
    )

    return LaunchDescription([
        SetEnvironmentVariable('LD_PRELOAD', preload),
        DeclareLaunchArgument(
            'start_gazebo',
            default_value='true',
            description='Internal: start Gazebo stack.',
        ),
        DeclareLaunchArgument(
            'start_nav2',
            default_value='true',
            description='Internal: start Nav2.',
        ),
        DeclareLaunchArgument(
            'start_rviz',
            default_value='false',
            description='Internal: start RViz.',
        ),
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Internal: use simulation clock.',
        ),
        DeclareLaunchArgument(
            'world',
            default_value=default_world_sdf(),
            description='Internal: Gazebo world SDF.',
        ),
        DeclareLaunchArgument(
            'map',
            default_value=default_map_yaml(),
            description='Internal: Nav2 map YAML.',
        ),
        DeclareLaunchArgument(
            'params_file',
            default_value=default_nav2_params_sim(),
            description='Internal: Nav2 parameters YAML.',
        ),
        SetEnvironmentVariable('MACHINE_TYPE', MACHINE_TYPE),
        SetEnvironmentVariable('need_compile', 'True'),
        SetEnvironmentVariable('GZ_SIM_RESOURCE_PATH', resource_paths),
        SetEnvironmentVariable('QT_QPA_PLATFORM', 'xcb'),
        gazebo,
        gazebo_bridge,
        robot_state_publisher,
        spawn_robot,
        nav2_after_gazebo,
        nav2_immediate,
        rviz,
    ])