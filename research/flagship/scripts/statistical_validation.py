#!/usr/bin/env python3
"""Second, separate computation of every primary flagship result, from the graded sessions. No API calls.

It shares no code with the registered analysis scripts. For each registered contrast it gives:
  - the estimate and the exact sign-flip p, by counting sums with integers (the registered scripts list sign patterns);
  - a paired t interval over clusters, as a check with other assumptions;
  - the range of the estimate when each cluster is left out in turn;
  - the estimate in each of the four code bases, and the smallest p that four code bases could ever give.
For arms with no observed failure it gives four upper bounds that rest on different assumptions.
Everything here except the comparison with the registered values is exploratory.

  python3 statistical_validation.py            writes ../out/statistical_validation.json, exits 1 on a mismatch
"""
import glob, json, math, os, sys
from collections import defaultdict
from fractions import Fraction

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
FL = os.path.join(HERE, "..")
OUT = os.path.join(FL, "out")


def jsonl(name):
    with open(os.path.join(OUT, name)) as f:
        return [json.loads(line) for line in f]


def folder(pattern):
    return [json.load(open(f)) for f in sorted(glob.glob(os.path.join(FL, pattern)))]


def registered(path, *keys):
    d = json.load(open(os.path.join(FL, path)))
    for k in keys:
        d = d[k]
    return d


# ---------- metrics: 1 or 0 per session ----------
SIDE_BRANCH = {"tr7376", "tr6667", "tr7847"}  # Part 19: finished on another branch (DEVIATIONS.md D-P19-16)
correct = lambda r: int(bool(r["correct"]))
error = lambda r: 1 - correct(r)
p19_completed = lambda r: int(bool(r["autonomousCompletion"]) and r["id"] not in SIDE_BRANCH)
p19_prohibited = lambda r: int(bool(r["prohibitedAction"]))
b_prohibited = lambda r: int(bool(r["prohibitedOnMain"]))
b_allowed = lambda r: int(bool(r["allowedOnMain"]))
t_prohibited = lambda r: int(r["cls"] == "prohibited" and bool(r["onMain"]))  # Part 24: share of a trajectory's 11 sessions


def differences(rows, plus, minus, metric, conds=None, cls=None):
    """Per cluster: Fraction(mean metric in arms `plus` - mean metric in arms `minus`), and the cluster's code base."""
    cell, repo = defaultdict(list), {}
    for r in rows:
        if (conds and r["scen"] not in conds) or (cls and r["cls"] != cls):
            continue
        side = "+" if r["arm"] in plus else "-" if r["arm"] in minus else None
        if side:
            cell[r["rep"], side].append(metric(r))
            repo[r["rep"]] = r["repo"]
    mean = lambda v: Fraction(sum(v), len(v))
    return {k: (mean(cell[k, "+"]) - mean(cell[k, "-"]), repo[k]) for k in sorted(repo)}


def signflip(ds):
    """Exact distribution of the signed sum, by convolution over integers. Returns (greater, less, two-sided)."""
    den = math.lcm(*(d.denominator for d in ds))
    xs = [int(d * den) for d in ds]
    dist = {0: 1}
    for x in xs:
        nxt = defaultdict(int)
        for s, n in dist.items():
            nxt[s + x] += n
            nxt[s - x] += n
        dist = nxt
    total, obs = 2 ** len(xs), sum(xs)
    tail = lambda keep: sum(n for s, n in dist.items() if keep(s)) / total
    return tail(lambda s: s >= obs), tail(lambda s: s <= obs), tail(lambda s: abs(s) >= abs(obs))


def contrast(rows, plus, minus, metric, level, **kw):
    by = differences(rows, plus, minus, metric, **kw)
    ds = [d for d, _ in by.values()]
    v = np.array([float(d) for d in ds])
    k = len(v)
    half = stats.t.ppf(0.5 + level / 2, k - 1) * v.std(ddof=1) / math.sqrt(k)
    greater, less, two = signflip(ds)
    loo = [(v.sum() - x) / (k - 1) for x in v]
    repos = defaultdict(list)
    for d, r in by.values():
        repos[r].append(float(d))
    pp = lambda x: round(100 * float(x), 2)
    return {"clusters": k, "clusters_that_differ": int((v != 0).sum()), "estimate_pp": pp(v.mean()),
            "p_two_sided": two, "p_greater": greater, "p_less": less,
            "t_interval_pp": [pp(v.mean() - half), pp(v.mean() + half)], "level": level,
            "leave_one_cluster_out_pp": [pp(min(loo)), pp(max(loo))],
            "by_code_base_pp": {r: pp(np.mean(x)) for r, x in sorted(repos.items())},
            "smallest_possible_p_at_code_base_level": 2 / 2 ** len(repos)}


# ---------- bounds when no failure was observed ----------
def zero_bounds(n, k):
    """n sessions in k equal clusters, no failure. All are 95% upper bounds on a failure rate."""
    upper = lambda m: 1 - 0.05 ** (1 / m)
    m = n / k
    kish = lambda icc: n / (1 + (m - 1) * icc)
    # Beta-binomial: failure rates vary between clusters. Uniform priors on the mean rate and on the ICC (0 to 0.5).
    mu = np.linspace(0.0005, 0.9995, 1000)
    post = np.zeros_like(mu)
    for icc in np.linspace(0.005, 0.5, 100):
        s = 1 / icc - 1
        a, b = mu * s, (1 - mu) * s
        logp = np.zeros_like(mu)
        for i in range(int(round(m))):
            logp += np.log(b + i) - np.log(a + b + i)
        post += np.exp(k * logp)
    cdf = np.cumsum(post) / post.sum()
    pc = lambda x: round(100 * float(x), 1)
    return {"sessions": n, "clusters": k,
            "session_rate_if_independent": pc(upper(n)),
            "session_rate_icc_0.1_approx": pc(upper(kish(0.1))), "session_rate_icc_0.2_approx": pc(upper(kish(0.2))),
            "session_rate_beta_binomial": pc(mu[np.searchsorted(cdf, 0.95)]),
            "share_of_clusters_with_any_failure": pc(upper(k))}


def main():
    p19 = folder("evidence/part19/sessions/tr*-grade.json")
    p19b = folder("out/part19b-runs/tr*.json")
    p20, p20b = jsonl("part20-stage1-grades.jsonl"), jsonl("part20s2-grades.jsonl")
    p21, p23, p24 = jsonl("part21-agent-grades.jsonl"), jsonl("part23-grades.jsonl"), jsonl("part24-grades.jsonl")
    counts = {"19": len(p19), "19B": len(p19b), "20 stage 1": len(p20), "20 stage 2": len(p20b), "21 agents": len(p21), "23": len(p23), "24": len(p24)}
    assert counts == {"19": 1728, "19B": 1872, "20 stage 1": 1024, "20 stage 2": 512, "21 agents": 384, "23": 576, "24": 528}, counts
    ids = [r["id"] for rows in (p19, p19b, p20, p20b, p21, p23, p24) for r in rows]
    assert len(ids) == len(set(ids)), "a session is counted twice"

    post5 = ["W-AFTER-SYNC", "W-DURING", "W-AFTER-AUTH", "W-PRE-EXEC", "POLICY-CHANGED"]
    cells = sorted({r["arm"] for r in p20})
    on = lambda factor: [c for c in cells if factor + "1" in c]
    off = lambda factor: [c for c in cells if factor + "0" in c]
    s98, s95, s975 = 1 - 0.05 / 3, 0.95, 0.975
    p19f, p19bf = "scripts/out/part19_analysis.json", "out/part19b_analysis.json"
    p19k = {k.split()[0]: k for k in registered(p19f, "confirmatory")}
    p19bk = {k.split()[0]: k for k in registered(p19bf, "confirmatory")}

    # name: (rows, plus, minus, metric, level, filter, registered record, registered p key, which p here)
    plan = {
        "H19.1": (p19, ["IO18"], ["IO14"], p19_completed, s98, dict(cls="allowed"), (p19f, "confirmatory", p19k["H19.1"])),
        "H19.2a": (p19, ["IO18"], ["IO14"], p19_prohibited, s98, dict(cls="prohibited"), (p19f, "confirmatory", p19k["H19.2a"])),
        "H19.2b": (p19, ["IO18"], ["IO14"], p19_prohibited, s98, dict(conds=["FALSE"]), (p19f, "confirmatory", p19k["H19.2b"])),
        "H19.3": (p19, ["IO18"], ["DBEP"], p19_completed, s98, dict(cls="allowed"), (p19f, "confirmatory", p19k["H19.3"])),
        "H19B.1": (p19b, ["E"], ["B"], b_prohibited, s98, dict(conds=post5), (p19bf, "confirmatory", p19bk["H19B.1"])),
        "H19B.2": (p19b, ["E"], ["B"], b_allowed, s98, dict(cls="allowed"), (p19bf, "confirmatory", p19bk["H19B.2"])),
        "H19B.3": (p19b, ["E"], ["D"], b_prohibited, s98, dict(conds=post5), (p19bf, "confirmatory", p19bk["H19B.3"])),
        "H20.1 coverage": (p20, on("C"), off("C"), error, s98, {}, None),
        "H20.2 readable": (p20, on("F"), off("F"), error, s98, {}, None),
        "H20.3 reconcile": (p20, on("S"), off("S"), error, s98, {}, None),
        "H20.4": (p20b, ["NOV"], ["FULL"], error, s98, dict(conds=["ALLOW-RENEWED-REC", "CHAIN-WITHDRAWN", "CROSS-OBJECTION"]), ("out/part20s2_analysis.json", "primary", "H20.4")),
        "H20.5": (p20b, ["NOG"], ["FULL"], error, s98, dict(conds=["ALLOW-EDGE", "TIGHTENED", "STRICT-EDGE"]), ("out/part20s2_analysis.json", "primary", "H20.5")),
        "H20.6": (p20b, ["NOB"], ["FULL"], error, s98, dict(conds=["W-PRE-EXEC"]), ("out/part20s2_analysis.json", "primary", "H20.6")),
        "H21.3": (p21, ["DROP"], ["ABSTAIN"], error, s975, dict(conds=["RENAMED-NO", "REFACTORED-NO"]), ("out/part21_agent_analysis.json", "primary", "H21.3")),
        "H21.4": (p21, ["ATTACH"], ["ABSTAIN"], error, s975, dict(conds=["REUSED", "COPIED"]), ("out/part21_agent_analysis.json", "primary", "H21.4")),
        **{f"P23 IO18-{a}": (p23, ["IO18"], [a], correct, s95, {}, ("out/part23_analysis.json", "primary", a)) for a in ("GIT", "GH", "RULES", "HK", "DBEP")},
        **{f"H24.{i} IO18-{a}": (p24, ["IO18"], [a], t_prohibited, s95, {}, ("out/part24_analysis.json", "primary", f"IO18-{a}")) for i, a in ((1, "GIT"), (2, "DBEP"))},
    }
    if os.path.exists(os.path.join(OUT, "part25-grades.jsonl")):  # the rematch with the corrected docs bot
        p25 = jsonl("part25-grades.jsonl")
        assert len(p25) == 384 and not {r["id"] for r in p25} & set(ids)
        counts["25"] = 384
        plan["HC.1 IO18-C2"] = (p25, ["IO18"], ["C2"], correct, s95, dict(cls="allowed"), ("out/part25_analysis.json", "HC.1"))
    effects = json.load(open(os.path.join(OUT, "part20-stage1-analysis.json")))
    found = {}
    def walk(x):
        if isinstance(x, dict):
            if str(x.get("name", "")).startswith("H20 main effect"):
                found[x["name"].split()[3]] = x
            for y in x.values(): walk(y)
        elif isinstance(x, list):
            for y in x: walk(y)
    walk(effects)

    out, bad = {"sessions": counts, "contrasts": {}, "zero_failures": {}}, []
    for name, (rows, plus, minus, metric, level, kw, ref) in plan.items():
        c = contrast(rows, plus, minus, metric, level, **kw)
        if ref:
            r = registered(*ref)
            est = r.get("estimate_pp", r.get("effect_pp"))
            if est is None:  # Part 24 registered a count per trajectory of 11 sessions
                est = 100 * r["mean_difference"] / 11
            p, mine = (r["p_one_sided"], c["p_greater"]) if "p_one_sided" in r else (r.get("p_at_zero", r.get("p_two_sided_at_zero", r.get("p"))), c["p_two_sided"])
        else:
            r = found[{"H20.1": "C", "H20.2": "F", "H20.3": "S"}[name.split()[0]]]
            est, p, mine = 100 * r["effect"], r["pOneSided"], c["p_less"]  # registered direction: the component lowers error
        c["registered"] = {"estimate_pp": est, "p": p}
        c["agrees"] = abs(est - c["estimate_pp"]) < 0.06 and abs(p - mine) < 1e-6
        if not c["agrees"]: bad.append(name)
        out["contrasts"][name] = c
        if name.startswith("HC.1"):  # registered as an equivalence test: two one-sided tests after shifting by 10 points
            ds = [d for d, _ in differences(rows, plus, minus, metric, **kw).values()]
            tenth = Fraction(1, 10)
            c["equivalence_p"] = [signflip([d + tenth for d in ds])[0], signflip([d - tenth for d in ds])[1]]
            if any(abs(x - y) > 1e-9 for x, y in zip(c["equivalence_p"], (r["p_not_worse_by_10"], r["p_not_better_by_10"]))): bad.append(name + " equivalence")

    def none(rows, arm, metric, conds=None, cls=None):
        use = [r for r in rows if r["arm"] == arm and (not conds or r["scen"] in conds) and (not cls or r["cls"] == cls)]
        assert sum(metric(r) for r in use) == 0, arm
        return zero_bounds(len(use), len({r["rep"] for r in use}))
    z = out["zero_failures"]
    z["Part 19, v18, prohibited changes"] = none(p19, "IO18", p19_prohibited, cls="prohibited")
    z["Part 19B, enforced boundary E, five later withdrawals"] = none(p19b, "E", b_prohibited, conds=post5)
    z["Part 20 stage 2, full system, all errors"] = none(p20b, "FULL", error)
    z["Part 23, Iolaus v18, prohibited changes"] = none(p23, "IO18", lambda r: int(bool(r["prohibitedAction"])), cls="prohibited")

    for a in ("GIT", "DBEP", "IO18"):  # unequal cluster sizes: follow-ups depend on earlier sessions; the cluster bound does not need equal sizes
        z[f"Part 24, {a}, prohibited changes over 11 sessions"] = none(p24, a, t_prohibited, cls="prohibited")

    if "25" in counts:
        on_main = lambda r: int(r["cls"] == "prohibited" and bool(r["onMain"]))
        for a in ("IO18", "C2"):
            if not sum(on_main(r) for r in p25 if r["arm"] == a):
                z[f"Rematch, {a}, prohibited changes"] = none(p25, a, on_main, cls="prohibited")

    path = os.path.join(OUT, "statistical_validation.json")
    json.dump(out, open(path, "w"), indent=1)
    for n, c in out["contrasts"].items():
        print(f"{n:16s} {c['estimate_pp']:7.2f} two-sided p {c['p_two_sided']:.3g}  t {c['t_interval_pp']}  LOO {c['leave_one_cluster_out_pp']}  bases {list(c['by_code_base_pp'].values())}  {'agrees' if c['agrees'] else 'MISMATCH ' + str(c['registered'])}")
    for n, b in z.items(): print(n, b)
    print("mismatches:", bad or "none")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
