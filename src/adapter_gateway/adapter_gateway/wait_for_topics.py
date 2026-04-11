import argparse
import sys
from typing import Dict

import rclpy
from rclpy.node import Node
from rclpy.qos import HistoryPolicy, QoSProfile, ReliabilityPolicy
from rosidl_runtime_py.utilities import get_message


def qos_for_topic(topic_name: str) -> QoSProfile:
    if topic_name in {'/scan', '/imu/data'}:
        return QoSProfile(
            history=HistoryPolicy.KEEP_LAST,
            depth=10,
            reliability=ReliabilityPolicy.BEST_EFFORT,
        )
    return QoSProfile(
        history=HistoryPolicy.KEEP_LAST,
        depth=10,
        reliability=ReliabilityPolicy.RELIABLE,
    )


class TopicWaiter(Node):
    def __init__(self, topic_specs, timeout: float) -> None:
        super().__init__('topic_waiter')
        self.deadline = self.get_clock().now().nanoseconds + int(timeout * 1e9)
        self.pending: Dict[str, bool] = {name: False for name, _ in topic_specs}
        self.topic_subscriptions = []
        for name, msg_type in topic_specs:
            self.topic_subscriptions.append(
                self.create_subscription(msg_type, name, self._mark(name), qos_for_topic(name))
            )

    def _mark(self, topic_name: str):
        def callback(_msg):
            self.pending[topic_name] = True
        return callback

    def wait(self) -> int:
        while rclpy.ok():
            if all(self.pending.values()):
                self.get_logger().info('Observed all required topics.')
                return 0
            if self.get_clock().now().nanoseconds > self.deadline:
                missing = ', '.join(name for name, seen in self.pending.items() if not seen)
                self.get_logger().error(f'Timed out waiting for topics: {missing}')
                return 1
            rclpy.spin_once(self, timeout_sec=0.2)
        return 1


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--timeout', type=float, default=30.0)
    parser.add_argument(
        '--topic',
        action='append',
        required=True,
        help='Topic spec in the form /topic:pkg/msg/Type',
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    specs = []
    for spec in args.topic:
        if ':' not in spec:
            print(f'Invalid topic spec: {spec}', file=sys.stderr)
            raise SystemExit(2)
        name, type_name = spec.split(':', 1)
        specs.append((name, get_message(type_name)))

    rclpy.init()
    node = TopicWaiter(specs, args.timeout)
    try:
        raise SystemExit(node.wait())
    finally:
        node.destroy_node()
        rclpy.shutdown()
