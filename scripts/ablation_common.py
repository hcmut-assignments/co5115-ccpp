"""Shared by the ablation scripts: same maps, starts and statistics.

The ablations are the tuning set. They use the 128 x 128 window at the top
left of each map (rows 0-127), which does not overlap the window the
benchmark reports on (rows 128-383, see run_benchmark.py), so a design choice
is never judged on the cells it was chosen on.
"""

import random

import numpy as np
from scipy import stats

from ccpp import grid
from ccpp import metrics

TUNING_WINDOW = (0, 0, 128)
MAPS = {
    'room16': 'data/maps/16room_000.map',
    'maze8': 'data/maps/maze512-8-0.map',
}


def run(variants: dict, num_starts: int = 30) -> None:
    """Runs every variant from the same start cells and prints statistics.

    Args:
      variants: Mapping from a variant name to a function (free, start) -> path.
      num_starts: The number of random start cells per map.
    """
    rng = random.Random(1)
    for name, path in MAPS.items():
        free = grid.crop(grid.load_movingai(path), *TUNING_WINDOW)
        cells = grid.stc_start_cells(free)
        starts = [rng.choice(cells) for _ in range(num_starts)]
        results = {variant: [] for variant in variants}
        for start in starts:
            target = grid.component(free, start)
            for variant, plan in variants.items():
                results[variant].append(
                    metrics.evaluate(plan(free, start), target)
                )
        print(name)
        base = None
        for variant, rows in results.items():
            turns = [row['turns'] for row in rows]
            length = [row['length'] for row in rows]
            base = base or turns
            if turns == base:
                p_value = '-'
            else:
                p_value = f'{stats.wilcoxon(base, turns).pvalue:.4f}'
            print(
                f'  {variant:22s} '
                f'turns median={np.median(turns):8.1f} '
                f'IQR=[{np.percentile(turns, 25):.0f},'
                f'{np.percentile(turns, 75):.0f}] '
                f'length median={np.median(length):8.1f} '
                f'wilcoxon_p_vs_first={p_value}'
            )
