import threading
import time
import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from pynput import keyboard


class KeyboardTeleop(Node):

    def __init__(self):
        super().__init__('keyboard_teleop')

        # Configurable movement parameters
        self.declare_parameter('linear_speed', 0.2)
        self.declare_parameter('angular_speed', 0.4)
        self.declare_parameter('publish_rate', 30.0)

        self.linear_speed = float(
            self.get_parameter('linear_speed').value
        )

        self.angular_speed = float(
            self.get_parameter('angular_speed').value
        )

        self.publish_rate = float(
            self.get_parameter('publish_rate').value
        )

        # Publisher
        self.publisher = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
        )

        # Keyboard state
        self.active_keys = set()
        self.emergency_stop_active = False
        self.key_lock = threading.Lock()

        # Velocity publishing timer
        self.timer = self.create_timer(
            1.0 / self.publish_rate,
            self.publish_velocity
        )

        self.get_logger().info(
            'BR Keyboard Teleoperation Started'
        )

        self.get_logger().info(
            'W/S: Forward/Backward'
        )

        self.get_logger().info(
            'A/D: Rotate Left/Right'
        )

        self.get_logger().info(
            'Q/R: Strafe Left/Right'
        )

        self.get_logger().info(
            'Space: Emergency Stop | Ctrl+C: Exit'
        )

    def on_key_press(self, key):

        # Emergency stop
        if key == keyboard.Key.space:

            with self.key_lock:
                self.active_keys.clear()
                self.emergency_stop_active = True

            return

        try:
            char = key.char.lower()
        except (AttributeError, TypeError):
            return

        if char not in ('w', 's', 'a', 'd', 'q', 'r'):
            return

        with self.key_lock:

            if not self.emergency_stop_active:
                self.active_keys.add(char)

    def on_key_release(self, key):

        # Release emergency stop key.
        # Previously held movement keys remain cleared.
        if key == keyboard.Key.space:

            with self.key_lock:
                self.emergency_stop_active = False

            return

        try:
            char = key.char.lower()
        except (AttributeError, TypeError):
            return

        with self.key_lock:
            self.active_keys.discard(char)

    def publish_velocity(self):

        with self.key_lock:
            keys = set(self.active_keys)
            emergency_stop = self.emergency_stop_active

        vx = 0.0
        vy = 0.0
        wz = 0.0

        if not emergency_stop:

            # Forward / backward
            if 'w' in keys:
                vx += 1.0

            if 's' in keys:
                vx -= 1.0

            # Strafe left / right
            if 'q' in keys:
                vy += 1.0

            if 'r' in keys:
                vy -= 1.0

            # Rotate left / right
            if 'a' in keys:
                wz += 1.0

            if 'd' in keys:
                wz -= 1.0

        # Normalize translation to prevent
        # diagonal movement exceeding maximum speed.
        magnitude = math.sqrt(vx * vx + vy * vy)

        if magnitude > 1.0:
            vx /= magnitude
            vy /= magnitude

        msg = Twist()

        msg.linear.x = vx * self.linear_speed
        msg.linear.y = vy * self.linear_speed
        msg.linear.z = 0.0

        msg.angular.x = 0.0
        msg.angular.y = 0.0
        msg.angular.z = wz * self.angular_speed

        self.publisher.publish(msg)


def main(args=None):

    rclpy.init(args=args)

    node = KeyboardTeleop()

    # Start global keyboard event listener.
    listener = keyboard.Listener(
        on_press=node.on_key_press,
        on_release=node.on_key_release
    )

    try:

        listener.start()

        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:

        # Stop keyboard listener.
        if listener.is_alive():
            listener.stop()
            listener.join(timeout=1.0)

        # Clear all movement commands.
        with node.key_lock:
            node.active_keys.clear()
            node.emergency_stop_active = True

        # Publish multiple zero-velocity messages
        # before shutting down.
        stop_msg = Twist()

        for _ in range(5):
            node.publisher.publish(stop_msg)
            time.sleep(0.02)

        node.get_logger().info(
            'Keyboard teleoperation stopped safely.'
        )

        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
