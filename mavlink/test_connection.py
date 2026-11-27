from pymavlink import mavutil

master = mavutil.mavlink_connection('/dev/tty.usbmodem1101', baud=115200)

print("Waiting for heartbeat...")
master.wait_heartbeat()
print(f"Heartbeat received! System: {master.target_system}, Component: {master.target_component}")

print("\nListening for messages (Ctrl+C to stop)...\n")
while True:
    msg = master.recv_match(blocking=True)
    if msg is None:
        continue
    print(msg.get_type(), ":", msg.to_dict())
