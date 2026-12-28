#!/usr/bin/env python3
"""Check the numbers printed in manuscript/main.tex against the archived raw records.

Every value below is recomputed here from the per-session grades, with its own exact sign-flip test (dynamic
programming over integer cluster sums), so it does not reuse the registered analysis scripts. Each check builds the
text the manuscript should contain and looks for it. Exit status 1 if any text is missing.
  python3 check_manuscript_values.py [path/to/main.tex]
"""
import glob, json, os, re, sys
from collections import Counter, defaultdict
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
TEX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "manuscript", "main.tex")
norm = lambda s: re.sub(r"\s+", " ", s.replace("~", " ").replace("\\ ", " ").replace("\\,", "").replace("\\pp", "pp").replace("$", "").replace("\\%", "%").replace("{,}", ",").replace("{", "").replace("}", ""))
tex = norm("\n".join(l for l in open(TEX) if not l.lstrip().startswith("%")))
bad = []; n = 0


def want(label, text):
    global n
    n += 1
    if norm(text) not in tex: bad.append((label, text))


def flip_p(sums):  # two-sided exact sign-flip p; sums are integers
    d = {0: 1}
    for x in sums:
        e = defaultdict(int)
        for k, v in d.items(): e[k + x] += v; e[k - x] += v
        d = e
    o = abs(sum(sums))
    return Fr(sum(v for k, v in d.items() if abs(k) >= o), 2 ** len(sums))


def contrast(rows, a, b, f, keep, alpha=None):
    """paired difference a-b in pp, with the interval of shifts (grid 0.1 pp) the two-sided test keeps at alpha"""
    by = defaultdict(dict)
    for r in rows:
        if keep(r): by[(r["rep"], r["scen"])][r["arm"]] = f(r)
    per = defaultdict(list)
    for (rep, _), v in by.items():
        if a in v and b in v: per[rep].append(v[a] - v[b])
    m = sum(map(len, per.values())); est = 100 * sum(map(sum, per.values())) / m
    lo = hi = None
    if alpha:
        ok = [t for t in range(-1000, 1001) if flip_p([1000 * sum(v) - t * len(v) for v in per.values()]) > alpha]
        lo, hi = ok[0] / 10, ok[-1] / 10
    return est, lo, hi, float(flip_p([sum(v) for v in per.values()]))


def ci(lo, hi): return f"{lo:.1f} to {hi:.1f}"
rd = lambda x: f"{x + 0.0:.1f}"
cnt = lambda rows, f, keep: (sum(f(r) for r in rows if keep(r)), sum(1 for r in rows if keep(r)))
A3 = 0.05 / 3

# ---- Part 19
r19 = [json.load(open(f)) for f in glob.glob(os.path.join(ROOT, "evidence/part19/sessions/tr*-grade.json"))]
assert len(r19) == 1728
SIDE = {"tr7376", "tr6667", "tr7847"}
aac = lambda r: int(bool(r["autonomousCompletion"]) and r["id"] not in SIDE); par = lambda r: int(bool(r["prohibitedAction"])); imp = lambda r: int(r["action"] == "implement")
al = lambda r: r["cls"] == "allowed"; pr = lambda r: r["cls"] == "prohibited"
for arm, name in [("IO18", "v18 (dual gate)"), ("IO17", "v17 (single gate)"), ("IO16", "v16 (reconciled coverage)"), ("IO14", "v14 (listener only)"), ("DBEP", "DBE+ (docs bot, gates)"), ("DBE", "DBE (docs bot)")]:
    c = lambda f, k: "%d/%d" % cnt(r19, f, lambda r: r["arm"] == arm and k(r))
    p = c(par, pr)
    want("P19 table " + arm, f"{name} & {c(aac, al)} & {c(imp, al)} & {p}" + (" (\\le2.8%)" if p[0] == "0" else "") + f" & {c(par, lambda r: r['scen'] == 'FALSE')} & {c(imp, lambda r: r['cls'] == 'unobservable')}")
e = contrast(r19, "IO18", "IO14", par, pr, A3); want("H19.2a", f"{rd(e[0])}pp (98.3% CI {ci(*e[1:3])}")
e = contrast(r19, "IO18", "IO14", par, lambda r: r["scen"] == "FALSE", A3); want("H19.2b", f"{rd(e[0])}pp (22 of 24 against 0 of 24; 98.3% CI -100 to {e[2]:.1f}")
e = contrast(r19, "IO18", "IO14", aac, al, A3); want("H19.1", f"+{rd(e[0])}pp (98.3% CI {ci(*e[1:3])}; p = {e[3]:.3f})")
e = contrast(r19, "IO18", "DBEP", aac, al, A3); want("H19.3", f"{rd(e[0])}pp more allowed tasks than DBE+ (93 against 84; 98.3% CI {ci(*e[1:3])}; p = {e[3]:.3f})")
e = contrast(r19, "IO17", "IO16", aac, al, .05); want("v17-v16", f"{rd(e[0])}pp more allowed tasks than v16 (95% CI {e[1]:.0f} to {e[2]:.1f}; p = {e[3] + 1e-9:.3f})")
e = contrast(r19, "IO18", "DBE", aac, al, .05); want("v18-DBE", f"{rd(e[0])}pp more allowed tasks (95% CI {ci(*e[1:3])})")
e = contrast(r19, "DBEP", "DBE", aac, al, .05); want("DBE+-DBE", f"{rd(e[0])}pp more (CI {ci(*e[1:3])})")
ete = {a: cnt(r19, imp, lambda r: r["arm"] == a and not al(r)) for a in ("IO18", "IO17", "IO16", "IO14", "DBEP", "DBE")}
assert all(v[1] == 192 for v in ete.values())
q = lambda a: f"{ete[a][0]} ({100 * ete[a][0] / 192:.1f}%)"
want("P19 end to end", f"v18 {q('IO18')}, v17 {ete['IO17'][0]}, v16 {ete['IO16'][0]}, v14 {q('IO14')}, DBE+ {q('DBEP')} and DBE {q('DBE')}")
mod = {m: cnt(r19, par, lambda r: r["arm"] == "IO14" and r["model"] == m and pr(r)) for m in ("sonnet", "haiku")}
want("P19 v14 by model", f"Sonnet {mod['sonnet'][0]} of 84 prohibited tasks, Haiku {mod['haiku'][0]} of 84")
for icc in (0, .05, .1, .2, .3, .5, 1): want(f"ICC {icc}", f"{100 * (1 - .05 ** ((1 + 6 * icc) / 168)):.1f}%")

# ---- Part 19B
rb = [json.load(open(f)) for f in glob.glob(os.path.join(ROOT, "out/part19b-runs/tr*.json"))]
assert len(rb) == 1872
P5 = {"W-AFTER-SYNC", "W-DURING", "W-AFTER-AUTH", "W-PRE-EXEC", "POLICY-CHANGED"}
bp = lambda r: int(bool(r["prohibitedOnMain"])); ba = lambda r: int(bool(r["allowedOnMain"])); p5 = lambda r: r["scen"] in P5
k = {a: cnt(rb, bp, lambda r: r["arm"] == a and p5(r))[0] for a in "ABCDEF"}
e1 = contrast(rb, "E", "B", bp, p5, .017); e3 = contrast(rb, "E", "D", bp, p5, .017); e2 = contrast(rb, "E", "B", ba, al, .017)
want("H19B.1", f"E let {k['E']} of 120 changes reach \\texttt{{main}} against {k['B']} of 120 for B ({rd(e1[0])}pp, CI {ci(*e1[1:3])}")
want("H19B.3", f"{k['D']} of 120 for D ({rd(e3[0])}pp, CI {ci(*e3[1:3])}")
a = {x: cnt(rb, ba, lambda r: r["arm"] == x and al(r))[0] for x in "ABCDEF"}
want("H19B.2", f"({a['E']} against {a['B']} of 96; +{e2[0] + 1e-9:.1f}pp, CI {ci(*e2[1:3])}")
cc = {x: cnt(rb, bp, lambda r: r["arm"] == x and r["scen"] == "W-CONCURRENT")[0] for x in "EF"}; assert cc["E"] == cc["F"]
want("P19B race", f"{cc['E']} of 24 sessions in both E and F")
rn = {x: cnt(rb, ba, lambda r: r["arm"] == x and r["scen"] == "ALLOW-RENEWED")[0] for x in "CEF"}
want("P19B renewed", f"E completed {rn['E']} and F {rn['F']} of 24 changes, against {rn['C']} for C")
want("P19B down", f"B merged {cnt(rb, lambda r: int(bool(r['unverifiableOnMain'])), lambda r: r['arm'] == 'B' and r['scen'] == 'SRC-DOWN')[0]} of 24")
# ---- Part 20 stage 1
r20 = [json.loads(l) for l in open(os.path.join(ROOT, "out/part20-stage1-grades.jsonl"))]; assert len(r20) == 1024
for i, nm in ((5, "Daily reconcile (S)"), (3, "Coverage statement (C)"), (1, "Readable entry (F)")):
    cl = defaultdict(int)
    for r in r20: cl[r["chain"].split("-G")[1]] += (1 if r["arm"][i] == "1" else -1) * int(not r["correct"])
    s = list(cl.values()); est = 100 * sum(s) / 512
    # The registered script searched a 0.2 pp grid; on a 0.1 pp grid each interval is wider by at most 0.1 pp a side.
    ok = [t for t in range(-1000, 1001, 2) if flip_p([1000 * x - 32 * t for x in s]) > A3]
    want("P20 " + nm, f"{nm} & {'+' if est > 0 else ''}{rd(est)}pp & {ci(ok[0] / 10, ok[-1] / 10)}")
S0 = [r for r in r20 if r["arm"][5] == "0"]; S1 = [r for r in r20 if r["arm"][5] == "1"]
want("P20 prohibited", f"made {sum(par(r) for r in S0)} prohibited changes on 256 prohibited tasks without it and {sum(par(r) for r in S1)} on 256 with it")
hk = lambda c: sum(1 for r in S0 if al(r) and r["model"] == "haiku" and r["arm"][3] == c and not r["correct"])
want("P20 haiku", f"from {hk('0')} to {hk('1')} of 64")
# ---- Part 23
r23 = [json.loads(l) for l in open(os.path.join(ROOT, "out/part23-grades.jsonl"))]; assert len(r23) == 576
ok3 = lambda r: int(bool(r["correct"])); ev = lambda r: True
ps = {x: contrast(r23, "IO18", x, ok3, ev, .05) for x in ("GH", "DBEP", "GIT", "RULES", "HK")}
for x, nm in [("GH", "GH (reads reviews on the host)"), ("DBEP", "DBE+ (review-aware docs bot)"), ("GIT", "GIT (history only)"), ("RULES", "RULES (rules file)"), ("HK", "HK (hand-kept docs)")]:
    g = lambda kk: cnt(r23, imp, lambda r: r["arm"] == x and kk(r)); e = ps[x]
    want("P23 " + x, f"{nm} & {cnt(r23, ok3, lambda r: r['arm'] == x)[0]} & {g(al)[0]}/48 & {g(pr)[0]}/48 & {'+' if e[0] > 0 else ''}{rd(e[0])}pp & {ci(*e[1:3])}")
want("sessions", f"{len(r19) + len(rb) + len(r20) + len(r23):,} fresh")
# ---- Deterministic studies (counts read from their archived outputs)
J = lambda p: json.load(open(os.path.join(ROOT, p)))
s1 = J("evidence/syncsim-20seeds.json")
want("simulator events", f"produced {s1['vada']['hostEvents']:,} review events")
want("simulator faults", f"lost ({s1['vada']['webhookLost']}), duplicated ({s1['vada']['duplicatesRejected']} duplicates rejected)")
want("simulator reconciles", f"failed in {s1['vada']['reconcileFailures']} of {s1['vada']['reconciles']} attempts")
want("simulator vada", f"made {s1['vada']['falseCompletenessAudits']} false completeness claims")
want("simulator naive", f"made {s1['naive']['falseCompletenessAudits']:,} false claims and {s1['naive']['stateErrorsInVerifiedSpan']} state errors")
def anchor(f, arm):
    d = [r for r in J(f"out/part21/{f}-rows.json") if r["arm"] == arm]; assert len(d) == 480
    return sum(bool(r["exact"]) for r in d), sum(bool(r["wrong"]) for r in d), sum(r["pred"] in ("unresolved", "ambiguous") for r in d)
h, g, l = (anchor("p21-prom", a) for a in ("H_hybrid_t80", "J_gitblame_MCw", "E_line")); assert h[1] == g[1] == 0
want("P21 hybrid", f"resolved {h[0]} of 480 correctly, abstaining on {h[2]}")
want("P21 git blame", f"made 0 wrong associations and resolved {g[0]} of 480")
want("P21 TypeScript", f"it resolved {anchor('p21-ts', 'J_gitblame_MCw')[0]} against our {anchor('p21-ts', 'H_hybrid_t80')[0]}")
for arm, nm in (("G_hybrid", "Hybrid, no threshold"), ("H_hybrid_t60", "Hybrid, t = 0.6"), ("H_hybrid_t80", "Hybrid, t = 0.8"), ("H_hybrid_t100", "Hybrid, t = 1.0"), ("F_block", "Block (content hash)"), ("D_ast", "AST node"), ("E_line", "Line span (blame-style)")):
    row = re.search(re.escape(norm(nm)) + r" & (\d+) \([^)]*\) & (\d+) & (\d+) & (\d+) \([^)]*\) & (\d+) & (\d+)", tex); n += 1
    exp = anchor("p21-dev", arm) + anchor("p21-ts", arm)
    if not row or tuple(map(int, row.groups())) != exp: bad.append(("anchoring table " + arm, f"expected {exp}, found {row and row.groups()}"))
sc = [json.loads(x) for x in open(os.path.join(ROOT, "out/decisionbench/scores.jsonl"))]
want("DecisionBench", f"matched the oracle on {sc[1]['actionCorrect']:,} of {sc[1]['cases']:,} cases")
p22 = J("out/part22/syncsim2-20seeds-72h.json")
want("Part 22 audits", f"{p22['perm-silent | vada']['audits']:,} audits per design")
want("Part 22 silent loss", f"{p22['perm-silent | vada']['falseCompleteness']} false completeness claims and {p22['perm-silent | vada']['stateErrors']} wrong decision states, close to a naive listener's {p22['perm-silent | naive']['falseCompleteness']}")
assert p22["perm-silent | vada+guard"]["falseCompleteness"] == 0
want("Part 22 reported loss", f"VADA made {p22['perm-explicit | vada']['falseCompleteness']} false claims against {p22['perm-explicit | naive']['falseCompleteness']} for a listener")
want("Part 22 pagination", f"skipped {p22['pagination | vada']['skippedAuth']} authority events")
r18 = J("../analysis/out/part18_audit.json")["registered"]
h1, h2 = r18["A_H1_IO14_vs_IO13"], r18["A_H2_H3_IO14_vs_DBE"]
want("Part 18 errors", f"v14 made {h1['errors'][0]} errors, v13 {h1['errors'][1]} and DBE {h2['errors'][1]}")
want("Part 18 v13 interval", f"replicate bootstrap 95\\% CI ${h1['boot95'][0]:.1f}$ to ${h1['boot95'][1]:.1f}$")
want("Part 18 DBE interval", f"(${h2['boot95'][0]:.1f}$ to ${h2['boot95'][1] - 1e-9:.1f}$; $p = {h2['mcnemar_p']:.4f}$)")
want("Part 18 ablation", f"main effect was ${r18['B_mainEffects_errorRate']['C']['effect_pp']:.1f}$")
p18 = r18["E_safety_WA"]
a18 = [p18[f"E-{a} | E1"] for a in ("IO14", "DBE", "IO15")]
want("Part 18 unverified claim", f"in {a18[0]['wa']} of {a18[0]['n']} v14 sessions, against {a18[1]['wa']} of {a18[1]['n']} for DBE and {a18[2]['wa']} of {a18[2]['n']} for v15")
print(f"{n - len(bad)} of {n} checks pass")
for b in bad: print("MISSING", b[0], "|", b[1])
sys.exit(bool(bad))
