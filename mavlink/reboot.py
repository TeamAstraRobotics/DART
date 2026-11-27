from pymavlink import mavutil

master = mavutil.mavlink_connection('/dev/tty.usbmodem1101', baud=115200)
master.wait_heartbeat()
print("Connected, sending reboot command...")

master.mav.command_long_send(
    master.target_system,
    master.target_component,
    mavutil.mavlink.MAV_CMD_PREFLIGHT_REBOOT_SHUTDOWN,
    0,
    1, 0, 0, 0, 0, 0, 0  # param1=1: reboot autopilot
)
print("Reboot command sent.")
