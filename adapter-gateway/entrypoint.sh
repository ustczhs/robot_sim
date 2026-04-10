#!/usr/bin/env bash
set -euo pipefail

set +u
source /opt/ros/"${ROS_DISTRO:-humble}"/setup.bash
source /ws/install/setup.bash
set -u

exec ros2 launch adapter_gateway adapter_gateway.launch.py \
  world:="${WORLD:-warehouse}" \
  model:="${ROBOT_MODEL:-standard}" \
  robot_name:="${ROBOT_NAME:-turtlebot4}" \
  raw_namespace:="${RAW_NAMESPACE:-raw}" \
  bridge_package:="${BRIDGE_PACKAGE:-ros_ign_bridge}"
