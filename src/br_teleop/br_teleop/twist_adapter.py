import time

import rclpy
from rclpy.node import Node

from geometry_msgs.msg import Twist
from geometry_msgs.msg import TwistStamped


class TwistAdapter(Node):

    def __init__(self):

        super().__init__('twist_adapter')

        self.declare_parameter('command_timeout', 0.5)
        self.declare_parameter('publish_rate', 40.0)
        self.declare_parameter('frame_id', 'base_link')

        self.command_timeout = self.get_parameter(
            'command_timeout').value

        self.publish_rate = self.get_parameter(
            'publish_rate').value

        self.frame_id = self.get_parameter(
            'frame_id').value

        self.last_command = Twist()
        self.last_received_time = None

        self.subscription = self.create_subscription(
            Twist,
            '/cmd_vel',
            self.command_callback,
            10
        )

        self.publisher = self.create_publisher(
            TwistStamped,
            '/mecanum_drive_controller/reference',
            10
        )

        self.timer = self.create_timer(
            1.0 / self.publish_rate,
            self.publish_command
        )

        self.get_logger().info('BR Twist Adapter Started')
        self.get_logger().info(
            'Subscribing: /cmd_vel'
        )
        self.get_logger().info(
            'Publishing: /mecanum_drive_controller/reference'
        )

    def command_callback(self, msg):

        self.last_command = msg
        self.last_received_time = time.monotonic()

    def publish_command(self):

        output = TwistStamped()

        # Timestamp using the ROS clock.
        output.header.stamp = self.get_clock().now().to_msg()

        output.header.frame_id = self.frame_id

        # Check command timeout.
        if self.last_received_time is None:

            command_valid = False

        else:

            elapsed = (
                time.monotonic() - self.last_received_time
            )

            command_valid = elapsed < self.command_timeout

        if command_valid:

            output.twist = self.last_command

        else:

            # Safe stop when commands are missing or expired.
            output.twist = Twist()

        self.publisher.publish(output)


def main(args=None):

    rclpy.init(args=args)

    node = TwistAdapter()

    try:

        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:

        # Publish a final zero-velocity command.
        stop_msg = TwistStamped()

        stop_msg.header.stamp = node.get_clock().now().to_msg()
        stop_msg.header.frame_id = node.frame_id

        node.publisher.publish(stop_msg)

        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
