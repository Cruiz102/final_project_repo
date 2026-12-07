import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('mentorpi_nav2')
    lidar_type = os.environ.get('LIDAR_TYPE', 'MS200')

    lidar_frame = LaunchConfiguration('lidar_frame', default='lidar_frame')
    scan_raw = LaunchConfiguration('scan_raw', default='scan_raw')
    scan_topic = LaunchConfiguration('scan_topic', default='scan_raw')
    use_laser_filter = LaunchConfiguration('use_laser_filter', default='false')

    include_dir = os.path.join(pkg_share, 'launch/include')
    if lidar_type == 'LD19':
        lidar_launch_path = os.path.join(include_dir, 'ldlidar_LD19.launch.py')
        filter_config = os.path.join(
            pkg_share, 'config/peripherals/lidar_filters_config_ld19.yaml')
    else:
        lidar_launch_path = os.path.join(include_dir, 'ms200_scan.launch.py')
        filter_config = os.path.join(
            pkg_share, 'config/peripherals/lidar_filters_config_ms200.yaml')

    filter_by_type = {
        'A1': 'lidar_filters_config_a1.yaml',
        'G4': 'lidar_filters_config_ms200.yaml',
        'LD14P': 'lidar_filters_config_ld14p.yaml',
        'LD19': 'lidar_filters_config_ld19.yaml',
        'MS200': 'lidar_filters_config_ms200.yaml',
    }
    if lidar_type in filter_by_type:
        filter_config = os.path.join(
            pkg_share, 'config/peripherals', filter_by_type[lidar_type])

    lidar_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(lidar_launch_path),
        launch_arguments={
            'lidar_frame': lidar_frame,
            'scan_raw': scan_raw,
            'topic_name': scan_raw,
        }.items(),
    )

    laser_filter_node = Node(
        package='laser_filters',
        executable='scan_to_scan_filter_chain',
        output='screen',
        parameters=[filter_config],
        remappings=[
            ('scan', scan_raw),
            ('scan_filtered', scan_topic),
        ],
        condition=IfCondition(use_laser_filter),
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'lidar_frame', default_value='lidar_frame',
            description='TF frame ID for the LiDAR'),
        DeclareLaunchArgument(
            'scan_raw', default_value='scan_raw',
            description='Raw LaserScan topic'),
        DeclareLaunchArgument(
            'scan_topic', default_value='scan_raw',
            description='Filtered scan topic (Nav2 / AMCL)'),
        DeclareLaunchArgument(
            'use_laser_filter', default_value='false',
            description='Run laser_filters chain on scan_raw'),
        lidar_launch,
        laser_filter_node,
    ])