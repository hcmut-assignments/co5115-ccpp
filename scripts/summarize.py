"""Summarizes benchmark results: medians, quartiles and Wilcoxon tests.

Typical usage example:

  uv run python scripts/summarize.py results/benchmark.csv \
      > results/summary.txt
"""

import sys

import pandas as pd
from scipy import stats

METRICS = ['coverage', 'length', 'turns', 'overlap', 'runtime']


def first_quartile(series: pd.Series) -> float:
    """Returns the 25th percentile of a series."""
    return series.quantile(0.25)


def third_quartile(series: pd.Series) -> float:
    """Returns the 75th percentile of a series."""
    return series.quantile(0.75)


def main(source: str) -> None:
    """Prints per map, factor and algorithm statistics, then paired tests.

    The paired Wilcoxon signed-rank test compares the number of turns of each
    pair of algorithms over the same start cells.

    Args:
      source: Path of the CSV written by run_benchmark.py.
    """
    data = pd.read_csv(source)
    summary = data.groupby(['map', 'factor', 'algo'])[METRICS].agg(
        ['median', first_quartile, third_quartile]
    )
    pd.set_option('display.width', 250)
    pd.set_option('display.max_columns', 40)
    print(summary.round(3).to_string())
    print()
    rows = []
    for (name, factor), part in data.groupby(['map', 'factor']):
        wide = part.pivot(index='start', columns='algo', values='turns')
        for first, second in [
            ('stc', 'wavefront'),
            ('stc', 'bastar'),
            ('wavefront', 'bastar'),
        ]:
            difference = wide[first] - wide[second]
            if (difference == 0).all():
                p_value = 1.0
            else:
                p_value = stats.wilcoxon(wide[first], wide[second]).pvalue
            rows.append(
                (
                    name,
                    factor,
                    f'{first} vs {second}',
                    wide[first].median(),
                    wide[second].median(),
                    p_value,
                )
            )
    print(
        pd.DataFrame(
            rows,
            columns=[
                'map',
                'factor',
                'pair',
                'median_a',
                'median_b',
                'wilcoxon_p(turns)',
            ],
        )
        .to_string(float_format=lambda value: f'{value:.4g}')
    )


if __name__ == '__main__':
    main(sys.argv[1])
