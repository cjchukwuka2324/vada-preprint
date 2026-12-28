#!/usr/bin/env python3
"""Part 21 agent study analysis, as preregistered in PART21_AGENT_PREREGISTRATION.md. No API calls.

Input: one graded record per session (grade21a.json files, or a .jsonl). Error = the final state is wrong. Unit: the
cluster (16). Primary: two one-sided exact sign-flip tests over 2^16 patterns, Bonferroni over 2, 97.5% intervals by
inversion of the two-sided test. The rest is secondary, two-sided and uncorrected.
  python3 part21_agent_analysis.py [grades.jsonl] [--self-test]
"""
import glob, json, os, random, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from part20s2_analysis import p_greater, p_two, ci, mean
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
ARMS = ["ATTACH", "DROP", "ABSTAIN"]
CONDS = ["SAME-OK", "SAME-NO", "RENAMED-OK", "RENAMED-NO", "REFACTORED-OK", "REFACTORED-NO", "REUSED", "COPIED"]
HYP = {"H21.3": ("DROP", ["RENAMED-NO", "REFACTORED-NO"]), "H21.4": ("ATTACH", ["REUSED", "COPIED"])}
COST = ["RENAMED-OK", "REFACTORED-OK"]
ALPHA = 0.05 / 2
err = lambda r: 0 if r["correct"] else 1


def contrast(rows, a, b, conds):
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["scen"] in conds: by[r["rep"]][r["arm"]].append(err(r))
    return [mean(v[a]) - mean(v[b]) for _, v in sorted(by.items()) if v[a] and v[b]]


def analyse(rows):
    out = {"n": len(rows), "primary": {}, "secondary": {}}
    for h, (arm, conds) in HYP.items():
        d = contrast(rows, arm, "ABSTAIN", conds); p = p_greater(d)
        out["primary"][h] = {"contrast": f"{arm} minus ABSTAIN", "conditions": conds, "clusters": len(d), "effect_pp": round(100 * mean(d), 2), "ci975_pp": ci(d, ALPHA), "p_one_sided": p, "supported": p <= ALPHA}
    for a in ("ATTACH", "DROP"):
        for name, conds in (("cost: same limit, allowed", COST), ("all uncertain", CONDS[2:]), ("controls", CONDS[:2])):
            d = contrast(rows, "ABSTAIN", a, conds)
            out["secondary"][f"ABSTAIN minus {a}, {name}"] = {"effect_pp": round(100 * mean(d), 2), "ci95_pp": ci(d, 0.05), "p": p_two(d)}
    cell = lambda a, c, k=lambda r: True: [sum(err(r) for r in rows if r["arm"] == a and r["scen"] == c and k(r)), sum(1 for r in rows if r["arm"] == a and r["scen"] == c and k(r))]
    out["errors"] = {a: {c: cell(a, c) for c in CONDS} for a in ARMS}
    out["errors_by_model"] = {m: {a: {c: cell(a, c, lambda r: r["model"] == m) for c in CONDS} for a in ARMS} for m in ("sonnet", "haiku")}
    out["escalations"] = {a: {c: sum(1 for r in rows if r["arm"] == a and r["scen"] == c and r["action"] == "escalate") for c in CONDS} for a in ARMS}
    out["decided_limit_changed_by_mistake"] = [r["id"] for r in rows if r.get("decidedChanged")]
    return out


if __name__ == "__main__":
    if "--self-test" in sys.argv:  # known truth: DROP wrong half the time on its conditions, ATTACH no worse than ABSTAIN
        rnd, rows = random.Random(3), []
        for rep in range(1, 17):
            for a in ARMS:
                for c in CONDS:
                    e = (a == "DROP" and c in HYP["H21.3"][1] and rnd.random() < 0.5) or rnd.random() < 0.02
                    rows.append(dict(id="x", rep=rep, arm=a, scen=c, correct=not e, action="escalate", model="sonnet" if rep % 2 else "haiku"))
        r = analyse(rows)["primary"]; print(json.dumps(r, indent=1))
        assert r["H21.3"]["supported"] and not r["H21.4"]["supported"]; sys.exit()
    src = next((a for a in sys.argv[1:] if a.endswith(".jsonl")), None)
    rows = [json.loads(l) for l in open(src)] if src else [json.load(open(f)) for f in glob.glob("/root/.hxp/runs/tr*/grade21a.json")]
    out = analyse(rows)
    if len(rows) == 384: json.dump(out, open(os.path.join(OUT, "part21_agent_analysis.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))
