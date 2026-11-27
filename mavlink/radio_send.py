import serial
import time

ser = serial.Serial('/dev/tty.usbserial-D30K1RS4', baudrate=57600, timeout=1)
print("Sender ready on D30K1RS4")

counter = 0
while True:
    msg = f"hello {counter}\n"
    ser.write(msg.encode())
    print(f"Sent: {msg.strip()}")
    counter += 1
    time.sleep(1)
