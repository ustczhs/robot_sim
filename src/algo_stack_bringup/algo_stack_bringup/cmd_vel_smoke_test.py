import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy


class CmdVelSmokeTest(Node):
    def __init__(self) -> None:
        super().__init__('cmd_vel_smoke_test')
        self.declare_parameter('linear_speed', 0.15)
        self.declare_parameter('angular_speed', 0.0)
        self.declare_parameter('duration', 5.0)
        self.declare_parameter('startup_delay', 2.0)

        self.publisher = self.create_publisher(
            Twist,
            '/cmd_vel',
            QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE),
        )
        self.start_time = self.get_clock().now()
        self.started = False
        self.timer = self.create_timer(0.1, self._tick)

    def _tick(self) -> None:
        elapsed = (self.get_clock().now() - self.start_time).nanoseconds / 1e9
        startup_delay = float(self.get_parameter('startup_delay').value)
        duration = float(self.get_parameter('duration').value)

        msg = Twist()
        if startup_delay <= elapsed < startup_delay + duration:
            msg.linear.x = float(self.get_parameter('linear_speed').value)
            msg.angular.z = float(self.get_parameter('angular_speed').value)
            if not self.started:
                self.get_logger().info('Publishing cmd_vel smoke-test trajectory.')
                self.started = True
        elif elapsed >= startup_delay + duration and self.started:
            self.get_logger().info('Smoke test finished, publishing stop command.')
            self.started = False

        self.publisher.publish(msg)


def main() -> None:
    rclpy.init()
    node = CmdVelSmokeTest()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()

