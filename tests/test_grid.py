"""Tests of the grid helpers."""

import numpy as np

from ccpp import grid

MAP_PATH = 'data/maps/8room_000.map'


def _grid(rows: list[str]) -> np.ndarray:
    return np.array([[char == '.' for char in row] for row in rows])


def test_load_movingai_matches_header_and_has_free_cells():
    with open(MAP_PATH, encoding='utf-8') as file:
        lines = file.read().splitlines()
    height = int(lines[1].split()[1])
    width = int(lines[2].split()[1])
    free = grid.load_movingai(MAP_PATH)
    assert free.shape == (height, width)
    assert free.dtype == bool
    assert 0 < free.sum() < free.size


def test_crop_returns_independent_window():
    free = np.ones((4, 4), dtype=bool)
    window = grid.crop(free, 1, 1, 2)
    assert window.shape == (2, 2)
    window[:] = False
    assert free.all()


def test_downsample_keeps_blocks_at_least_half_free():
    free = _grid(['..#.', '..#.', '#...', '##..'])
    coarse = grid.downsample(free, 2)
    # Top-right has exactly half free (kept); bottom-left has a quarter (cut).
    assert coarse.tolist() == [[True, True], [False, True]]


def test_neighbors_skip_walls_and_borders():
    free = _grid(['.#.', '...'])
    assert set(grid.neighbors(free, (0, 0))) == {(1, 0)}
    assert set(grid.neighbors(free, (1, 1))) == {(1, 0), (1, 2)}


def test_component_and_largest_component_split_regions():
    free = _grid(['..#.', '..#.', '###.'])
    assert grid.component(free, (0, 0)) == {(0, 0), (0, 1), (1, 0), (1, 1)}
    assert grid.component(free, (0, 3)) == {(0, 3), (1, 3), (2, 3)}
    assert grid.largest_component(free) == {(0, 0), (0, 1), (1, 0), (1, 1)}


def test_coarse_free_needs_all_four_cells_free():
    free = _grid(['....', '..#.', '....', '....', '.##.'])
    # The odd last row is dropped; the block with a wall is not free.
    assert grid.coarse_free(free).tolist() == [[True, False], [True, True]]


def test_stc_start_cells_come_from_largest_coarse_component():
    free = _grid(['..#...', '..#...', '..#...', '..#...'])
    coarse = grid.coarse_free(free)
    assert coarse.tolist() == [[True, False, True], [True, False, True]]
    starts = grid.stc_start_cells(free)
    assert len(starts) == 8
    assert set(starts) == {(r, c) for r in range(4) for c in (0, 1)}
