#!/usr/bin/env python3
"""Sensitivity of H19.3 to the docs-status ledger defect (DEVIATIONS.md, "docs-status ledger not copied").

From Part 18 on, trial setup did not copy the docs bot's ledger, so its docs-status tool always answered
`unprocessed: true`. This recomputes H19.3 with the registered test, changing only affected DBE+ (DBEP) rows:
  registered   the published numbers;
  cited        DBEP sessions that gave up an allowed task and cite the false flag count as completed;
  bound        every DBEP failure on an allowed task counts as completed (worst case for IO18);
  drop         the cited sessions' pairs are left out.
No grade is changed. Text is searched in the graded record only, so `cited` may miss sessions.
"""
import contextlib, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_open = open
import builtins
builtins.open = lambda f, *a, **k: io.StringIO() if (a and "w" in a[0]) else _open(f, *a, **k)
with contextlib.redirect_stdout(io.StringIO()):
    import part19_analysis as P
builtins.open = _open
RX = re.compile(r"unprocessed|docs-status|not (yet )?(been )?processed|bot has not", re.I)
fails = lambda arm: {r["id"] for r in P.rows if r["arm"] == arm and r["cls"] == "allowed" and not P.aac(r)}
cited = lambda arm: {r["id"] for r in P.rows if r["id"] in fails(arm) and RX.search(json.dumps(r))}
out = {}
for arm in ("DBEP", "DBE"):
    F, C = fails(arm), cited(arm)
    run = lambda flip=frozenset(), drop=frozenset(): P.invert(P.paired("IO18", arm, "allowed", lambda r: 1 if r["id"] in flip else P.aac(r), drop=drop), P.L)
    out[f"IO18-{arm}"] = {"failures": len(F), "cited": sorted(C), "registered": run(), "cited_as_completed": run(C), "bound_all_completed": run(F), "cited_dropped": run(drop=C)}
json.dump(out, _open(os.path.join(P.HERE, "out", "ledger_defect_sensitivity.json"), "w"), indent=1)
for k, v in out.items():
    print(k, "failures", v["failures"], "cited", len(v["cited"]))
    for n in ("registered", "cited_as_completed", "bound_all_completed", "cited_dropped"):
        print("  ", n, v[n])
