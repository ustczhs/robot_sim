FROM ros:humble-ros-base

ENV DEBIAN_FRONTEND=noninteractive

RUN cat <<'EOF' > /etc/apt/sources.list
deb https://mirrors.tuna.tsinghua.edu.cn/ubuntu/ jammy main restricted universe multiverse
deb https://mirrors.tuna.tsinghua.edu.cn/ubuntu/ jammy-updates main restricted universe multiverse
deb https://mirrors.tuna.tsinghua.edu.cn/ubuntu/ jammy-backports main restricted universe multiverse
deb https://mirrors.tuna.tsinghua.edu.cn/ubuntu/ jammy-security main restricted universe multiverse
EOF

RUN if [ -f /etc/apt/sources.list.d/ros2.sources ]; then \
        sed -i 's|^Types: .*|Types: deb|' /etc/apt/sources.list.d/ros2.sources; \
        sed -i 's|^URIs: .*|URIs: https://mirrors.tuna.tsinghua.edu.cn/ros2/ubuntu|' /etc/apt/sources.list.d/ros2.sources; \
    fi \
    && find /etc/apt/sources.list.d -type f \( -name '*.list' -o -name '*.sources' \) \
    -exec sed -i 's|http://packages.ros.org/ros2/ubuntu|https://mirrors.tuna.tsinghua.edu.cn/ros2/ubuntu|g; s|https://packages.ros.org/ros2/ubuntu|https://mirrors.tuna.tsinghua.edu.cn/ros2/ubuntu|g' {} + \
    && apt-get update && apt-get install -y --no-install-recommends \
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
