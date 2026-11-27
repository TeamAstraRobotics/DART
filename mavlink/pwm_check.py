from pymavlink import mavutil
import time

master = mavutil.mavlink_connection('/dev/tty.usbmodem1101', baud=115200)
master.wait_heartbeat()

master.mav.request_data_stream_send(
    master.target_system, master.target_component,
    mavutil.mavlink.MAV_DATA_STREAM_ALL, 10, 1)

master.mav.command_long_send(
    master.target_system, master.target_component,
    mavutil.mavlink.MAV_CMD_DO_MOTOR_TEST, 0,
    3, 0, 20, 3, 0, 0, 0)   # motor 3, 20% throttle, 3 seconds

start = time.time()
while time.time() - start < 4:
    msg = master.recv_match(type='SERVO_OUTPUT_RAW', blocking=True, timeout=1)
    if msg:
        print(msg.servo1_raw, msg.servo2_raw, msg.servo3_raw, msg.servo4_raw)
