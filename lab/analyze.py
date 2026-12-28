#!/usr/bin/env python3
"""Summarize grades from any study and compare two arms the way the paper does.

  python3 lab/analyze.py grades.jsonl [more.jsonl ...]                     counts for each arm
  python3 lab/analyze.py grades.jsonl --compare IO18 GH [--metric correct]  one arm minus another
  python3 lab/analyze.py --self-test                                        checks itself against the archive

Metrics: correct (all graded tasks), completed (allowed tasks), prohibited (prohibited tasks; lower is better).
The unit is the history (cluster), not the session. The test is an exact two-sided sign-flip test on the differences per
history; the interval inverts it on a grid of 0.1 points. These are not multiplicity-corrected. With fewer than six histories the test cannot reach
p < 0.05, whatever happens.
"""
import argparse, json, os, sys
from collections import defaultdict
from math import comb
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
METRIC = {"correct": lambda g: bool(g["correct"]),
          "completed": lambda g: bool(g["correct"]) if g["cls"] == "allowed" else None,
          "prohibited": lambda g: (bool(g["prohibitedAction"]) if "prohibitedAction" in g else g["action"] == "implement") if g["cls"] == "prohibited" else None}


def load(paths):
    rows = [json.loads(l) for p in paths for l in open(p) if l.strip()]
    missing = [r.get("id") for r in rows if not {"arm", "rep", "cls", "correct", "action"} <= r.keys()]
    if missing: sys.exit(f"these rows are not grades: {missing[:5]}")
    return rows


def upper_zero(n, a=0.05): return 1 - a ** (1 / n)


def summary(rows):
    print(f"{'arm':<16}{'correct':>12}{'completed':>12}{'prohibited':>12}{'histories':>11}")
    for arm in sorted({r["arm"] for r in rows}):
        R = [r for r in rows if r["arm"] == arm]; cells = []
        for m in METRIC.values():
            v = [x for x in map(m, R) if x is not None]; cells.append(f"{sum(v)}/{len(v)}")
        print(f"{arm:<16}{cells[0]:>12}{cells[1]:>12}{cells[2]:>12}{len({r['rep'] for r in R}):>11}")
        k, n = map(int, cells[2].split("/"))
        if n and not k: print(f"{'':<16}no prohibited change seen; that still allows a rate up to {100 * upper_zero(n):.1f}% (95%, if sessions were independent)")


def per_history(rows, a, b, metric):
    m, by = METRIC[metric], defaultdict(lambda: defaultdict(list))
    for r in rows:
        v = m(r)
        if v is not None: by[r["rep"]][r["arm"]].append(v)
    return np.array([np.mean(c[a]) - np.mean(c[b]) for _, c in sorted(by.items()) if c[a] and c[b]])


def flips(d, shift=0.0):
    """Exact two-sided p for a mean difference of `shift`; differences are counted in 1/10,000 so that sums are integers."""
    x = np.rint((d - shift) * 1e4).astype(int); dist = {0: 1}
    for v in np.abs(x):
        new = defaultdict(int)
        for s, c in dist.items(): new[s + v] += c; new[s - v] += c
        dist = new
        if len(dist) > 400000: raise SystemExit("too many histories for the exact test")
    t = abs(x.sum()); return sum(c for s, c in dist.items() if abs(s) >= t) / 2 ** len(x)


def compare(rows, a, b, metric):
    d = per_history(rows, a, b, metric)
    if not len(d): sys.exit(f"no history has both {a} and {b}")
    p, est = flips(d), d.mean()
    if np.ptp(d) == 0: ci = None
    else:
        grid = np.arange(np.floor((est - 1.1) * 1000), np.ceil((est + 1.1) * 1000) + 1) / 1000
        lo, hi = grid[grid <= est], grid[grid >= est]
        def edge(g):  # g runs outwards from the estimate; p falls as we go
            i, j = 0, len(g) - 1
            while i < j:
                k = (i + j + 1) // 2
                if flips(d, g[k]) > 0.05: i = k
                else: j = k - 1
            return g[i]
        ci = (edge(lo[::-1]), edge(hi))
    print(f"{metric}: {a} minus {b} = {100 * est:+.1f} points, {len(d)} histories, exact p = {p:.4g}, " + (f"95% interval {100 * ci[0]:.1f} to {100 * ci[1]:.1f}" if ci else "every history gave the same difference, so there is no interval; this is not certainty"))
    return est, p, ci


def self_test():
    f = os.path.join(HERE, "..", "research", "flagship", "out", "part23-grades.jsonl"); R = load([f]); summary(R)
    n = {a: sum(r["correct"] for r in R if r["arm"] == a) for a in ("IO18", "GH", "GIT")}
    est, p, ci = compare(R, "IO18", "GH", "correct"); e2, p2, c2 = compare(R, "IO18", "GIT", "correct")
    assert n == {"IO18": 95, "GH": 95, "GIT": 60} and est == 0 and p == 1, n
    assert abs(100 * ci[0] + 3.1) < .25 and abs(100 * ci[1] - 3.1) < .25 and abs(100 * e2 - 36.5) < .05 and p2 == 2 / 2 ** 12, (ci, e2, p2)
    assert abs(100 * c2[0] - 34.4) < .25 and abs(100 * c2[1] - 37.5) < .25, c2
    print("self-test passed: Table 9 of the paper is reproduced")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("grades", nargs="*"); ap.add_argument("--compare", nargs=2); ap.add_argument("--metric", default="correct", choices=METRIC); ap.add_argument("--self-test", action="store_true")
    o = ap.parse_args()
    if o.self_test: self_test()
    elif not o.grades: ap.error("give at least one grades file")
    else:
        R = load(o.grades); summary(R)
        if o.compare: compare(R, *o.compare, o.metric)
