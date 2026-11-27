import glob, time
from pymavlink import mavutil

port = glob.glob('/dev/tty.usbmodem*')[0]
m = mavutil.mavlink_connection(port, baud=115200)
m.wait_heartbeat()
m.mav.param_set_send(m.target_system, m.target_component,
                     b'DISARM_DELAY', 0, mavutil.mavlink.MAV_PARAM_TYPE_REAL32)
time.sleep(1)
m.mav.param_request_read_send(m.target_system, m.target_component, b'DISARM_DELAY', -1)
r = m.recv_match(type='PARAM_VALUE', blocking=True, timeout=5)
print(r.param_id, r.param_value if r else 'no reply')
