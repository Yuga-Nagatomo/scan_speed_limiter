# SPDX-FileCopyrightText: 2026 Yuga Nagatomo
# SPDX-License-Identifier: BSD-3-Clause

import math
import time

from geometry_msgs.msg import Twist
import rclpy
from rclpy.node import Node
from scan_speed_limiter.speed_control import calculate_speed_scale
from sensor_msgs.msg import LaserScan


class ScanSpeedLimiterNode(Node):

    def __init__(self):
        super().__init__('scan_speed_limiter_node')

        self.declare_parameter('slow_down_distance', 1.0)
        self.declare_parameter('stop_distance', 0.3)
        self.declare_parameter('scan_timeout', 0.5)

        self.slow_down_distance = self.get_parameter(
            'slow_down_distance'
        ).value
        self.stop_distance = self.get_parameter(
            'stop_distance'
        ).value
        self.scan_timeout = self.get_parameter(
            'scan_timeout'
        ).value

        self.nearest_distance = None
        self.last_scan_time = None
        self.raw_cmd = Twist()

        self.scan_sub = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            10
        )

        self.cmd_sub = self.create_subscription(
            Twist,
            '/cmd_vel_raw',
            self.cmd_callback,
            10
        )

        self.cmd_pub = self.create_publisher(
            Twist,
            '/cmd_vel_safe',
            10
        )

        self.timer = self.create_timer(
            0.1,
            self.publish_safe_cmd
        )

        self.get_logger().info('Scan speed limiter started.')

    def scan_callback(self, msg):
        valid_ranges = []

        for i, distance in enumerate(msg.ranges):
            angle = msg.angle_min + i * msg.angle_increment

            if abs(angle) > math.radians(30):
                continue

            if not math.isfinite(distance):
                continue

            if distance < msg.range_min or distance > msg.range_max:
                continue

            valid_ranges.append(distance)

        if valid_ranges:
            self.nearest_distance = min(valid_ranges)
        else:
            self.nearest_distance = None

        self.last_scan_time = time.monotonic()

    def cmd_callback(self, msg):
        self.raw_cmd = msg
        self.publish_safe_cmd()

    def publish_safe_cmd(self):
        safe_cmd = Twist()

        safe_cmd.linear.y = self.raw_cmd.linear.y
        safe_cmd.linear.z = self.raw_cmd.linear.z
        safe_cmd.angular.x = self.raw_cmd.angular.x
        safe_cmd.angular.y = self.raw_cmd.angular.y
        safe_cmd.angular.z = self.raw_cmd.angular.z

        if self.raw_cmd.linear.x > 0.0:
            if self.last_scan_time is None:
                scale = 0.0
            elif time.monotonic() - self.last_scan_time > self.scan_timeout:
                scale = 0.0
            else:
                scale = calculate_speed_scale(
                    self.nearest_distance,
                    self.slow_down_distance,
                    self.stop_distance
                )

            safe_cmd.linear.x = self.raw_cmd.linear.x * scale
        else:
            safe_cmd.linear.x = self.raw_cmd.linear.x

        self.cmd_pub.publish(safe_cmd)


def main(args=None):
    rclpy.init(args=args)
    node = ScanSpeedLimiterNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
