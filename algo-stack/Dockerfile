FROM ghcr.io/sloretz/ros:humble-ros-base

ARG http_proxy
ARG https_proxy
ARG all_proxy

ENV DEBIAN_FRONTEND=noninteractive
ENV http_proxy=${http_proxy}
ENV https_proxy=${https_proxy}
ENV all_proxy=${all_proxy}

RUN apt-get update && apt-get install -y --no-install-recommends \
    ros-humble-geometry-msgs \
    ros-humble-nav-msgs \
    ros-humble-rosgraph-msgs \
    ros-humble-sensor-msgs \
    ros-humble-tf2-msgs \
    python3-colcon-common-extensions \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /ws

COPY src/algo_stack_bringup /ws/src/algo_stack_bringup
COPY algo-stack/entrypoint.sh /entrypoint.sh

RUN . /opt/ros/humble/setup.sh && colcon build --symlink-install

ENTRYPOINT ["/entrypoint.sh"]
