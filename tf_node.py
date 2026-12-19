import math

import rclpy
from geometry_msgs.msg import TransformStamped
from rclpy.node import Node
from tf2_ros import TransformBroadcaster
from turtlesim.msg import Pose


class TurtleBroadcaster(Node):
    def __init__(self):
        super().__init__("tf_broadcaster")

        self.broadcaster = TransformBroadcaster(self)
        self.create_subscription(
            Pose, "/turtle1/pose", self.send_turtle_pose, 10
        )

    def send_turtle_pose(self, pose):
        update = TransformStamped()

        update.header.stamp = self.get_clock().now().to_msg()
        update.header.frame_id = "world"
        update.child_frame_id = "turtle1"

        update.transform.translation.x = pose.x
        update.transform.translation.y = pose.y

        half_angle = pose.theta / 2.0
        update.transform.rotation.z = math.sin(half_angle)
        update.transform.rotation.w = math.cos(half_angle)

        self.broadcaster.sendTransform(update)


def main():
    rclpy.init()
    node = TurtleBroadcaster()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()