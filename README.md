# Turtle Artist · Task 2

The current version draws a square in turtlesim from an action goal and reports the side number and percentage as it draws.

# Current progress(What all I am done with till now)

- **Verified in turtlesim:** `/draw_shape` accepts a square goal with a configurable side length, reports live feedback, and returns `SUCCEEDED` when the square finishes.
- **Stats:** `stats_node.py` tracks distance on `/distance_travelled`. Shape counting and the `/get_stats` service still need an end-to-end test.
- **TF:** `tf_node.py` broadcasts the position and heading of `turtle1` relative to `world`.
- **Cancellation:** The cancel callback is in place but is failing idk why, and it needs to be fixed.

Build the interfaces

Run these commands from the repository folder with ROS 2 Humble and turtlesim installed.

```bash
source /opt/ros/humble/setup.bash
colcon build --packages-select turtle_artist_interfaces
source install/setup.bash
```

Run the square demo

**Terminal 1 · Start turtlesim**

```bash
source /opt/ros/humble/setup.bash
ros2 run turtlesim turtlesim_node
```

**Terminal 2 · Start the action server from the repository folder**

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
python3 perfect_square_node.py
```

**Terminal 3 · Send a goal from the repository folder**

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 action send_goal /draw_shape turtle_artist_interfaces/action/DrawShape \
  '{shape: square, size: 1.0}' --feedback
```

The turtle should draw a square with sides of one turtlesim unit. The goal terminal displays `side_number` and `percent_complete` while it draws.

## Remaining work
(Second Turtle will be added soon)
- Verify cancellation and `/get_stats` in a live run.
- Add triangle drawing, live speed parameters, and pen color controls.
- Broadcast the `turtle2` frame and add a follower that keeps a standoff distance.
- Add the single-command launch file and parameter YAML.
- Run the geometry tests, `rosdep`, `ros2 doctor`, and a bag recording and replay. Add the rqt graph and TF tree captures to the README.
