"""Tests of Wavefront."""

import numpy as np

from ccpp import grid
from ccpp import metrics
from ccpp import wavefront
import helpers


def test_wavefront_full_coverage():
    for free in (helpers.open_room(9, 7), helpers.room_with_wall()):
        target = grid.component(free, (0, 0))
        result = metrics.evaluate(wavefront.wavefront(free, (0, 0)), target)
        assert result['coverage'] == 100.0


def test_wavefront_covers_only_the_start_component():
    free = helpers.open_room(3, 5)
    free[:, 2] = False
    path = wavefront.wavefront(free, (0, 0))
    assert set(path) == grid.component(free, (0, 0))


def test_distance_transform_is_bfs_distance():
    free = helpers.open_room(2, 3)
    distance = wavefront.distance_transform(free, (0, 0))
    assert distance[(0, 0)] == 0
    assert distance[(1, 2)] == 3
    assert len(distance) == 6


def test_distance_transform_skips_walls():
    free = np.array([[True, False, True], [True, True, True]])
    distance = wavefront.distance_transform(free, (0, 0))
    assert distance[(0, 2)] == 4


def test_path_to_nearest_unvisited_walks_shortest_path():
    free = helpers.open_room(1, 5)
    visited = {(0, 0), (0, 1), (0, 2)}
    steps = wavefront.path_to_nearest_unvisited(free, (0, 0), visited)
    assert steps == [(0, 1), (0, 2), (0, 3)]


def test_wavefront_covers_fully_with_or_without_straight_preference():
    free = helpers.room_with_wall()
    target = grid.component(free, (0, 0))
    for straight_pref in (True, False):
        path = wavefront.wavefront(free, (0, 0), straight_pref=straight_pref)
        assert metrics.evaluate(path, target)['coverage'] == 100.0
