#!/usr/bin/env python3
"""Power for the corrected-comparator study (CORRECTED_COMPARATOR_PROTOCOL.md). Simulation only, no agent data.

Outcome: correct action, one session per arm x condition x cluster. Cluster effects are beta-binomial with the
given intraclass correlation, drawn independently per arm (conservative: a shared cluster effect would cancel in
the paired difference). The test is the exact sign-flip test over cluster sums of paired differences.
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RNG = np.random.default_rng(20261227)
SIMS = 2000


def upper_tail(x):
    """Exact one-sided sign-flip p-value for integer cluster sums (large positive sum is extreme)."""
    x = [abs(int(v)) for v in x], int(sum(x))
    mags, obs = x
    dist, off = np.ones(1), 0
    for m in mags:
        if m == 0:
            continue
        new = np.zeros(len(dist) + 2 * m)
        new[: len(dist)] += dist / 2
        new[2 * m:] += dist / 2
        dist, off = new, off + m
    return float(dist[max(0, obs + off):].sum())


def draw(p, k, m, icc):
    if p >= 1:
        return np.full(k, m)
    c = (1 - icc) / icc
    return RNG.binomial(m, RNG.beta(p * c, (1 - p) * c, size=k))


def power(p1, p0, k, m, icc, alpha, margin=0.0):
    """Share of simulated studies rejecting 'arm1 - arm0 <= -margin' at one-sided alpha."""
    shift, hits = round(margin * 20 * m), 0
    for _ in range(SIMS):
        d = 20 * (draw(p1, k, m, icc) - draw(p0, k, m, icc)) + shift
        hits += upper_tail(d) <= alpha
    return round(hits / SIMS, 3)


if __name__ == "__main__":
    out = {"sims": SIMS, "seed": 20261227, "superiority": [], "equivalence": []}
    for k in (16, 24, 32):
        for icc in (0.05, 0.1):
            for p0, p1 in ((0.875, 0.97), (0.90, 0.97), (0.92, 0.97)):
                out["superiority"].append({"clusters": k, "allowedConditions": 4, "icc": icc, "frozen": p0, "corrected": p1,
                                           "power": power(p1, p0, k, 4, icc, 0.0125)})
            for margin in (0.05, 0.10):
                one_side = power(0.97, 0.97, k, 4, icc, 0.0125, margin)
                out["equivalence"].append({"clusters": k, "icc": icc, "both": 0.97, "margin": margin, "powerOneSide": one_side,
                                           "powerBothSidesAtLeast": round(max(0, 2 * one_side - 1), 3)})
    json.dump(out, open(os.path.join(HERE, "..", "out", "power_corrected_comparator.json"), "w"), indent=1)
    for key in ("superiority", "equivalence"):
        print(key)
        for r in out[key]:
            print("  ", r)
