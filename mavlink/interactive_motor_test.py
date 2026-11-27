from pymavlink import mavutil
import time

PORT = '/dev/tty.usbserial-D30K1RS4'
BAUD = 57600

master = mavutil.mavlink_connection(PORT, baud=BAUD)
master.wait_heartbeat()
print(f"Connected. System: {master.target_system}")

while True:
    user_input = input("\nEnter motor number (1-4), or 'q' to quit: ").strip()
    if user_input.lower() == 'q':
        break

    if not user_input.isdigit() or not (1 <= int(user_input) <= 4):
        print("Enter a number 1-4.")
        continue

    motor_number = int(user_input)
    throttle_percent = 10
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

    start = time.time()
    while time.time() - start < 3:
        msg = master.recv_match(blocking=True, timeout=1)
        if msg is None:
            continue
        if msg.get_type() in ('COMMAND_ACK', 'STATUSTEXT'):
            print(msg.get_type(), ":", msg.to_dict())

print("Done.")
