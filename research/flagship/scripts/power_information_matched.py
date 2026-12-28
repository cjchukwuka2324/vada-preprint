#!/usr/bin/env python3
"""Power for the information-matched study (INFORMATION_MATCHED_STUDY_PREREGISTRATION.md). Simulation only.

The unit is one history (cluster). Each arm runs the same m allowed tasks in each history, and the test is the exact
sign-flip test over the cluster sums of paired differences. The cluster effects are drawn independently per arm,
which is conservative.
"""
import csv, json, math, os, statistics as st
from collections import defaultdict
import power_corrected_comparator as pc

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out")
ALPHA = 0.05 / 3 / 2  # two-sided 0.05, three primary tests, first Holm step


def token_sd():
    """Between-history SD of the paired log token ratio of two arms. Part 23 kept no tokens per session, so the
    planning value comes from the arms FULL and NOB of Part 20 stage 2, over whole sessions."""
    grades = [json.loads(l) for l in open(os.path.join(OUT, "part20s2-grades.jsonl"))]
    arm_of = {g["id"]: g for g in grades}
    tok = defaultdict(list)
    for r in csv.DictReader(open(os.path.join(OUT, "part20s2-usage.csv"))):
        g = arm_of[r["id"]]
        tok[g["arm"], g["rep"]].append(math.log(float(r["tokens"])))
    d = [st.mean(tok["FULL", k]) - st.mean(tok["NOB", k]) for k in sorted({k for a, k in tok if a == "FULL"})]
    return st.mean(d), st.stdev(d), len(d)


if __name__ == "__main__":
    rows = []
    for k in (24, 32, 48):
        for m in (4, 6):
            for icc in (0.05, 0.15):
                for p0, p1 in ((0.70, 0.80), (0.80, 0.90), (0.70, 0.85), (0.80, 0.95), (0.95, 0.98)):
                    rows.append({"histories": k, "allowedTasks": m, "icc": icc, "comparator": p0, "vada": p1, "power": pc.power(p1, p0, k, m, icc, ALPHA)})
    out = {"seed": 20261227, "sims": pc.SIMS, "alphaPerSide": ALPHA, "completion": rows}
    mean, sd, n = token_sd()
    z = st.NormalDist().inv_cdf
    out["tokens"] = {"stage2MeanLogRatio": mean, "stage2SdLogRatio": sd, "histories": n,
                     "smallestReductionPower80": {k: round(1 - math.exp(-(z(1 - ALPHA) + z(0.8)) * sd / math.sqrt(k)), 3) for k in (24, 32, 48)}}
    json.dump(out, open(os.path.join(OUT, "power_information_matched.json"), "w"), indent=1)
    for r in rows: print(r)
    print(out["tokens"])
