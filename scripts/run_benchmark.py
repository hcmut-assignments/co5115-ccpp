"""Runs STC, Wavefront and BA* on the benchmark maps and writes a CSV.

Typical usage example:

  uv run python scripts/run_benchmark.py results/benchmark.csv 30
"""

import csv
import random
import sys
import time

from ccpp import bastar
from ccpp import grid
from ccpp import metrics
from ccpp import stc
from ccpp import wavefront

ALGORITHMS = {
    'stc': stc.stc,
    'wavefront': wavefront.wavefront,
    'bastar': bastar.bastar,
}
MAPS = {
    'room8': 'data/maps/8room_000.map',
    'room16': 'data/maps/16room_000.map',
    'room32': 'data/maps/32room_000.map',
    'room64': 'data/maps/64room_000.map',
    'maze4': 'data/maps/maze512-4-0.map',
    'maze8': 'data/maps/maze512-8-0.map',
}


def main(
    destination: str,
    size: int = 256,
    factors: tuple[int, ...] = (2, 4),
    num_starts: int = 30,
    seed: int = 0,
) -> None:
    """Benchmarks every algorithm and writes one CSV row per run.

    Args:
      destination: Path of the output CSV.
      size: Side length of the window cropped from each map.
      factors: The downsampling factors.
      num_starts: The number of random start cells per map and factor.
      seed: The seed of the start cell choice.
    """
    rng = random.Random(seed)
    rows = []
    for name, path in MAPS.items():
        window = grid.crop(grid.load_movingai(path), 128, 128, size)
        for factor in factors:
            free = grid.downsample(window, factor)
            cells = grid.stc_start_cells(free)
            if len(cells) < 16:
                continue
            starts = [rng.choice(cells) for _ in range(num_starts)]
            for index, start in enumerate(starts):
                target = grid.component(free, start)
                for algorithm, plan in ALGORITHMS.items():
                    began = time.perf_counter()
                    path_cells = plan(free, start)
                    runtime = time.perf_counter() - began
                    scored = (
                        path_cells[:-1] if algorithm == 'stc' else path_cells
                    )
                    rows.append(
                        {
                            'map': name,
                            'factor': factor,
                            'cells': len(target),
                            'start': index,
                            'algo': algorithm,
                            'runtime': runtime,
                            **metrics.evaluate(scored, target),
                        }
                    )
            print(name, factor, len(cells), flush=True)
    with open(destination, 'w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    main(
        sys.argv[1],
        num_starts=int(sys.argv[2]) if len(sys.argv) > 2 else 30,
    )
