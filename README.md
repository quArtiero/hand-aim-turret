# hand-aim-turret

EN1 final project. Hand-controlled turret using a webcam: the hand position sets the aim and closing the fist fires.

Status: in progress. Only the computer vision part is done.

## Features

- Hand tracking with MediaPipe Hand Landmarker (21 landmarks)
- Aim angles from landmark 9, using the camera field of view
- Exponential moving average to smooth the aim
- Fist detection (4 fingers bent, thumb ignored)
- Single shot per fist (open to closed transition), resets when the hand leaves the frame

## Outputs

Updated every frame while a hand is detected:

| Variable | Description | Measured range |
|---|---|---|
| `theta_x_smoothed` | horizontal angle (deg), positive = right | -30 to 30 |
| `theta_y_smoothed` | vertical angle (deg), positive = up | -20 to 20 |
| `shoot` | `True` on the frame the shot fires | bool |

The measured range is smaller than the camera FOV (±36, ±22) because the hand leaves the frame before landmark 9 reaches the edge.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
curl -o hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task
python3 main.py
```

Press `q` to quit. `FOV` in `main.py` is set to 72 (MacBook camera); change it for other webcams.

## TODO

- Choose hardware (LEGO SPIKE Prime or servos)
- Send angles and shot from the laptop to the hardware
- Map angles to motor movement
- Physical build
