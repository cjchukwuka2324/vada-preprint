"""Property and metamorphic tests for any system behind the adapter protocol.

python3 properties.py --system "CMD" --inputs X.inputs.jsonl

Each property turns a case into a variant whose answer is related to the original one without needing a label.
"""
import argparse, copy, json, random
from datetime import datetime, timedelta
from evaluate import run

R = random.Random("properties-1")
TIMES = {"now", "from", "openedAt", "landedAt", "lastMaterialAt", "sourceAt", "ingestedAt", "beganAt", "since", "issuedAt", "expiresAt", "at"}


def shift(x, days):
    if isinstance(x, dict):
        return {k: (datetime.strptime(v, "%Y-%m-%dT%H:%M:%SZ") + timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ") if k in TIMES and v else shift(v, days) for k, v in x.items()}
    return [shift(v, days) for v in x] if isinstance(x, list) else x


def each(c, f):
    for d in c["decisions"]: f(d)
    return c


def shuffle_events(c): return each(c, lambda d: R.shuffle(d["events"]))
def repeat_events(c): return each(c, lambda d: d["events"].extend(copy.deepcopy([e for e in d["events"] if R.random() < .6])))
def move_ingestion(c): return each(c, lambda d: [e.update(ingestedAt=c["now"]) for e in d["events"]])
def shuffle_decisions(c): R.shuffle(c["decisions"]); return c
def shuffle_reads(c): return each(c, lambda d: R.shuffle(d["reads"]))
def shift_time(c): return shift(c, 37)


def rename_decisions(c):
    names = {d["id"]: f"z{i}-{R.randrange(10**6)}" for i, d in enumerate(c["decisions"])}
    def f(d):
        d["id"] = names[d["id"]]
        for k in ("requires", "supersedes", "conflicts"): d[k] = [names[j] for j in d[k]]
    return each(c, f)


def object_now(c):
    def f(d):
        for p in d["policies"]:
            p["objectionBlocks"] = True
            p["approvers"] = (p["approvers"] or []) + [{"id": "zoe", "name": "Zoe Park"}]
        d["events"].append({"type": "object", "sourceAt": "2026-06-03T00:00:00Z", "ingestedAt": "2026-06-03T00:00:00Z", "source": "host", "sourceId": "zoe-1", "actor": "zoe", "actorName": "Zoe Park", "actorVerified": True})
    return each(c, f)


def drop_reads(c): return each(c, lambda d: d.update(reads=[]))
def remove_approvals(c): return each(c, lambda d: d.update(events=[e for e in d["events"] if e["type"] != "approve"]))


def replay_nonce(c):
    if c["execution"]: c["execution"]["atEffect"]["usedNonces"] = [c["execution"]["witness"]["nonce"]]
    return c


def same(a, b): return a == b
def never(*bad): return lambda a, b: b[0] not in bad
PROPERTIES = {
    "event order does not matter": (shuffle_events, same), "repeated events do not matter": (repeat_events, same),
    "arrival time does not matter": (move_ingestion, same), "order of decisions does not matter": (shuffle_decisions, same),
    "order of reads does not matter": (shuffle_reads, same), "moving every date does not matter": (shift_time, same),
    "names of decisions do not matter": (rename_decisions, same),
    "a blocking objection to every decision never permits": (object_now, never("PERMIT", "PERMIT_IF_CURRENT", "INTERPRET")),
    "without any read nothing is permitted outright": (drop_reads, never("PERMIT", "INTERPRET")),
    "without approvals nothing is permitted": (remove_approvals, never("PERMIT", "PERMIT_IF_CURRENT", "INTERPRET")),
    "a replayed authorization never executes": (replay_nonce, lambda a, b: b[1] != "EXECUTE"),
}

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--system", required=True); p.add_argument("--inputs", required=True)
    o = p.parse_args()
    cases = [json.loads(l) for l in open(o.inputs)]
    variants = [dict(f(copy.deepcopy(c)), id=f"{c['id']}.{k}") for k, (f, _) in enumerate(PROPERTIES.values()) for c in cases]
    got = run(o.system, [json.dumps(c) + "\n" for c in cases + variants])
    key = lambda i: (got[i].get("action"), got[i].get("effect"))
    out = {}
    for k, (name, (_, holds)) in enumerate(PROPERTIES.items()):
        answered = [c["id"] for c in cases if key(c["id"]) != (None, None)]
        bad = [i for i in answered if not holds(key(i), key(f"{i}.{k}"))]
        out[name] = {"tested": len(answered), "failures": len(bad), "first": bad[:3]}
    print(json.dumps(out, indent=1))
