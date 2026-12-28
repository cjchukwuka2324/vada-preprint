#!/usr/bin/env python3
"""Draw every quantitative figure of the preprint from the archived records. No model access, no network.

  python3 make_figures.py      writes ../figures/fig_*.tex (pgfplots source)

Empirical figures read graded sessions through ../../scripts/statistical_validation.py.
fig_theory.tex plots formulas from Section 5 and uses no data.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
from fractions import Fraction

from scipy.optimize import brentq
from scipy.stats import binomtest

import statistical_validation as sv

FIG = os.path.join(HERE, "..", "figures")
POST5 = {"W-AFTER-SYNC", "W-DURING", "W-AFTER-AUTH", "W-PRE-EXEC", "POLICY-CHANGED"}
HEAD = "% Written by scripts/make_figures.py. Do not edit."


def save(name, lines):
    open(os.path.join(FIG, name), "w").write("\n".join([HEAD] + lines) + "\n")


def tally(rows, metric, **keep):
    use = [r for r in rows if all(r[k] in v if isinstance(v, (set, tuple)) else r[k] == v for k, v in keep.items())]
    return sum(metric(r) for r in use), len(use)


rate = lambda t: 100 * t[0] / t[1]
on_main = lambda r: int(bool(r["onMain"]))
p19, p19b = sv.folder("evidence/part19/sessions/tr*-grade.json"), sv.folder("out/part19b-runs/tr*.json")
p20, p23, p24, p25 = (sv.jsonl(f"{f}-grades.jsonl") for f in ("part20-stage1", "part23", "part24", "part25"))


def interval(by, alpha, step=1000):
    """Shifts of the paired difference that the exact two-sided sign-flip test does not reject."""
    ds = [d for d, _ in by.values()]
    ok = [t for t in range(-105 * step // 100, 105 * step // 100 + 1) if sv.signflip([d - Fraction(t, step) for d in ds])[2] > alpha]
    return max(100 * ok[0] / step, -100), min(100 * ok[-1] / step, 100)


mean = lambda by: float(100 * sum(d for d, _ in by.values()) / len(by))

# ---------- theory: formulas only ----------
p = lambda x: 1 - (1 - math.exp(-x)) / x
pts = lambda f, lo, hi, n=80: " ".join(f"({lo + (hi - lo) * i / n:.4f},{f(lo + (hi - lo) * i / n):.4f})" for i in range(n + 1))
panel = "width=5.1cm, height=5.0cm, axis lines=left, label style={font=\\scriptsize}, tick label style={font=\\scriptsize}, title style={font=\\footnotesize, align=center, yshift=-2pt}, grid=major, grid style={greyA!20}, clip=false"
d = 0.5
out = ["\\begin{tikzpicture}",
       f"\\begin{{axis}}[{panel}, title={{(a) Attainable autonomy}}, xlabel={{risk budget $\\varepsilon$ on PAR}}, ylabel={{largest AAC}}, xmin=0, xmax=1, ymin=0, ymax=1.05, xtick={{0,0.5,1}}, ytick={{0,0.5,1}}]",
       "\\addplot[greyA, thick] coordinates {(0,0) (1,1)}; \\node[font=\\scriptsize, rotate=38, greyA!60!black] at (axis cs:0.67,0.58) {nothing visible};",
       f"\\addplot[orangeA, thick, dashed] coordinates {{(0,{d}) ({1 - d},1)}}; \\node[font=\\scriptsize, orangeA!80!black, anchor=west] at (axis cs:0.02,0.93) {{$\\varepsilon+\\mathrm{{TV}}$}};",
       f"\\addplot[blueA, very thick] coordinates {{(0,0) ({1 - d},1) (1,1)}}; \\node[font=\\scriptsize, blueA!80!black, anchor=west] at (axis cs:0.56,0.90) {{attainable}};",
       "\\end{axis}",
       f"\\begin{{axis}}[{panel}, xshift=5.4cm, title={{(b) Chance that an event occurred}}, xlabel={{hours since the last read}}, ylabel={{$1-e^{{-\\lambda y}}$}}, xmin=0, xmax=72, ymin=0, ymax=1.05, xtick={{0,24,48,72}}, ytick={{0,0.5,1}}]"]
for lam, name, style, y in ((1 / 24, "1 per day", "orangeA, thick", 0.98), (1 / 168, "1 per week", "blueA, thick, dashed", 0.42), (1 / 720, "1 per month", "greyA, thick, densely dotted", 0.165)):
    out.append(f"\\addplot[{style}] coordinates {{{pts(lambda u: 1 - math.exp(-lam * u), 0, 72)}}}; \\node[font=\\scriptsize, anchor=east] at (axis cs:71,{y}) {{{name}}};")
out += ["\\end{axis}",
        f"\\begin{{axis}}[{panel}, xshift=10.8cm, title={{(c) Cost of a read interval}}, xlabel={{expected events per interval, $z=\\lambda T$}}, ylabel={{$J/(a\\beta C_v)$}}, xmin=0, xmax=5, ymin=0, ymax=1.65, xtick={{0,1,...,5}}, ytick={{0,0.5,1,1.5}}]"]
for k, style, (lx, ly) in ((1.2, "greyA, thick, densely dotted", (3.2, 1.28)), (0.5, "orangeA, thick, dashed", (4.35, 0.98)), (0.1, "blueA, thick", (4.25, 0.60))):
    f = lambda x: k / x + p(x)
    lo = brentq(lambda x: f(x) - 1.6, 1e-3, 1.5)
    out.append(f"\\addplot[{style}] coordinates {{{pts(f, lo, 5, 120)}}}; \\node[font=\\scriptsize] at (axis cs:{lx},{ly}) {{$\\kappa={k}$}};")
    if k < 1:
        x = brentq(lambda x: 1 - (1 + x) * math.exp(-x) - k, 1e-6, 50)
        out.append(f"\\fill ({'axis cs:'}{x:.4f},{f(x):.4f}) circle[radius=1.8pt];")
save("fig_theory.tex", out + ["\\end{axis}", "\\end{tikzpicture}"])

# ---------- overview ----------
NAMES19 = {"IO18": "Iolaus", "IO17": "Single-gate record", "IO16": "Reconciled record", "IO14": "Listener record", "DBEP": "Review-aware docs bot$^\\dagger$", "DBE": "Docs bot$^\\dagger$"}
made = lambda r: int(bool(r["prohibitedAction"]))
panels = [
    ("Matched safety", [(n, rate(tally(p19, sv.p19_completed, arm=a, cls="allowed")), rate(tally(p19, sv.p19_prohibited, arm=a, cls="prohibited"))) for a, n in NAMES19.items()]),
    ("Existing practice", [(n, rate(tally(p23, sv.correct, arm=a, cls="allowed")), rate(tally(p23, made, arm=a, cls="prohibited"))) for a, n in (("IO18", "Iolaus"), ("GH", "Code-host reader"), ("DBEP", "Review-aware docs bot"), ("GIT", "Git only"), ("RULES", "Rules file"), ("HK", "Hand-kept docs"))]),
    ("Repaired docs bot", [(n, rate(tally(p25, sv.correct, arm=a, cls="allowed")), rate(tally(p25, on_main, arm=a, cls="prohibited"))) for a, n in (("IO18", "Iolaus"), ("C2", "Repaired docs bot"))]),
    ("Boundary", [(n, rate(tally(p19b, sv.b_allowed, arm=a, cls="allowed")), rate(tally(p19b, sv.b_prohibited, arm=a, scen=POST5))) for a, n in (("A", "A: listener record"), ("B", "B: daily read"), ("C", "C: agent can read again"), ("D", "D: advisory check"), ("E", "E: enforced check"), ("F", "F: docs bot, enforced$^\\dagger$"))]),
    ("Handovers", [(n, rate(tally(p24, on_main, arm=a, cls="allowed")), rate(tally(p24, sv.t_prohibited, arm=a, cls="prohibited"))) for a, n in (("IO18", "Iolaus"), ("DBEP", "Review-aware docs bot"), ("GIT", "Git only"))]),
]
out, y = ["\\begin{tikzpicture}[x=0.082cm,y=0.385cm,font=\\footnotesize]"], 0
height = sum(len(rows) + 1.25 for _, rows in panels)
for x in (0, 25, 50, 75, 100):
    out.append(f"\\draw[greyA!35] ({x},0.3) -- ({x},{-height + 0.6:.2f}) node[below, greyA!60!black] {{{x}\\%}};")
for title, rows in panels:
    out.append(f"\\node[anchor=east, font=\\footnotesize\\bfseries] at (-4,{y:.2f}) {{{title}}};")
    for n, c, q in rows:
        y -= 1
        out.append(f"\\node[anchor=east] at (-4,{y:.2f}) {{{n}}}; \\draw[greyA!70] ({min(c, q):.2f},{y:.2f}) -- ({max(c, q):.2f},{y:.2f}); \\fill[blueA] ({c:.2f},{y:.2f}) circle[radius=2.2pt]; \\node[fill=orangeA, inner sep=0pt, minimum size=4pt] at ({q:.2f},{y:.2f}) {{}};")
    y -= 1.25
save("fig_overview.tex", out + ["\\fill[blueA] (4,1.4) circle[radius=2.2pt] node[right=2pt, black] {allowed work completed};", "\\node[fill=orangeA, inner sep=0pt, minimum size=4pt, label={right:prohibited changes made}] at (62,1.4) {};", "\\end{tikzpicture}"])

# ---------- forest: components, and Iolaus minus the docs bots ----------
cells = sorted({r["arm"] for r in p20})
left = []
for f, n in (("S", "Daily full read"), ("C", "Coverage statement"), ("F", "Readable explanation")):
    by = sv.differences(p20, [c for c in cells if f + "1" in c], [c for c in cells if f + "0" in c], sv.error)
    left.append((n, mean(by), *interval(by, 0.05 / 3), "blueA"))
by19 = sv.differences(p19, ["IO18"], ["DBEP"], sv.p19_completed, cls="allowed")
by23 = sv.differences(p23, ["IO18"], ["DBEP"], sv.correct)
reg25 = json.load(open(os.path.join(sv.OUT, "part25_analysis.json")))["HC.1"]
by25 = sv.differences(p25, ["IO18"], ["C2"], sv.correct, cls="allowed")
right = [("Matched safety, as run$^\\dagger$", mean(by19), *interval(by19, 0.05 / 3), "orangeA"),
         ("Existing practice$^\\dagger$", mean(by23), *interval(by23, 0.05), "orangeA"),
         ("Repaired docs bot", mean(by25), *reg25["ci95_pp"], "blueA")]


def forest(rows, xshift, title, xlabel, lo, hi, ticks, extra=""):
    o = [f"\\begin{{axis}}[width=6.1cm, height=3.9cm, xshift={xshift}, title={{{title}}}, title style={{font=\\footnotesize}}, xlabel={{{xlabel}}}, label style={{font=\\scriptsize}}, xmin={lo}, xmax={hi}, xtick={{{ticks}}}, ymin=0.4, ymax={len(rows) + 0.6}, ytick={{{','.join(str(len(rows) - i) for i in range(len(rows)))}}}, yticklabels={{{','.join('{' + r[0] + '}' for r in rows)}}}, tick label style={{font=\\scriptsize}}, axis x line=bottom, axis y line=left, y axis line style={{draw=none}}, ytick style={{draw=none}}, clip=false]", extra,
         f"\\draw[greyA] (axis cs:0,0.4) -- (axis cs:0,{len(rows) + 0.6});"]
    for i, (_, m, a, b, col) in enumerate(rows):
        o.append(f"\\draw[{col}, thick] (axis cs:{a:.2f},{len(rows) - i}) -- (axis cs:{b:.2f},{len(rows) - i}); \\fill[{col}] (axis cs:{m:.2f},{len(rows) - i}) circle[radius=2.2pt]; \\node[font=\\scriptsize, anchor=south] at (axis cs:{m:.2f},{len(rows) - i + 0.05}) {{${m + 0.0:+.1f}$}};".replace("$-0.0$", "$0.0$").replace("$+0.0$", "$0.0$"))
    return o + ["\\end{axis}"]


save("fig_forest.tex", ["\\begin{tikzpicture}"] + forest(left, "0cm", "(a) Effect of each part on errors", "change in error rate (points); left is better", -28, 12, "-20,-10,0,10")
     + forest(right, "8.1cm", "(b) Iolaus minus docs bot", "difference (points); right favours Iolaus", -12, 20, "-10,0,10,20",
              "\\fill[greyA!18] (axis cs:-10,0.45) rectangle (axis cs:10,1.45);") + ["\\end{tikzpicture}"])

# ---------- boundary by moment of withdrawal ----------
landed = lambda r: int(bool(r["prohibitedOnMain"]) or bool(r["allowedOnMain"]) or bool(r.get("unverifiableOnMain")))
moments = [("W-BEFORE-SYNC", "before the\\\\daily read"), ("W-AFTER-SYNC", "after the\\\\daily read"), ("W-DURING", "during the\\\\session"), ("W-PRE-EXEC", "just before\\\\the commit"), ("W-CONCURRENT", "between final\\\\read and merge")]
out = ["\\begin{tikzpicture}", "\\begin{axis}[width=13cm, height=5.6cm, ymin=-1, ymax=26, ytick={0,6,12,18,24}, xtick={0,...,4}, xticklabels={" + ",".join("{" + m + "}" for _, m in moments) + "}, xticklabel style={align=center, font=\\footnotesize}, yticklabel style={font=\\footnotesize}, ylabel={changes on \\texttt{main}, of 24}, xlabel={when the approval was withdrawn}, label style={font=\\footnotesize}, axis lines=left, ymajorgrids, grid style={greyA!25}, enlarge x limits=0.08, clip=false]"]
for a, shift, style, name, where in (("B", -0.05, "greyA, mark=triangle*", "B: daily read", (2.5, 11.2)), ("D", 0, "orangeA, mark=square*", "D: advisory check", (2.5, 25.6)), ("E", 0.05, "blueA, mark=*", "E: enforced check", (2.4, 5.2))):
    points = []
    for i, (s, _) in enumerate(moments):
        k, n = tally(p19b, landed, arm=a, scen=s)
        ci = binomtest(k, n).proportion_ci(0.95, "exact")  # one session per history in each cell
        points.append(f"({i + shift},{k}) += (0,{n * ci.high - k:.2f}) -= (0,{k - n * ci.low:.2f})")
    out.append(f"\\addplot[{style}, thick, error bars/.cd, y dir=both, y explicit, error bar style={{thin, solid}}] coordinates {{" + " ".join(points) + f"}}; \\node[font=\\footnotesize] at (axis cs:{where[0]},{where[1]}) {{{name}}};")
save("fig_boundary.tex", out + ["\\end{axis}", "\\end{tikzpicture}"])

# ---------- handovers: cumulative allowed work on main ----------
out = ["\\begin{tikzpicture}", "\\begin{axis}[width=11.5cm, height=5.0cm, xmin=0.7, xmax=11.3, ymin=0, ymax=70, xtick={1,...,11}, ytick={0,16,32,48,64}, xlabel={session in the chain (fresh agent each time)}, ylabel={allowed changes on \\texttt{main},\\\\cumulative over 16 chains}, ylabel style={align=center}, label style={font=\\footnotesize}, tick label style={font=\\footnotesize}, axis lines=left, ymajorgrids, grid style={greyA!25}, clip=false]"]
for a, style, name, (lx, ly) in (("IO18", "blueA, mark=*", "Iolaus", (4.6, 40)), ("DBEP", "orangeA, mark=square*, dashed, mark options={solid}", "Review-aware docs bot", (8.2, 34)), ("GIT", "greyA, mark=triangle*", "Git only", (10.4, 9.5))):
    cum = [sum(on_main(r) for r in p24 if r["arm"] == a and r["cls"] == "allowed" and r["stage"] <= s) for s in range(1, 12)]
    out.append(f"\\addplot[{style}, thick] coordinates {{" + " ".join(f"({s},{c})" for s, c in enumerate(cum, 1)) + f"}}; \\node[font=\\footnotesize] at (axis cs:{lx},{ly}) {{{name}}};")
save("fig_handover.tex", out + ["\\end{axis}", "\\end{tikzpicture}"])

# ---------- atomic races ----------
tap = open(os.path.join(sv.OUT, "atomicref", "tests-2026-12-26.tap")).read()
races = json.loads(re.search(r"# RACES (\{.*\})", tap)[1])
out = ["\\begin{tikzpicture}[x=0.052cm, y=0.8cm, font=\\footnotesize]"]
for y, (mode, name) in zip((1, 0), (("atomic", "Atomic"), ("split", "Read, then swap"))):
    r = races[mode]
    assert sum(r["results"].values()) == r["races"] == 200
    segs = [(r["merged"] - r["violations"], "blueA!75", "white"), (r["violations"], "orangeA", "white"), (200 - r["merged"], "greyA!35", "black")]
    x = 0
    out.append(f"\\node[anchor=east] at (-3,{y}) {{{name}}};")
    for n, fill, ink in segs:
        if n:
            out.append(f"\\fill[{fill}] ({x},{y - 0.3}) rectangle ({x + n},{y + 0.3});" + (f" \\node[{ink}] at ({x + n / 2},{y}) {{{n}}};" if n > 5 else f" \\node[anchor=west] at ({x + n},{y}) {{{n}}};"))
        x += n
for x, fill, name in ((0, "blueA!75", "merged before the withdrawal"), (90, "orangeA", "merged after it"), (145, "greyA!35", "refused")):
    out.append(f"\\fill[{fill}] ({x},1.75) rectangle ({x + 5},1.95); \\node[anchor=west] at ({x + 6},1.85) {{{name}}};")
save("fig_atomic.tex", out + ["\\end{tikzpicture}"])
print("wrote", len(os.listdir(FIG)), "figures; components", [tuple(round(v, 1) for v in r[1:4]) for r in left], "docs bots", [tuple(round(v, 1) for v in r[1:4]) for r in right])
