# DART

Drone autonomy code for Astra Robotics: MAVLink control of a Pixhawk flight
controller, and ArUco marker detection for vision-based hover.

## Layout

| Path | What |
|---|---|
| `mavlink/` | pymavlink scripts, run from a laptop wired to the Pixhawk over USB |
| `ros2/pixhawk_bridge/` | ROS2 Humble package bridging Pixhawk telemetry onto ROS2 topics |
| `aruco/` | ArUco marker detection, built up in stages (step1 to step3) |

## Hardware

- Pixhawk flight controller, ArduPilot firmware, connected to the host over USB
- Raspberry Pi 3 Model A+ as onboard computer, headless over SSH
- USB camera. Lenovo cam works at 640x480 YUYV on the Pi; some cameras only
  stream 1080p MJPG on Linux

## Config

**Serial**

- Port: `/dev/tty.usbmodem1101` (macOS). On Linux / the Pi it is usually
  `/dev/ttyACM0`
- Baud: `115200`
- Find yours: `ls /dev/tty.*` (macOS) or `ls /dev/ttyACM*` (Linux)

**ArUco** (`aruco/aruco_step3.py`)

- Dictionary: `DICT_4X4_50`, `marker_0.png` is marker id 0
- `CAM_INDEX = 0`, `GRID_STEP = 50` px, `DEADBAND = 20` px

**ROS2 node** (`pixhawk_bridge/mavlink_node.py`)

- Parameters: `port`, `baud`
- Publishes `pixhawk/imu_raw` (Float64MultiArray) and
  `pixhawk/battery_voltage` (Float32)
- Polls MAVLink at 50 Hz, requests `MAV_DATA_STREAM_ALL` at 10 Hz

## Setup

ArUco:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r aruco/requirements.txt

On the headless Pi install `opencv-contrib-python-headless` instead.

MAVLink:

    pip install pymavlink
    python mavlink/test_connection.py

ROS2:

    cp -r ros2/pixhawk_bridge ~/ros2_ws/src/
    cd ~/ros2_ws && colcon build --packages-select pixhawk_bridge
    source install/setup.bash
    ros2 run pixhawk_bridge mavlink_node

## Notes

- Virtual environments are gitignored. Do not commit them.
- Props OFF before running `motor_test.py`, `interactive_motor_test.py` or
  `motor_dir_check.py`.
