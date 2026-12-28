#!/usr/bin/env python3
"""Compare the frozen study code with the hashes printed in Appendix F of the paper.

The Iolaus programs, and one documentation bot that contains Iolaus code, are not included. For those the check is only that
the author's list of hashes, NOT_INCLUDED.json, agrees with the paper. An outside reader cannot check them against the files.
"""
import hashlib, json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
tex = open(os.path.join(ROOT, "research/flagship/v1-final/VADA_FLAGSHIP_PREPRINT_V1_FINAL.tex")).read()
table = tex[tex.index("Main frozen files"):]; table = table[:table.index(r"\end{table}")].replace(r"\_", "_")
rows = re.findall(r"\\texttt\{((?:harness|vada|iolaus-cli)/[\w.-]+)\}([^&]*)&\s*\\texttt\{([0-9a-f]{16})\}", table)
bad = 0; sha = lambda p: hashlib.sha256(open(os.path.join(ROOT, "experiments/handover", p), "rb").read()).hexdigest()
absent = json.load(open(os.path.join(ROOT, "experiments/handover/iolaus-cli/NOT_INCLUDED.json")))
for path, note, want in rows:
    if "as frozen" in note: path = path.replace("a23.mjs", "a23-first-150-sessions.mjs")
    got = (absent[path] if path in absent else sha(path))[:16]
    if got != want: bad += 1; print("DIFFERS", path, got, "printed:", want)
if len(rows) < 20: sys.exit(f"only {len(rows)} rows found in the paper's table")
print(f"{len(rows)} files, {sum(p in absent for p, _, _ in rows)} of them not included and compared with the author's list, " + ("all match" if not bad else f"{bad} differ")); sys.exit(bool(bad))
