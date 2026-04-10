#!/usr/bin/env bash
set -euo pipefail

set +u
source /opt/ros/"${ROS_DISTRO:-humble}"/setup.bash
source /ws/install/setup.bash
set -u

echo "[sim-core] DISPLAY=${DISPLAY:-<unset>}"
echo "[sim-core] NVIDIA_VISIBLE_DEVICES=${NVIDIA_VISIBLE_DEVICES:-<unset>}"
echo "[sim-core] NVIDIA_DRIVER_CAPABILITIES=${NVIDIA_DRIVER_CAPABILITIES:-<unset>}"
echo "[sim-core] LIBGL_ALWAYS_SOFTWARE=${LIBGL_ALWAYS_SOFTWARE:-0}"
echo "[sim-core] GALLIUM_DRIVER=${GALLIUM_DRIVER:-<unset>}"

# Diagnose common black-screen causes without taking over display ownership.
if command -v xset >/dev/null 2>&1; then
  if ! xset q >/dev/null 2>&1; then
    echo "[sim-core][warn] X11 display check failed (xset q). Verify host X11 forwarding and xhost permissions."
  fi
else
  echo "[sim-core][warn] xset not found; skipping X11 probe."
fi

if command -v glxinfo >/dev/null 2>&1; then
  if ! glxinfo -B; then
    echo "[sim-core][warn] OpenGL probe failed (glxinfo -B). Check NVIDIA runtime or try LIBGL_ALWAYS_SOFTWARE=1."
  fi
else
  echo "[sim-core][warn] glxinfo not found; skipping OpenGL probe."
fi

exec ros2 launch sim_core_bringup sim_core.launch.py \
  world:="${WORLD:-warehouse}" \
  model:="${ROBOT_MODEL:-standard}" \
  robot_name:="${ROBOT_NAME:-turtlebot4}" \
  headless:="${HEADLESS:-false}" \
  use_gui_config:="${USE_GUI_CONFIG:-false}" \
  x:="${SPAWN_X:-0.0}" \
  y:="${SPAWN_Y:-0.0}" \
  z:="${SPAWN_Z:-0.05}" \
  yaw:="${SPAWN_YAW:-0.0}"
