"""Plots the runtime of each algorithm against visited cells on log-log axes.

Typical usage example:

  uv run python scripts/plot_scaling.py results/scaling.csv results/plot.png
"""

import sys

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DISPLAY = (
    ('bastar', 'BA*', 'o'),
    ('wavefront', 'Wavefront', 's'),
    ('stc', 'STC', '^'),
)


def main(source: str, destination: str) -> None:
    """Reads the scaling CSV and saves the log-log plot.

    Args:
      source: Path of the CSV written by scaling.py.
      destination: Path of the output image.
    """
    matplotlib.use('Agg')
    data = pd.read_csv(source)
    fig, axes = plt.subplots(figsize=(6.2, 3.8))
    for key, name, marker in DISPLAY:
        part = data[data['algo'] == key].sort_values('cells')
        slope = np.polyfit(
            np.log(part['cells']), np.log(part['runtime']), 1
        )[0]
        slope_str = f'{slope:.2f}'.replace('.', '{,}')
        axes.loglog(
            part['cells'],
            part['runtime'],
            f'{marker}-',
            linewidth=1.6,
            markersize=5,
            label=f'{name} (hệ số góc $\\approx {slope_str}$)',
        )
    axes.set_xlabel('Số ô đã thăm $N$')
    axes.set_ylabel('Thời gian chạy trung vị (s)')
    axes.legend(frameon=True, fontsize=9)
    axes.grid(True, which='both', linestyle='--', alpha=0.3)
    fig.tight_layout()
    fig.savefig(destination, dpi=200)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
