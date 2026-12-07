import serial
import time

# bse motors spin same direction
ser = serial.Serial(
    "/dev/tty.usbmodem2042318942521", 115200
)  # open serial port that the hub is connected to this one is the base
ser.write(b"\x03")  # send Ctrl-C to stop any running program on the hub
time.sleep(0.5)
ser.write(b"from hub import port\r")
ser.write(b"import motor\r")
ser.write(
    b"motor.run_for_degrees(port.B, 360, 200);motor.run_for_degrees(port.D, 360, 200)\r"
)
time.sleep(2)
ser.close()
