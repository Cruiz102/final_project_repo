#!/usr/bin/env python3

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    lidar_frame = LaunchConfiguration('lidar_frame', default='lidar_frame')
    scan_raw = LaunchConfiguration('scan_raw', default='scan_raw')

    ordlidar_node = Node(
        package='oradar_lidar',
        executable='oradar_scan',
        name='MS200',
        output='screen',
        parameters=[
            {'device_model': 'MS200'},
            {'frame_id': lidar_frame},
            {'scan_topic': 'MS200/scan'},
            {'port_name': '/dev/ldlidar'},
            {'baudrate': 230400},
            {'angle_min': 0.0},
            {'angle_max': 360.0},
            {'range_min': 0.05},
            {'range_max': 12.0},
            {'clockwise': False},
            {'motor_speed': 15},
        ],
        remappings=[('/MS200/scan', scan_raw)],
    )

    return LaunchDescription([
        DeclareLaunchArgument('lidar_frame', default_value='lidar_frame'),
        DeclareLaunchArgument('scan_raw', default_value='scan_raw'),
        DeclareLaunchArgument('topic_name', default_value='scan_raw'),
        ordlidar_node,
    ])