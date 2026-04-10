# robot_sim

ROS 2 Humble phase-1 scaffold for a three-container TurtleBot4 simulation stack:

- `sim-core`: Gazebo Sim startup and TurtleBot4 spawn
- `adapter-gateway`: ROS bridge, topic standardization, TF publishing, and health checks
- `algo-stack`: interface-gated placeholder algorithm container with an optional `/cmd_vel` smoke test

## Layout

- `sim-core/`: Docker image and entrypoint for pure simulation
- `adapter-gateway/`: Docker image and entrypoint for standard ROS 2 adaptation
- `algo-stack/`: Docker image and entrypoint for the phase-1 algorithm placeholder
- `compose/docker-compose.yml`: single-host `host` network deployment
- `src/`: local ROS 2 packages used by the three containers

## Phase 1 contract

The adapter exports these standard topics:

- `/scan`
- `/odom`
- `/imu/data`
- `/joint_states`
- `/tf`
- `/tf_static`
- `/clock`
- `/cmd_vel`

## Quick start

Allow local Docker containers to open X11 windows on the host desktop:

```bash
xhost +local:docker
```

Then build and start the stack:

```bash
docker compose -f compose/docker-compose.yml build
docker compose -f compose/docker-compose.yml up
```

The default compose configuration starts `sim-core` with GUI enabled and NVIDIA / `/dev/dri` passthrough.
By default, the stack now starts Gazebo GUI without the TurtleBot4 custom `gui.config` to maximize compatibility in Docker/X11 environments.
If you need the TurtleBot4 GUI layout, set `USE_GUI_CONFIG=true`.
For NVIDIA hosts, make sure the current shell exports a valid display first, for example:

```bash
echo "$DISPLAY"
```

If this is empty, set it before starting compose:

```bash
export DISPLAY=:0
```

Set `HEADLESS=true` before `up` if you want to disable the Gazebo window and run server-only mode.
You can optionally set `IGN_RENDER_ENGINE=ogre` or `GZ_RENDER_ENGINE=ogre` if the Gazebo window opens but the 3D view is blank.
If Gazebo GUI still fails with errors like `failed to create drawable` or `QGLXContext: Failed to create dummy context`, make sure the host has the NVIDIA Container Toolkit configured:

```bash
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
```

Then rerun:

```bash
docker compose -f compose/docker-compose.yml up
```
Set `RUN_SMOKE_TEST=true` in the compose file or environment if you want the algo container to publish a simple forward `/cmd_vel` pattern for closed-loop verification.
The default world is `maze`, because it is local and starts much more reliably in containers than `warehouse`, which downloads many remote Fuel assets.

## GUI diagnostics

To isolate GUI problems from the normal stack startup, run the `sim-core` image directly without the project entrypoint:

```bash
docker run -it --rm \
  --net=host \
  --ipc=host \
  -e DISPLAY=$DISPLAY \
  -e QT_X11_NO_MITSHM=1 \
  -e LIBGL_ALWAYS_SOFTWARE=1 \
  -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
  --device /dev/dri \
  --entrypoint bash \
  robot-sim/sim-core:phase1
```

Inside the container, use these checks:

```bash
echo $DISPLAY
ls -l /tmp/.X11-unix
ls /dev/dri
xeyes
glxinfo -B
```

Interpretation:

- If `xeyes` fails, treat it as an X11 problem first.
- If `xeyes` works but `glxinfo -B` fails, treat it as a Mesa / DRI / OpenGL issue.
- If both work but Gazebo is still blank, try `IGN_RENDER_ENGINE=ogre` or `GZ_RENDER_ENGINE=ogre`.
- If Gazebo opens but remains black with default GUI, try enabling TurtleBot4 GUI config explicitly:

```bash
USE_GUI_CONFIG=true docker compose -f compose/docker-compose.yml up sim-core
```

- If `LIBGL_ALWAYS_SOFTWARE=1` works but hardware rendering does not, you can keep software rendering as a local development fallback while the hardware path is investigated.

The `sim-core` entrypoint now prints startup probes (`DISPLAY`, NVIDIA runtime variables, and `glxinfo -B`) to help you identify whether failure is in X11 forwarding or GL context setup.

To force software rendering as fallback during diagnosis:

```bash
LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=llvmpipe docker compose -f compose/docker-compose.yml up
```

If you want to try the larger warehouse scene later:

```bash
WORLD=warehouse docker compose -f compose/docker-compose.yml up
```

## Build mirrors

The Docker images default to the Tsinghua Ubuntu and ROS 2 mirrors during `docker compose build`.
The first build may still take a while because TurtleBot4 and Gazebo dependencies are large.
If you later build this project outside mainland China or in CI, you may want to switch the Dockerfiles back to the official Ubuntu and ROS 2 package sources.
