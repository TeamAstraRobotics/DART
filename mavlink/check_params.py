from pymavlink import mavutil

master = mavutil.mavlink_connection('/dev/tty.usbmodem1101', baud=115200)
master.wait_heartbeat()
print("Heartbeat OK, requesting full parameter list...")

master.mav.param_request_list_send(
    master.target_system,
    master.target_component
)

found = {}
while True:
    msg = master.recv_match(type='PARAM_VALUE', blocking=True, timeout=5)
    if msg is None:
        break
    name = msg.param_id.strip('\x00') if isinstance(msg.param_id, str) else msg.param_id
    if 'SAFETY' in name or 'ARMING' in name:
        found[name] = msg.param_value

print("\n--- Matches ---")
for k, v in found.items():
    print(k, "=", v)
