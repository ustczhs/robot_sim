from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    interface_stub = Node(
        package='algo_stack_bringup',
        executable='interface_stub',
        output='screen',
        parameters=[{'use_sim_time': True}],
    )

    smoke_test = Node(
        package='algo_stack_bringup',
        executable='cmd_vel_smoke_test',
        output='screen',
        parameters=[{
            'use_sim_time': True,
            'linear_speed': LaunchConfiguration('linear_speed'),
            'angular_speed': LaunchConfiguration('angular_speed'),
            'duration': LaunchConfiguration('duration'),
        }],
        condition=IfCondition(LaunchConfiguration('run_smoke_test')),
    )

    return LaunchDescription([
        DeclareLaunchArgument('run_smoke_test', default_value='false'),
        DeclareLaunchArgument('linear_speed', default_value='0.15'),
        DeclareLaunchArgument('angular_speed', default_value='0.0'),
        DeclareLaunchArgument('duration', default_value='5.0'),
        interface_stub,
        smoke_test,
    ])
