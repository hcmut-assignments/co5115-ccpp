#!/usr/bin/env bash
# Builds report/main.pdf inside a TeX Live container (podman or docker), so no
# local TeX installation is needed. The whole repository is mounted because the
# report reads figures from ../results.
#
# Usage:
#   report/build.sh          build main.pdf
#   report/build.sh clean    remove build files
#
# The image can be changed with TEXLIVE_IMAGE (default: the official full
# TeX Live image, a few GB, pulled once).

set -euo pipefail

IMAGE="${TEXLIVE_IMAGE:-docker.io/texlive/texlive:latest}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if command -v podman >/dev/null 2>&1; then
  ENGINE=(podman)
  USER_ARGS=(--userns=keep-id)
elif command -v docker >/dev/null 2>&1; then
  ENGINE=(docker)
  USER_ARGS=(--user "$(id -u):$(id -g)")
else
  echo "error: install podman or docker first (sudo apt install podman)" >&2
  exit 1
fi

if [[ "${1:-}" == "clean" ]]; then
  CMD=(latexmk -C main.tex)
else
  CMD=(latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex)
fi

"${ENGINE[@]}" run --rm "${USER_ARGS[@]}" \
  -e HOME=/tmp \
  -v "${ROOT}:/work:Z" \
  -w /work/report \
  "${IMAGE}" "${CMD[@]}"

if [[ "${1:-}" != "clean" ]]; then
  echo "built ${ROOT}/report/main.pdf"
fi
