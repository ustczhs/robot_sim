FROM ghcr.io/sloretz/ros:humble-desktop-full

ARG http_proxy
ARG https_proxy
ARG all_proxy

ENV DEBIAN_FRONTEND=noninteractive
ENV http_proxy=${http_proxy}
ENV https_proxy=${https_proxy}
ENV all_proxy=${all_proxy}

RUN apt-get update && apt-get install -y --no-install-recommends \
    ros-humble-irobot-create-description \
    ros-humble-controller-manager \
    ros-humble-irobot-create-common-bringup \
    ros-humble-turtlebot4-simulator \
    ros-humble-turtlebot4-description \
    ros-humble-irobot-create-ignition-bringup \
    ros-humble-irobot-create-nodes \
    ros-humble-robot-state-publisher \
    ros-humble-joint-state-publisher \
    ros-humble-tf2-ros \
    ros-humble-ros-ign-bridge \
    ros-humble-ros-ign-gazebo \
    ros-humble-xacro \
    python3-colcon-common-extensions \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /ws

COPY src/adapter_gateway /ws/src/adapter_gateway
COPY scripts/wait_for_ignition.sh /usr/local/bin/wait_for_ignition.sh
COPY adapter-gateway/entrypoint.sh /entrypoint.sh

RUN . /opt/ros/humble/setup.sh && colcon build --symlink-install

ENTRYPOINT ["/entrypoint.sh"]
