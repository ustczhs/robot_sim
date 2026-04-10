#!/usr/bin/env bash
set -euo pipefail

set +u
source /opt/ros/"${ROS_DISTRO:-humble}"/setup.bash
source /ws/install/setup.bash
set -u

ros2 run algo_stack_bringup wait_for_topics \
  --timeout 120 \
  --topic /clock:rosgraph_msgs/msg/Clock \
  --topic /scan:sensor_msgs/msg/LaserScan \
  --topic /odom:nav_msgs/msg/Odometry \
  --topic /tf:tf2_msgs/msg/TFMessage

exec ros2 launch algo_stack_bringup algo_stack.launch.py \
  run_smoke_test:="${RUN_SMOKE_TEST:-false}" \
  linear_speed:="${SMOKE_LINEAR_SPEED:-0.15}" \
  angular_speed:="${SMOKE_ANGULAR_SPEED:-0.0}" \
  duration:="${SMOKE_DURATION:-5.0}"
