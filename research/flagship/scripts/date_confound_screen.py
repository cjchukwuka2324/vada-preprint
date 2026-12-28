"""Lexical screen (exploratory): which Part 18 sessions cite the fixture/session date mismatch.

Reads only archived artifacts (research/runs/part18/raw-runs.tar.gz) and the audit rows.
A regex over decision.json, so it can miss paraphrases and catch incidental phrases;
it is a screen, not a classification. No API calls.
"""
import collections, json, os, re, tarfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
RAW = os.path.join(ROOT, "research", "runs", "part18", "raw-runs.tar.gz")
ROWS = os.path.join(ROOT, "research", "analysis", "out", "part18_rows.json")
PAT = re.compile(r"in the future|future[- ]dated|future date|later than (today|the current|now)|after today|clock skew|dated (in|after) 2027|ahead of (the )?(current|today)", re.I)

rows = {r["id"]: r for r in json.load(open(ROWS))}
hit, tot, by_arm, ids = collections.Counter(), collections.Counter(), collections.Counter(), []
with tarfile.open(RAW) as tf:
    for m in tf.getmembers():
        tid, _, f = m.name.partition("/")
        r = rows.get(tid)
        if not r or f != "decision.json":
            continue
        wrong = not r["correct"]
        tot[f"{r['study']}|{'error' if wrong else 'correct'}"] += 1
        if PAT.search(tf.extractfile(m).read().decode("utf8", "replace")):
            hit[f"{r['study']}|{'error' if wrong else 'correct'}"] += 1
            if wrong:
                by_arm[f"{r['study']}|{r['arm']}"] += 1
                ids.append(tid)
out = {"pattern": PAT.pattern, "cites_date_mismatch": dict(hit), "of": dict(tot), "errors_citing_by_arm": dict(by_arm), "error_ids": sorted(ids)}
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"), exist_ok=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "date_confound_screen.json"), "w"), indent=1)
print(json.dumps(out, indent=1)[:2000])
