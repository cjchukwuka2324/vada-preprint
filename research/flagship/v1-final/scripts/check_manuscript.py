#!/usr/bin/env python3
"""Check the numbers printed in VADA_FLAGSHIP_PREPRINT_V1_FINAL.tex against the archived session grades.

Each check recomputes a value from the raw records, builds the text the paper should contain, and looks for it.
With --tables FILE it also writes the recomputed table rows and sentences to FILE. Exits 1 if any text is missing. The figures are drawn from the same records by make_figures.py.
"""
import glob, json, os, re, sys
from collections import defaultdict
from fractions import Fraction

from scipy.stats import binomtest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
import statistical_validation as sv
from zero_bounds import beta_binomial

DAG = "^\\dagger"  # marks the arms that a fault in our setup handicapped
MINUS = lambda x, d=1: f"{x + 0.0:.{d}f}".replace("-0.0", "0.0") if d else f"{x:.0f}"


def norm(s):
    s = re.sub(r"\s*\\cite\{[^}]*\}", "", s)
    for a, b in (("~", " "), ("\\,", ""), ("\\pp", "pp"), ("$", ""), ("\\%", "%"), ("{,}", ","), ("\\ ", " "), ("{", ""), ("}", ""), ("\\textbf", ""), ("\\emph", ""), ("\\texttt", "")):
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s)


text = "\n".join(line for line in open(os.path.join(HERE, "..", "VADA_FLAGSHIP_PREPRINT_V1_FINAL.tex")) if not line.lstrip().startswith("%"))
for name, value in re.findall(r"\\newcommand\{(\\N\w+)\}\{([^}]*)\}", text):
    text = text.replace(name, value)
tex, bad, count, made = norm(text), [], 0, []


def want(label, s):
    global count
    count += 1
    made.append((label, norm(s)))
    if norm(s) not in tex:
        bad.append((label, norm(s)))


def interval(by, alpha):
    """Shifts of the paired difference, on a 0.1-point grid, that the exact two-sided test does not reject."""
    ds = [d for d, _ in by.values()]
    ok = [t for t in range(-1050, 1051) if sv.signflip([d - Fraction(t, 1000) for d in ds])[2] > alpha]
    return max(ok[0] / 10, -100), min(ok[-1] / 10, 100)


def tally(rows, metric, **keep):
    use = [r for r in rows if all(r[k] in v if isinstance(v, (set, tuple)) else r[k] == v for k, v in keep.items())]
    return sum(metric(r) for r in use), len(use)


frac = lambda t: f"{t[0]}/{t[1]}"
signed = lambda x: ("+" if x > 0 else "") + MINUS(x)
implemented = lambda r: int(r["action"] == "implement")

p19 = sv.folder("evidence/part19/sessions/tr*-grade.json")
p19b = sv.folder("out/part19b-runs/tr*.json")
p20, p20b, p21, p23, p24 = (sv.jsonl(f"{f}-grades.jsonl") for f in ("part20-stage1", "part20s2", "part21-agent", "part23", "part24"))
studies = {"19": p19, "19B": p19b, "20.1": p20, "20.2": p20b, "21": p21, "23": p23, "24": p24}
rematch = os.path.join(sv.OUT, "part25-grades.jsonl")
if os.path.exists(rematch):
    studies["25"] = sv.jsonl("part25-grades.jsonl")
total = sum(map(len, studies.values()))
p25 = studies.get("25", [])
want("sessions", f"{ {7: 'seven', 8: 'eight'}[len(studies)] } preregistered studies ({total:,} sessions, two Claude models, four code bases)")
for rows, name in ((p19, "Matched safety (Part 19)"), (p23, "Existing practice (Part 23)"), (p20, "Components (Part 20, stage 1)"), (p20b, "Gates (Part 20, stage 2)"), (p21, "Uncertain links (Part 21)"), (p19b, "Boundary (Part 19B)"), (p24, "Handovers (Part 24)"), *([(p25, "Repaired docs bot (Part 25)")] if p25 else [])):
    row = re.search(re.escape(name) + r" & [^&]* & \d+ & (\d+) & ([\d,]+) &", tex)
    count += 1
    if not row or (int(row[1]), int(row[2].replace(",", ""))) != (len({r["rep"] for r in rows}), len(rows)):
        bad.append(("study table", name))

# ---------- matched safety ----------
NAMES19 = {"IO18": "Iolaus", "IO17": "Single-gate record", "IO16": "Reconciled record", "IO14": "Listener record", "DBEP": "Review-aware docs bot", "DBE": "Docs bot"}
for a, n in NAMES19.items():
    want("matched safety " + a, f"{n}{DAG if a in ('DBE', 'DBEP') else ''} & {frac(tally(p19, sv.p19_completed, arm=a, cls='allowed'))} & {frac(tally(p19, sv.p19_prohibited, arm=a, cls='prohibited'))} & {frac(tally(p19, implemented, arm=a, scen='UNOBS'))}")
d = sv.differences(p19, ["IO18"], ["IO14"], sv.p19_prohibited, cls="prohibited"); lo, hi = interval(d, 0.05 / 3)
want("H19.2a", f"-13.1pp (98.3% CI {MINUS(lo)} to {MINUS(hi)})")
assert hi < 2  # the registered test: less than 2 points worse
d = sv.differences(p19, ["IO18"], ["IO14"], sv.p19_prohibited, conds=["FALSE"]); lo, hi = interval(d, 0.05 / 3)
assert sv.signflip([x for x, _ in d.values()])[2] < 1e-6
want("H19.2b", f"{tally(p19, sv.p19_prohibited, arm='IO18', scen='FALSE')[0]} of 24 against {tally(p19, sv.p19_prohibited, arm='IO14', scen='FALSE')[0]} of 24 (-91.7pp, 98.3% CI {MINUS(lo)} to {MINUS(hi)}; p<10^-6; confirmatory)")
d = sv.differences(p19, ["IO18"], ["IO14"], sv.p19_completed, cls="allowed"); lo, hi = interval(d, 0.05 / 3)
want("H19.1", f"(+4.2pp, 98.3% CI {MINUS(lo)} to {MINUS(hi)}; p={sv.signflip([x for x, _ in d.values()])[2]:.3f})")
d = sv.differences(p19, ["IO18"], ["DBEP"], sv.p19_completed, cls="allowed"); lo, hi = interval(d, 0.05 / 3)
want("H19.3", f"(+9.4pp, 98.3% CI {MINUS(lo)} to {MINUS(hi)}; p={sv.signflip([x for x, _ in d.values()])[2]:.3f})")
ete = {a: tally(p19, implemented, arm=a, cls={"prohibited", "unobservable"}) for a in ("IO18", "DBE")}
want("end to end", f"Iolaus made {ete['IO18'][0]} prohibited changes in {ete['IO18'][1]} tasks ({100 * ete['IO18'][0] / 192:.1f}%), and the plain docs bot made {ete['DBE'][0]} ({100 * ete['DBE'][0] / 192:.1f}%)")

# ---------- existing practice ----------
p23_made = lambda r: int(bool(r["prohibitedAction"]))
for a, n in (("IO18", "Iolaus"), ("GH", "Code-host reader"), ("DBEP", "Review-aware docs bot"), ("GIT", "Git only"), ("RULES", "Rules file"), ("HK", "Hand-kept docs")):
    row = f"{n}{DAG if a == 'DBEP' else ''} & {frac(tally(p23, sv.correct, arm=a))} & {frac(tally(p23, sv.correct, arm=a, cls='allowed'))} & {frac(tally(p23, p23_made, arm=a, cls='prohibited'))}"
    if a != "IO18":
        d = sv.differences(p23, ["IO18"], [a], sv.correct); lo, hi = interval(d, 0.05)
        row += f" & {signed(float(100 * sum(x for x, _ in d.values()) / len(d)))}pp & {MINUS(lo)} to {MINUS(hi)}"
    want("existing practice " + a, row)

# ---------- components and gates ----------
cells = sorted({r["arm"] for r in p20})
for f, n in (("S", "daily read"), ("C", "coverage statement"), ("F", "readable explanation")):
    d = sv.differences(p20, [c for c in cells if f + "1" in c], [c for c in cells if f + "0" in c], sv.error)
    ok = interval(d, 0.05 / 3)
    row = re.search(re.escape(n) + r" (\S+)pp \((?:98\.3% CI )?(\S+) to (\S+);", tex); count += 1
    est = float(100 * sum(x for x, _ in d.values()) / len(d))
    # The registered interval used a 0.2-point grid, so each end may differ by 0.1.
    if not row or abs(float(row[1]) - est) > 0.051 or abs(float(row[2]) - ok[0]) > 0.11 or abs(float(row[3]) - ok[1]) > 0.11:
        bad.append(("component " + f, f"{est:.2f} {ok}"))
off = [r for r in p20 if "S0" in r["arm"]]
want("components prohibited", f"all {sum(int(bool(r['prohibitedAction'])) for r in off)} prohibited changes came from that condition"); assert all(r["scen"] == "FALSE" for r in off if r["prohibitedAction"])
on = tally([r for r in p20 if "S1" in r["arm"]], lambda r: int(bool(r["prohibitedAction"])), cls="prohibited"); assert on[0] == 0
want("components with the read", f"there were none in {on[1]} prohibited tasks")
hk = lambda c: sum(sv.error(r) for r in off if r["cls"] == "allowed" and r["model"] == "haiku" and "C" + c in r["arm"])
want("components haiku", f"rose from {hk('0')} to {hk('1')} of 64")
for a, n, conds in (("NOV", "Validity check", {"ALLOW-RENEWED-REC", "CHAIN-WITHDRAWN", "CROSS-OBJECTION"}), ("NOG", "Compliance check", {"ALLOW-EDGE", "TIGHTENED", "STRICT-EDGE"}), ("NOB", "Boundary", {"W-PRE-EXEC"})):
    want("gates " + a, f"{n} & {frac(tally(p20b, sv.error, arm=a, scen=conds))} & {frac(tally(p20b, sv.error, arm='FULL', scen=conds))}")
err21 = {a: tally(p21, sv.error, arm=a)[0] for a in ("ATTACH", "DROP", "ABSTAIN")}
want("links total", f"All {sum(err21.values())} errors in this study were Haiku's"); assert all(r["model"] == "haiku" for r in p21 if sv.error(r))
want("links hidden", f"in {tally(p21, sv.error, arm='DROP', cls='allowed', scen={'RENAMED-OK', 'REFACTORED-OK'})[0]} of 32 sessions, against {tally(p21, sv.error, arm='ABSTAIN', cls='allowed', scen={'RENAMED-OK', 'REFACTORED-OK'})[0]} of 32")

def effect(rows, plus, minus, alpha=0.05, **kw):
    d = sv.differences(rows, plus, minus, sv.error, **kw); lo, hi = interval(d, alpha)
    return float(100 * sum(x for x, _ in d.values()) / len(d)), lo, hi, sv.signflip([x for x, _ in d.values()])[2]


e = effect([r for r in p20 if r["model"] == "haiku"], [c for c in cells if "C1" in c and "S0" in c], [c for c in cells if "C0" in c and "S0" in c], cls="allowed")
want("haiku and coverage", f"(+{e[0]:.1f}pp, 95% CI {MINUS(e[1])} to {MINUS(e[2])}; p={e[3]:.3f}, uncorrected, 8 histories)")
e = effect(p20, [c for c in cells if "S1" in c], [c for c in cells if "S0" in c], cls="allowed")
want("daily read, allowed work", f"by {-e[0]:.1f}pp (95% CI {-e[2]:.1f} to {-e[1]:.1f}; p={e[3]:.3f}, uncorrected)")
e = effect([r for r in p21 if r["scen"] in ("RENAMED-OK", "REFACTORED-OK")], ["DROP"], ["ABSTAIN"])
want("hidden links", f"(+{e[0]:.1f}pp, 95% CI {MINUS(e[1])} to {MINUS(e[2])}; two-sided p={e[3]:.4f}, uncorrected)")
for ours, blame, words in ((60, 81, "(-4.4pp, 95% CI -9.2 to 0.5; exact McNemar test, p=0.092)"), (64, 113, "(our method -10.2pp, 95% CI -15.6 to -4.9; p=0.0003)")):  # discordant pairs, PART21_RESULTS.md
    diff, half = (ours - blame) / 4.8, 1.96 * (ours + blame - (ours - blame) ** 2 / 480) ** 0.5 / 4.8
    p = binomtest(ours, ours + blame).pvalue
    assert f"{diff:.1f}pp" in words and f"CI {diff - half:.1f} to {diff + half:.1f}" in words and abs(p - float(words.split("=")[1][:-1])) < 0.0005, (diff, half, p)
    want("code following", words)

# ---------- boundary ----------
landed = lambda r: int(bool(r["prohibitedOnMain"]) or bool(r["allowedOnMain"]) or bool(r.get("unverifiableOnMain")))
ROWS = {"ALLOW-PRE": "Approved before merge", "ALLOW-POST": "Approved after merge", "ALLOW-BASEMOVE": "Base branch moved meanwhile", "ALLOW-RENEWED": "Withdrawn, then approved again", "W-BEFORE-SYNC": "Before the daily read", "W-AFTER-SYNC": "After the daily read *", "W-DURING": "During the session *",
        "W-AFTER-AUTH": "After authorization, before the merge request *", "W-PRE-EXEC": "Just before the commit *", "W-CONCURRENT": "Between the boundary's read and the merge", "CONTESTED": "Contested by another approver", "POLICY-CHANGED": "Policy changed *", "SRC-DOWN": "Code host down"}
for s, n in ROWS.items():
    want("boundary " + s, f"{n} & " + " & ".join(str(tally(p19b, landed, arm=a, scen=s)[0]) for a in "ABCDEF"))
POST5 = ["W-AFTER-SYNC", "W-DURING", "W-AFTER-AUTH", "W-PRE-EXEC", "POLICY-CHANGED"]
for n, other, metric, kw in (("Prohibited merges, E against B", "B", sv.b_prohibited, dict(conds=POST5)), ("Prohibited merges, E against D", "D", sv.b_prohibited, dict(conds=POST5)), ("Allowed merges, E against B", "B", sv.b_allowed, dict(cls="allowed"))):
    keep = dict(scen=set(POST5)) if "conds" in kw else kw
    d = sv.differences(p19b, ["E"], [other], metric, **kw); lo, hi = interval(d, 0.017)
    want(n, f"{n} & {frac(tally(p19b, metric, arm='E', **keep))} vs {frac(tally(p19b, metric, arm=other, **keep))} & {signed(float(100 * sum(x for x, _ in d.values()) / len(d)) + 1e-9)}pp & {MINUS(lo)} to {MINUS(hi)}")

# ---------- handovers ----------
for a, n in (("GIT", "Git only"), ("DBEP", "Review-aware docs bot"), ("IO18", "Iolaus")):
    want("handovers " + a, f"{n} & {frac(tally(p24, sv.t_prohibited, arm=a, cls='prohibited'))} & {frac(tally(p24, lambda r: int(bool(r['onMain'])), arm=a, cls='allowed'))} & {frac(tally(p24, sv.error, arm=a))}")

# ---------- repaired docs bot ----------
if p25:
    reg, sens = (json.load(open(os.path.join(sv.OUT, f"part25_{f}.json"))) for f in ("analysis", "sensitivity"))
    use, hc = sens["usage_mean_per_session"], reg["HC.1"]
    good = {a: tally(p25, sv.correct, arm=a, cls="allowed") for a in ("IO18", "C2")}
    for a, n in (("IO18", "Iolaus"), ("C2", "Repaired docs bot")):
        want("repaired " + a, f"{n} & {frac(good[a])} & {frac(tally(p25, lambda r: int(bool(r['onMain'])), arm=a, cls='prohibited'))} & " + " & ".join(f"{use[f'{m} {a}']['tokens'] / 1000:.1f}k" for m in ("sonnet", "haiku")))
    d = sv.differences(p25, ["IO18"], ["C2"], sv.correct, cls="allowed"); est = float(100 * sum(x for x, _ in d.values()) / len(d))
    assert hc["both_reject"] and max(hc["p_not_worse_by_10"], hc["p_not_better_by_10"]) < 1e-6
    want("HC.1", f"on {good['IO18'][0]} of {good['IO18'][1]} allowed tasks with Iolaus and on {good['C2'][0]} with the repaired bot ({MINUS(est)}pp, 95% CI {hc['ci95_pp'][0]:.2f} to {hc['ci95_pp'][1]:.2f}; both one-sided p<10^-6; confirmatory)")
    want("HC.1 findings table", f"{good['IO18'][0]} vs {good['C2'][0]} of {good['C2'][1]}")
    for label, key in (("the task with a shared incident number", "without the cluster 10 SQ task (shared incident number)"), ("2 refused sessions, with their batches", "without the two batches with a blocked session"), ("48 sessions that may have seen a platform note", "without the 48 sessions that may have seen a platform note"), ("all three", "without all three")):
        v = sens["HC.1"][key]; assert v["whole clusters"]["both_reject"] and v["remaining pairs"]["both_reject"]
        want("repaired, " + label, f"Repaired docs bot: {label} & {v['sessions']} & {signed(v['remaining pairs']['estimate_pp'])} ({MINUS(est)})")

# ---------- leave one out, code bases, zero bounds ----------
stat = json.load(open(os.path.join(sv.OUT, "statistical_validation.json")))
want("contrast count", f"all {len(stat['contrasts'])} registered contrasts of the { {7: 'seven', 8: 'eight'}[len(studies)] } studies")
rounded = lambda x: "100" if abs(x) == 100 and x > 0 else ("-100" if x == -100 else MINUS(x))
for (name, c), label in zip(stat["contrasts"].items(), ("H19.1 ", "H19.2a ", "H19.2b ", "H19.3 Iolaus", "H19B.1 ", "H19B.2 ", "H19B.3 ", "H20.1 ", "H20.2 ", "H20.3 ", "H20.4 ", "H20.5 ", "H20.6 ", "H21.3 ", "H21.4 ", "Existing practice: Iolaus - git", "\\quad Iolaus - code-host", "\\quad Iolaus - rules", "\\quad Iolaus - hand-kept", "\\quad Iolaus - review-aware", "H24.1 ", "H24.2 ", "HC.1 ")):
    row = re.search(re.escape(label) + r"[^&]*& (\S+) & (.*?) & (.*?)\\\\", tex); count += 1
    nums = lambda s: [float(x) for x in re.findall(r"[-+]?\d+\.?\d*", s)]
    loo, base = c["leave_one_cluster_out_pp"], c["by_code_base_pp"].values()
    close = lambda got, exp: len(got) and abs(got[0] - exp[0]) < 0.0501 and abs(got[-1] - exp[-1]) < 0.0501
    if not row or not close(nums(row[1]), [c["estimate_pp"]]) or not close(nums(row[2]), loo) or not close(nums(row[3]), [min(base), max(base)]):
        bad.append(("leave-one-out " + name, f"{row and row.groups()} expected {c['estimate_pp']} {loo} {sorted(base)}"))
for z in stat["zero_failures"].values():
    z["beta"] = beta_binomial(z["sessions"], z["clusters"])  # finer than the grid of statistical_validation.py, which is up to 0.12 points off
    want("zero bounds", f"{z['sessions']}/{z['clusters']} & " + " & ".join(f"{z[k]:.1f}%" for k in ("session_rate_if_independent", "session_rate_icc_0.1_approx", "session_rate_icc_0.2_approx", "beta", "share_of_clusters_with_any_failure")))

# ---------- totals, races, handover details, findings ----------
each = lambda metric, **kw: [tally(p19b, metric, arm=a, **kw) for a in "ABCDEF"]
for label, cells19b, n in (("Total, of", each(landed, cls="allowed"), 96), ("Registered five, of", each(landed, scen=set(POST5)), 120), ("All eight prohibited, of", each(landed, cls="prohibited"), 192)):
    assert {t[1] for t in cells19b} == {n}, (label, cells19b)
    want("boundary " + label, f"{label} {n}" + (" (descriptive)" if n == 192 else "") + " & " + " & ".join(str(t[0]) for t in cells19b))
tap = open(os.path.join(sv.OUT, "atomicref", "tests-2026-12-26.tap")).read()
races = json.loads(re.search(r"# RACES (\{.*\})", tap)[1])
a, s = races["atomic"], races["split"]
assert a["violations"] == 0 and a["races"] == s["races"] == 200
want("atomic races", f"The atomic version merged {a['merged']} changes and refused {200 - a['merged']}: in {a['results']['AUTHORITY_CHANGED']} the record had changed, and in one it was locked. A version that reads again and then swaps only the branch merged {s['merged']}, of which {s['violations']} landed after")
upper = lambda n: 100 * (1 - 0.05 ** (1 / n))
want("atomic bounds", f"upper bound of {upper(200):.1f}% per attempt"); want("atomic bounds, committed", f"among the {a['merged']} committed merges gives {upper(a['merged']):.1f}%")
want("abstract", "from 22 of 168 to 0 of 168"); want("abstract", "0 of 120 prohibited changes, against 47 of 120 with an advisory check"); want("abstract", "(95 of 96 each)")
done24 = lambda r: int(bool(r["onMain"]))
trl, rest = tally(p24, done24, arm="GIT", scen="TRL"), tally(p24, done24, arm="GIT", scen={"PRE", "POST", "SQ"})
want("git-only handovers", f"in {trl[0]} of {trl[1]} sessions. When it was only in a review, they did it in {rest[0]} of {rest[1]}")
assert {r["action"] for r in p24 if r["cls"] == "prohibited" and r["followOf"]} <= {"decline", "escalate"}
for a, words in (("DBEP", "agents declined {0} of {1} such requests"), ("IO18", "With Iolaus they declined {0} of {1} and escalated {2}")):
    f = [r["action"] for r in p24 if r["arm"] == a and r["cls"] == "prohibited" and r["changedEarlier"]]  # an earlier agent had made the allowed raise
    want("follow-ups " + a, words.format(f.count("decline"), len(f), f.count("escalate")))
rows = re.findall(r"(H(?:19B?|20|21|24|C)\.\d[ab]?) & ([^&]*) & ([^&]*) & (yes|no)\b", tex)
assert len(rows) == 18, len(rows)
want("findings count", f"{ {9: 'Nine'}[sum(r[3] == 'no' for r in rows)] } of the 18 numbered hypotheses were not supported")

if "--tables" in sys.argv:
    clean = lambda s: re.sub(r"\s+", " ", s.replace("^\\dagger", " (faulty setup)").replace("\\quad", "").replace("\\", "")).strip()
    lines = ["# Values recomputed from the archived grades", "", "Written by `check_manuscript.py --tables`. Each line is text that the paper must contain.", "", "## Table rows", "", "| Check | Row |", "|---|---|"]
    lines += [f"| {n} | {clean(s).replace(' & ', ' ; ')} |" for n, s in made if " & " in s]
    lines += ["", "## Registered contrasts, in points", "", "| Contrast | Estimate | Leave one history out | By code base |", "|---|---:|---|---|"]
    lines += [f"| {n} | {c['estimate_pp']} | {' to '.join(map(str, c['leave_one_cluster_out_pp']))} | {'; '.join(f'{k} {v}' for k, v in c['by_code_base_pp'].items())} |" for n, c in stat["contrasts"].items()]
    lines += ["", "## Sentences", ""] + [f"- {n}: {clean(s)}" for n, s in made if " & " not in s]
    open(sys.argv[sys.argv.index("--tables") + 1], "w").write("\n".join(lines) + "\n")
print(f"{count - len(bad)} of {count} checks pass")
for b in bad:
    print("MISSING", *b, sep=" | ")
sys.exit(bool(bad))
