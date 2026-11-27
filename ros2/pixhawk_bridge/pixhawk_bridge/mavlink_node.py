import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray, Float32
from pymavlink import mavutil


class PixhawkBridge(Node):
    def __init__(self):
        super().__init__('pixhawk_bridge')

        self.imu_pub = self.create_publisher(Float64MultiArray, 'pixhawk/imu_raw', 10)
        self.battery_pub = self.create_publisher(Float32, 'pixhawk/battery_voltage', 10)

        self.declare_parameter('port', '/dev/tty.usbmodem1101')
        self.declare_parameter('baud', 115200)
        port = self.get_parameter('port').value
        baud = self.get_parameter('baud').value

        self.get_logger().info(f'Connecting to {port} @ {baud}...')
        self.master = mavutil.mavlink_connection(port, baud=baud)
        self.master.wait_heartbeat()
        self.get_logger().info('Heartbeat received. Connected.')

        self.master.mav.request_data_stream_send(
            self.master.target_system,
            self.master.target_component,
            mavutil.mavlink.MAV_DATA_STREAM_ALL,
            10,
            1
        )
        self.get_logger().info('Requested data streams.')

        self.timer = self.create_timer(0.02, self.poll_mavlink)

    def poll_mavlink(self):
        msg = self.master.recv_match(blocking=False)
        if msg is None:
            return

        msg_type = msg.get_type()

        if msg_type == 'RAW_IMU':
            imu_msg = Float64MultiArray()
            # order: xacc, yacc, zacc, xgyro, ygyro, zgyro
            imu_msg.data = [
                msg.xacc / 1000.0 * 9.81,
                msg.yacc / 1000.0 * 9.81,
                msg.zacc / 1000.0 * 9.81,
                msg.xgyro / 1000.0,
                msg.ygyro / 1000.0,
                msg.zgyro / 1000.0,
            ]
            self.imu_pub.publish(imu_msg)
            self.get_logger().info(f'Published IMU: {imu_msg.data}')

        elif msg_type == 'SYS_STATUS':
            batt_msg = Float32()
            batt_msg.data = msg.voltage_battery / 1000.0
            self.battery_pub.publish(batt_msg)


def main(args=None):
    rclpy.init(args=args)
    node = PixhawkBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
