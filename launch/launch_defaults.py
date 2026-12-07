"""CETL / MentorPi Nav2 launch defaults — read without running anything."""

import os

from ament_index_python.packages import get_package_prefix
from ament_index_python.packages import get_package_share_directory

_PKG = 'mentorpi_nav2'


def _share() -> str:
    return os.path.join(get_package_prefix(_PKG), 'share', _PKG)


def default_map_yaml() -> str:
    return os.path.join(_share(), 'maps', 'cetl_track_map.yaml')


def default_world_sdf() -> str:
    return os.path.join(_share(), 'worlds', 'cetl_track.sdf')


def default_nav2_params_sim() -> str:
    return os.path.join(get_package_share_directory(_PKG), 'config', 'nav2_params.yaml')


def default_nav2_params_robot() -> str:
    return os.path.join(get_package_share_directory(_PKG), 'config', 'nav2_params_robot.yaml')


def default_rviz_config() -> str:
    from ament_index_python.packages import get_package_share_directory as share

    bringup_share = share('nav2_bringup')
    return os.path.join(bringup_share, 'rviz', 'nav2_default_view.rviz')


MAP_GAZEBO_OFFSET_X = 0.525
MAP_GAZEBO_OFFSET_Y = 1.425

DEFAULT_INITIAL_X = 0.5
DEFAULT_INITIAL_Y = 0.5
DEFAULT_INITIAL_YAW = 0.0
DEFAULT_SPAWN_Z = 0.30

ROBOT_SPAWN_DELAY_S = 5.0
NAV2_START_DELAY_S = 12.0

MACHINE_TYPE = 'MentorPi_Acker'

DEFAULT_MODE = 'sim'