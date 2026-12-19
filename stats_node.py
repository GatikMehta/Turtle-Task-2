import math

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64
from turtlesim.msg import Pose
from std_msgs.msg import String


class StatsNode(Node):
    def __init__(self):
        super().__init__("stats_node")

        self.previous_x = None
        self.previous_y = None
        self.total_distance = 0.0

        self.distance_pub = self.create_publisher(
            Float64, "/distance_travelled", 10
        )
        self.create_subscription(Pose, "/turtle1/pose", self.read_pose, 10)
        self.shapes_drawn = 0
        self.create_subscription(String, "/shape_completed", self.count_shape, 10)

    def read_pose(self, pose):
        if self.previous_x is not None:
            dx = pose.x - self.previous_x
            dy = pose.y - self.previous_y
            distance = math.hypot(dx, dy)
            self.total_distance += distance

        self.previous_x = pose.x
        self.previous_y = pose.y

        message = Float64()
        message.data = self.total_distance
        self.distance_pub.publish(message)
    def count_shape(self, message):
        self.shapes_drawn += 1
        print("Finished shape:", message.data)
        print("Shapes drawn:", self.shapes_drawn)

def main():
    rclpy.init()
    node = StatsNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()

if __name__ == "__main__":
    main()