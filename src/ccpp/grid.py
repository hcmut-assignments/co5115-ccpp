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


def coarse_free(free: np.ndarray) -> np.ndarray:
    """Returns the 2x2 coarse grid, free only if all four cells are free."""
    height, width = free.shape[0] // 2, free.shape[1] // 2
    blocks = free[: height * 2, : width * 2].reshape(height, 2, width, 2)
    return blocks.all(axis=(1, 3))


def stc_start_cells(free: np.ndarray) -> list[tuple[int, int]]:
    """Returns the cells of the largest coarse component, at full resolution."""
    coarse = coarse_free(free)
    cells = largest_component(coarse)
    starts = []
    for i, j in cells:
        for sub_row in (0, 1):
            for sub_col in (0, 1):
                starts.append((2 * i + sub_row, 2 * j + sub_col))
    return starts
