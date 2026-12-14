import cv2 as cv
import mediapipe as mp
import time
import math
from hand_tracking import calculate_distance
from tutorial import Tutorial

# +++OPENCV+++
video = cv.VideoCapture(0)
video_opened = video.isOpened()

# +++MEDIAPIPE+++
path = "hand_landmarker.task"

# +++FOV+++
# FOV camera this is used later in the project,
# i calculated the fov of my macbook camera to be 72, if we use a webcam we just change the FOV
FOV = 72
half_FOV_rad = math.radians(FOV / 2)

# the ratio of the image eg 16:9 can change also so we need to calculate it
image_width = video.get(cv.CAP_PROP_FRAME_WIDTH)
image_height = video.get(cv.CAP_PROP_FRAME_HEIGHT)
tan_vertical = math.tan(half_FOV_rad) * image_height / image_width
FOV_vertical = 2 * math.degrees(math.atan(tan_vertical))

# dont worry about this, this makes sense in line 94-95 we need an initial value to iterate from
theta_x_smoothed = 0
theta_y_smoothed = 0
ALPHA = 0.35  # alpha is how much we want to reduce noise, the smaller alpha the smoother it is but too much makes it so the movememnt is super delayed too big = no change

# +++++FINGERPAIRS+++++
# this is the points in the hand detection we use to determine if the hand is closed or not
pairs = [
    (8, 6),
    (12, 10),
    (16, 14),
    (20, 18),
]  # these are finger tip and finger joint pairs
was_closed = False  # this is used to determine if the hand was closed in the previous frame, so that we dont full auto, check lines 115-120

# defines the options for the hand landmarker model, including the path to the model and the running mode
options = mp.tasks.vision.HandLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(model_asset_path=path),
    running_mode=mp.tasks.vision.RunningMode.VIDEO,  # sets the running mode to video, which means the model will process video frames in real-time
    num_hands=1,  # sets the maximum number of hands to detect to 1 this is all we need for our project
)

hand_landmarker = mp.tasks.vision.HandLandmarker.create_from_options(
    options
)  # creates the hand landmarker model using the options defined above

# this is the state variable, it has standard and tutorial
gamemode = "standard"

# tutorial class (see tutorial.py)
kids_tutorial = Tutorial()

# spike prime
import serial

USE_HUBS = True  # change this to True if connected to spike prime hubs
last_order = 0
MIN_STEP = 0  # minimum degreees change to move motors, this avoid overloading them
# it lowkey works fine with 0 but I might find better humbers with different builds
REDUCTION = 4  # Base gear ratio basically


# base stuff
if USE_HUBS:
    base_ser = "/dev/tty.usbmodem2042318942521"
    base_hub = serial.Serial(
        base_ser, 115200
    )  # open serial port that the hub is connected to this one is the base
    time.sleep(2)
    base_hub.write(b"\x03")  # send Ctrl-C to stop any running program on the hub
    base_hub.write(b"from hub import port\r")
    base_hub.write(b"import motor\r")
    base_hub.write(
        b"motor.reset_relative_position(port.B, 0); motor.reset_relative_position(port.D, 0)\r"
    )
    print("Base connected")

    # shooting part
    shoot_ser = "/dev/tty.usbmodem3387346E31321"
    shoot_hub = serial.Serial(shoot_ser, 115200)  # opens serial port for shooting hub
    time.sleep(2)

    shoot_hub.write(b"\x03")
    time.sleep(0.5)
    shoot_hub.write(b"from hub import port\r")
    shoot_hub.write(b"import time\r")
    shoot_hub.write(b"import motor\r")
    shoot_hub.write(b"import motor_pair\r")
    shoot_hub.write(b"motor_pair.pair(motor_pair.PAIR_1, port.B, port.D)\r")
    print("Turret connected")

# reload functionality so we dont overfeed the hub (needs to be over 2s)
RELOAD_TIME = 4
last_shot = time.time()

while video_opened:
    elapsed_time = (
        time.time()
    )  # gets the current time in seconds since the epoch (January 1, 1970)
    elapsed_time = int(
        elapsed_time * 1000
    )  # converts the time to an integer, and multiplies it by 1000 to convert it to milliseconds, which is the unit of time used by mediapipe

    read, frame = video.read()
    stop = cv.waitKey(
        1
    )  # defines 1 millisecond as wait time between frames, returns the number code of the key pressed

    if (
        stop == ord("q") or not read
    ):  # Stop when 'q' is pressed (ord gives the number code for q) or if no frame is read
        video.release()  # Frees the camera for other programs to use
        cv.destroyAllWindows()  # Closes the window
        hand_landmarker.close()  # Closes the hand landmarker model, this is important to free the memory used by the model
        if USE_HUBS:
            base_hub.write(
                b"motor.run_to_relative_position(port.B, 0, 500);motor.run_to_relative_position(port.D,0,500)\r"
            )
            time.sleep(1)
            base_hub.close()
            shoot_hub.close()
        break
    elif stop == ord("t") and gamemode != "tutorial":
        gamemode = "tutorial"
        kids_tutorial.start()
        print("Tutorial started")

    elif stop == ord("t") and gamemode == "tutorial":
        gamemode = "standard"
        kids_tutorial.reset()
        print("Tutorial ended")

    frame = cv.flip(frame, 1)  # Flips the frame horizontally (mirror effect)
    frame_rgb = cv.cvtColor(
        frame, cv.COLOR_BGR2RGB
    )  # Opencv uses Blue green red clor code, while media pipe works with RGB, therefor we need to convert the color code of the video frames from BGR to RGB

    mediapipe_frame = mp.Image(
        image_format=mp.ImageFormat.SRGB, data=frame_rgb
    )  # OpenCV has its own way of presenting the frames data, in a numpy matrix, but mediapipe does not understand that, so we need to convert the frame to a mediapipe image format, which is done by creating a mediapipe image object and passing the frame data and the color format as arguments

    detected_hand = hand_landmarker.detect_for_video(
        image=mediapipe_frame, timestamp_ms=elapsed_time
    )  # detects the hand in the frame, it needs time as an argument because the model needs to know the time between frames to work properly, it uses this time to calculate the speed of the hand movement and to predict the position of the hand in the next frame

    if gamemode == "tutorial":
        kids_tutorial.stage_1(
            detected_hand.hand_landmarks
        )  # checks if the user has completed stage 1 of the tutorial

    if detected_hand.hand_landmarks:  # checks if the model detected a hand in the frame
        height, width, _ = frame.shape  # gets the height and width of the frame

        for point in detected_hand.hand_landmarks[
            0
        ]:  # loops through the list of hand landmarks, which is a list of 21 points, each point is a landmark on the hand(CHECK LANDMARKS SVG)
            x, y = int(point.x * width), int(
                point.y * height
            )  # calculates the xy coordinate of point in pixels, by multiplying the normalized x coordinate (between 0 and 1) by the width of the frame
            if point == detected_hand.hand_landmarks[0][9]:
                cv.circle(
                    frame, (x, y), 8, (0, 0, 255), -1
                )  # draws red dot on the bottom middle finger
            else:
                cv.circle(
                    frame, (x, y), 8, (0, 255, 0), -1
                )  # draws a green dot on the point, the dot has a radius of 8 pixels and is filled with color (the -1 argument means that the dot is filled with color)

        # now for the aim, we need one things, a good point to act as the aim, one that moves almost like the center of the hand , and that when the hand closes doesnt move much so that the aim is nto messe up at that point
        # I decided to use the bottom of the midlle finger, point 9
        aim_point = detected_hand.hand_landmarks[0][9]
        # we need to calculate how much that point is moving away from the center, let it be dx and dy
        dx = (
            aim_point.x - 0.5
        )  # calculates the difference between the x coordinate of the point and the center of the frame
        dy = (
            aim_point.y - 0.5
        )  # calculates the difference between the y coordinate of the point and the center of the frame
        # now for our project we need angles not distance i calculated those in the beginning of the code
        # lets use theta_x and theta_y for the change in angle
        theta_x = dx * FOV
        theta_y = (
            -dy * FOV_vertical
        )  # this is negative because the y axis is inverted, the top is considered y=0

        # now, we need to reduce noise, the hand even when stopped is kindof moving so we need to use a filter that, in thsi case use a low pass filter
        # a low pass filter is a filter that alows low frequency signal to pass and blocks high frequency signal, in our case the low frequency signal is the movement of the hand
        theta_x_smoothed = ALPHA * theta_x + (1 - ALPHA) * theta_x_smoothed
        theta_y_smoothed = ALPHA * theta_y + (1 - ALPHA) * theta_y_smoothed

        target = -int(REDUCTION * (theta_x_smoothed))
        if abs(target - last_order) >= MIN_STEP:
            if USE_HUBS:
                base_hub.write(
                    f"motor.run_to_relative_position(port.B, {target}, 500);motor.run_to_relative_position(port.D, {target}, 500)\r".encode()
                )
                base_hub.reset_input_buffer()  # clear the buffer to avoid overflow, this is important because if the buffer is full the hub will stop responding and the motors will stop moving
            last_order = target

        if gamemode == "tutorial":
            kids_tutorial.stage_2(
                theta_x_smoothed
            )  # checks if the user has completed stage 2 of the tutorial

        # now for the shooting part, this happen when the hand is closed, therefore when the tip of the finger, is below the middle of the finger
        # anoter way of saying that is when the distance from the tip of the finger to the wrist it smaller than the distance from the middle of the finger to the wrist
        wrist = detected_hand.hand_landmarks[0][0]
        fingers_closed = 0
        hand_closed = False
        shoot = False

        for tip, joint in pairs:
            tip = detected_hand.hand_landmarks[0][tip]
            joint = detected_hand.hand_landmarks[0][joint]
            distance_tip_wrist = calculate_distance(tip, wrist)
            distance_middle_wrist = calculate_distance(joint, wrist)

            if distance_tip_wrist < distance_middle_wrist:
                fingers_closed += 1

        hand_inside = True
        for point in detected_hand.hand_landmarks[0]:
            if point.x < 0 or point.x > 1 or point.y < 0 or point.y > 1:
                hand_inside = False

        if fingers_closed == 4 and hand_inside:  # only shoot if all fingers closed
            hand_closed = True

        if hand_closed and not was_closed:  # if u had an open hand and closed, shoot
            was_closed = True
            shoot = True

        elif (
            not hand_closed and was_closed
        ):  # if u have open hand and u shot, u can shoot again
            was_closed = False

        fire = (
            shoot and gamemode == "standard" and time.time() - last_shot > RELOAD_TIME
        )  # only shoot if in standard mode and reloaded
        if fire:
            print(fire)
            if USE_HUBS:
                shoot_hub.write(
                    b"motor_pair.move_tank(motor_pair.PAIR_1, 1050, 1050); time.sleep_ms(1000); motor.run_for_degrees(port.F, 180, 1050);time.sleep_ms(600);motor.run_for_degrees(port.F, -180, 1050);time.sleep_ms(1000);motor_pair.stop(motor_pair.PAIR_1) \r"
                )
                shoot_hub.reset_input_buffer()
            last_shot = time.time()

        if gamemode == "tutorial":
            if kids_tutorial.stage_3(shoot):
                gamemode = "standard"
                print("Tutorial ended")

    else:  # thsi is for the big uif statement, if u take ur hand out of frame while closed it still counts as a reload
        was_closed = False

    if gamemode == "tutorial":
        kids_tutorial.draw(frame)
    cv.imshow("video frame", frame)  # shows the video regular frame in a window
