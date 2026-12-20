"""Profiles the three algorithms: hot functions and peak Python memory.

Uses the maze8 map at factor 2 (the benchmark window) and five seeded starts.
Time is profiled with cProfile and memory with tracemalloc in separate runs, so
the two tools do not disturb each other.

Typical usage example:

  uv run python scripts/profiling.py > results/profile.txt
"""

import cProfile
import io
import pstats
import random
import tracemalloc

from ccpp import bastar
from ccpp import grid
from ccpp import stc
from ccpp import wavefront

ALGORITHMS = {
    'stc': stc.stc,
    'wavefront': wavefront.wavefront,
    'bastar': bastar.bastar,
}
NUM_STARTS = 5
TOP = 6


def hot_functions(plan, free, starts) -> str:
    """Returns the functions with most own time while planning from starts."""
    profiler = cProfile.Profile()
    profiler.enable()
    for start in starts:
        plan(free, start)
    profiler.disable()
    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream)
    stats.sort_stats('tottime').print_stats(TOP)
    lines = stream.getvalue().splitlines()
    first = next(index for index, line in enumerate(lines) if 'ncalls' in line)
    return '\n'.join(line for line in lines[first : first + TOP + 1])


def peak_memory(plan, free, starts) -> float:
    """Returns the largest Python allocation peak, in MiB, over the starts."""
    peak = 0
    for start in starts:
        tracemalloc.start()
        plan(free, start)
        peak = max(peak, tracemalloc.get_traced_memory()[1])
        tracemalloc.stop()
    return peak / 2**20


def main() -> None:
    """Prints the profile of every algorithm."""
    rng = random.Random(0)
    window = grid.crop(
        grid.load_movingai('data/maps/maze512-8-0.map'), 128, 128, 256
    )
    free = grid.downsample(window, 2)
    cells = grid.stc_start_cells(free)
    starts = [rng.choice(cells) for _ in range(NUM_STARTS)]
    print(f'maze8, factor 2, {free.shape}, {NUM_STARTS} starts, seed 0')
    for name, plan in ALGORITHMS.items():
        peak = peak_memory(plan, free, starts)
        print(f'\n== {name}: peak memory {peak:.2f} MiB')
        print(hot_functions(plan, free, starts))


if __name__ == '__main__':
    main()
