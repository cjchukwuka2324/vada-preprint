#!/bin/sh
# One command for everything that can be reproduced without a model: recompute the numbers, tables and figures of the paper
# from the archived grades, check them against the text, and compile the PDF.
#
#   v1-final/reproduce.sh [path/to/tla2tools.jar]
#
# Needs Python 3.11+ with requirements.txt. Uses Node.js 22, LaTeX and Java if present, and says what it skipped.
# About two minutes. Rewrites the figures, the ledger and the recomputed values, which come out identical. The new PDF goes to
# /tmp/VADA_REBUILT.pdf, or to $PDF_OUT. Exit 0 if no step failed.
cd "$(dirname "$0")/.." || exit 1
jar=${1:+$(realpath "$1")}; failed=0; model=$(mktemp); export PYTHONDONTWRITEBYTECODE=1
step() { what=$1; expect=$2; shift 2; if out=$("$@" 2>&1) && echo "$out" | grep -q -- "$expect"; then echo "PASS  $what: $(echo "$out" | grep -- "$expect" | tail -1)"; else echo "FAIL  $what"; echo "$out" | tail -15; failed=1; fi; }
skip() { echo "SKIP  $1"; }
have() { command -v "$1" >/dev/null 2>&1; }

if [ -f ../../MANIFEST.sha256 ]; then step "Files match their SHA-256 hashes" "all match" sh -c 'cd ../.. && sha256sum --quiet -c MANIFEST.sha256 && echo "$(wc -l < MANIFEST.sha256) files, all match"'; fi
if [ -n "$jar" ] && have java; then (step "Half-open model" "as expected" sh -c "OUT=\$(mktemp -d) v1-final/formal/run.sh \"$jar\" && echo '8 configurations behave as expected'"; exit $failed) >"$model" & else skip "Model checking (give the path to tla2tools.jar, and install Java)"; fi; model_job=$!
step "Registered contrasts, second program" "mismatches: none" python3 scripts/statistical_validation.py
step "Session accounting and bounds" "of .* checks pass" python3 v1-final/scripts/check_statistics.py
step "Tables and numbers in the text" "of .* checks pass" python3 v1-final/scripts/check_manuscript.py --tables v1-final/evidence/regenerated_values.md
step "Mathematics" "of .* checks pass" python3 v1-final/scripts/check_mathematics.py
step "Authorization predicates" "of .* checks pass" python3 v1-final/scripts/check_authorization.py
step "Data dictionary" "all described" python3 v1-final/scripts/data_dictionary.py
step "Figures" "wrote" python3 v1-final/scripts/make_figures.py
step "Claim ledger" "all covered" sh -c 'cd v1-final/scripts && python3 build_ledger.py'
if have node; then step "Reference semantics" "^# fail 0" node --test --test-reporter=tap v1-final/reference/coverage.test.mjs; else skip "Reference semantics (no Node.js)"; fi
if have pdflatex && have bibtex; then step "PDF" "Output written" sh -c 't=$(mktemp -d) && cp -r v1-final/*.tex v1-final/references.bib v1-final/figures v1-final/build.sh "$t" && "$t/build.sh" && cp "$t/VADA_FLAGSHIP_PREPRINT_V1_FINAL.pdf" "${PDF_OUT:-/tmp/VADA_REBUILT.pdf}"; e=$?; rm -rf "$t"; exit $e'; else skip "PDF (no LaTeX)"; fi
if have pdffonts && [ -f v1-final/VADA_FLAGSHIP_PREPRINT_V1_FINAL.log ]; then step "Layout" "of .* checks pass" python3 v1-final/scripts/check_layout.py; fi
if [ -n "$model_job" ]; then wait "$model_job" || failed=1; cat "$model"; fi; rm -f "$model"
exit $failed
