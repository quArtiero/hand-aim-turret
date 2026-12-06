import cv2 as cv
import time

AIM_LIMIT = 15  # degrees, this is the limit of how much the user needs to move the hand to complete the stage 2 of tutorials


class Tutorial:
    def __init__(self):
        self.reset()

    def start(self):
        self.reset()
        self.stage = 1

    def reset(self):
        self.stage = 0
        self.moved_right = False
        self.moved_left = False
        self.time_see_hand = None

    def stage_1(self, hand_shown):
        if hand_shown:
            if self.time_see_hand is None:
                self.time_see_hand = (
                    time.time()
                )  # sets the time when the hand was first detected
            if (
                time.time() - self.time_see_hand > 1.5
            ):  # if the hand has been detected for more than 1.5 seconds, we can start the tutorial
                if self.stage == 1:
                    print("Stage 1: OK")
                    self.stage = 2
        else:
            self.time_see_hand = None

    def stage_2(self, angle_x):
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
