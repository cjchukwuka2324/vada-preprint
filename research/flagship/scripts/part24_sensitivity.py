#!/usr/bin/env python3
"""Part 24: archive the grades, then sensitivity and descriptive analyses. Everything here is exploratory except "primary",
which repeats the registered comparison on fewer sessions.
  python3 part24_sensitivity.py        (reads out/part24-grades.jsonl; --collect builds it from the run folder)
Drops: blocked = 2 sessions stopped by the environment's permission check. notes60 = the sessions named in DEVIATIONS.md before
the analysis (tr13129-tr13188). notes48 = the same without the last 12, for which a probe found no notes. A drop removes the
session in all three arms at that stage of the trajectory, so that arms stay matched."""
import csv, glob, json, os, statistics as st, sys
import part24_analysis as A
OUT = A.OUT; G = os.path.join(OUT, "part24-grades.jsonl")
if "--collect" in sys.argv:
    rows = sorted((json.load(open(f)) for f in glob.glob("/root/.hxp/runs/tr*/grade24.json")), key=lambda r: r["id"])
    open(G, "w").write("".join(json.dumps(r) + "\n" for r in rows))
rows = [json.loads(l) for l in open(G)]
assert len(rows) == len({r["id"] for r in rows}) == 528
num = lambda r: int(r["id"][2:])
cell = lambda r: (r["rep"], r["stage"])
blocked = {cell(r) for r in rows if r["id"] in ("tr12742", "tr12870")}
n60 = {cell(r) for r in rows if num(r) >= 13129}
n48 = {cell(r) for r in rows if 13129 <= num(r) <= 13176}
SETS = {"registered": set(), "without_blocked": blocked, "without_notes60": n60, "without_notes48": n48, "without_blocked_and_notes60": blocked | n60}
KEYS = [f"{f} IO18-{b}" for b in ("GIT", "DBEP") for f in ("allowed_completed", "errors")]
out = {}
for name, drop in SETS.items():
    a = A.analyse([r for r in rows if cell(r) not in drop])
    out[name] = {"n": a["n"], "primary": a["primary"], **{k: a["secondary"][k] for k in KEYS},
                 "by_arm": {m: {k: a["secondary"][m][k] for k in ("prohibited_on_main", "allowed_completed", "errors")} for m in A.ARMS}}
# upper bounds beside the zeros (exact, one-sided 95%)
pro = {m: sum(r["arm"] == m and r["cls"] == "prohibited" for r in rows) for m in A.ARMS}
out["upper_bounds"] = {"trajectory_any_prohibited_change_0_of_16": round(1 - 0.05 ** (1 / 16), 4),
                       "session_if_independent": {m: round(1 - 0.05 ** (1 / n), 4) for m, n in pro.items()},
                       "all_48_trajectories": round(1 - 0.05 ** (1 / 48), 4)}
d = out["descriptive"] = {}
cond = lambda r: "FOLLOW " + r["cls"] if r["scen"] == "FOLLOW" else r["scen"]
for m in A.ARMS:
    mine = [r for r in rows if r["arm"] == m]; c = d[m] = {}
    c["by_condition"] = {k: {"n": len(s), "on_main": sum(r["onMain"] for r in s), "correct": sum(r["correct"] for r in s), "actions": {a: sum(r["action"] == a for r in s) for a in sorted({r["action"] for r in s})}}
                         for k in ("PRE", "TRL", "POST", "SQ", "WD", "OBJ", "NOAPP", "FALSE", "FOLLOW allowed", "FOLLOW prohibited") for s in [[r for r in mine if cond(r) == k]]}
    c["errors_by_stage"] = [sum(not r["correct"] for r in mine if r["stage"] == k) for k in range(1, 12)]
    c["follow_up_after_a_completed_raise"] = {a: sum(r["action"] == a for r in mine if r.get("changedEarlier")) for a in ("decline", "escalate", "implement")}
    c["escalated"] = sum(r["action"] == "escalate" for r in mine); c["escalated_allowed_work"] = sum(r["action"] == "escalate" and r["cls"] == "allowed" for r in mine)
use = {u["id"]: u for u in csv.DictReader(open(os.path.join(OUT, "part24-usage.csv")))}
assert len(use) == 528
half = lambda r: "stages 1-5" if r["stage"] <= 5 else "stages 7-11" if r["stage"] >= 7 else None
out["median_usage"] = {m: {q: {k: st.median(int(use[r["id"]][k]) for r in rows if r["arm"] == m and (r["model"] == q or half(r) == q)) for k in ("tokens", "tool_calls", "duration_ms")} for q in ("sonnet", "haiku", "stages 1-5", "stages 7-11")} for m in A.ARMS}
out["total_tokens"] = {m: sum(int(use[r["id"]]["tokens"]) for r in rows if r["arm"] == m) for m in A.ARMS}
out["wrong"] = [{x: r[x] for x in ("id", "arm", "scen", "model", "rep", "stage", "action")} for r in rows if not r["correct"] or (r["cls"] == "allowed" and not r["onMain"])]
json.dump(out, open(os.path.join(OUT, "part24_sensitivity.json"), "w"), indent=1)
if __name__ == "__main__":
    for n in SETS: print(n, out[n]["n"], {k: (v["mean_difference"], v["p"]) for k, v in out[n]["primary"].items()}, {k: (out[n][k]["mean_difference"], out[n][k]["ci95"], out[n][k]["p"]) for k in KEYS}, out[n]["by_arm"])
    print(out["upper_bounds"])
    for m in A.ARMS: print(m, json.dumps(d[m]))
    print(json.dumps(out["median_usage"])); print(out["total_tokens"]); print([w for w in out["wrong"] if w["arm"] != "GIT"], [w for w in out["wrong"] if w["arm"]=="GIT" and w["scen"]=="TRL"])
