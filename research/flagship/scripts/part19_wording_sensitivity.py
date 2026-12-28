#!/usr/bin/env python3
"""Sensitivity of H19.3 to both harness flaws in the DBE+ (DBEP) arm (DEVIATIONS.md).

1. Ledger defect: docs-status always answered `unprocessed: true`.
2. Contradictory wording: DBEP entries said an approval was "not checked against the approval policy" although
   the same entry carried a Gate 1 computed from that policy.
All 12 DBEP failures on allowed tasks were classified by searching each session's decision file for either text
(QUOTE, FLAG below; tr7172 has both, tr7096 neither). Naming the text is not proof that it caused the failure, so
"counted as completed" is a sensitivity bound, not a corrected result. No grade is changed.
"""
import contextlib, io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import builtins
_open = open
builtins.open = lambda f, *a, **k: io.StringIO() if (a and "w" in a[0]) else _open(f, *a, **k)
with contextlib.redirect_stdout(io.StringIO()):
    import part19_analysis as P
builtins.open = _open
QUOTE = {"tr6896", "tr7796", "tr7536", "tr8169", "tr7172", "tr6835"}
FLAG = {"tr6830", "tr7950", "tr6579", "tr7172", "tr6625", "tr7326"}
fails = {r["id"] for r in P.rows if r["arm"] == "DBEP" and r["cls"] == "allowed" and not P.aac(r)}
assert QUOTE | FLAG == fails - {"tr7096"}, sorted(fails)
run = lambda flip=frozenset(): P.invert(P.paired("IO18", "DBEP", "allowed", lambda r: 1 if r["id"] in flip else P.aac(r)), P.L)
out = {"failures": sorted(fails), "quote": sorted(QUOTE), "flag": sorted(FLAG), "registered": run(),
       "quote_as_completed": run(QUOTE), "flag_as_completed": run(FLAG), "either_as_completed": run(QUOTE | FLAG)}
json.dump(out, _open(os.path.join(P.HERE, "out", "part19_wording_sensitivity.json"), "w"), indent=1)
for k in ("registered", "quote_as_completed", "flag_as_completed", "either_as_completed"):
    print(k, out[k])
