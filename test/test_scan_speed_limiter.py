
# SPDX-FileCopyrightText: 2026 Yuga Nagatomo
# SPDX-License-Identifier: BSD-3-Clause

import math
import time

from geometry_msgs.msg import Twist
import rclpy
from rclpy.executors import SingleThreadedExecutor
from scan_speed_limiter.scan_speed_limiter_node import ScanSpeedLimiterNode
from sensor_msgs.msg import LaserScan


def spin_until(executor, condition, timeout=2.0):
    deadline = time.monotonic() + timeout

    while time.monotonic() < deadline:
        executor.spin_once(timeout_sec=0.05)

        if condition():
            return True

    return condition()


def make_scan(distance):
    scan = LaserScan()
    scan.angle_min = -math.pi / 2
    scan.angle_increment = math.pi / 180
    scan.range_min = 0.05
    scan.range_max = 10.0
    scan.ranges = [5.0] * 181
    scan.ranges[90] = distance

    return scan


def has_output(messages, linear_x, angular_z):
    return any(
        math.isclose(msg.linear.x, linear_x, abs_tol=1e-6)
        and math.isclose(msg.angular.z, angular_z, abs_tol=1e-6)
        for msg in messages
    )


def test_ros_communication():
    rclpy.init()

    limiter = ScanSpeedLimiterNode()
    test_node = rclpy.create_node('scan_speed_limiter_test_client')

    executor = SingleThreadedExecutor()
    executor.add_node(limiter)
    executor.add_node(test_node)

    received = []

    scan_pub = test_node.create_publisher(
        LaserScan,
        '/scan',
        10
    )

    cmd_pub = test_node.create_publisher(
        Twist,
        '/cmd_vel_raw',
        10
    )

    test_node.create_subscription(
        Twist,
        '/cmd_vel_safe',
        received.append,
        10
    )

    try:
        # Wait for ROS 2 topic connections.
        assert spin_until(
            executor,
            lambda: (
                scan_pub.get_subscription_count() > 0
                and cmd_pub.get_subscription_count() > 0
            )
        )

        # Test obstacle at 0.65 m.
        scan_pub.publish(make_scan(0.65))

        assert spin_until(
            executor,
            lambda: (
                limiter.nearest_distance is not None
                and math.isclose(
                    limiter.nearest_distance,
                    0.65,
                    abs_tol=1e-6
                )
            )
        )

        received.clear()

        command = Twist()
        command.linear.x = 0.8
        command.angular.z = 0.2
        cmd_pub.publish(command)

        assert spin_until(
            executor,
            lambda: has_output(received, 0.4, 0.2)
        ), 'Speed was not reduced correctly.'

        # Test obstacle at 0.2 m.
        scan_pub.publish(make_scan(0.2))

        assert spin_until(
            executor,
            lambda: (
                limiter.nearest_distance is not None
                and math.isclose(
                    limiter.nearest_distance,
                    0.2,
                    abs_tol=1e-6
                )
            )
        )

        received.clear()

        command.linear.x = 0.6
        command.angular.z = 0.25
        cmd_pub.publish(command)

        assert spin_until(
            executor,
            lambda: has_output(received, 0.0, 0.25)
        ), 'Forward speed was not stopped.'

        # Test stale LiDAR data.
        scan_pub.publish(make_scan(2.0))

        assert spin_until(
            executor,
            lambda: (
                limiter.nearest_distance is not None
                and math.isclose(
                    limiter.nearest_distance,
                    2.0,
                    abs_tol=1e-6
                )
            )
        )

        stale_deadline = (
            limiter.last_scan_time + limiter.scan_timeout + 0.1
        )

        assert spin_until(
            executor,
            lambda: time.monotonic() >= stale_deadline
        )

        received.clear()

        command.linear.x = 0.7
        command.angular.z = 0.3
        cmd_pub.publish(command)

        assert spin_until(
            executor,
            lambda: has_output(received, 0.0, 0.3)
        ), 'Forward speed was not stopped after scan timeout.'

    finally:
        executor.shutdown()
        limiter.destroy_node()
        test_node.destroy_node()
        rclpy.shutdown()
