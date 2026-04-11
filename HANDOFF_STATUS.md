# robot_sim Current Status

Last updated: 2026-04-11

This document summarizes the current state of `/home/oem/code/robot_sim`, what has already been fixed, what was learned during debugging, and what follow-up work would still be useful in a new conversation.

## Goal

Make the full stack in this repo usable end-to-end:

- `sim-core` starts Ignition Gazebo with GUI
- TurtleBot4 simulation is spawned correctly
- `ros2_control` comes up correctly
- `adapter-gateway` becomes `healthy`
- `algo-stack` can start after `adapter-gateway`

The user requested that only `/home/oem/code/robot_sim` be modified.
`/home/oem/docker` was used only as a known-good reference and was not modified.

## What Has Been Fixed

### 1. GUI black screen issue is mostly resolved

`sim-core` launch was changed from a split server and GUI flow to a single-process invocation:

`ign gazebo <world>.sdf -r -v 4`

Current behavior:

- `robot-sim-sim-core` starts
- Ignition GUI path is retained
- world loads
- the earlier black screen problem is no longer the main blocker

### 2. `sim-core` image now contains the control plugin package

The image was updated to include:

- `ros-humble-ign-ros2-control`

Verified inside the image:

- `/opt/ros/humble/lib/libign_ros2_control-system.so`
- `/opt/ros/humble/lib/libgz_ros2_control-system.so`

### 3. Ignition system plugin search path was fixed

Previously Gazebo logged:

`Failed to load system plugin [libign_ros2_control-system.so] : couldn't find shared library`

This was addressed by explicitly setting:

- `IGN_GAZEBO_SYSTEM_PLUGIN_PATH`
- `GZ_SIM_SYSTEM_PLUGIN_PATH`

to include `/opt/ros/humble/lib` in `src/sim_core_bringup/launch/sim_core.launch.py`.

### 4. `robot_state_publisher` and `gz_ros2_control` startup order is fixed

The key bringup change was to move `robot_state_publisher` into `sim-core` so it exists before the robot is spawned and before `gz_ros2_control` tries to fetch `robot_description`.

Current behavior:

- Gazebo loads the control plugin
- `gz_ros2_control` connects to `robot_state_publisher`
- `controller_manager` services appear
- `joint_state_broadcaster` activates
- `diffdrive_controller` activates

### 5. Cross-container ROS communication was stabilized

`adapter-gateway` and `algo-stack` now use `ipc: host` in compose.

This mattered because `sim-core` already used host networking and host IPC, while the other containers did not. After aligning IPC, the controller manager service interactions became reliable enough for the spawners to complete.

### 6. Controller update rate is now aligned with the Gazebo step rate

The upstream Create3 control config used `update_rate: 1000`, while this simulation is stepping at roughly `0.003 s`.

Local control configs were added under this repo and set to `300 Hz` so the controller manager no longer starts with an impossible update period for this world.

### 7. Topic waiters and adapter QoS handling were fixed

The repo now uses topic-specific QoS in the waiting utilities so best-effort topics such as `/scan` and `/imu/data` are not falsely reported as missing.

Additionally:

- `algo-stack` wait logic no longer crashes by assigning to the reserved `Node.subscriptions` attribute
- `algo-stack` placeholder subscriptions now use sensor-compatible QoS

### 8. `/imu/data` is currently synthesized as a compatibility fallback

The current TurtleBot4 Ignition topic graph in this setup exposes:

- `/scan`
- `/odom`
- `/joint_states`
- `/tf`

but does not expose a native ROS IMU topic that reaches `adapter-gateway`.

To make the phase-1 adapter contract complete and keep the healthcheck meaningful, `adapter-gateway` now synthesizes a minimal `/imu/data` message from odometry when no real raw IMU stream is available.

### 9. `adapter-gateway` healthcheck shell bug was fixed

Previously the healthcheck failed immediately with:

`/bin/sh: 1: source: not found`

This was fixed in `compose/docker-compose.yml` by switching the healthcheck command to:

`bash -lc 'source ... && ros2 run adapter_gateway wait_for_topics ...'`

## Files Modified

These files were modified during the investigation:

- `README.md`
- `adapter-gateway/Dockerfile`
- `algo-stack/Dockerfile`
- `compose/docker-compose.yml`
- `sim-core/Dockerfile`
- `sim-core/entrypoint.sh`
- `src/adapter_gateway/adapter_gateway/topic_adapter.py`
- `src/adapter_gateway/adapter_gateway/wait_for_topics.py`
- `src/adapter_gateway/config/control.yaml`
- `src/adapter_gateway/launch/adapter_gateway.launch.py`
- `src/adapter_gateway/setup.py`
- `src/algo_stack_bringup/algo_stack_bringup/interface_stub.py`
- `src/algo_stack_bringup/algo_stack_bringup/wait_for_topics.py`
- `src/sim_core_bringup/config/control.yaml`
- `src/sim_core_bringup/launch/sim_core.launch.py`
- `src/sim_core_bringup/setup.py`

## Current Runtime Status

At the time of writing:

- `robot-sim-sim-core` starts successfully and becomes `healthy`
- `robot-sim-adapter-gateway` starts successfully and becomes `healthy`
- `robot-sim-algo-stack` starts after `adapter-gateway`

Observed runtime behavior:

- world loads
- robot is spawned
- `ros2_control` plugin loads correctly
- `controller_manager` services are available
- `/joint_states` and `/odom` are present
- `/imu/data` is present via adapter fallback
- `adapter-gateway` healthcheck passes
- `algo-stack` starts and sees the standard adapter topics

## Remaining Caveats

### Caveat 1: IMU is fallback-generated, not bridged from Gazebo

If a later phase needs physically meaningful inertial data, the next task should be to expose or bridge a real IMU topic from the simulation instead of relying on odometry-derived fallback data.

### Caveat 2: There are duplicate publishers on some standard topics

At the moment:

- `/odom` is published both by `diffdrive_controller` and the adapter
- `/joint_states` is published both by `joint_state_broadcaster` and the adapter

This is acceptable for the current phase-1 placeholder stack, but if stricter interface ownership is needed later, the repo should choose one canonical publisher per standard topic.

### Caveat 3: Docker build can fail if broken proxy variables are inherited

This environment had stale proxy variables pointing at `127.0.0.1:7897`.

When those variables are present, `apt-get update` during image build may fail. For reliable local builds, unset:

- `http_proxy`
- `https_proxy`
- `all_proxy`
- `HTTP_PROXY`
- `HTTPS_PROXY`
- `ALL_PROXY`

## Recommended Next Work

The next conversation should continue from here with cleanup and fidelity improvements, not with the original controller-manager debugging.

### Priority 1

Replace the synthetic IMU fallback with a real simulation-backed IMU path if downstream algorithms require it.

### Priority 2

Decide whether `/odom` and `/joint_states` should continue to be available both from the native publishers and the adapter, or whether the phase-1 contract should be tightened so only one canonical publisher exists per standard topic.

### Priority 3

Exercise `RUN_SMOKE_TEST=true` and, if desired, add an explicit compose or CI smoke test that asserts:

- `sim-core` healthy
- `adapter-gateway` healthy
- `algo-stack` started
- standard adapter topics observed within a timeout

## Useful Commands For The Next Conversation

Build:

```bash
cd /home/oem/code/robot_sim
env -u http_proxy -u https_proxy -u all_proxy -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY \
  docker compose -f compose/docker-compose.yml build sim-core adapter-gateway algo-stack
```

Bring up:

```bash
cd /home/oem/code/robot_sim
env -u http_proxy -u https_proxy -u all_proxy -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY \
  HEADLESS=true docker compose -f compose/docker-compose.yml up -d
```

Bring down:

```bash
cd /home/oem/code/robot_sim
docker compose -f compose/docker-compose.yml down
```

Check container state:

```bash
docker compose -f compose/docker-compose.yml ps
```

Check `sim-core` logs:

```bash
docker logs robot-sim-sim-core 2>&1 | grep -nE 'gz_ros2_control|ign_ros2_control|controller_manager|robot_state_publisher|ros2_control'
```

Check `adapter-gateway` logs:

```bash
docker logs robot-sim-adapter-gateway 2>&1 | grep -nE 'controller_manager|spawner|joint_states|odom|imu|tf|topic_waiter|topic_adapter'
```

Check `algo-stack` logs:

```bash
docker logs robot-sim-algo-stack
```
