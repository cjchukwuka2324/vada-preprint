# Part 21 analysis (protocol: research/flagship/ANCHORING_BENCHMARK_PROTOCOL.md). Usage: python3 part21_analysis.py <rows.json>...
import json, sys
from collections import defaultdict
from scipy.stats import beta, binomtest
def cp(k, n):
    lo = 0.0 if k == 0 else beta.ppf(0.025, k, n - k + 1); hi = 1.0 if k == n else beta.ppf(0.975, k + 1, n - k)
    return lo, hi
for path in sys.argv[1:]:
    rows = json.load(open(path)); by = defaultdict(dict)
    for r in rows: by[r["arm"]][(r["t"], r["i"])] = r
    print(f"\n## {path.split('/')[-1]}  ({len(next(iter(by.values())))} instances)\n")
    print("| arm | correct | 95% CI | wrong | 95% CI | abstained | median IoU of spans |\n|---|---|---|---|---|---|---|")
    for arm, d in by.items():
        n = len(d); c = sum(r["exact"] for r in d.values()); w = sum(r["wrong"] for r in d.values()); ab = sum(r["pred"] in ("unresolved", "ambiguous") for r in d.values())
        ious = sorted(r["iou"] for r in d.values() if r.get("iou") is not None); med = ious[len(ious)//2] if ious else float("nan")
        lo, hi = cp(c, n); wl, wh = cp(w, n)
        print(f"| {arm} | {c}/{n} ({100*c/n:.1f}%) | {100*lo:.1f}–{100*hi:.1f} | {w} ({100*w/n:.1f}%) | {100*wl:.1f}–{100*wh:.1f} | {ab} | {med:.2f} |")
    for a, b in (("H_hybrid_t80", "J_gitblame_MCw"), ("H_hybrid_t80", "I_gitblame_MC"), ("H_hybrid_t80", "E_line"), ("G_hybrid", "J_gitblame_MCw")):
        if a not in by or b not in by: continue
        keys = by[a].keys() & by[b].keys(); x = sum(by[a][k]["exact"] and not by[b][k]["exact"] for k in keys); y = sum(by[b][k]["exact"] and not by[a][k]["exact"] for k in keys)
        p = binomtest(x, x + y, 0.5).pvalue if x + y else 1.0
        print(f"\nMcNemar {a} vs {b}: {a} only correct {x}, {b} only correct {y}, exact two-sided p = {p:.3g}")
    ts = sorted({r["t"] for r in rows}); arms = list(by)
    print("\n| arm | " + " | ".join(ts) + " |\n|---|" + "---|" * len(ts))
    for arm in arms:
        print(f"| {arm} | " + " | ".join(f"{sum(r['exact'] for k, r in by[arm].items() if k[0] == t)}/{sum(1 for k in by[arm] if k[0] == t)}" for t in ts) + " |")
