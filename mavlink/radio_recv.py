import serial

ser = serial.Serial('/dev/tty.usbserial-D30K0FW6', baudrate=57600, timeout=1)
print("Receiver ready on D30K0FW6")

while True:
    line = ser.readline()
    if line:
        print(f"Received: {line.decode(errors='replace').strip()}")
