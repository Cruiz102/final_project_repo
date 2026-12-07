import os

from ament_index_python.packages import PackageNotFoundError
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from nav2_common.launch import ReplaceString


def launch_setup(context):
    pkg_share = get_package_share_directory('mentorpi_nav2')
    use_namespace = LaunchConfiguration('use_namespace').perform(context)
    use_sim_time = LaunchConfiguration('use_sim_time').perform(context)
    enable_odom = LaunchConfiguration('enable_odom').perform(context)
    namespace = LaunchConfiguration('namespace').perform(context)

    actions = []

    actions.append(
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(pkg_share, 'launch/include/imu_filter.launch.py')),
            condition=IfCondition(enable_odom),
        )
    )

    try:
        get_package_share_directory('controller')
        actions.append(
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(pkg_share, 'launch/include/odom_publisher.launch.py')),
                launch_arguments={
                    'namespace': namespace,
                    'use_namespace': use_namespace,
                    'imu_frame': LaunchConfiguration('imu_frame'),
                    'frame_prefix': LaunchConfiguration('frame_prefix'),
                    'base_frame': LaunchConfiguration('base_frame'),
                    'odom_frame': LaunchConfiguration('odom_frame'),
                }.items(),
                condition=IfCondition(enable_odom),
            )
        )
    except PackageNotFoundError:
        pass

    ekf_yaml = os.path.join(pkg_share, 'config/controller/ekf.yaml')
    if use_namespace == 'false':
        ekf_param = ReplaceString(
            source_file=ekf_yaml,
            replacements={'namespace/': ''},
        )
    else:
        ekf_param = ReplaceString(
            source_file=ekf_yaml,
            replacements={'namespace/': (LaunchConfiguration('namespace'), '/')},
        )

    actions.append(
        Node(
            package='robot_localization',
            executable='ekf_node',
            name='ekf_filter_node',
            output='screen',
            parameters=[ekf_param, {'use_sim_time': use_sim_time == 'true'}],
            remappings=[
                ('/tf', 'tf'),
                ('/tf_static', 'tf_static'),
                ('odometry/filtered', 'odom'),
                ('cmd_vel', 'controller/cmd_vel'),
            ],
            condition=IfCondition(enable_odom),
        )
    )

    return actions


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('namespace', default_value=''),
        DeclareLaunchArgument('use_namespace', default_value='false'),
        DeclareLaunchArgument('use_sim_time', default_value='false'),
        DeclareLaunchArgument('enable_odom', default_value='true'),
        DeclareLaunchArgument('map_frame', default_value='map'),
        DeclareLaunchArgument('odom_frame', default_value='odom'),
        DeclareLaunchArgument('base_frame', default_value='base_footprint'),
        DeclareLaunchArgument('imu_frame', default_value='imu_link'),
        DeclareLaunchArgument('frame_prefix', default_value=''),
        OpaqueFunction(function=launch_setup),
    ])