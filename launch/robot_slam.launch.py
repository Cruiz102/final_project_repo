import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    GroupAction,
    IncludeLaunchDescription,
    OpaqueFunction,
    TimerAction,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import PushRosNamespace


def launch_setup(context):
    pkg_share = get_package_share_directory('mentorpi_nav2')

    enable_save = LaunchConfiguration('enable_save').perform(context)
    slam_method = LaunchConfiguration('slam_method').perform(context)
    sim = LaunchConfiguration('sim').perform(context)
    master_name = LaunchConfiguration('master_name').perform(context)
    robot_name = LaunchConfiguration('robot_name').perform(context)

    if slam_method != 'slam_toolbox':
        return []

    frame_prefix = '' if robot_name == '/' else f'{robot_name}/'
    use_sim_time = 'true' if sim == 'true' else 'false'
    map_frame = f'{frame_prefix}map'
    odom_frame = f'{frame_prefix}odom'
    base_frame = f'{frame_prefix}base_footprint'
    scan_topic = f'{frame_prefix}scan_raw'

    base_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_share, 'launch/include/robot.launch.py')),
        launch_arguments={
            'sim': sim,
            'master_name': master_name,
            'robot_name': robot_name,
        }.items(),
    )

    slam_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_share, 'launch/include/slam_base.launch.py')),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'map_frame': map_frame,
            'odom_frame': odom_frame,
            'base_frame': base_frame,
            'scan_topic': scan_topic,
            'enable_save': enable_save,
        }.items(),
    )

    return [
        GroupAction(
            actions=[
                PushRosNamespace(robot_name),
                base_launch,
                TimerAction(period=10.0, actions=[slam_launch]),
            ]
        ),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('enable_save', default_value='true'),
        DeclareLaunchArgument('slam_method', default_value='slam_toolbox'),
        DeclareLaunchArgument('sim', default_value='false'),
        DeclareLaunchArgument('master_name', default_value='/'),
        DeclareLaunchArgument('robot_name', default_value='/'),
        OpaqueFunction(function=launch_setup),
    ])