"""Tests of STC."""

import numpy as np

from ccpp import grid
from ccpp import metrics
from ccpp import stc
import helpers


def test_stc_covers_even_room_exactly_once():
    free = helpers.open_room(8, 8)
    path = stc.stc(free, (0, 0))
    result = metrics.evaluate(path[:-1], set(zip(*np.nonzero(free))))
    assert result['coverage'] == 100.0
    assert result['overlap'] == 0.0
    assert path[0] == path[-1]


def test_stc_every_subcell_once_on_ragged_room():
    free = helpers.room_with_wall()
    start = grid.stc_start_cells(free)[0]
    path = stc.stc(free, start)
    assert len(set(path[:-1])) == len(path) - 1


def test_stc_path_is_4_connected_and_covers_coarse_cells():
    free = helpers.room_with_wall()
    start = grid.stc_start_cells(free)[0]
    path = stc.stc(free, start)
    # evaluate() asserts that consecutive cells are 4-adjacent.
    metrics.evaluate(path, set(path))
    coarse_cells = grid.largest_component(grid.coarse_free(free))
    assert {(r // 2, c // 2) for r, c in path} == coarse_cells


def test_spanning_tree_has_one_edge_pair_per_extra_cell():
    coarse = helpers.open_room(3, 4)
    tree, cells = stc.spanning_tree(coarse, (0, 0))
    assert len(cells) == 12
    assert len(tree) == 2 * (len(cells) - 1)
