import rclpy
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.qos import HistoryPolicy, QoSProfile, ReliabilityPolicy
from rosgraph_msgs.msg import Clock
from sensor_msgs.msg import Imu, LaserScan
from tf2_msgs.msg import TFMessage


def sensor_qos() -> QoSProfile:
    return QoSProfile(
        history=HistoryPolicy.KEEP_LAST,
        depth=10,
        reliability=ReliabilityPolicy.BEST_EFFORT,
    )


def reliable_qos() -> QoSProfile:
    return QoSProfile(
        history=HistoryPolicy.KEEP_LAST,
        depth=10,
        reliability=ReliabilityPolicy.RELIABLE,
    )


class InterfaceStub(Node):
    def __init__(self) -> None:
        super().__init__('algo_interface_stub')
        self.last_seen = {}
        self.create_subscription(LaserScan, '/scan', self._mark('/scan'), sensor_qos())
        self.create_subscription(Odometry, '/odom', self._mark('/odom'), reliable_qos())
        self.create_subscription(Imu, '/imu/data', self._mark('/imu/data'), sensor_qos())
        self.create_subscription(TFMessage, '/tf', self._mark('/tf'), reliable_qos())
        self.create_subscription(Clock, '/clock', self._mark('/clock'), reliable_qos())
        self.create_timer(15.0, self._report)

    def _mark(self, topic_name: str):
        def callback(_msg):
            self.last_seen[topic_name] = self.get_clock().now().nanoseconds
        return callback

    def _report(self) -> None:
        if not self.last_seen:
            self.get_logger().warn('Waiting for standard adapter topics.')
            return
        topics = ', '.join(sorted(self.last_seen.keys()))
        self.get_logger().info(f'Algorithm placeholder sees: {topics}')


def main() -> None:
    rclpy.init()
    node = InterfaceStub()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
