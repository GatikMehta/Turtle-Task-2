#!/usr/bin/env python3
import math
from std_msgs.msg import String
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from turtlesim.srv import Spawn
from rclpy.action import ActionServer
from rclpy.task import Future
from turtle_artist_interfaces.action import DrawShape
from rclpy.action import ActionServer, CancelResponse

def normalize_angle(a):
    return math.atan2(math.sin(a), math.cos(a))


class SquareNode(Node):
    def __init__(self):
        super().__init__('perfect_square_node')
        self.me= None 
        self.start_position = None
        self.turn_goal = None
        self.sides_done = 0
        self.create_subscription(Pose, '/turtle1/pose', self.me_cb, 10)
        self.cmd_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.create_timer(0.02, self.control_loop)
        self.completed_pub = self.create_publisher(String, "/shape_completed", 10)
        self.drawing_done = None
        self.action_server = ActionServer(
            self, DrawShape, "/draw_shape", self.draw_square,
            cancel_callback=self.cancel_draw,
        )

    def me_cb(self, msg):
        self.me = msg
        if self.start_position is None:
            self.start_position = (msg.x, msg.y)


    def control_loop(self):
        if self.drawing_done is None or self.drawing_done.done():
                    return
        if self.active_goal.is_cancel_requested:
            self.drawing_done.set_result(False)
            return   
        if self.me is None or self.start_position is None:
            return
       
        start_x,start_y = self.start_position
        dx = self.me.x - start_x
        dy = self.me.y - start_y
        dist = math.hypot(dx,dy)
        if self.feedback_ticks % 10 == 0:
            feedback = DrawShape.Feedback()

            if self.turn_goal is None:
                feedback.side_number = self.sides_done + 1
                fraction_of_side = min(dist / self.side_length, 1.0)
                feedback.percent_complete = (self.sides_done + fraction_of_side) * 25.0
            else:
                feedback.side_number = self.sides_done
                feedback.percent_complete = self.sides_done * 25.0

            self.active_goal.publish_feedback(feedback)

        self.feedback_ticks += 1
        
        cmd = Twist()
        
        if self.sides_done < 4:
            if self.turn_goal is None:
                if dist < self.side_length:
                    cmd.linear.x = 1.0
                else:
                    self.sides_done += 1
                    if self.sides_done < 4:
                        self.turn_goal = self.me.theta + math.pi / 2
            else:
                heading_err = normalize_angle(self.turn_goal - self.me.theta)
                if abs(heading_err) > 0.03:
                    cmd.angular.z = 3.0 * heading_err
                else:
                    self.start_position = (self.me.x, self.me.y)
                    self.turn_goal = None

        self.cmd_pub.publish(cmd)
        if self.sides_done == 4:
         self.drawing_done.set_result(True)
    async def draw_square(self, goal_handle):
        result = DrawShape.Result()
        goal = goal_handle.request

        if goal.shape != "square":
            goal_handle.abort()
            result.message = "Use square for now."
            return result

        if not math.isfinite(goal.size) or goal.size <= 0.0:
            goal_handle.abort()
            result.message = "Size must be a positive number."
            return result

        if self.drawing_done is not None and not self.drawing_done.done():
            goal_handle.abort()
            result.message = "A square is already being drawn."
            return result
    

        self.side_length = goal.size
        self.sides_done = 0
        self.turn_goal = None
        self.start_position = None
        self.active_goal = goal_handle
        self.feedback_ticks = 0
        self.drawing_done = Future()
        finished = await self.drawing_done

        if not finished:
            goal_handle.canceled()
            result.success = False
            result.message = "Drawing cancelled."
            return result
        feedback = DrawShape.Feedback()
        feedback.side_number = 4
        feedback.percent_complete = 100.0
        goal_handle.publish_feedback(feedback)
        goal_handle.succeed()
        message = String()
        message.data = "square"
        self.completed_pub.publish(message)
        result.success = True
        result.message = "Square completed."
        return result
    def cancel_draw(self, goal_handle):
        if self.drawing_done is None or self.drawing_done.done():
            return CancelResponse.REJECT

        if goal_handle != self.active_goal:
            return CancelResponse.REJECT

        self.cmd_pub.publish(Twist())
        self.get_logger().warning("Goal cancelled.")
        return CancelResponse.ACCEPT

def main(args=None):
    rclpy.init(args=args)
    node = SquareNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()