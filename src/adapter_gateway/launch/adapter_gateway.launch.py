import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction, IncludeLaunchDescription, OpaqueFunction, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node, PushRosNamespace


def _launch_setup(context, *args, **kwargs):
    world = LaunchConfiguration('world').perform(context)
    model = LaunchConfiguration('model').perform(context)
    robot_name = LaunchConfiguration('robot_name').perform(context)
    raw_namespace = LaunchConfiguration('raw_namespace').perform(context)
    bridge_package = LaunchConfiguration('bridge_package').perform(context)

    tb4_description = get_package_share_directory('turtlebot4_description')
    create_bridge_pkg = get_package_share_directory('irobot_create_ignition_bringup')
    create_common_pkg = get_package_share_directory('irobot_create_common_bringup')
    create_control_pkg = get_package_share_directory('irobot_create_control')
    xacro_file = os.path.join(tb4_description, 'urdf', model, 'turtlebot4.urdf.xacro')
    create3_bridge_launch = os.path.join(
        create_bridge_pkg, 'launch', 'create3_ros_ignition_bridge.launch.py'
    )
    create3_ignition_nodes_launch = os.path.join(
        create_bridge_pkg, 'launch', 'create3_ignition_nodes.launch.py'
    )

    control_params = PathJoinSubstitution([create_control_pkg, 'config', 'control.yaml'])
    hazards_params = PathJoinSubstitution([create_common_pkg, 'config', 'hazard_vector_params.yaml'])
    ir_intensity_params = PathJoinSubstitution([create_common_pkg, 'config', 'ir_intensity_vector_params.yaml'])
    wheel_status_params = PathJoinSubstitution([create_common_pkg, 'config', 'wheel_status_params.yaml'])
    mock_params = PathJoinSubstitution([create_common_pkg, 'config', 'mock_params.yaml'])
    robot_state_params = PathJoinSubstitution([create_common_pkg, 'config', 'robot_state_params.yaml'])
    kidnap_estimator_params = PathJoinSubstitution([create_common_pkg, 'config', 'kidnap_estimator_params.yaml'])
    ui_mgr_params = PathJoinSubstitution([create_common_pkg, 'config', 'ui_mgr_params.yaml'])

    joint_state_broadcaster_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster', '-c', '/controller_manager'],
        parameters=[control_params],
        output='screen',
    )

    diffdrive_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['diffdrive_controller', '-c', '/controller_manager'],
        parameters=[control_params],
        output='screen',
    )

    diffdrive_controller_after_joint_state = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=joint_state_broadcaster_spawner,
            on_exit=[diffdrive_controller_spawner],
        )
    )

    hazards_vector_node = Node(
        package='irobot_create_nodes',
        executable='hazards_vector_publisher',
        name='hazards_vector_publisher',
        parameters=[hazards_params, {'use_sim_time': True}],
        output='screen',
    )

    ir_intensity_vector_node = Node(
        package='irobot_create_nodes',
        executable='ir_intensity_vector_publisher',
        name='ir_intensity_vector_publisher',
        parameters=[ir_intensity_params, {'use_sim_time': True}],
        output='screen',
    )

    motion_control_node = Node(
        package='irobot_create_nodes',
        executable='motion_control',
        name='motion_control',
        parameters=[{'use_sim_time': True}],
        output='screen',
        remappings=[
            ('/tf', 'tf'),
            ('/tf_static', 'tf_static'),
        ],
    )

    wheel_status_node = Node(
        package='irobot_create_nodes',
        executable='wheel_status_publisher',
        name='wheel_status_publisher',
        parameters=[wheel_status_params, {'use_sim_time': True}],
        output='screen',
    )

    mock_topics_node = Node(
        package='irobot_create_nodes',
        executable='mock_publisher',
        name='mock_publisher',
        parameters=[mock_params, {'use_sim_time': True}],
        output='screen',
    )

    robot_state_node = Node(
        package='irobot_create_nodes',
        executable='robot_state',
        name='robot_state',
        parameters=[robot_state_params, {'use_sim_time': True}],
        output='screen',
    )

    kidnap_estimator_node = Node(
        package='irobot_create_nodes',
        executable='kidnap_estimator_publisher',
        name='kidnap_estimator_publisher',
        parameters=[kidnap_estimator_params, {'use_sim_time': True}],
        output='screen',
    )

    ui_mgr_node = Node(
        package='irobot_create_nodes',
        executable='ui_mgr',
        name='ui_mgr',
        parameters=[ui_mgr_params, {'use_sim_time': True}, {'gazebo': 'ignition'}],
        output='screen',
    )

    raw_bridge_group = GroupAction([
        PushRosNamespace(raw_namespace),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(create3_bridge_launch),
            launch_arguments={
                'robot_name': robot_name,
                'dock_name': 'standard_dock',
                'namespace': '',
                'world': world,
            }.items(),
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(create3_ignition_nodes_launch),
            launch_arguments={
                'robot_name': robot_name,
                'dock_name': 'standard_dock',
            }.items(),
        ),
        joint_state_broadcaster_spawner,
        diffdrive_controller_after_joint_state,
        hazards_vector_node,
        ir_intensity_vector_node,
        motion_control_node,
        wheel_status_node,
        mock_topics_node,
        robot_state_node,
        kidnap_estimator_node,
        ui_mgr_node,
    ])

    lidar_bridge = Node(
        package=bridge_package,
        executable='parameter_bridge',
        output='screen',
        arguments=[
            f'/world/{world}/model/{robot_name}/link/rplidar_link/sensor/rplidar/scan'
            '@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan'
        ],
        remappings=[
            (
                f'/world/{world}/model/{robot_name}/link/rplidar_link/sensor/rplidar/scan',
                f'/{raw_namespace}/scan',
            )
        ],
    )

    clock_bridge = Node(
        package=bridge_package,
        executable='parameter_bridge',
        output='screen',
        arguments=['/clock@rosgraph_msgs/msg/Clock[ignition.msgs.Clock'],
        remappings=[('/clock', f'/{raw_namespace}/clock')],
    )

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[
            {'use_sim_time': True},
            {
                'robot_description': Command([
                    'xacro', ' ', xacro_file, ' ',
                    'gazebo:=ignition', ' ',
                    'namespace:=',
                ])
            },
        ],
    )

    topic_adapter = Node(
        package='adapter_gateway',
        executable='topic_adapter',
        output='screen',
        parameters=[{
            'raw_scan_topic': f'/{raw_namespace}/scan',
            'raw_odom_topic': f'/{raw_namespace}/odom',
            'raw_imu_topic': f'/{raw_namespace}/imu',
            'raw_joint_states_topic': f'/{raw_namespace}/joint_states',
            'raw_clock_topic': f'/{raw_namespace}/clock',
            'raw_tf_topic': f'/{raw_namespace}/tf',
            'raw_tf_static_topic': f'/{raw_namespace}/tf_static',
            'raw_cmd_vel_topic': f'/{raw_namespace}/cmd_vel',
        }],
    )

    return [
        raw_bridge_group,
        lidar_bridge,
        clock_bridge,
        robot_state_publisher,
        topic_adapter,
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('world', default_value='warehouse'),
        DeclareLaunchArgument('model', default_value='standard'),
        DeclareLaunchArgument('robot_name', default_value='turtlebot4'),
        DeclareLaunchArgument('raw_namespace', default_value='raw'),
        DeclareLaunchArgument('bridge_package', default_value='ros_ign_bridge'),
        OpaqueFunction(function=_launch_setup),
    ])
