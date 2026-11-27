from pymavlink import mavutil
import time

master = mavutil.mavlink_connection('/dev/tty.usbmodem1101', baud=115200)
master.wait_heartbeat()
print(f"Connected. System: {master.target_system}")

motor_number = 4
throttle_percent = 50
duration_sec = 2

master.mav.command_long_send(
    master.target_system,
    master.target_component,
    mavutil.mavlink.MAV_CMD_DO_MOTOR_TEST,
    0,
    motor_number,
    0,
    throttle_percent,
    duration_sec,
    0, 0, 0
)

print("Command sent. Listening for 3 seconds...")
start = time.time()
while time.time() - start < 3:
    msg = master.recv_match(blocking=True, timeout=1)
    if msg is None:
        continue
    if msg.get_type() in ('COMMAND_ACK', 'STATUSTEXT'):
        print(msg.get_type(), ":", msg.to_dict())
