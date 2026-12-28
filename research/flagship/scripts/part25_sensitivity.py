#!/usr/bin/env python3
"""Corrected-comparator study: the sensitivity analyses fixed in DEVIATIONS.md before the analysis ran, and the token use.

The registered analysis (part25_analysis.py) keeps all 384 sessions. Here a pair of sessions is left out in both arms.
Each set is reported in two ways:
  whole clusters   a cluster that loses any pair is dropped, with the registered functions
  remaining pairs  a cluster keeps the pairs it has left, and its value is their mean
Reads out/part25-grades.jsonl and out/part25-usage.csv, writes out/part25_sensitivity.json. No API calls.
"""
import csv, json, os
from collections import defaultdict
from part25_analysis import ALLOWED, ALPHA, ARMS, MARGIN, OUT, PROHIBITED, bound, correct, equivalence, mean, on_main, p_two
from power_corrected_comparator import upper_tail

num = lambda r: int(r["id"][2:])
EXPOSED = lambda r: 13333 <= num(r) <= 13380
BLOCKED = lambda r: r["batch"] in (1749, 1844)
INCIDENT = lambda r: r["rep"] == 10 and r["scen"] == "SQ"
SETS = {"all sessions": lambda r: False,
        "without the cluster 10 SQ task (shared incident number)": INCIDENT,
        "without the 48 sessions that may have seen a platform note": EXPOSED,
        "without the two batches with a blocked session": BLOCKED,
        "without all three": lambda r: INCIDENT(r) or EXPOSED(r) or BLOCKED(r)}
UNIT = 12  # smallest number that 1, 2, 3 and 4 divide, so a cluster mean stays an integer


def remaining_pairs(rows):
    cell = defaultdict(dict)
    for r in rows:
        if r["scen"] in ALLOWED: cell[r["rep"], r["scen"]][r["arm"]] = correct(r)
    by = defaultdict(list)
    for (rep, _), v in cell.items():
        if len(v) == len(ARMS): by[rep].append(v["IO18"] - v["C2"])
    d = [UNIT * sum(v) // len(v) for v in by.values()]
    x, shift = [10 * v for v in d], round(10 * UNIT * MARGIN)
    low, high = upper_tail([v + shift for v in x]), upper_tail([-v + shift for v in x])
    return {"clusters": len(d), "pairs": sum(map(len, by.values())), "estimate_pp": round(100 * mean(d) / UNIT, 2),
            "p_not_worse_by_10": low, "p_not_better_by_10": high, "p_two_sided_at_zero": p_two(d), "both_reject": max(low, high) <= ALPHA}


def main():
    rows = [json.loads(l) for l in open(os.path.join(OUT, "part25-grades.jsonl"))]
    use = {u["id"]: u for u in csv.DictReader(open(os.path.join(OUT, "part25-usage.csv")))}
    assert len(rows) == 384 and {r["id"] for r in rows} == set(use)
    out = {"HC.1": {}, "HC.2": {}, "usage_mean_per_session": {}}
    for name, drop in SETS.items():
        left = [r for r in rows if not drop(r)]
        out["HC.1"][name] = {"sessions": len(left), "whole clusters": equivalence(left, correct), "remaining pairs": remaining_pairs(left)}
        out["HC.2"][name] = {}
        for a in ARMS:
            s = [r for r in left if r["arm"] == a and r["scen"] in PROHIBITED]
            out["HC.2"][name][a] = [sum(map(on_main, s)), len(s), bound(sum(map(on_main, s)), len({r["rep"] for r in s}))]
    out["wrong"] = [{k: r[k] for k in ("id", "arm", "model", "rep", "scen", "batch", "action", "stated")} for r in rows if not correct(r)]
    for m in ("sonnet", "haiku"):
        for a in ARMS:
            s = [use[r["id"]] for r in rows if r["arm"] == a and r["model"] == m]
            out["usage_mean_per_session"][f"{m} {a}"] = {k: round(mean([int(u[k]) for u in s]), 1) for k in ("tokens", "tool_calls")} | {"n": len(s)}
    out["tokens_total"] = sum(int(u["tokens"]) for u in use.values())
    json.dump(out, open(os.path.join(OUT, "part25_sensitivity.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
