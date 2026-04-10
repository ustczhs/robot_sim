import rclpy
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.qos import QoSProfile
from rosgraph_msgs.msg import Clock
from sensor_msgs.msg import Imu, LaserScan
from tf2_msgs.msg import TFMessage


class InterfaceStub(Node):
    def __init__(self) -> None:
        super().__init__('algo_interface_stub')
        qos = QoSProfile(depth=10)
        self.last_seen = {}
        self.create_subscription(LaserScan, '/scan', self._mark('/scan'), qos)
        self.create_subscription(Odometry, '/odom', self._mark('/odom'), qos)
        self.create_subscription(Imu, '/imu/data', self._mark('/imu/data'), qos)
        self.create_subscription(TFMessage, '/tf', self._mark('/tf'), qos)
        self.create_subscription(Clock, '/clock', self._mark('/clock'), qos)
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

