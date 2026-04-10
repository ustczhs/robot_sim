import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription, OpaqueFunction, SetEnvironmentVariable, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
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
    ros_ign_gazebo = get_package_share_directory('ros_ign_gazebo')

    xacro_file = os.path.join(tb4_description, 'urdf', model, 'turtlebot4.urdf.xacro')
    gui_config = os.path.join(tb4_bringup, 'gui', model, 'gui.config')

    server_args = f'{world_name}.sdf -r -v 4 -s --headless-rendering'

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

    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ros_ign_gazebo, 'launch', 'ign_gazebo.launch.py')
        ),
        launch_arguments={'ign_args': server_args}.items(),
    )

    use_gui_config = LaunchConfiguration('use_gui_config').perform(context).lower() == 'true'
    gui = []
    if not headless:
        ign_bin = shutil.which('ign') or '/usr/bin/ign'
        gui_cmd = [ign_bin, 'gazebo', '-g', '--force-version', '6']
        if use_gui_config:
            gui_cmd.extend(['--gui-config', gui_config])
        gui = [
            TimerAction(
                period=2.0,
                actions=[
                    ExecuteProcess(
                        cmd=gui_cmd,
                        output='screen',
                    )
                ],
            )
        ]

    temp_dir = tempfile.mkdtemp(prefix='sim_core_')
    robot_urdf = os.path.join(temp_dir, f'{robot_name}.urdf')
    with open(robot_urdf, 'w', encoding='utf-8') as urdf_file:
        subprocess.run(
            ['xacro', xacro_file, 'gazebo:=ignition'],
            check=True,
            stdout=urdf_file,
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
        sim,
        *gui,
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
