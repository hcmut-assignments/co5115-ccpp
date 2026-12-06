"""Tests of the coverage metrics."""

import pytest

from ccpp import metrics


def test_straight_path_has_no_turns_and_no_overlap():
    path = [(0, 0), (0, 1), (0, 2)]
    result = metrics.evaluate(path, set(path))
    assert result == {
        'coverage': 100.0,
        'length': 2,
        'turns': 0,
        'overlap': 0.0,
    }


def test_u_turn_counts_as_one_turn_and_revisits_as_overlap():
    path = [(0, 0), (0, 1), (0, 0)]
    result = metrics.evaluate(path, {(0, 0), (0, 1), (1, 0)})
    assert result['turns'] == 1
    assert result['overlap'] == 50.0
    assert result['coverage'] == pytest.approx(200 / 3)
