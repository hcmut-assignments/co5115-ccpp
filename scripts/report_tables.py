"""Writes the LaTeX result tables of the report from results/benchmark.csv.

Typical usage example:

  uv run python scripts/report_tables.py results/benchmark.csv report/tables
"""

import os
import sys

import pandas as pd

ALGORITHMS = (('stc', 'STC'), ('wavefront', 'Wavefront'), ('bastar', 'BA*'))
MAPS = ('room8', 'room16', 'room32', 'room64', 'maze4', 'maze8')


def rows_for(data: pd.DataFrame, factor: int, with_quartiles: bool) -> list:
    """Returns the LaTeX table rows of one downsampling factor."""
    lines = []
    for name in MAPS:
        for key, label in ALGORITHMS:
            part = data[
                (data['map'] == name)
                & (data['factor'] == factor)
                & (data['algo'] == key)
            ]
            turns = part['turns']
            if with_quartiles:
                turn_cell = (
                    f'{turns.median():.0f} '
                    f'[{turns.quantile(0.25):.0f}, {turns.quantile(0.75):.0f}]'
                )
            else:
                turn_cell = f'{turns.median():.0f}'
            coverage = part['coverage'].median()
            length = part['length'].median()
            overlap = part['overlap'].median()
            runtime = part['runtime'].median()
            lines.append(
                f'{name} & {label} & {coverage:.1f} & {length:.0f} & '
                f'{turn_cell} & {overlap:.1f} & {runtime:.3f} \\\\'
            )
        lines.append('\\midrule')
    return lines[:-1]


def write_table(path: str, lines: list, header: str) -> None:
    """Writes a tabular environment to path."""
    with open(path, 'w', encoding='utf-8') as file:
        file.write('\\begin{tabular}{llrrrrr}\n\\toprule\n')
        file.write(header + ' \\\\\n\\midrule\n')
        file.write('\n'.join(lines) + '\n')
        file.write('\\bottomrule\n\\end{tabular}\n')


def main(source: str, directory: str) -> None:
    """Writes the main table (factor 2) and the full table (both factors)."""
    data = pd.read_csv(source)
    os.makedirs(directory, exist_ok=True)
    plain = (
        'Map & Algorithm & Coverage (\\%) & Length & Turns & Overlap (\\%) '
        '& Runtime (s)'
    )
    write_table(
        os.path.join(directory, 'main-table.tex'),
        rows_for(data, 2, False),
        plain,
    )
    quartile = plain.replace('Turns', 'Turns [q1, q3]')
    for factor in (2, 4):
        write_table(
            os.path.join(directory, f'full-table-x{factor}.tex'),
            rows_for(data, factor, True),
            quartile,
        )


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
