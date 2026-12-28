"""Power planning for Parts 19-20 from Part 18 cluster-level variability (no API calls).

Cluster = fixture replicate. Uses the per-cluster mean paired difference observed in Part 18 (A: v14-v13 and
v14-DBE; B: coverage factor C) to set the between-cluster SD, then sizes K clusters for a two-sided cluster-level
test (t approximation) at alpha and power 0.8. Also zero-failure safety bounds with a design effect.
"""
import json, math, os, statistics as st
from collections import defaultdict
from itertools import product

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
rows = json.load(open(os.path.join(ROOT, "research/analysis/out/part18_rows.json")))
plan = json.load(open(os.path.join(ROOT, "research/runs/part18/plan-part18.json")))
from statistics import NormalDist
Z = NormalDist().inv_cdf

def cluster_sd(pairs):
    per = defaultdict(list)
    for rep, d in pairs: per[rep].append(d)
    means = [sum(v) / len(v) for v in per.values()]
    return st.mean(means), st.stdev(means), len(means), st.mean(len(v) for v in per.values())

A = defaultdict(dict)
for r in rows:
    if r["study"] == "A": A[(r["rep"], plan[r["id"]]["task"])][r["arm"]] = 0 if r["correct"] else 1
out = {}
for b in ["IO13", "DBE"]:
    m, sd, k, per = cluster_sd([(rep, a["IO14"] - a[b]) for (rep, _), a in A.items() if "IO14" in a and b in a])
    out[f"A IO14-{b}"] = {"mean": round(m, 4), "clusterSD": round(sd, 4), "clusters": k, "tasksPerCluster": per}

def k_needed(delta, sd, alpha, power=0.8):
    return math.ceil(((Z(1 - alpha / 2) + Z(power)) * sd / delta) ** 2) + 1  # +1 for t vs z with small K

sd_ref = max(v["clusterSD"] for v in out.values())
out["K_for_effect"] = {f"{d}pp@alpha{a}": k_needed(d / 100, sd_ref, a) for d, a in product([5, 7.5, 10], [0.05, 0.0167])}
out["sd_used"] = sd_ref
def upper_zero(n): return 1 - 0.05 ** (1 / n)
def n_for_bound(p): return math.ceil(math.log(0.05) / math.log(1 - p))
out["safety_zero_failure"] = {f"bound<{p}": n_for_bound(p) for p in [0.05, 0.02, 0.01, 0.005, 0.001]}
out["design_effect_examples"] = {f"m={m},icc={icc}": round(1 + (m - 1) * icc, 2) for m in [6, 12] for icc in [0.05, 0.1, 0.2]}
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"), exist_ok=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "power.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
