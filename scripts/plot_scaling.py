"""Plots the runtime of each algorithm against visited cells on log-log axes.

Typical usage example:

  uv run python scripts/plot_scaling.py results/scaling.csv results/plot.png
"""

import sys

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd


def main(source: str, destination: str) -> None:
    """Reads the scaling CSV and saves the log-log plot.

    Args:
      source: Path of the CSV written by scaling.py.
      destination: Path of the output image.
    """
    matplotlib.use('Agg')
    data = pd.read_csv(source)
    fig, axes = plt.subplots(figsize=(6, 4))
    for algorithm, part in data.groupby('algo'):
        axes.loglog(part['cells'], part['runtime'], 'o-', label=algorithm)
    axes.set_xlabel('visited cells N')
    axes.set_ylabel('runtime median (s)')
    axes.legend()
    axes.grid(True, which='both', alpha=0.3)
    fig.tight_layout()
    fig.savefig(destination, dpi=150)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
