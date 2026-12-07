"""Small grids shared by the tests."""

import numpy as np


def open_room(height, width):
    """Returns a fully free grid."""
    return np.ones((height, width), dtype=bool)


def room_with_wall():
    """Returns an 8x8 room with a horizontal wall that leaves both ends open."""
    free = open_room(8, 8)
    free[3, 1:7] = False
    return free
