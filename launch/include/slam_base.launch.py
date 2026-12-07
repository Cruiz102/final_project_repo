import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from nav2_common.launch import RewrittenYaml


def launch_setup(context):
    pkg_share = get_package_share_directory('mentorpi_nav2')
    enable_save = LaunchConfiguration('enable_save').perform(context)

    slam_params = RewrittenYaml(
        source_file=os.path.join(pkg_share, 'config/slam/slam.yaml'),
        param_rewrites={
            'use_sim_time': LaunchConfiguration('use_sim_time'),
            'map_frame': LaunchConfiguration('map_frame'),
            'odom_frame': LaunchConfiguration('odom_frame'),
            'base_frame': LaunchConfiguration('base_frame'),
            'scan_topic': LaunchConfiguration('scan_topic'),
        },
        convert_types=True,
    )

    remappings = [
        ('/tf', 'tf'),
        ('/tf_static', 'tf_static'),
        ('/map', 'map'),
        ('/map_metadata', 'map_metadata'),
    ]
    if enable_save == 'false':
        remappings.append(('/slam_toolbox/save_map', '/save_map'))

    return [
        Node(
            package='slam_toolbox',
            executable='sync_slam_toolbox_node',
            name='slam_toolbox',
            output='screen',
            parameters=[slam_params],
            remappings=remappings,
        ),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('enable_save', default_value='true'),
        DeclareLaunchArgument('use_sim_time', default_value='false'),
        DeclareLaunchArgument('map_frame', default_value='map'),
        DeclareLaunchArgument('odom_frame', default_value='odom'),
        DeclareLaunchArgument('base_frame', default_value='base_footprint'),
        DeclareLaunchArgument('scan_topic', default_value='scan_raw'),
        OpaqueFunction(function=launch_setup),
    ])