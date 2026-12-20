"""Writes the LaTeX result tables of the report from results/benchmark.csv.

Typical usage example:

  uv run python scripts/report_tables.py results/benchmark.csv report/tables
"""

import os
import sys

import pandas as pd

ALGORITHMS = (('stc', 'STC'), ('wavefront', 'Wavefront'), ('bastar', 'BA*'))
MAPS = ('room8', 'room16', 'room32', 'room64', 'maze4', 'maze8')


def fmt_dec(value: float, digits: int) -> str:
    """Formats a float with Vietnamese decimal comma."""
    return f'{value:.{digits}f}'.replace('.', ',')


def fmt_int(value: float) -> str:
    """Formats a rounded integer with thin space thousands separator."""
    rounded = int(round(value))
    if rounded >= 10000:
        return f'{rounded:,}'.replace(',', '\\,')
    return str(rounded)


def rows_for(data: pd.DataFrame, factor: int, with_quartiles: bool) -> list:
    """Returns the LaTeX table rows of one downsampling factor."""
    lines = []
    for name in MAPS:
        stats = []
        for key, label in ALGORITHMS:
            part = data[
                (data['map'] == name)
                & (data['factor'] == factor)
                & (data['algo'] == key)
            ]
            turns = part['turns']
            stats.append(
                {
                    'label': label,
                    'coverage': part['coverage'].median(),
                    'length': part['length'].median(),
                    'turns_med': turns.median(),
                    'turns_q1': turns.quantile(0.25),
                    'turns_q3': turns.quantile(0.75),
                    'overlap': part['overlap'].median(),
                    'runtime': part['runtime'].median(),
                }
            )
        min_turns = min(item['turns_med'] for item in stats)
        min_runtime = min(item['runtime'] for item in stats)
        for index, item in enumerate(stats):
            map_col = f'\\texttt{{{name}}}' if index == 0 else ''
            med_str = fmt_int(item['turns_med'])
            if item['turns_med'] == min_turns:
                med_str = f'\\textbf{{{med_str}}}'
            if with_quartiles:
                q1_str = fmt_int(item['turns_q1'])
                q3_str = fmt_int(item['turns_q3'])
                turn_cell = f'{med_str} [{q1_str}; {q3_str}]'
            else:
                turn_cell = med_str
            rt_str = fmt_dec(item['runtime'], 3)
            if item['runtime'] == min_runtime:
                rt_str = f'\\textbf{{{rt_str}}}'
            lines.append(
                f'{map_col} & {item["label"]} & '
                f'{fmt_dec(item["coverage"], 1)} & '
                f'{fmt_int(item["length"])} & '
                f'{turn_cell} & '
                f'{fmt_dec(item["overlap"], 1)} & '
                f'{rt_str} \\\\'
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
    """Writes the main table (factor 2, with IQR) and full tables (both factors)."""
    data = pd.read_csv(source)
    os.makedirs(directory, exist_ok=True)
    header_iqr = (
        'Bản đồ & Thuật toán & Độ phủ (\\%) & Độ dài & '
        'Số lần quay [$Q_1$; $Q_3$] & Trùng lặp (\\%) & Thời gian (s)'
    )
    write_table(
        os.path.join(directory, 'main-table.tex'),
        rows_for(data, 2, True),
        header_iqr,
    )
    for factor in (2, 4):
        write_table(
            os.path.join(directory, f'full-table-x{factor}.tex'),
            rows_for(data, factor, True),
            header_iqr,
        )


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
