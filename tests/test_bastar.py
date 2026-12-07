"""Tests of BA*."""

from ccpp import bastar
from ccpp import grid
from ccpp import metrics
import helpers


def test_bastar_full_coverage():
    for free in (helpers.open_room(9, 7), helpers.room_with_wall()):
        target = grid.component(free, (0, 0))
        result = metrics.evaluate(bastar.bastar(free, (0, 0)), target)
        assert result['coverage'] == 100.0


def test_bastar_open_room_is_boustrophedon():
    # Priority north-south-east-west (Algorithm 3): the robot sweeps column by
    # column, 6 columns, 5 shifts east, 2 turns per shift.
    free = helpers.open_room(4, 6)
    path = bastar.bastar(free, (0, 0))
    result = metrics.evaluate(path, grid.component(free, (0, 0)))
    assert result['overlap'] == 0.0
    assert result['turns'] == 10
    assert path[:5] == [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1)]


def test_bastar_backtracks_over_covered_tiles_only():
    # Starting in the middle, the first motion ends at a critical point with
    # uncovered tiles behind it; A* must walk back over covered tiles.
    free = helpers.open_room(4, 6)
    path = bastar.bastar(free, (1, 2))
    assert set(path) == grid.component(free, (1, 2))
    first_return = path.index((3, 4), path.index((3, 4)) + 1)
    assert path[first_return - 1] == (3, 5)
    assert len(path) > len(set(path))


def test_astar_uses_only_covered_tiles():
    visited = {(0, 0), (0, 1), (0, 2), (1, 2)}
    assert bastar.astar(visited, (0, 0), (1, 2)) == [(0, 1), (0, 2), (1, 2)]
