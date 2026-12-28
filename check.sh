#!/bin/sh
# Recompute the paper's numbers from the archive and test the code. No model, key or network. About a minute.
cd "$(dirname "$0")" || exit 1
T=$(mktemp -d); F=research/flagship; B=experiments/handover/decisionbench; export PYTHONDONTWRITEBYTECODE=1
run() { n=$1; want=$2; shift 2; if "$@" >"$T/$n" 2>&1 && { [ -z "$want" ] || grep -q -- "$want" "$T/$n"; }; then echo "pass  $n"; else echo "FAIL  $n"; tail -15 "$T/$n"; touch "$T/failed"; fi; }
bench() { python3 $B/generate.py 20261224 1200 >"$T/cases" && cmp "$T/cases" $F/out/decisionbench/decisionbench-rc1-seed20261224.jsonl && node $B/adapter-core.mjs <"$T/cases" >"$T/pred" && python3 $B/score.py "$T/cases" "$T/pred"; }
run hashes "" sha256sum --quiet -c MANIFEST.sha256
run statistics "mismatches: none" python3 $F/scripts/statistical_validation.py
run manuscript "115 of 115" python3 $F/v1-final/scripts/check_manuscript.py &
run claims "all covered" python3 $F/v1-final/scripts/build_ledger.py &
run figures "" python3 $F/v1-final/scripts/make_figures.py &
run authorization "27 of 27" python3 $F/v1-final/scripts/check_authorization.py &
run data-dictionary "all described" python3 $F/v1-final/scripts/data_dictionary.py &
run mathematics "27 of 27" python3 $F/v1-final/scripts/check_mathematics.py &
run accounting "44 of 44" python3 $F/v1-final/scripts/check_statistics.py &
wait
run analysis-tool "self-test passed" python3 lab/analyze.py --self-test &
run frozen-code "all match" python3 lab/verify_frozen.py &
run code-tests "" node --test experiments/handover/vada/*.test.mjs $F/v1-final/reference/*.test.mjs &
run decisionbench "" bench &
wait
if [ -d .git ]; then run unchanged "" git diff --exit-code --stat; fi
if [ -e "$T/failed" ]; then echo "Something failed. Full output is in $T"; exit 1; fi
rm -rf "$T"; echo "Everything passed."
