import cv2 as cv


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
