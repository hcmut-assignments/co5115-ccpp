"""Occupancy grid helpers: loading, cropping, resampling and connectivity.

A grid is a boolean numpy array where True marks a free cell. A cell is a
(row, column) tuple.
"""

import collections

import numpy as np

DIRECTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1))


def load_movingai(path: str) -> np.ndarray:
    """Reads a MovingAI .map file.

    Args:
      path: Path of the map file.

    Returns:
      A boolean grid, True for the free cells ('.', 'G' and 'S').
    """
    with open(path, encoding='utf-8') as file:
        lines = file.read().splitlines()
    height = int(lines[1].split()[1])
    width = int(lines[2].split()[1])
    rows = lines[4 : 4 + height]
    return np.array(
        [[char in '.GS' for char in row[:width]] for row in rows], dtype=bool
    )


def crop(free: np.ndarray, top: int, left: int, size: int) -> np.ndarray:
    """Returns a copy of the size x size window at (top, left)."""
    return free[top : top + size, left : left + size].copy()


def downsample(free: np.ndarray, factor: int) -> np.ndarray:
    """Shrinks the grid by an integer factor.

    A coarse cell is free when at least half of its block is free.

    Args:
      free: The grid.
      factor: The block side length.

    Returns:
      The coarse grid.
    """
    if factor == 1:
        return free.copy()
    height = free.shape[0] // factor * factor
    width = free.shape[1] // factor * factor
    blocks = free[:height, :width].reshape(
        height // factor, factor, width // factor, factor
    )
    return blocks.mean(axis=(1, 3)) >= 0.5


def neighbors(free: np.ndarray, cell: tuple[int, int]):
    """Yields the free 4-neighbors of a cell."""
    row, col = cell
    for d_row, d_col in DIRECTIONS:
        next_row, next_col = row + d_row, col + d_col
        if (
            0 <= next_row < free.shape[0]
            and 0 <= next_col < free.shape[1]
            and free[next_row, next_col]
        ):
            yield (next_row, next_col)


def component(free: np.ndarray, start: tuple[int, int]) -> set[tuple[int, int]]:
    """Returns the set of cells connected to start."""
    seen = {start}
    queue = collections.deque([start])
    while queue:
        current = queue.popleft()
        for neighbor in neighbors(free, current):
            if neighbor not in seen:
                seen.add(neighbor)
                queue.append(neighbor)
    return seen


def largest_component(free: np.ndarray) -> set[tuple[int, int]]:
    """Returns the largest set of connected free cells."""
    remaining = set(zip(*np.nonzero(free)))
    best = set()
    while remaining:
        cells = component(free, next(iter(remaining)))
        remaining -= cells
        if len(cells) > len(best):
            best = cells
    return best
