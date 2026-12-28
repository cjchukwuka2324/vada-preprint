#!/usr/bin/env python3
"""Write ../release/VADA_FROZEN_INVENTORY.json: every research file at the freeze commit, by group, with git blob and last commit.

usage: inventory.py [commit]    default: the freeze commit. Reads git only, so later edits cannot change the result.
"""
import json, os, re, subprocess, sys

FREEZE = "6f0a94e4634d0648b2016a9901e2b4715b5d576b"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = subprocess.check_output(["git", "-C", HERE, "rev-parse", "--show-toplevel"], text=True).strip()
git = lambda *a: subprocess.check_output(["git", "-C", ROOT, *a], text=True)
F, H = "research/flagship/", "experiments/handover/"
# name, state, patterns (first group that matches a file keeps it)
GROUPS = [
    ("Manuscript source", "authoritative", F + r"v1-final/VADA_FLAGSHIP_PREPRINT_V1_FINAL\.(tex|bbl|pdf)$"),
    ("Bibliography", "authoritative", F + r"v1-final/(references\.bib|VADA_REFERENCE_VERIFICATION\.md|evidence/reference_checks\.csv)$"),
    ("Claim ledger", "authoritative; older ledgers are history", F + r"(v1-final/VADA_FINAL_CLAIM_LEDGER\.json|VADA_CLAIM_LEDGER\.json|CLAIM_LEDGER\.csv)$"),
    ("Earlier preprint", "frozen history", F + r"(arxiv-v1|manuscript)/"),
    ("TLA+ models and output", "original model frozen; half-open variant authoritative", F + r"(formal|v1-final/formal)/"),
    ("Formal specifications and proofs", "historical; the paper and the errata count", F + r"(VADA_(FORMAL|GENERALIZED|CONDITIONAL|MATHEMATICAL).*|FORMAL_VERIFICATION_REPORT|EXECUTION_BOUNDARY_.*|DECISIONBENCH_.*|v1-final/VADA_SPECIFICATION_ERRATA)\.md$"),
    ("Preregistrations", "frozen", F + r"(PREREG_PART19|PART\w+_(PREREGISTRATION|DESIGN_DRAFT)|CORRECTED_COMPARATOR_PREREGISTRATION|INFORMATION_MATCHED_STUDY_PREREGISTRATION|STATISTICAL_ANALYSIS_PLAN)\.md$"),
    ("Deviations and run notes", "append only", F + r"(DEVIATIONS|\w*RUN_NOTES|PROGRESS)\.md$"),
    ("Results reports", "frozen", F + r"\w*RESULTS\.md$"),
    ("Session grades and evidence", "frozen", F + r"(evidence|out)/"),
    ("Analysis scripts", "frozen for registered analyses", F + r"(scripts|v1-final/scripts)/"),
    ("Replication package", "built from this overlay", F + r"(replication|v1-final/package|v1-final/reference)/"),
    ("Other flagship reports", "mixed", F),
    ("Harness", "frozen", H + r"harness/"),
    ("DecisionBench fixtures", "RC1 frozen; v2 held out, not run", H + r"decisionbench/"),
    ("Reference implementations and comparators", "frozen", H + r"vada/"),
    ("Product code used as an arm", "never public as source", H + r"iolaus-cli/"),
    ("Parts 1 to 18", "history; not counted in the paper's 7,008", H),
]


def main(commit):
    groups = {n: {"state": s, "files": {}} for n, s, _ in GROUPS}
    for line in git("ls-tree", "-r", "-l", commit, "--", F, H).splitlines():
        meta, path = line.split("\t"); _, _, blob, size = meta.split()
        name = next(n for n, _, p in GROUPS if re.match(p, path))
        groups[name]["files"][path] = [blob, int(size)]
    out = {"commit": commit, "commit_time": git("show", "-s", "--format=%cI", commit).strip(), "branch": "release/vada-preprint-v1", "groups": []}
    for n, s, _ in GROUPS:
        files = groups[n]["files"]
        paths = [os.path.commonpath(files)] if files else []
        last = git("log", "-1", "--format=%h %cs", commit, "--", *(list(files) if len(files) < 400 else paths)).strip() if files else None
        out["groups"].append({"group": n, "state": s, "files": len(files), "bytes": sum(v[1] for v in files.values()), "last_change": last,
                              "blobs": files if len(files) <= 60 else {"tree of " + p: git("rev-parse", f"{commit}:{p}").strip() for p in paths}})
    dst = os.path.join(HERE, "..", "release", "VADA_FROZEN_INVENTORY.json")
    json.dump(out, open(dst, "w"), indent=1); open(dst, "a").write("\n")
    for g in out["groups"]: print(f"| {g['group']} | {g['files']:,} | {g['bytes'] / 1e6:.1f} MB | {g['last_change']} | {g['state']} |")


main(sys.argv[1] if len(sys.argv) > 1 else FREEZE)
