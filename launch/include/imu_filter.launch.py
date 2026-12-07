import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import TimerAction
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('mentorpi_nav2')
    calib_file_path = os.path.join(pkg_share, 'config/calibration/imu_calib.yaml')

    imu_calib_node = Node(
        package='imu_calib',
        executable='apply_calib',
        name='imu_calib',
        output='screen',
        parameters=[{'calib_file': calib_file_path}],
        remappings=[
            ('raw', '/ros_robot_controller/imu_raw'),
            ('corrected', 'imu_corrected'),
        ],
    )

    imu_filter_node = Node(
        package='imu_complementary_filter',
        executable='complementary_filter_node',
        name='imu_filter',
        output='screen',
        parameters=[
            {
                'use_mag': False,
                'do_bias_estimation': True,
                'do_adaptive_gain': True,
                'publish_debug_topics': False,
            }
        ],
        remappings=[
            ('/tf', 'tf'),
            ('/imu/data_raw', 'imu_corrected'),
            ('imu/data', 'imu'),
        ],
    )

    return LaunchDescription([
        TimerAction(period=5.0, actions=[imu_calib_node, imu_filter_node]),
    ])