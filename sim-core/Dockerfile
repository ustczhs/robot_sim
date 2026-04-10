FROM ros:humble

ENV DEBIAN_FRONTEND=noninteractive
ENV QT_X11_NO_MITSHM=1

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
    ros-humble-irobot-create-description \
    ros-humble-turtlebot4-simulator \
    ros-humble-turtlebot4-description \
    ros-humble-robot-state-publisher \
    ros-humble-joint-state-publisher \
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
