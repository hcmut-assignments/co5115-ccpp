"""Compares path length with the optimal cover length on small grids.

The optimum is a shortest walk visiting every free cell, computed by dynamic
programming over subsets of cells (the Held-Karp recurrence).

Typical usage example:

  uv run python scripts/optimality_gap.py > results/optimality_gap.txt
"""

import random

import numpy as np

from ccpp import bastar
from ccpp import grid
from ccpp import metrics
from ccpp import stc
from ccpp import wavefront


def optimal_cover_length(free, start, cells):
    """Returns the length of the shortest walk from start visiting all cells.

    Args:
      free: The boolean grid.
      start: The start cell, one of cells.
      cells: The free cells to visit.
    """
    index = {cell: i for i, cell in enumerate(cells)}
    num_cells = len(cells)
    distances = []
    for source in cells:
        from_source = wavefront.distance_transform(free, source)
        distances.append([from_source[target] for target in cells])
    full = (1 << num_cells) - 1
    infinity = 10**9
    best = [[infinity] * num_cells for _ in range(1 << num_cells)]
    best[1 << index[start]][index[start]] = 0
    for mask in range(1 << num_cells):
        for i in range(num_cells):
            if best[mask][i] == infinity:
                continue
            for j in range(num_cells):
                if not mask >> j & 1:
                    value = best[mask][i] + distances[i][j]
                    new_mask = mask | 1 << j
                    if value < best[new_mask][j]:
                        best[new_mask][j] = value
    return min(best[full])


def instances(num_instances: int, seed: int) -> list:
    """Returns random 4x5 grids with 8 to 14 connected free cells.

    Args:
      num_instances: The number of grids.
      seed: The seed of the random generator.

    Returns:
      A list of tuples (free grid, sorted list of free cells).
    """
    rng = random.Random(seed)
    result = []
    while len(result) < num_instances:
        blocked_grid = np.ones((4, 5), dtype=bool)
        for _ in range(rng.randint(2, 5)):
            blocked_grid[rng.randrange(4), rng.randrange(5)] = False
        free = np.zeros((4, 5), dtype=bool)
        cells = list(zip(*np.nonzero(blocked_grid)))
        connected = grid.component(blocked_grid, cells[0])
        for cell in connected:
            free[cell] = True
        if 8 <= len(connected) <= 14:
            result.append((free, sorted(connected)))
    return result


def main(num_instances: int = 50) -> None:
    """Prints the median length over optimal of each algorithm.

    Args:
      num_instances: The number of small grids.
    """
    rng = random.Random(7)
    gaps = {'wavefront': [], 'bastar': [], 'stc': []}
    stc_coverage = []
    for free, cells in instances(num_instances, 3):
        start = rng.choice(cells)
        optimum = optimal_cover_length(free, start, cells)
        for name, plan in (
            ('wavefront', wavefront.wavefront),
            ('bastar', bastar.bastar),
        ):
            result = metrics.evaluate(plan(free, start), set(cells))
            gaps[name].append(result['length'] / optimum)
        try:
            path = stc.stc(free, start)
            result = metrics.evaluate(path[:-1], set(cells))
            stc_coverage.append(result['coverage'])
            if result['coverage'] == 100.0:
                gaps['stc'].append(result['length'] / optimum)
        except (KeyError, IndexError):
            stc_coverage.append(0.0)
    for name, values in gaps.items():
        if values:
            print(
                f'{name}: length/optimal median={np.median(values):.3f} '
                f'IQR=[{np.percentile(values, 25):.3f},'
                f'{np.percentile(values, 75):.3f}] n={len(values)}'
            )
    print(
        f'stc coverage median {np.median(stc_coverage):.1f}% '
        f'(n={len(stc_coverage)})'
    )


if __name__ == '__main__':
    main()
