from pymavlink import mavutil

master = mavutil.mavlink_connection('/dev/tty.usbmodem1101', baud=115200)
master.wait_heartbeat()
print("Connected")

master.mav.param_set_send(
    master.target_system,
    master.target_component,
    b'BRD_SAFETY_DEFLT',
    0,
    mavutil.mavlink.MAV_PARAM_TYPE_REAL32
)

while True:
    msg = master.recv_match(type='PARAM_VALUE', blocking=True, timeout=5)
    if msg is None:
        print("Timed out")
        break
    name = msg.param_id.strip('\x00')
    if name == 'BRD_SAFETY_DEFLT':
        print("Confirmed set:", msg)
        break
