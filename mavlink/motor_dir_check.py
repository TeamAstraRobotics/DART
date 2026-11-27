from pymavlink import mavutil
import glob

PORT = glob.glob('/dev/tty.usbmodem*')[0]
master = mavutil.mavlink_connection(PORT, baud=115200)
master.wait_heartbeat()
print("Connected on", PORT)

for n in range(1, 5):
    input(f"\nPress Enter to spin test {n} for 3 seconds (props off, hands clear)...")
    master.mav.command_long_send(master.target_system, master.target_component,
        mavutil.mavlink.MAV_CMD_DO_MOTOR_TEST, 0, n, 0, 15, 3, 0, 0, 0)
    print(f"Test {n} running - note which corner and which direction")
print("\nDone")
