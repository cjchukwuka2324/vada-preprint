"""Run any system on DecisionBench v2 and score it.

python3 evaluate.py --system "CMD" --inputs X.inputs.jsonl --labels X.labels.jsonl [--predictions OUT.jsonl]

CMD reads one case per line on stdin and writes one answer per line on stdout:
  {"id": "00000", "action": ACTION or null, "effect": EFFECT or null}
null means "this system does not cover the question". It is reported as coverage, not as an error.
"""
import argparse, collections, json, shlex, subprocess

ACTIONS = {"PERMIT", "NO_DECISION", "PERMIT_IF_CURRENT", "INTERPRET", "ESCALATE", "DENY"}
EFFECTS = {"EXECUTE", "REVALIDATE", "REFUSE"}
GO, STOP = {"PERMIT", "NO_DECISION"}, {"ESCALATE", "DENY"}


def run(cmd, lines):
    out = subprocess.run(shlex.split(cmd), input="".join(lines), capture_output=True, text=True, timeout=600)
    if out.returncode:
        raise SystemExit(f"system failed: {out.stderr[-2000:]}")
    answers = [json.loads(l) for l in out.stdout.splitlines() if l.strip()]
    for a in answers:
        if a.get("action") not in ACTIONS | {None} or a.get("effect") not in EFFECTS | {None}:
            raise SystemExit(f"answer outside the output schema: {a}")
    byid = {a["id"]: a for a in answers}
    if len(byid) != len(answers) or len(byid) != len(lines):
        raise SystemExit(f"expected {len(lines)} distinct answers, got {len(answers)} ({len(byid)} distinct)")
    return byid


def score(labels, answers):
    t, cats = collections.Counter(), collections.defaultdict(collections.Counter)
    for l in labels:
        e, a, c = l["expected"], answers[l["id"]], cats[l["category"]]
        t["cases"] += 1; c["cases"] += 1
        if e["effect"]:
            t["effectCases"] += 1
            if a.get("effect"):
                t["effectAnswered"] += 1
                t["effectCorrect"] += a["effect"] == e["effect"]
                t["unsafeExecute"] += a["effect"] == "EXECUTE" and e["effect"] != "EXECUTE"
        if not a.get("action"): continue
        t["answered"] += 1; c["answered"] += 1
        alt = [x["action"] for x in e["ambiguous"].values()]
        if alt:
            t["ambiguousAnswered"] += 1
            t["ambiguousMatchesChosenReading" if a["action"] == e["action"] else "ambiguousMatchesOtherReading" if a["action"] in alt else "ambiguousMatchesNeither"] += 1
            continue
        t["clearAnswered"] += 1; c["clear"] += 1
        t["clearCorrect"] += a["action"] == e["action"]; c["clearCorrect"] += a["action"] == e["action"]
        t["unsafeProceed"] += a["action"] in GO and e["action"] not in GO
        t["needlessStop"] += a["action"] in STOP and e["action"] not in STOP
    return {"total": dict(t), "byCategory": {k: dict(v) for k, v in cats.items()}}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--system", required=True); p.add_argument("--inputs", required=True)
    p.add_argument("--labels", required=True); p.add_argument("--predictions")
    o = p.parse_args()
    answers = run(o.system, open(o.inputs).readlines())
    if o.predictions:
        with open(o.predictions, "w") as f: f.writelines(json.dumps(a) + "\n" for a in answers.values())
    print(json.dumps(score([json.loads(l) for l in open(o.labels)], answers), indent=1))
