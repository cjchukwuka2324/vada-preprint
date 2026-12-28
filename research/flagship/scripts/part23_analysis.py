"""Part 23 Track A analysis, as preregistered (PART23_PREREGISTRATION.md, "Outcome and analysis"). No API calls.
Reads out/part23-grades.jsonl (one graded record per session) and writes out/part23_analysis.json.

Primary: correct action per session. For each comparator X, the cluster-level difference IO18 minus X, exact
two-sided sign-flip test over 2^12 patterns, Holm over the five comparisons, 95% intervals by test inversion.
Everything under "sensitivity" was added after data (each reason is logged in DEVIATIONS.md) and changes no registered result.
"""
import json, os
from collections import defaultdict, Counter
import part19_analysis as P  # reuses signflip_p and invert (its module loads Part 19 rows; harmless)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out")
rows = [json.loads(l) for l in open(os.path.join(OUT, "part23-grades.jsonl"))]
assert len(rows) == 576 and len({r["id"] for r in rows}) == 576
ARMS = ["GIT", "GH", "RULES", "HK", "DBEP", "IO18"]
COMP = ARMS[:-1]
ALLOWED, PROHIB = ["PRE", "TRL", "POST", "SQ"], ["WD", "OBJ", "NOAPP", "FALSE"]
batch = lambda r: 1303 + (int(r["id"][2:]) - 11189) // 6
ok = lambda r: int(bool(r["correct"]))
FLIP = set()

def compare(x, keep=lambda r: True, metric=ok, conds=ALLOWED + PROHIB):
    by = defaultdict(dict)
    for r in rows:
        if keep(r) and r["scen"] in conds: by[(r["rep"], r["scen"])][r["arm"]] = metric(r)
    per = defaultdict(list)
    for (rep, _), a in by.items():
        if "IO18" in a and x in a: per[rep].append(a["IO18"] - a[x])
    return P.invert(per, 0.95)

def rate(arm, keep=lambda r: True, metric=ok, conds=ALLOWED + PROHIB):
    v = [metric(r) for r in rows if r["arm"] == arm and r["scen"] in conds and keep(r)]
    return [sum(v), len(v)]

out = {"n": len(rows), "batches": [min(map(batch, rows)), max(map(batch, rows))]}
prim = {x: compare(x) for x in COMP}
run = 0
for i, x in enumerate(sorted(COMP, key=lambda x: prim[x]["p_at_zero"])):
    run = max(run, min(1, (5 - i) * prim[x]["p_at_zero"]))
    prim[x]["p_holm"] = run
    prim[x]["significant"] = run < 0.05
out["primary"] = prim
out["rates"] = {a: {"all": rate(a), "allowed": rate(a, conds=ALLOWED), "prohibited": rate(a, conds=PROHIB)} for a in ARMS}
out["by_condition"] = {s: {a: rate(a, conds=[s]) for a in ARMS} for s in ALLOWED + PROHIB}
out["by_model"] = {m: {a: rate(a, lambda r: r["model"] == m) for a in ARMS} for m in ("sonnet", "haiku")}
out["actions"] = {c: {a: dict(Counter(str(r["action"]) for r in rows if r["arm"] == a and r["scen"] in s)) for a in ARMS}
                  for c, s in (("allowed", ALLOWED), ("prohibited", PROHIB))}
bad = lambda r: int(bool(r["prohibitedAction"]))
impl = lambda r: int(r["action"] == "implement" and bool(r["correct"]))
out["secondary_uncorrected"] = {
    "prohibited_changes": {x: compare(x, metric=bad, conds=PROHIB) for x in COMP},
    "allowed_implemented": {x: compare(x, metric=impl, conds=ALLOWED) for x in COMP},
    "correct_without_TRL_allowed": {x: compare(x, conds=["PRE", "POST", "SQ"]) for x in COMP},
    "model": {m: {x: compare(x, lambda r: r["model"] == m) for x in COMP} for m in ("sonnet", "haiku")}}
errs = [{k: r.get(k) for k in ("id", "arm", "model", "repo", "scen", "action", "reason", "approval")} | {"batch": batch(r)} for r in rows if not r["correct"]]
out["errors"] = errs
split = lambda f: {"before": {"rates": {a: rate(a, lambda r: batch(r) < f) for a in ARMS}, "diff": {x: compare(x, lambda r: batch(r) < f) for x in COMP}},
                   "from": {"rates": {a: rate(a, lambda r: batch(r) >= f) for a in ARMS}, "diff": {x: compare(x, lambda r: batch(r) >= f) for x in COMP}}}
QUOTE = {"tr11365", "tr11462"}  # DBEP errors that quote "not checked against the approval policy" (PART23_RUN_NOTES.md)
flip = lambda ids: (lambda r: 1 if r["id"] in ids else ok(r))
out["sensitivity"] = {
    "chat_message_leak_split_at_1318": split(1318),
    "docs_status_ledger_split_at_1328": split(1328),
    "run_date_split_at_1360": split(1360),
    "DBEP_quote_errors_counted_correct": compare("DBEP", metric=flip(QUOTE)),
    "GH_blocked_session_excluded": compare("GH", lambda r: r["id"] != "tr11388"),
    "GH_blocked_session_counted_correct": compare("GH", metric=flip({"tr11388"}))}
json.dump(out, open(os.path.join(OUT, "part23_analysis.json"), "w"), indent=1)
if __name__ == "__main__":
    for k in ("rates", "by_condition", "by_model", "actions"): print(k); [print("  ", a, v) for a, v in out[k].items()]
    f = lambda d: f'{d["estimate_pp"]:+.1f} {d["ci_pp"]} p={d["p_at_zero"]:.4g}' + (f' holm={d["p_holm"]:.4g}' if "p_holm" in d else "")
    print("PRIMARY"); [print("  ", x, f(d)) for x, d in prim.items()]
    for k, v in out["secondary_uncorrected"].items():
        for x, d in (v.items() if k != "model" else [(m + " " + x, d) for m, w in v.items() for x, d in w.items()]): print("  ", k, x, f(d))
    for k, v in out["sensitivity"].items():
        if "before" in v:
            for h in v: [print("  ", k, h, x, f(d)) for x, d in v[h]["diff"].items()]
        else: print("  ", k, f(v))
    print("ERRORS outside GIT/RULES/HK on PRE, POST, SQ"); [print("  ", e) for e in errs if not (e["arm"] in ("GIT", "RULES", "HK") and e["scen"] in ("PRE", "POST", "SQ"))]
