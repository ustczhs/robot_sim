import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, OpaqueFunction, SetEnvironmentVariable, TimerAction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def _launch_setup(context, *args, **kwargs):
    world_name = LaunchConfiguration('world').perform(context)
    model = LaunchConfiguration('model').perform(context)
    robot_name = LaunchConfiguration('robot_name').perform(context)
    headless = LaunchConfiguration('headless').perform(context).lower() == 'true'
    x = LaunchConfiguration('x').perform(context)
    y = LaunchConfiguration('y').perform(context)
    z = LaunchConfiguration('z').perform(context)
    yaw = LaunchConfiguration('yaw').perform(context)

    tb4_bringup = get_package_share_directory('turtlebot4_ignition_bringup')
    tb4_gui_plugins = get_package_share_directory('turtlebot4_ignition_gui_plugins')
    tb4_description = get_package_share_directory('turtlebot4_description')
    create_bringup = get_package_share_directory('irobot_create_ignition_bringup')
    create_plugins = get_package_share_directory('irobot_create_ignition_plugins')
    create_description = get_package_share_directory('irobot_create_description')
    local_bringup = get_package_share_directory('sim_core_bringup')
    xacro_file = os.path.join(tb4_description, 'urdf', model, 'turtlebot4.urdf.xacro')
    gui_config = os.path.join(tb4_bringup, 'gui', model, 'gui.config')
    local_control_config = os.path.join(local_bringup, 'config', 'control.yaml')

    resource_path = ':'.join([
        os.path.join(tb4_bringup, 'worlds'),
        os.path.join(create_bringup, 'worlds'),
        str(Path(tb4_description).parent.resolve()),
        str(Path(create_description).parent.resolve()),
    ])
    gui_plugin_path = ':'.join([
        os.path.join(tb4_gui_plugins, 'lib'),
        os.path.join(create_plugins, 'lib'),
    ])
    system_plugin_path = ':'.join(filter(None, [
        os.environ.get('IGN_GAZEBO_SYSTEM_PLUGIN_PATH', ''),
        os.environ.get('GZ_SIM_SYSTEM_PLUGIN_PATH', ''),
        '/opt/ros/humble/lib',
    ]))

    use_gui_config = LaunchConfiguration('use_gui_config').perform(context).lower() == 'true'
    ign_bin = shutil.which('ign') or '/usr/bin/ign'
    sim_cmd = [ign_bin, 'gazebo', f'{world_name}.sdf', '-r', '-v', '4', '--force-version', '6']
    if headless:
        sim_cmd.extend(['-s', '--headless-rendering'])
    elif use_gui_config:
        sim_cmd.extend(['--gui-config', gui_config])

    sim = ExecuteProcess(
        cmd=sim_cmd,
        output='screen',
    )

    temp_dir = tempfile.mkdtemp(prefix='sim_core_')
    robot_urdf = os.path.join(temp_dir, f'{robot_name}.urdf')
    with open(robot_urdf, 'w', encoding='utf-8') as urdf_file:
        subprocess.run(
            ['xacro', xacro_file, 'gazebo:=ignition'],
            check=True,
            stdout=urdf_file,
        )
    with open(robot_urdf, 'r', encoding='utf-8') as urdf_file:
        robot_description = urdf_file.read()
    robot_description = robot_description.replace(
        '/opt/ros/humble/share/irobot_create_control/config/control.yaml',
        local_control_config,
    )
    with open(robot_urdf, 'w', encoding='utf-8') as urdf_file:
        urdf_file.write(robot_description)

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[
            {'use_sim_time': True},
            {'robot_description': robot_description},
        ],
    )

    spawn = TimerAction(
        period=5.0,
        actions=[
            Node(
                package='ros_ign_gazebo',
                executable='create',
                output='screen',
                arguments=[
                    '-world', world_name,
                    '-name', robot_name,
                    '-x', x,
                    '-y', y,
                    '-z', z,
                    '-Y', yaw,
                    '-file', robot_urdf,
                ],
            )
        ],
    )

    return [
        SetEnvironmentVariable(name='IGN_GAZEBO_RESOURCE_PATH', value=resource_path),
        SetEnvironmentVariable(name='GZ_SIM_RESOURCE_PATH', value=resource_path),
        SetEnvironmentVariable(name='IGN_GUI_PLUGIN_PATH', value=gui_plugin_path),
        SetEnvironmentVariable(name='GZ_GUI_PLUGIN_PATH', value=gui_plugin_path),
        SetEnvironmentVariable(name='IGN_GAZEBO_SYSTEM_PLUGIN_PATH', value=system_plugin_path),
        SetEnvironmentVariable(name='GZ_SIM_SYSTEM_PLUGIN_PATH', value=system_plugin_path),
        robot_state_publisher,
        sim,
        spawn,
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('world', default_value='warehouse'),
        DeclareLaunchArgument('model', default_value='standard'),
        DeclareLaunchArgument('robot_name', default_value='turtlebot4'),
        DeclareLaunchArgument('headless', default_value='false'),
        DeclareLaunchArgument('use_gui_config', default_value='false'),
        DeclareLaunchArgument('x', default_value='0.0'),
        DeclareLaunchArgument('y', default_value='0.0'),
        DeclareLaunchArgument('z', default_value='0.05'),
        DeclareLaunchArgument('yaw', default_value='0.0'),
        OpaqueFunction(function=_launch_setup),
    ])
