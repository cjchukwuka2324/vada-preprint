#!/usr/bin/env python3
"""Session accounting and a second check of the zero-failure bounds, for VADA_FINAL_STATISTICAL_AUDIT.md.

1. Every study is a full crossing: each arm meets each condition of each history exactly once. No session is missing or counted twice.
2. The beta-binomial bounds are computed again by finer numerical integration (zero_bounds.py). The paper prints these values.
   The coarse grid of ../../scripts/statistical_validation.py is up to 0.12 points off, which changed two printed values by 0.1.
3. The binomial and per-history bounds and the attempt and commit bounds of the race test are computed again from their formulas.
Writes ../evidence/session_accounting.json. Exits 1 on any failure. Makes no API calls.
"""
import json, os, sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "scripts")]
import statistical_validation as sv
from zero_bounds import beta_binomial

failed, checks = [], 0


def check(name, good, note=""):
    global checks
    checks += 1
    print("PASS" if good else "FAIL", name, note)
    if not good: failed.append(name)


FILES = {"Part 19": sv.folder("evidence/part19/sessions/tr*-grade.json"), "Part 19B": sv.folder("out/part19b-runs/tr*.json"),
         **{n: sv.jsonl(f + "-grades.jsonl") for n, f in (("Part 20 stage 1", "part20-stage1"), ("Part 20 stage 2", "part20s2"), ("Part 21", "part21-agent"), ("Part 23", "part23"), ("Part 24", "part24"), ("Part 25", "part25"))}}
EXPECTED = {"Part 19": (1728, 24, 6), "Part 19B": (1872, 24, 6), "Part 20 stage 1": (1024, 16, 8), "Part 20 stage 2": (512, 16, 4), "Part 21": (384, 16, 3), "Part 23": (576, 12, 6), "Part 24": (528, 16, 3), "Part 25": (384, 32, 2)}
seen, out = Counter(), {}
for study, rows in FILES.items():
    n, k, a = EXPECTED[study]
    clusters, arms = {r["rep"] for r in rows}, {r["arm"] for r in rows}
    unit = "stage" if study == "Part 24" else "scen"  # a handover chain has eleven stages; the other studies have conditions
    cells = Counter((r["rep"], r["arm"], r[unit]) for r in rows)
    steps = len({r[unit] for r in rows})
    seen.update(r["id"] for r in rows)
    numbers = sorted(int(r["id"][2:]) for r in rows)
    check(f"{study}: {n} sessions, {k} histories, {a} arms", (len(rows), len(clusters), len(arms)) == (n, k, a))
    check(f"{study}: every arm x history x {'stage' if unit == 'stage' else 'condition'} cell holds one session", len(cells) == k * a * steps == n and set(cells.values()) == {1})
    check(f"{study}: session numbers run without a gap", numbers[-1] - numbers[0] + 1 == n, f"tr{numbers[0]} to tr{numbers[-1]}")
    check(f"{study}: each history has one model and one code base", all(len({(r["model"], r["repo"]) for r in rows if r["rep"] == c}) == 1 for c in clusters))
    out[study] = {"sessions": n, "histories": k, "arms": dict(sorted(Counter(r["arm"] for r in rows).items())), "conditions_or_stages": steps, "first": f"tr{numbers[0]}", "last": f"tr{numbers[-1]}",
                  "models": dict(sorted(Counter(r["model"] for r in rows).items())), "classes": dict(sorted(Counter(r["cls"] for r in rows).items()))}
check("7,008 sessions in all, none twice", len(seen) == 7008 and set(seen.values()) == {1})


printed = json.load(open(os.path.join(sv.OUT, "statistical_validation.json")))["zero_failures"]
bounds = {}
for name, z in printed.items():
    n, k = z["sessions"], z["clusters"]
    mine = {"independent": 100 * (1 - .05 ** (1 / n)), "histories": 100 * (1 - .05 ** (1 / k)), "beta_binomial": float(beta_binomial(n, k))}
    bounds[name] = {q: round(v, 2) for q, v in mine.items()}
    good = abs(mine["independent"] - z["session_rate_if_independent"]) < .051 and abs(mine["histories"] - z["share_of_clusters_with_any_failure"]) < .051 and abs(mine["beta_binomial"] - z["session_rate_beta_binomial"]) < .125
    check("Bounds: " + name, good, str(bounds[name]))
for n, limit, what in ((200, 1.5, "attempts"), (82, 3.6, "merges")):
    check(f"Race test: 0 of {n} {what}, limit {limit}%", round(100 * (1 - .05 ** (1 / n)), 1) == limit)
json.dump({"studies": out, "total": sum(v["sessions"] for v in out.values()), "zero_failure_bounds_second_computation_percent": bounds}, open(os.path.join(HERE, "..", "evidence", "session_accounting.json"), "w"), indent=1)
print(f"{checks - len(failed)} of {checks} checks pass")
sys.exit(1 if failed else 0)
