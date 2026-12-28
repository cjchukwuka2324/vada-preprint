#!/bin/sh
# Compile the manuscript. Needs pdflatex and bibtex (TeX Live 2023 or later).
set -e
cd "$(dirname "$0")"
trap '[ $? = 0 ] || { echo "FAILED"; grep -A3 "^!" VADA_FLAGSHIP_PREPRINT_V1_FINAL.log; }' EXIT
pdflatex -interaction=nonstopmode -halt-on-error VADA_FLAGSHIP_PREPRINT_V1_FINAL.tex >/dev/null
bibtex -terse VADA_FLAGSHIP_PREPRINT_V1_FINAL
pdflatex -interaction=nonstopmode -halt-on-error VADA_FLAGSHIP_PREPRINT_V1_FINAL.tex >/dev/null
pdflatex -interaction=nonstopmode -halt-on-error VADA_FLAGSHIP_PREPRINT_V1_FINAL.tex >/dev/null
grep -E 'Overfull|undefined|multiply|Output written' VADA_FLAGSHIP_PREPRINT_V1_FINAL.log || true
