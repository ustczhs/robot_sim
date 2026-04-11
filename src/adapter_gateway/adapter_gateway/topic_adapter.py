from typing import Dict

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.qos import (
    DurabilityPolicy,
    HistoryPolicy,
    QoSProfile,
    ReliabilityPolicy,
)
from rosgraph_msgs.msg import Clock
from sensor_msgs.msg import Imu, JointState, LaserScan
from tf2_msgs.msg import TFMessage


def sensor_qos() -> QoSProfile:
    return QoSProfile(
        history=HistoryPolicy.KEEP_LAST,
        depth=10,
        reliability=ReliabilityPolicy.BEST_EFFORT,
    )


def reliable_qos(depth: int = 10) -> QoSProfile:
    return QoSProfile(
        history=HistoryPolicy.KEEP_LAST,
        depth=depth,
        reliability=ReliabilityPolicy.RELIABLE,
    )


def tf_static_qos() -> QoSProfile:
    return QoSProfile(
        history=HistoryPolicy.KEEP_LAST,
        depth=1,
        reliability=ReliabilityPolicy.RELIABLE,
        durability=DurabilityPolicy.TRANSIENT_LOCAL,
    )


class TopicAdapter(Node):
    def __init__(self) -> None:
        super().__init__('topic_adapter')

        self.declare_parameter('raw_scan_topic', '/raw/scan')
        self.declare_parameter('raw_odom_topic', '/raw/odom')
        self.declare_parameter('raw_imu_topic', '/raw/imu')
        self.declare_parameter('raw_joint_states_topic', '/raw/joint_states')
        self.declare_parameter('raw_clock_topic', '/raw/clock')
        self.declare_parameter('raw_tf_topic', '/raw/tf')
        self.declare_parameter('raw_tf_static_topic', '')
        self.declare_parameter('raw_cmd_vel_topic', '/raw/cmd_vel')
        self.declare_parameter('synthesize_imu_from_odom', True)
        self.declare_parameter('imu_source_odom_topic', '/odom')

        self.scan_pub = self.create_publisher(LaserScan, '/scan', sensor_qos())
        self.odom_pub = self.create_publisher(Odometry, '/odom', reliable_qos())
        self.imu_pub = self.create_publisher(Imu, '/imu/data', sensor_qos())
        self.joint_states_pub = self.create_publisher(JointState, '/joint_states', reliable_qos())
        self.clock_pub = self.create_publisher(Clock, '/clock', reliable_qos())
        self.tf_pub = self.create_publisher(TFMessage, '/tf', reliable_qos(100))
        self.tf_static_pub = self.create_publisher(TFMessage, '/tf_static', tf_static_qos())
        self.cmd_vel_pub = self.create_publisher(Twist, self._topic('raw_cmd_vel_topic'), reliable_qos(1))

        self.latest: Dict[str, int] = {}

        self.create_subscription(
            LaserScan,
            self._topic('raw_scan_topic'),
            self._relay('/scan', self.scan_pub),
            sensor_qos(),
        )
        self.create_subscription(
            Odometry,
            self._topic('raw_odom_topic'),
            self._relay_odom,
            reliable_qos(),
        )
        if self.get_parameter('synthesize_imu_from_odom').value:
            self.create_subscription(
                Odometry,
                self._topic('imu_source_odom_topic'),
                self._publish_synthetic_imu,
                reliable_qos(),
            )
        self.create_subscription(
            Imu,
            self._topic('raw_imu_topic'),
            self._relay('/imu/data', self.imu_pub),
            sensor_qos(),
        )
        self.create_subscription(
            JointState,
            self._topic('raw_joint_states_topic'),
            self._relay('/joint_states', self.joint_states_pub),
            reliable_qos(),
        )
        self.create_subscription(
            Clock,
            self._topic('raw_clock_topic'),
            self._relay('/clock', self.clock_pub),
            reliable_qos(),
        )
        self.create_subscription(
            TFMessage,
            self._topic('raw_tf_topic'),
            self._relay('/tf', self.tf_pub),
            reliable_qos(100),
        )

        raw_tf_static = self._topic('raw_tf_static_topic')
        if raw_tf_static:
            self.create_subscription(
                TFMessage,
                raw_tf_static,
                self._relay('/tf_static', self.tf_static_pub),
                tf_static_qos(),
            )

        self.create_subscription(Twist, '/cmd_vel', self._forward_cmd_vel, reliable_qos(1))
        self.create_timer(15.0, self._log_health)

    def _topic(self, parameter_name: str) -> str:
        return str(self.get_parameter(parameter_name).value).strip()

    def _relay(self, label: str, publisher):
        def callback(msg):
            self.latest[label] = self.get_clock().now().nanoseconds
            publisher.publish(msg)
        return callback

    def _relay_odom(self, msg: Odometry) -> None:
        self.latest['/odom'] = self.get_clock().now().nanoseconds
        self.odom_pub.publish(msg)

    def _publish_synthetic_imu(self, msg: Odometry) -> None:
        imu = Imu()
        imu.header = msg.header
        imu.header.frame_id = 'imu_link'
        imu.orientation = msg.pose.pose.orientation
        imu.angular_velocity = msg.twist.twist.angular
        imu.linear_acceleration.x = 0.0
        imu.linear_acceleration.y = 0.0
        imu.linear_acceleration.z = 0.0
        imu.orientation_covariance[0] = -1.0
        imu.angular_velocity_covariance[0] = -1.0
        imu.linear_acceleration_covariance[0] = -1.0
        self.latest['/imu/data'] = self.get_clock().now().nanoseconds
        self.imu_pub.publish(imu)

    def _forward_cmd_vel(self, msg: Twist) -> None:
        self.latest['/cmd_vel'] = self.get_clock().now().nanoseconds
        self.cmd_vel_pub.publish(msg)

    def _log_health(self) -> None:
        if not self.latest:
            self.get_logger().warn('No adapted traffic observed yet.')
            return
        seen = ', '.join(sorted(self.latest.keys()))
        self.get_logger().info(f'Adapter active on topics: {seen}')


def main() -> None:
    rclpy.init()
    node = TopicAdapter()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
