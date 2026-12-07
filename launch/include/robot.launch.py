import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.conditions import UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def launch_setup(context):
    pkg_share = get_package_share_directory('mentorpi_nav2')

    sim = LaunchConfiguration('sim').perform(context)
    use_joy = LaunchConfiguration('use_joy').perform(context)
    use_depth_camera = LaunchConfiguration('use_depth_camera').perform(context)
    master_name = LaunchConfiguration('master_name').perform(context)
    robot_name = LaunchConfiguration('robot_name').perform(context)
    depth_camera_name = LaunchConfiguration('depth_camera_name').perform(context)

    topic_prefix = '' if robot_name == '/' else '/%s' % robot_name
    frame_prefix = '' if robot_name == '/' else '%s/' % robot_name
    namespace = '' if robot_name == '/' else robot_name
    use_namespace = 'false' if robot_name == '/' else 'true'
    use_sim_time = 'true' if sim == 'true' else 'false'
    enable_odom = 'false' if sim == 'true' else 'true'

    map_frame = (
        '{}map'.format(frame_prefix)
        if robot_name == master_name
        else '{}/map'.format(master_name)
    )
    cmd_vel_topic = '{}/controller/cmd_vel'.format(topic_prefix)
    scan_raw = '{}/scan_raw'.format(topic_prefix)
    scan_topic = '{}/scan_raw'.format(topic_prefix)
    odom_frame = '{}odom'.format(frame_prefix)
    base_frame = '{}base_footprint'.format(frame_prefix)
    lidar_frame = '{}lidar_frame'.format(frame_prefix)
    imu_frame = '{}imu_link'.format(frame_prefix)

    max_linear_sim = '0.7'
    max_linear = '0.2'
    max_angular_sim = '3.5'
    max_angular = '0.5'

    actions = []

    try:
        peripherals_share = get_package_share_directory('peripherals')
    except Exception:
        peripherals_share = None

    controller_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_share, 'launch/include/controller.launch.py')),
        launch_arguments={
            'namespace': namespace,
            'use_namespace': use_namespace,
            'frame_prefix': frame_prefix,
            'odom_frame': odom_frame,
            'base_frame': base_frame,
            'map_frame': map_frame,
            'imu_frame': imu_frame,
            'use_sim_time': use_sim_time,
            'enable_odom': enable_odom,
        }.items(),
    )
    actions.append(controller_launch)

    lidar_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_share, 'launch/include/lidar.launch.py')),
        launch_arguments={
            'lidar_frame': lidar_frame,
            'scan_topic': scan_topic,
            'scan_raw': scan_raw,
        }.items(),
        condition=UnlessCondition(LaunchConfiguration('sim')),
    )
    actions.append(lidar_launch)

    if peripherals_share is not None and use_depth_camera.perform(context) == 'true':
        actions.append(
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(peripherals_share, 'launch/depth_camera.launch.py')),
                launch_arguments={
                    'depth_camera_name': depth_camera_name,
                    'tf_prefix': frame_prefix,
                }.items(),
            )
        )

    if peripherals_share is not None and use_joy == 'true':
        actions.append(
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(peripherals_share, 'launch/joystick_control.launch.py')),
                launch_arguments={
                    'max_linear': max_linear_sim if sim == 'true' else max_linear,
                    'max_angular': max_angular_sim if sim == 'true' else max_angular,
                    'remap_cmd_vel': cmd_vel_topic,
                }.items(),
            )
        )

    return actions


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('sim', default_value='false'),
        DeclareLaunchArgument('master_name', default_value='/'),
        DeclareLaunchArgument('robot_name', default_value='/'),
        DeclareLaunchArgument('depth_camera_name', default_value='depth_cam'),
        DeclareLaunchArgument('use_joy', default_value='false'),
        DeclareLaunchArgument('use_depth_camera', default_value='false'),
        OpaqueFunction(function=launch_setup),
    ])