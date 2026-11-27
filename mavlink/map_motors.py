from pymavlink import mavutil
import time

master = mavutil.mavlink_connection('/dev/tty.usbmodem1101', baud=115200)
master.wait_heartbeat()

master.mav.request_data_stream_send(
    master.target_system, master.target_component,
    mavutil.mavlink.MAV_DATA_STREAM_ALL, 10, 1)

for n in range(1, 5):
    master.mav.command_long_send(
        master.target_system, master.target_component,
        mavutil.mavlink.MAV_CMD_DO_MOTOR_TEST, 0,
        n, 0, 20, 2, 0, 0, 0)

    peak = [1000] * 4
    start = time.time()
    while time.time() - start < 3:
        msg = master.recv_match(type='SERVO_OUTPUT_RAW', blocking=True, timeout=1)
        if msg:
            vals = [msg.servo1_raw, msg.servo2_raw, msg.servo3_raw, msg.servo4_raw]
            peak = [max(p, v) for p, v in zip(peak, vals)]

    pins = [i + 1 for i, p in enumerate(peak) if p > 1050]
    print(f"test {n} -> output pin(s) {pins}")
    time.sleep(1)
