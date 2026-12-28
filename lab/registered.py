#!/usr/bin/env python3
"""Run the registered analysis of every study on the archived grades and compare with the archived results.

The scripts are the frozen ones and write their result next to the data. So each runs in a temporary mirror of
research/flagship that has the data but not that result, and the file it writes there is compared with the archived one.
"""
import json, math, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); F = os.path.join(ROOT, "research/flagship")
# study, script, its arguments, the result it writes (relative to research/flagship)
JOBS = [("matched safety", "part19_analysis.py", [], "scripts/out/part19_analysis.json"),
        ("boundary", "part19b_analysis.py", [], "out/part19b_analysis.json"),
        ("gates", "part20s2_analysis.py", ["out/part20s2-grades.jsonl"], "out/part20s2_analysis.json"),
        ("gates, sensitivity", "part20s2_sensitivity.py", [], "out/part20s2_sensitivity.json"),
        ("uncertain links", "part21_agent_analysis.py", ["out/part21-agent-grades.jsonl"], "out/part21_agent_analysis.json"),
        ("uncertain links, sensitivity", "part21_agent_sensitivity.py", [], "out/part21_agent_sensitivity.json"),
        ("existing practice", "part23_analysis.py", [], "out/part23_analysis.json"),
        ("handovers", "part24_analysis.py", ["out/part24-grades.jsonl"], "out/part24_analysis.json"),
        ("handovers, sensitivity", "part24_sensitivity.py", [], "out/part24_sensitivity.json"),
        ("repaired docs bot", "part25_analysis.py", ["out/part25-grades.jsonl"], "out/part25_analysis.json"),
        ("repaired docs bot, sensitivity", "part25_sensitivity.py", [], "out/part25_sensitivity.json"),
        ("components", None, [], "out/part20-stage1-analysis.json")]


def link(src, dst, skip=()):
    os.makedirs(dst, exist_ok=True)
    for n in os.listdir(src):
        if n not in skip: os.symlink(os.path.join(src, n), os.path.join(dst, n))


def components(tmp):  # this script reads one folder per session and prints its result
    for r in map(json.loads, open(os.path.join(F, "out/part20-stage1-grades.jsonl"))):
        d = os.path.join(tmp, r["id"]); os.makedirs(d); json.dump(r, open(os.path.join(d, "grade20.json"), "w"))
    r = subprocess.run(["node", os.path.join(ROOT, "experiments/handover/analysis/analyze_p20s1.mjs"), tmp], capture_output=True, text=True)
    if r.returncode: return r, None
    got = json.loads(r.stdout)
    if got.get("excluded") == []: del got["excluded"]  # an option added after the archived run; empty when unused
    return r, got


def differences(a, b, at=""):
    """Every place where two results differ. Floats may differ in the last digits, because numpy uses the processor's own instructions."""
    if isinstance(a, dict) and isinstance(b, dict): return [d for k in sorted({*a, *b}) for d in (differences(a[k], b[k], f"{at}/{k}") if k in a and k in b else [f"{at}/{k} is only in one"])]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b): return [d for i, (x, y) in enumerate(zip(a, b)) for d in differences(x, y, f"{at}/{i}")]
    # The mixed models (glmm) are fitted by an optimizer that stops at a tolerance of its own, so they agree to fewer digits.
    if isinstance(a, float) and isinstance(b, float) and math.isclose(a, b, rel_tol=1e-3 if "glmm" in at else 1e-9, abs_tol=1e-12): return []
    return [] if a == b else [f"{at}: {str(a)[:60]} instead of {str(b)[:60]}"]


def run(job):
    study, script, args, want = job
    with tempfile.TemporaryDirectory() as tmp:
        if script is None: r, got = components(tmp)
        else:
            m = os.path.join(tmp, "research/flagship"); base = os.path.basename(want)
            link(F, m, ("scripts", "out")); link(os.path.join(F, "out"), os.path.join(m, "out"), (base,))
            shutil.copytree(os.path.join(F, "scripts"), os.path.join(m, "scripts"), ignore=shutil.ignore_patterns("__pycache__", base)); os.symlink(os.path.join(ROOT, "experiments"), os.path.join(tmp, "experiments"))
            if "19b" in script or "23" in script: shutil.copy(os.path.join(F, "scripts/out/part19_analysis.json"), os.path.join(m, "scripts/out"))
            r = subprocess.run([sys.executable, "-B", os.path.join(m, "scripts", script), *args], cwd=m, capture_output=True, text=True)
            out = os.path.join(m, want); got = json.load(open(out)) if os.path.exists(out) else None
    if r.returncode or got is None: return False, study, r.stderr[-500:] or "it wrote no result"
    diff = differences(got, json.load(open(os.path.join(F, want))))
    return not diff, study, f"DIFFERS from the archived result in {len(diff)} places: " + "; ".join(diff[:8]) if diff else "same as the archived result"


with ThreadPoolExecutor(4) as ex: res = list(ex.map(run, JOBS))
for ok, study, note in res: print("pass " if ok else "FAIL ", study.ljust(31), note)
n = sum(ok for ok, _, _ in res); print(f"{n} of {len(res)} registered analyses"); sys.exit(n < len(res))
