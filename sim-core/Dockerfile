FROM ghcr.io/sloretz/ros:humble-desktop-full

ARG http_proxy
ARG https_proxy
ARG all_proxy

ENV DEBIAN_FRONTEND=noninteractive
ENV QT_X11_NO_MITSHM=1
ENV http_proxy=${http_proxy}
ENV https_proxy=${https_proxy}
ENV all_proxy=${all_proxy}

RUN apt-get update && apt-get install -y --no-install-recommends \
    ros-humble-irobot-create-description \
    ros-humble-irobot-create-nodes \
    ros-humble-turtlebot4-simulator \
    ros-humble-turtlebot4-description \
    ros-humble-robot-state-publisher \
    ros-humble-joint-state-publisher \
    ros-humble-ign-ros2-control \
    ros-humble-ros-ign-gazebo \
    ros-humble-xacro \
    mesa-utils \
    x11-apps \
    x11-xserver-utils \
    libgl1 \
    libgl1-mesa-dri \
    libglu1-mesa \
    libegl1 \
    libegl-mesa0 \
    libgbm1 \
    libglvnd0 \
    libglx0 \
    libopengl0 \
    libxext6 \
    libxrender1 \
    libsm6 \
    python3-colcon-common-extensions \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /ws

COPY src/sim_core_bringup /ws/src/sim_core_bringup
COPY scripts/wait_for_ignition.sh /usr/local/bin/wait_for_ignition.sh
COPY sim-core/entrypoint.sh /entrypoint.sh

RUN . /opt/ros/humble/setup.sh && colcon build --symlink-install

ENTRYPOINT ["/entrypoint.sh"]
