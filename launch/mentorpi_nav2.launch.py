"""MentorPi Nav2 — mode:=sim (Gazebo) or mode:=robot (hardware). See launch/README.md."""

import os
import sys
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, LogInfo, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration

sys.path.insert(0, str(Path(__file__).resolve().parent))
from launch_defaults import (  # noqa: E402
    DEFAULT_MODE,
    default_map_yaml,
    default_nav2_params_robot,
    default_nav2_params_sim,
    default_world_sdf,
)

_VALID_MODES = ('sim', 'robot')


def generate_launch_description():
    share = get_package_share_directory('mentorpi_nav2')

    def launch_setup(context):
        mode = LaunchConfiguration('mode').perform(context)
        if mode not in _VALID_MODES:
            raise RuntimeError(f"Unknown mode '{mode}'. Use: sim | robot")

        map_val = LaunchConfiguration('map').perform(context) or default_map_yaml()
        world_val = LaunchConfiguration('world').perform(context) or default_world_sdf()
        params_arg = LaunchConfiguration('params_file').perform(context)

        core = os.path.join(share, 'launch', '_bringup_core.launch.py')
        actions = [LogInfo(msg=f'[mentorpi_nav2.launch.py] mode={mode}')]

        if mode == 'sim':
            params_val = params_arg or default_nav2_params_sim()
            actions.append(
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(core),
                    launch_arguments={
                        'start_gazebo': 'true',
                        'start_nav2': 'true',
                        'start_rviz': 'true',
                        'use_sim_time': 'true',
                        'map': map_val,
                        'params_file': params_val,
                        'world': world_val,
                    }.items(),
                )
            )
        else:
            params_val = params_arg or default_nav2_params_robot()
            actions.append(
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(
                        os.path.join(share, 'launch', 'include', 'robot.launch.py')
                    ),
                    launch_arguments={'sim': 'false'}.items(),
                )
            )
            actions.append(
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(core),
                    launch_arguments={
                        'start_gazebo': 'false',
                        'start_nav2': 'true',
                        'start_rviz': 'true',
                        'use_sim_time': 'false',
                        'map': map_val,
                        'params_file': params_val,
                        'world': world_val,
                    }.items(),
                )
            )

        return actions

    return LaunchDescription([
        DeclareLaunchArgument(
            'mode',
            default_value=DEFAULT_MODE,
            description='sim | robot',
        ),
        DeclareLaunchArgument(
            'map',
            default_value=default_map_yaml(),
            description='Nav2 map YAML.',
        ),
        DeclareLaunchArgument(
            'params_file',
            default_value='',
            description='Nav2 params YAML; empty uses nav2_params.yaml (sim) or nav2_params_robot.yaml (robot).',
        ),
        DeclareLaunchArgument(
            'world',
            default_value=default_world_sdf(),
            description='Gazebo world SDF (sim only).',
        ),
        OpaqueFunction(function=launch_setup),
    ])