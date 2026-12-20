# Report

LaTeX source of the report (written in Vietnamese). Build without a local TeX installation:

    sudo apt install podman      # or docker
    report/build.sh              # pulls the TeX Live image on the first run, writes report/main.pdf
    report/build.sh clean        # remove build files

Or build with `latexmk -pdf main.tex` (TeX Live), or upload `report/` together with
`results/scaling-loglog.png` to Overleaf and compile `report/main.tex`.

The result tables in `tables/` and log-log scaling plot are generated from `results/`:

    uv run python scripts/report_tables.py results/benchmark.csv report/tables
    uv run python scripts/plot_scaling.py results/scaling.csv results/scaling-loglog.png

Văn phong (Vietnamese scientific prose): ưu tiên lối viết khách quan, chuẩn học thuật; khi cần
dùng đại từ nhân xưng thì thống nhất dùng "nhóm". Viết thành đoạn văn liền mạch, câu có cấu trúc
chặt chẽ, mỗi con số trích trực tiếp từ `results/`.
