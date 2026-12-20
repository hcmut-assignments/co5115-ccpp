"""Measures runtime against the number of visited cells for each algorithm.

Typical usage example:

  uv run python scripts/scaling.py results/scaling.csv
"""

import random
import sys
import time

import numpy as np

from ccpp import bastar
from ccpp import grid
from ccpp import stc
from ccpp import wavefront

ALGORITHMS = {
    'stc': stc.stc,
    'wavefront': wavefront.wavefront,
    'bastar': bastar.bastar,
}
SIZES = (32, 64, 96, 128, 192, 256, 384)


def main(destination: str) -> None:
    """Writes median runtime per window size and prints log-log slopes.

    Args:
      destination: Path of the output CSV with columns size, cells, algo and
        runtime.
    """
    rng = random.Random(0)
    full = grid.load_movingai('data/maps/maze512-8-0.map')
    rows = []
    for size in SIZES:
        free = grid.downsample(grid.crop(full, 64, 64, size), 1)
        cells = grid.stc_start_cells(free)
        times = {name: [] for name in ALGORITHMS}
        covered = {name: [] for name in ALGORITHMS}
        for _ in range(10):
            start = rng.choice(cells)
            for name, plan in ALGORITHMS.items():
                began = time.perf_counter()
                path = plan(free, start)
                times[name].append(time.perf_counter() - began)
                covered[name].append(len(set(path)))
        for name in ALGORITHMS:
            rows.append(
                (
                    size,
                    int(np.median(covered[name])),
                    name,
                    float(np.median(times[name])),
                )
            )
        print(size, flush=True)
    with open(destination, 'w', encoding='utf-8') as file:
        file.write('size,cells,algo,runtime\n')
        for row in rows:
            file.write(f'{row[0]},{row[1]},{row[2]},{row[3]:.6f}\n')
    for name in ALGORITHMS:
        points = [(row[1], row[3]) for row in rows if row[2] == name]
        slope = np.polyfit(
            np.log([point[0] for point in points]),
            np.log([point[1] for point in points]),
            1,
        )[0]
        print(f'{name}: log-log slope = {slope:.2f}')


if __name__ == '__main__':
    main(sys.argv[1])
