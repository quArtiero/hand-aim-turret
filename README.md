# hand-aim-turret

> 🚧 **Ongoing project.** For now this repo only has the computer-vision code. It will be updated as the project moves forward.

EN1 Final Project (Tufts). The idea is to aim a turret with your hand through a webcam: move your hand to aim, close your fist to shoot.

## What works so far

- Live webcam feed, mirrored (OpenCV).
- Hand tracking with the 21 landmarks drawn on screen (MediaPipe Hand Landmarker, Tasks API).
- **Aim:** the base of the middle finger (landmark 9) is mapped to horizontal and vertical angles using the camera's field of view, then smoothed with an exponential moving average to remove jitter.
- **Shoot:** the hand counts as closed when all 4 fingers (thumb excluded) are bent. One shot fires only on the open → closed transition, not on every frame.

Each frame, `main.py` produces:

| Variable | Meaning |
|---|---|
| `theta_x_smoothed` | horizontal angle in degrees (positive = right) |
| `theta_y_smoothed` | vertical angle in degrees (positive = up) |
| `shoot` | `True` only on the frame the shot happens |

## Next steps

- Connect the aim and the shot to the hardware (most likely a LEGO SPIKE Prime hub, possibly servos).
- Build the physical setup.

## How to run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# download the hand landmark model into this folder
curl -o hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task

python3 main.py
```

Press `q` in the video window to quit.

`FOV` in `main.py` is the horizontal field of view of the camera (72° for a MacBook camera). Change it if you use a different webcam.

`hand_landmarks.svg` shows the number of each hand landmark.
