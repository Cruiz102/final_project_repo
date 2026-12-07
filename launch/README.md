# mentorpi_nav2 launch

## Single entry point

```bash
cd ~/mentorpi_gazebo
source /opt/ros/jazzy/setup.bash
colcon build --paths mentorpi_nav2
source install/setup.bash

# Simulation: Gazebo + Nav2 + RViz (CETL track)
ros2 launch mentorpi_nav2 mentorpi_nav2.launch.py mode:=sim

# Real robot: lidar + EKF + Nav2 + RViz (needs onboard drivers/controller packages)
ros2 launch mentorpi_nav2 mentorpi_nav2.launch.py mode:=robot
```

In RViz use **Nav2 Goal** or **2D Goal Pose** to send targets. There is no automated demo node.

### Launch arguments

| Argument | Default | Notes |
|----------|---------|--------|
| `mode` | `sim` | `sim` or `robot` |
| `map` | CETL map yaml | |
| `params_file` | empty | Uses `nav2_params.yaml` (sim) or `nav2_params_robot.yaml` (robot) |
| `world` | CETL SDF | Ignored when `mode:=robot` (no Gazebo) |

## Read without launching

| What | File |
|------|------|
| Map / world / spawn pose / delays | [`launch_defaults.py`](launch_defaults.py) |
| Nav2 tuning (sim) | [`../config/nav2_params.yaml`](../config/nav2_params.yaml) |
| Nav2 tuning (robot) | [`../config/nav2_params_robot.yaml`](../config/nav2_params_robot.yaml) |
| Gazebo bridge + Nav2 wiring | [`_bringup_core.launch.py`](_bringup_core.launch.py) (internal) |

## Other

- **SLAM:** [`robot_slam.launch.py`](robot_slam.launch.py) (separate from this launch)
- **Hardware pieces:** [`include/robot.launch.py`](include/robot.launch.py) (included automatically when `mode:=robot`)