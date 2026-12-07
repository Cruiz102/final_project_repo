import os

from ament_index_python.packages import PackageNotFoundError
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def launch_setup(context):
    try:
        get_package_share_directory('controller')
    except PackageNotFoundError:
        return []

    pkg_share = get_package_share_directory('mentorpi_nav2')
    calibrate_params = os.path.join(pkg_share, 'config/controller/calibrate_params.yaml')

    base_frame = LaunchConfiguration('base_frame').perform(context)
    odom_frame = LaunchConfiguration('odom_frame').perform(context)
    imu_frame = LaunchConfiguration('imu_frame')
    frame_prefix = LaunchConfiguration('frame_prefix')
    namespace = LaunchConfiguration('namespace')
    use_namespace = LaunchConfiguration('use_namespace')

    actions = [
        Node(
            package='controller',
            executable='odom_publisher',
            name='odom_publisher',
            output='screen',
            parameters=[
                calibrate_params,
                {
                    'base_frame_id': base_frame,
                    'odom_frame_id': odom_frame,
                    'pub_odom_topic': True,
                },
            ],
        ),
    ]

    try:
        desc_share = get_package_share_directory('mentorpi_description')
        actions.insert(
            0,
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(desc_share, 'launch/robot_description.launch.py')),
                launch_arguments={
                    'frame_prefix': frame_prefix,
                    'use_gui': 'false',
                    'use_rviz': 'false',
                    'use_sim_time': 'false',
                    'use_namespace': use_namespace,
                    'namespace': namespace,
                }.items(),
            ),
        )
    except PackageNotFoundError:
        pass

    try:
        rrc_share = get_package_share_directory('ros_robot_controller')
        actions.insert(
            1,
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(rrc_share, 'launch/ros_robot_controller.launch.py')),
                launch_arguments={'imu_frame': imu_frame}.items(),
            ),
        )
    except PackageNotFoundError:
        pass

    return actions


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('namespace', default_value=''),
        DeclareLaunchArgument('use_namespace', default_value='false'),
        DeclareLaunchArgument('odom_frame', default_value='odom'),
        DeclareLaunchArgument('base_frame', default_value='base_footprint'),
        DeclareLaunchArgument('imu_frame', default_value='imu_link'),
        DeclareLaunchArgument('frame_prefix', default_value=''),
        OpaqueFunction(function=launch_setup),
    ])