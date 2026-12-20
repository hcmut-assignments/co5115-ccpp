# Report

LaTeX source of the report (written in Vietnamese). Build with `latexmk -pdf main.tex`
(TeX Live), or upload this folder together with `../results/` to Overleaf and compile
`main.tex`.

The result tables in `tables/` are generated from `results/benchmark.csv`:

    uv run python scripts/report_tables.py results/benchmark.csv report/tables

Unfinished parts are printed in red by `\todo{...}`; search the sources for `\todo` and remove
them all before submitting. Each file in `sections/` has one owner (first line of the file).
