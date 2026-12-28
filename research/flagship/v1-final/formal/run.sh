#!/bin/sh
# Check the half-open model, two configurations at a time (about a minute). Needs Java 11+ and tla2tools.jar
# (https://github.com/tlaplus/tlaplus/releases).   formal/run.sh /path/to/tla2tools.jar
# The margin configurations run one time step longer (MaxT = 4): with fewer steps no permission can run out after the check.
# Expected: atomic-naive, atomic-gap, locked-authority and margin pass. split-gap violates ExecutionSafety and
# locked-expiry and margin-stall violate ExpiryRespected. margin-reached shows that the margin mode does commit. Exit 0 if all agree.
jar=$(realpath "${1:?path to tla2tools.jar}"); cd "$(dirname "$0")" || exit 1; out=${OUT:-out}; mkdir -p "$out"
one() {
  t=$(mktemp -d); java -XX:+UseSerialGC -cp "$jar" tlc2.TLC -workers 1 -deadlock -noGenerateSpecTE -metadir "$t" -config $1.cfg VADAAuthHalfOpen.tla 2>/dev/null >"$out/$1.txt"; rm -rf "$t"
  if grep -q "$2" "$out/$1.txt"; then r=ok; else r=UNEXPECTED; fi
  echo "$r  $1: $2; $(grep -o '[0-9,]* distinct states' "$out/$1.txt" | tail -1)"
}
pass="No error has been found"
{ (one atomic-naive "$pass"; one margin-reached "Invariant NeverExecuted is violated"; one split-gap "Invariant ExecutionSafety is violated") &
  (one atomic-gap "$pass"; one margin "$pass"; one margin-stall "Invariant ExpiryRespected is violated") &
  (one locked-authority "$pass"; one locked-expiry "Invariant ExpiryRespected is violated") & wait; } | tee "$out/summary.txt"
! grep -q UNEXPECTED "$out/summary.txt"
