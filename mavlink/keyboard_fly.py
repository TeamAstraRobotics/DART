import curses
import glob
import sys
import time
from pymavlink import mavutil

# ---- settings (edit these) ----
STEP_RP = 100        # roll/pitch stick offset in microseconds (about 6 degrees of tilt)
STEP_YAW = 150       # yaw stick offset
HOLD = 0.5           # seconds a roll/pitch/yaw keypress keeps its deflection
STEP_THR = 10        # throttle change per r/f press, in microseconds
STEP_INTERVAL = 0.25 # minimum seconds between throttle steps (limits key-repeat when held)
THR_MIN = 1000       # throttle when disarmed / after c
THR_LIMIT = 1600     # throttle will not go above this - raise it slowly
RATE = 20            # RC override messages per second
# --------------------------------

link = sys.argv[1] if len(sys.argv) > 1 else 'usb'
if link == 'radio':
    ports, baud = glob.glob('/dev/tty.usbserial*'), 57600
else:
    ports, baud = glob.glob('/dev/tty.usbmodem*'), 115200
if not ports:
    raise SystemExit(f"No {link} device found")
PORT = ports[0]

master = mavutil.mavlink_connection(PORT, baud=baud)
print(f"Waiting for heartbeat on {PORT} ...")
master.wait_heartbeat()
master.mav.request_data_stream_send(
    master.target_system, master.target_component,
    mavutil.mavlink.MAV_DATA_STREAM_EXTENDED_STATUS, 2, 1)


def send_arm():
    master.mav.command_long_send(
        master.target_system, master.target_component,
        mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM, 0, 1, 0, 0, 0, 0, 0, 0)


def disarm(force=False):
    master.mav.command_long_send(
        master.target_system, master.target_component,
        mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM, 0,
        0, 21196 if force else 0, 0, 0, 0, 0, 0)


def send_sticks(roll, pitch, thr, yaw):
    master.mav.rc_channels_override_send(
        master.target_system, master.target_component,
        roll, pitch, thr, yaw, 65535, 65535, 65535, 65535)


def held(last, key, now):
    return 1 if now - last.get(key, 0) < HOLD else 0


def run(scr):
    curses.curs_set(0)
    scr.nodelay(True)
    last = {}
    volt = None
    note = ''
    next_hb = 0
    arm_send_at = None
    thr_base = THR_MIN
    last_step = 0
    try:
        while True:
            now = time.time()

            # 1. read anything the Pixhawk sent
            while True:
                m = master.recv_match(blocking=False)
                if m is None:
                    break
                t = m.get_type()
                if t == 'SYS_STATUS':
                    volt = m.voltage_battery / 1000.0
                elif t == 'STATUSTEXT':
                    note = m.text

            # 2. read keypresses
            while True:
                k = scr.getch()
                if k == -1:
                    break
                c = chr(k).lower() if 0 <= k < 256 else ''
                if c == ' ':
                    disarm(force=True)
                    thr_base = THR_MIN
                    note = 'EMERGENCY DISARM sent'
                elif c == 'z':
                    master.set_mode('STABILIZE')
                    thr_base = THR_MIN
                    arm_send_at = now + 0.4
                    note = 'arming (STABILIZE, throttle minimum)...'
                elif c == 'x':
                    disarm()
                    thr_base = THR_MIN
                    note = 'disarm sent'
                elif c == 'l':
                    master.set_mode('LAND')
                    note = 'LAND mode'
                elif c == 'p':
                    return
                elif c == 'c':
                    thr_base = THR_MIN
                    note = 'throttle to minimum'
                elif c in ('r', 'f'):
                    if master.motors_armed() and now - last_step >= STEP_INTERVAL:
                        thr_base += STEP_THR if c == 'r' else -STEP_THR
                        thr_base = max(THR_MIN, min(THR_LIMIT, thr_base))
                        last_step = now
                        note = f'throttle {thr_base}' + (' (limit)' if thr_base == THR_LIMIT else '')
                elif c and c in 'wasdqe':
                    last[c] = now

            # throttle never stays raised while disarmed
            if not master.motors_armed() and arm_send_at is None:
                thr_base = THR_MIN

            # 3. keys -> sticks (roll/pitch/yaw return to centre when keys are released)
            roll = 1500 + STEP_RP * (held(last, 'd', now) - held(last, 'a', now))
            pitch = 1500 + STEP_RP * (held(last, 's', now) - held(last, 'w', now))
            yaw = 1500 + STEP_YAW * (held(last, 'e', now) - held(last, 'q', now))
            thr = thr_base
            if arm_send_at is not None and now >= arm_send_at:
                send_arm()
                arm_send_at = None
            send_sticks(roll, pitch, thr, yaw)

            # 4. heartbeat so the Pixhawk knows a ground station is alive
            if now >= next_hb:
                master.mav.heartbeat_send(
                    mavutil.mavlink.MAV_TYPE_GCS,
                    mavutil.mavlink.MAV_AUTOPILOT_INVALID, 0, 0, 0)
                next_hb = now + 1

            # 5. screen
            scr.erase()
            lines = [
                f"link {PORT} @ {baud}",
                f"mode {master.flightmode}   armed {master.motors_armed()}   battery {volt} V",
                f"THROTTLE {thr} (limit {THR_LIMIT})   roll {roll}  pitch {pitch}  yaw {yaw}",
                f"msg: {note}",
                "",
                "z arm   x disarm   SPACE EMERGENCY STOP   l land   c throttle to min   p quit",
                "r/f throttle up/down by step   w/s pitch fwd/back   a/d roll   q/e yaw",
            ]
            for i, line in enumerate(lines):
                try:
                    scr.addstr(i, 0, line)
                except curses.error:
                    pass
            scr.refresh()
            time.sleep(1 / RATE)
    finally:
        # on any exit: if still armed, land; then hand the sticks back
        try:
            if master.motors_armed():
                master.set_mode('LAND')
            master.mav.rc_channels_override_send(
                master.target_system, master.target_component, 0, 0, 0, 0, 0, 0, 0, 0)
        except Exception:
            pass


curses.wrapper(run)
print("Exited. If the drone was armed it was put in LAND mode.")
