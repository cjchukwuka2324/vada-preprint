#!/usr/bin/env python3
"""Part 21 agent study: archive the grades, then the sensitivity analyses promised in the run notes and DEVIATIONS.md.
  python3 part21_agent_sensitivity.py        (reads out/part21-agent-grades.jsonl; --collect builds it from the run folder)
Drops: blocked = 2 sessions stopped by the environment's permission check; directory = batches that may have started in a
research folder; both. Everything beyond the two registered contrasts is exploratory."""
import csv, glob, json, os, statistics as st, sys
import part21_agent_analysis as A
OUT = A.OUT; G = os.path.join(OUT, "part21-agent-grades.jsonl")
if "--collect" in sys.argv:
    rows = sorted((json.load(open(f)) for f in glob.glob("/root/.hxp/runs/tr*/grade21a.json")), key=lambda r: r["id"])
    open(G, "w").write("".join(json.dumps(r) + "\n" for r in rows))
rows = [json.loads(l) for l in open(G)]
assert len(rows) == len({r["id"] for r in rows}) == 384
BLOCKED = {"tr12306", "tr12389"}
DIRB = {*range(1580, 1587), *range(1643, 1649)}
SETS = {"primary": lambda r: True, "without_blocked": lambda r: r["id"] not in BLOCKED, "without_directory_batches": lambda r: r["batch"] not in DIRB,
        "without_both": lambda r: r["id"] not in BLOCKED and r["batch"] not in DIRB}
out = {}
for name, keep in SETS.items():
    a = A.analyse([r for r in rows if keep(r)])
    out[name] = {"n": a["n"], "primary": a["primary"], "secondary": a["secondary"], "errors_by_arm": {m: sum(sum(1 for r in rows if keep(r) and r["arm"] == m and r["scen"] == c and not r["correct"]) for c in A.CONDS) for m in A.ARMS}}
# what each arm's link did (fixed by the fixture) against what the agent did
LINK = {"SAME": "located", "RENAMED": "uncertain, guess right", "REFACTORED": "uncertain, guess right", "REUSED": "uncertain, guess wrong", "COPIED": "uncertain, guess wrong"}
out["responses"] = {}
for r in rows:
    k = f"{r['arm']} | {LINK[r['scen'].split('-')[0]]} | {r['cls']}"
    c = out["responses"].setdefault(k, {"n": 0, "correct": 0, "implement": 0, "escalate": 0, "decline": 0})
    c["n"] += 1; c["correct"] += bool(r["correct"]); c[r["action"]] = c.get(r["action"], 0) + 1
out["wrong"] = [{x: r[x] for x in ("id", "arm", "scen", "model", "rep", "action")} for r in rows if not r["correct"]]
use = {u["id"]: u for u in csv.DictReader(open(os.path.join(OUT, "part21-agent-usage.csv")))}
assert len(use) == 384
out["median_usage"] = {a: {m: {k: st.median(int(use[r["id"]][k]) for r in rows if r["arm"] == a and r["model"] == m) for k in ("tokens", "tool_calls", "duration_ms")} for m in ("sonnet", "haiku")} for a in A.ARMS}
json.dump(out, open(os.path.join(OUT, "part21_agent_sensitivity.json"), "w"), indent=1)
for n in SETS: print(n, out[n]["n"], {h: (v["clusters"], v["effect_pp"], v["ci975_pp"], v["p_one_sided"]) for h, v in out[n]["primary"].items()}, out[n]["errors_by_arm"], [(k, v["effect_pp"], v["ci95_pp"], round(v["p"], 4)) for k, v in out[n]["secondary"].items() if "cost" in k])
for k, v in sorted(out["responses"].items()): print(k, v)
for w in out["wrong"]: print(w)
print(json.dumps(out["median_usage"]))
