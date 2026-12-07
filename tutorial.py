import cv2 as cv
import time

AIM_LIMIT = 15  # degrees, this is the limit of how much the user needs to move the hand to complete the stage 2 of tutorials
HAND_TIMER = 1.5

# Constants for the progress bar
BAR_LEFT = 1 / 6
BAR_RIGHT = 5 / 6
BAR_TOP = 11 / 14
BAR_BOTTOM = 6 / 7

# Constants for the arrows
RIGHT_START = 2 / 3
RIGHT_END = 4 / 5
LEFT_START = 1 / 3
LEFT_END = 1 / 5

# HAND size
IMAGE_WIDTH = 500
IMAGE_HEIGHT = 500

# HAND offset
OPEN_HAND_OFFSET_X = 16 / 640 * IMAGE_WIDTH
OPEN_HAND_OFFSET_Y = 12 / 640 * IMAGE_HEIGHT

ANIMATION_INTERVAL = 0.8  # seconds, this is the interval of how much time the hand image will be shown in the tutorial, it will be used to animate the hand image in stage 3


class Tutorial:
    def __init__(self):
        self.reset()

        self.open_hand_img = cv.imread("assets/open_hand.png", cv.IMREAD_UNCHANGED)
        self.open_hand_img = cv.resize(self.open_hand_img, (IMAGE_WIDTH, IMAGE_HEIGHT))

        self.closed_hand_img = cv.imread("assets/closed_hand.png", cv.IMREAD_UNCHANGED)
        self.closed_hand_img = cv.resize(
            self.closed_hand_img, (IMAGE_WIDTH, IMAGE_HEIGHT)
        )

    def start(self):
        self.reset()
        self.stage = 1

    def reset(self):
        self.stage = 0
        self.moved_right = False
        self.moved_left = False
        self.time_see_hand = None
        self.progress = 0
        self.current_angle_x = 0

    def stage_1(self, hand_shown):
        if hand_shown:
            if self.time_see_hand is None:
                self.time_see_hand = (
                    time.time()
                )  # sets the time when the hand was first detected

            if (
                time.time() - self.time_see_hand > HAND_TIMER
            ):  # if the hand has been detected for more than 1.5 seconds, we can start the tutorial
                if self.stage == 1:
                    print("Stage 1: OK")
                    self.stage = 2
        else:
            self.time_see_hand = None

    def stage_2(self, angle_x):
        self.current_angle_x = angle_x  # store the current angle for drawing purposes
        if self.stage == 2:
            if angle_x > AIM_LIMIT:
                self.moved_right = True
            if angle_x < -AIM_LIMIT:
                self.moved_left = True
            if self.moved_right and self.moved_left:
                print("Stage 2: OK")
                self.stage = 3

    def stage_3(self, shot):
        if self.stage == 3 and shot:
            print("Stage 3: OK")
            self.reset()  # resets the tutorial after completing stage 3
            return True  # returns True to indicate that the tutorial has been completed
        else:
            return False

    def draw(self, img):
        height, width, _ = img.shape  # gets the height and width of the frame

        draw_rectangle(img, (255, 0, 0), 5)
        if self.stage == 1:
            self.draw_icon(
                img, self.open_hand_img, OPEN_HAND_OFFSET_X, OPEN_HAND_OFFSET_Y
            )

            if self.time_see_hand is not None:
                self.progress = (
                    time.time() - self.time_see_hand
                ) / HAND_TIMER  # calculates the progress percentage based on the elapsed time
            else:
                self.progress = 0

            # progress bar
            cv.rectangle(
                img,
                (int(width * BAR_LEFT), int(height * BAR_TOP)),
                (
                    int(width * (BAR_LEFT + (BAR_RIGHT - BAR_LEFT) * self.progress)),
                    int(height * BAR_BOTTOM),
                ),
                (0, 255, 0),
                -1,
            )

            # progress bar border
            cv.rectangle(
                img,
                (int(width * BAR_LEFT), int(height * BAR_TOP)),
                (int(width * BAR_RIGHT), int(height * BAR_BOTTOM)),
                (0, 0, 0),
                5,
            )

        elif self.stage == 2:
            cv.arrowedLine(
                img,
                (int(width * RIGHT_START), int(height / 2)),
                (int(width * RIGHT_END), int(height / 2)),
                (0, 0, 0),
                15,
            )
            cv.arrowedLine(
                img,
                (int(width * LEFT_START), int(height / 2)),
                (int(width * LEFT_END), int(height / 2)),
                (0, 0, 0),
                15,
            )

            if self.current_angle_x > 0:
                progress_right = min(
                    self.current_angle_x / AIM_LIMIT, 1
                )  # ensures that the progress does not exceed 1
            else:
                progress_right = 0

            if self.current_angle_x < 0:
                progress_left = min(
                    -self.current_angle_x / AIM_LIMIT, 1
                )  # ensures that the progress does not exceed 1
            else:
                progress_left = 0

            if self.moved_right:
                progress_right = 1
            if self.moved_left:
                progress_left = 1

            cv.arrowedLine(
                img,
                (int(width * RIGHT_START), int(height / 2)),
                (
                    int(
                        width
                        * (RIGHT_START + (RIGHT_END - RIGHT_START) * progress_right)
                    ),
                    int(height / 2),
                ),
                (0, 255, 0),
                15,
            )

            cv.arrowedLine(
                img,
                (int(width * LEFT_START), int(height / 2)),
                (
                    int(width * (LEFT_START + (LEFT_END - LEFT_START) * progress_left)),
                    int(height / 2),
                ),
                (0, 255, 0),
                15,
            )
        elif self.stage == 3:
            if int(time.time() / ANIMATION_INTERVAL) % 2 == 0:
                self.draw_icon(
                    img, self.open_hand_img, OPEN_HAND_OFFSET_X, OPEN_HAND_OFFSET_Y
                )
            else:
                self.draw_icon(img, self.closed_hand_img, 0, 0)

    def draw_icon(self, img, hand_img, offset_x, offset_y):
        # Icon position
        height, width, _ = img.shape
        icon_x = width // 2
        icon_y = int(1 / 4 * height)

        # white circle behind hand image
        cv.circle(
            img,
            (icon_x, icon_y),
            2 * IMAGE_WIDTH // 5,
            (255, 255, 255),
            -1,
        )

        # positions for the images to be in center of screen
        x_beginning = int((icon_x - IMAGE_WIDTH // 2) - offset_x)
        x_end = x_beginning + IMAGE_WIDTH
        y_beginning = int((icon_y - IMAGE_HEIGHT // 2) - offset_y)
        y_end = y_beginning + IMAGE_HEIGHT

        alpha = (
            hand_img[:, :, 3:4] / 255.0
        )  # calculates the alpha channel of the  hand image, which is used for blending the hand image with the background
        background = img[
            y_beginning:y_end, x_beginning:x_end
        ]  # gets the background of the frame where the hand image will be placed
        hand_colors = hand_img[
            :, :, :3
        ]  # gets the color channels of the  hand image, which will be blended with the background

        img[y_beginning:y_end, x_beginning:x_end] = (
            alpha * hand_colors + (1 - alpha) * background
        )  # blends the  hand image with the background using the alpha channel, and places the result back into the original frame


def draw_rectangle(img, color, thickness):
    """
    Draws a rectangle on the given image.

    Parameters:
        img (numpy.ndarray): The image on which to draw the rectangle.
        color (tuple): The color of the rectangle in BGR format.
        thickness (int): The thickness of the rectangle border.
    """
    height, width = img.shape[:2]  # ignore z
    top_left = (0, 0)
    bottom_right = (width - 1, height - 1)
    cv.rectangle(img, top_left, bottom_right, color, thickness)
