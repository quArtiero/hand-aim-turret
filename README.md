# hand-aim-turret

EN1 final project. Hand-controlled LEGO SPIKE Prime turret using a webcam: the hand position sets the aim and closing the fist fires.

Status: working prototype. Horizontal aim and firing are connected to the hardware; vertical aim is computed but not used yet.

## Features

- Hand tracking with MediaPipe Hand Landmarker (21 landmarks)
- Aim angles from landmark 9, using the camera field of view
- Exponential moving average to smooth the aim
- Fist detection (4 fingers bent, thumb ignored), only counted when the whole hand is inside the frame
- Single shot per fist (open to closed transition), resets when the hand leaves the frame
- Tutorial mode for young kids (`t` key): show your hand, aim left and right, close your fist. The real shot is blocked during the tutorial
- Laptop drives two SPIKE Prime hubs over USB serial by sending commands to each hub's MicroPython REPL

## Hardware

Two LEGO SPIKE Prime hubs running the official SPIKE 3 firmware, each connected to the laptop with a USB cable.

| Hub | Ports | Function |
|---|---|---|
| Base | B, D | rotate the turret (same gear, same direction), gear ratio 4:1 |
| Shooter | B, D | flywheels |
| Shooter | F | feeder, one revolution per shot |

## Outputs

Updated every frame while a hand is detected:

| Variable | Description | Measured range |
|---|---|---|
| `theta_x_smoothed` | horizontal angle (deg), positive = right | -30 to 30 |
| `theta_y_smoothed` | vertical angle (deg), positive = up | -20 to 20 |
| `shoot` | `True` on the frame the fist closes | bool |
| `fire` | `shoot` outside tutorial mode, triggers the real shot | bool |

The measured range is smaller than the camera FOV (±36, ±22) because the hand leaves the frame before landmark 9 reaches the edge.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
curl -o hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task
```

`FOV` in `main.py` is set to 72 (MacBook camera); change it for other webcams.

## Running

1. Turn on both hubs and connect them with USB. Close the SPIKE app.
2. Check the serial ports with `ls /dev/tty.usbmodem*` and update `base_ser` and `shoot_ser` in `main.py` if they changed.
3. Point the turret straight ahead (this position becomes zero).
4. `python3 main.py`

Keys: `t` starts or ends the tutorial, `q` quits. Always quit with `q` so the turret returns to center.

If the hardware does not respond and the terminal shows no error, the hub probably rejected the command. Open the hub REPL with `screen /dev/tty.usbmodemXXXX 115200`, paste the same command and read the error. Exit `screen` with Ctrl+A, K, Y, otherwise the port stays busy.

## Files

- `main.py`: camera loop, hand tracking, aim, fist detection, hub communication
- `hand_tracking.py`: distance helper
- `tutorial.py`: tutorial stages and drawings
- `test_spike.py`: quick motor test for the base hub
- `assets/`: tutorial icons

## TODO

- Vertical aim motor
- Clamp the turret target to its physical limits
- Tutorial: celebration screen at the end
- Clear error message when a hub is not connected
