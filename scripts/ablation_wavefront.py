"""Ablation of the Wavefront straight-ahead tie break.

The first part runs on the tuning window of ablation_common. The second part
cross-checks the same choice on the maps and start cells the benchmark reports
on at downsampling factor 2.

Typical usage example:

  uv run python scripts/ablation_wavefront.py > results/ablation_wavefront.txt
"""

import functools
import random

import numpy as np

import ablation_common
import run_benchmark
from ccpp import grid
from ccpp import metrics
from ccpp import wavefront

VARIANTS = {
    'straight_pref=True': functools.partial(
        wavefront.wavefront, straight_pref=True
    ),
    'straight_pref=False': functools.partial(
        wavefront.wavefront, straight_pref=False
    ),
}


def cross_check(num_starts: int = 30) -> None:
    """Prints median turns of both variants on the benchmark window.

    The random generator is consumed in the same order as in run_benchmark, so
    that the start cells are the ones of the reported results.

    Args:
      num_starts: The number of start cells per map and factor.
    """
    rng = random.Random(0)
    for name, path in run_benchmark.MAPS.items():
        window = grid.crop(grid.load_movingai(path), 128, 128, 256)
        for factor in (2, 4):
            free = grid.downsample(window, factor)
            cells = grid.stc_start_cells(free)
            if len(cells) < 16:
                continue
            starts = [rng.choice(cells) for _ in range(num_starts)]
            if factor != 2:
                continue
            turns = {variant: [] for variant in VARIANTS}
            for start in starts:
                target = grid.component(free, start)
                for variant, plan in VARIANTS.items():
                    result = metrics.evaluate(plan(free, start), target)
                    turns[variant].append(result['turns'])
            medians = ' '.join(
                f'{variant} median={np.median(values):.1f}'
                for variant, values in turns.items()
            )
            print(f'  {name:8s} {medians}')


def main() -> None:
    """Prints the ablation and its cross-check."""
    print('Wavefront: straight-ahead tie break (tuning window)')
    ablation_common.run(VARIANTS)
    print('Cross-check on the benchmark window, factor 2: turns')
    cross_check()


if __name__ == '__main__':
    main()
