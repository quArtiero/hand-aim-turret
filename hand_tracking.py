import math


# Functions
def calculate_distance(a, b):  # calculates distance between two mediapipe points
    return math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2)
