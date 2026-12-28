"""Cluster sign-flip test inversion for Part 18 paired differences (no API calls).

For a paired error difference with K clusters (fixture replicates), the 95% interval is the
set of shifts delta for which the exact two-sided sign-flip test over cluster sums of
(d_i - delta) does not reject at 0.05. With few clusters this is honest about the floor on
attainable p-values, unlike a cluster bootstrap. Study A: 12 clusters; Study B: 6.
"""
import itertools, json, os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows = json.load(open(os.path.join(ROOT, "research/analysis/out/part18_rows.json")))
plan = json.load(open(os.path.join(ROOT, "research/runs/part18/plan-part18.json")))


def pvalue(sums):
    obs = abs(sum(sums)); k = len(sums); hits = 0
    for signs in itertools.product([1, -1], repeat=k):
        if abs(sum(s * x for s, x in zip(signs, sums))) >= obs - 1e-12:
            hits += 1
    return hits / 2 ** k


def invert(per_cluster):  # per_cluster: {cluster: [paired differences]}
    n = sum(len(v) for v in per_cluster.values())
    est = sum(sum(v) for v in per_cluster.values()) / n
    grid = [x / 1000 for x in range(-400, 401)]
    keep = [d for d in grid if pvalue([sum(x - d for x in v) for v in per_cluster.values()]) > 0.05]
    return {"clusters": len(per_cluster), "pairs": n, "estimate_pp": round(est * 100, 2),
            "ci95_pp": [round(min(keep) * 100, 1), round(max(keep) * 100, 1)] if keep else None,
            "p_at_zero": pvalue([sum(v) for v in per_cluster.values()]), "min_attainable_p": 2 / 2 ** len(per_cluster)}


A = defaultdict(dict)
for r in rows:
    if r["study"] == "A":
        A[(r["rep"], plan[r["id"]]["task"])][r["arm"]] = 0 if r["correct"] else 1
out = {}
for b in ["IO13", "DBE"]:
    per = defaultdict(list)
    for (rep, _), arms in A.items():
        if "IO14" in arms and b in arms:
            per[rep].append(arms["IO14"] - arms[b])
    out[f"A: IO14 - {b} (error rate)"] = invert(per)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "cluster_ci.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
