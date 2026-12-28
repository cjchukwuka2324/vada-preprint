#!/bin/sh
# Run the model checker on every configuration and compare with the results in the paper.
#   run.sh <path to tla2tools.jar> [--large]     --large adds the two-decision model (6,154,434 states, a few minutes)
JAR=$(realpath "$1") || exit 2; cd "$(dirname "$0")" || exit 1; T=$(mktemp -d); bad=0
go() { mkdir "$T/$1"; cp VADAAuth.tla "$1.cfg" "$T/$1"; (cd "$T/$1" && java -cp "$JAR" tlc2.TLC -workers "$3" -config "$1.cfg" VADAAuth.tla >out 2>&1); if grep -q "$2" "$T/$1/out"; then echo "pass  $1: $2"; else echo "FAIL  $1: expected $2"; tail -5 "$T/$1/out"; bad=1; fi; }
go atomic-FALSE "ReconstructionAtWatermark is violated" 1
go split-TRUE "ExecutionSafety is violated" 1
go advisory-TRUE "ExecutionSafety is violated" 1
go atomic-TRUE "345684 distinct states found, 0 states left" 4
[ "$2" = --large ] && go atomic-TRUE-2dec "6154434 distinct states found, 0 states left" 4
rm -rf "$T"; exit $bad
