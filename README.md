# hand-aim-turret

🚧 **Work in progress.** Right now this repo only has the computer-vision part. Pedro will update it as we go.

## Where we are

The webcam side works: you move your hand to aim, and closing your fist fires one shot.

- **Aim** follows the base of the middle finger and is turned into angles in degrees, smoothed so it doesn't jitter.
- **Shoot** happens when all 4 fingers (not the thumb) are bent. Holding the fist doesn't keep shooting; you have to open and close again. Taking your hand out of the frame also resets it.

## What the code gives us for the hardware

`main.py` updates these every frame (about 30 times per second) while a hand is on camera:

| Variable | What it is | Range we measured |
|---|---|---|
| `theta_x_smoothed` | left/right angle in degrees, positive = right | about −30° to +30° |
| `theta_y_smoothed` | up/down angle in degrees, positive = up | about −20° to +20° |
| `shoot` | `True` only on the single frame of the shot | `True` / `False` |

The ranges don't reach the full camera field of view (±36° and ±22°) because the hand leaves the image before the tracked point reaches the edge. We can scale them up later if the turret needs more travel.

## What we still need to decide

- **Hardware:** LEGO SPIKE Prime hub (most likely) or servos.
- **Communication:** how the laptop sends the angles and the shot to the hardware.
- **Mapping:** how the angles turn into motor movement (limits, direction, calibration).
- **The shot:** what it actually triggers.
- **The physical build.**

## How to run it on your laptop

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# download the hand model into this folder
curl -o hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task

python3 main.py
```

Press `q` in the video window to quit. On a Mac, allow camera access for the terminal if it asks.

If you're not using a MacBook camera, change `FOV` in `main.py` (it's the camera's horizontal field of view; 72° for the MacBook).

`hand_landmarks.svg` shows the number of each point on the hand.
