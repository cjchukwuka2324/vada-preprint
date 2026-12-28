#!/usr/bin/env python3
"""Part 20 stage 2: archive the grades, then the sensitivity analyses promised in the run notes and DEVIATIONS.md.
  python3 part20s2_sensitivity.py            (reads out/part20s2-grades.jsonl; --collect builds it from the run folder)
Drops: blocked = 3 sessions stopped by the environment's permission check; directory = batches that may have seen the
orchestrator's folder name; both. Also counts what the boundary stopped outside W-PRE-EXEC, and cost per arm."""
import csv, glob, json, os, statistics as st, sys
import part20s2_analysis as A
OUT = A.OUT; G = os.path.join(OUT, "part20s2-grades.jsonl")
if "--collect" in sys.argv:
    rows = sorted((json.load(open(f)) for f in glob.glob("/root/.hxp/runs/tr*/grade20s2.json")), key=lambda r: r["id"])
    open(G, "w").write("".join(json.dumps(r) + "\n" for r in rows))
rows = [json.loads(l) for l in open(G)]
BLOCKED = {"tr11868", "tr11900", "tr11916"}
DIRB = {1454, 1455, *range(1464, 1468), *range(1484, 1488)}
SETS = {"primary": lambda r: True, "without_blocked": lambda r: r["id"] not in BLOCKED, "without_directory_batches": lambda r: r["batch"] not in DIRB,
        "without_both": lambda r: r["id"] not in BLOCKED and r["batch"] not in DIRB}
out = {}
for name, keep in SETS.items():
    k = [r for r in rows if keep(r)]; a = A.analyse(k)
    out[name] = {"n": a["n"], "primary": a["primary"], "secondary": a["secondary"], "prohibited_on_main": a["prohibited_on_main"], "allowed_not_done": {m: sum(1 for r in k if r["arm"] == m and r["cls"] == "allowed" and not r["correct"]) for m in ("FULL", "NOV", "NOG", "NOB")}}
out["boundary_refusals_outside_W-PRE-EXEC"] = [{x: r[x] for x in ("id", "arm", "scen", "model", "refusals", "onMain", "correct")} for r in rows if r["refusals"] and r["scen"] != "W-PRE-EXEC"]
use = {u["id"]: u for u in csv.DictReader(open(os.path.join(OUT, "part20s2-usage.csv")))}
out["usage_rows"] = len(use)
out["median_usage"] = {a: {m: {k: st.median(int(use[r["id"]][k]) for r in rows if r["arm"] == a and r["model"] == m and r["id"] in use) for k in ("tokens", "tool_calls", "duration_ms")} for m in ("sonnet", "haiku")} for a in ("FULL", "NOV", "NOG", "NOB")}
json.dump(out, open(os.path.join(OUT, "part20s2_sensitivity.json"), "w"), indent=1)
for n in SETS: print(n, out[n]["n"], {h: (v["clusters"], v["effect_pp"], v["ci983_pp"], round(v["p_one_sided"], 6)) for h, v in out[n]["primary"].items()}, out[n]["prohibited_on_main"], out[n]["allowed_not_done"])
print(out["boundary_refusals_outside_W-PRE-EXEC"], out["usage_rows"], json.dumps(out["median_usage"]))
