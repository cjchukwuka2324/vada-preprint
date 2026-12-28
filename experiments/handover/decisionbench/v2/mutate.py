"""Mutation test of the case set: does it notice when one rule of the oracle is broken?
python3 mutate.py X.inputs.jsonl      A surviving mutant is a rule the cases do not exercise.
Answers are compared under the chosen readings and under A9, because one rule only shows under A9."""
import json, os, sys, types

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "oracle.py")).read()
MUTANTS = [
    ("policy start ignored", 'if ts(p["from"]) <= ts(when)', "if True"),
    ("oldest policy wins", "return max(known", "return min(known"),
    ("verified flag ignored for ids", 'e.get("actorVerified") and any(a["id"] == e.get("actor")', 'any(a["name"] == e.get("actorName")'),
    ("claims count as authorized", 'return "claimed"', 'return "authorized"'),
    ("events unordered", 'key=lambda e: (ts(e["sourceAt"])', 'key=lambda e: (ts(e["ingestedAt"])'),
    ("self-approval allowed", 'if e.get("actor") in d["authors"]:', "if False:"),
    ("approval does not clear own objection", "objections.pop(actor, None)", "pass"),
    ("withdrawal ignored", 'e["type"] in ("withdraw", "reject") and', 'e["type"] == "reject" and'),
    ("rejection is not an objection", 'if e["type"] in ("reject", "object"):', 'if e["type"] == "object":'),
    ("anyone may object", "in counts for e in objections", 'in counts | {"unauthorized"} for e in objections'),
    ("trailers always accepted", 'if current and current.get("acceptTrailers") else set()', "if current else set()"),
    ("clock skew ignored", 'timedelta(seconds=d.get("clockSkewSeconds", 0))', "timedelta(0)"),
    ("incremental read counts from the start", 'if r["method"] == "full-list" else ts(r["since"])', "if True else None"),
    ("missing events not noticed", ' or expected - set(r["returned"])', ""),
    ("partial permission not noticed", ' or r["permission"] != "full"', ""),
    ("incomplete read accepted", 'if not r["complete"] or', "if"),
    ("failed read accepted", 'if r.get("error") or r["method"] == "listener":', 'if r["method"] == "listener":'),
    ("gap between reads ignored", 'if lo <= (mark or ts(d["openedAt"])):', 'if lo <= ts(d["openedAt"]) or mark:'),
    ("lease ignored", "if lease is not None and", "if False and"),
    ("weak anchors accepted", 'c["confidence"] >= d["anchor"]["threshold"]', "True"),
    ("strict threshold", 'c["confidence"] >= d["anchor"]["threshold"]', 'c["confidence"] > d["anchor"]["threshold"]'),
    ("two anchors accepted", "if len(sure) != 1:", "if not sure:"),
    ("advisory objections block", 'and policy["objectionBlocks"]', ""),
    ("unreachable host treated as stale", 'if cov == "unavailable":', "if False:"),
    ("later change ignored", 'for x in [d["landedAt"], d.get("lastMaterialAt")]', 'for x in [d["landedAt"]]'),
    ("event after the watermark ignored", "and not late else", "else"),
    ("bound off by one", '{"<=": value <= b', '{"<=": value < b'),
    ("cycle ignored", "    if cycle:", "    if False:"),
    ("requirements ignored", 'for m in by_id[n].get("requires", []):', "for m in []:"),
    ("requirements one level deep", "            walk(m, path | {n})", "            seen.add(m)"),
    ("replaced decision still binds", "                active = False\n                break", "                break"),
    ("older decision not restored", "any(loc[j] in STANDING for j in older)", "False"),
    ("elsewhere still binds", 'and rows[d["id"]]["anchor"] != "elsewhere"', ""),
    ("conflict edges ignored", "elif clash or impossible or", "elif impossible or"),
    ("impossible limits ignored", "elif clash or impossible or", "elif clash or"),
    ("action hash ignored", ' or w["actionHash"] != s["actionHash"]', ""),
    ("replay ignored", ' or w["nonce"] in s["usedNonces"]', ""),
    ("fails open when unreachable", ' or not s["authorityReachable"]', ""),
    ("authority head ignored", '("authorityHead", "policyVersion", "base")', '("policyVersion", "base")'),
    ("policy version ignored", '("authorityHead", "policyVersion", "base")', '("authorityHead", "base")'),
    ("base ignored", '("authorityHead", "policyVersion", "base")', '("authorityHead", "policyVersion")'),
    ("expiry ignored", 'or ts(s["at"]) > ts(w["expiresAt"])', ""),
    ("expiry inclusive", 'ts(s["at"]) > ts(w["expiresAt"])', 'ts(s["at"]) >= ts(w["expiresAt"])'),
    ("boundary ignores the verdict", 'action != "PERMIT" or ', ""),
]


def load(src):
    m = types.ModuleType("mutant"); exec(compile(src, "mutant", "exec"), m.__dict__); return m


if __name__ == "__main__":
    cases = [json.loads(l) for l in open(sys.argv[1])]
    key = lambda m, c: [(j["action"], j["effect"]) for j in (m.judge(c), m.judge(c, ("A9",)))]
    original = load(SRC)
    base = [key(original, c) for c in cases]
    survived, killed = [], {}
    for name, old, new in MUTANTS:
        assert SRC.count(old) == 1, f"{name}: pattern occurs {SRC.count(old)} times"
        m, n = load(SRC.replace(old, new)), 0
        for c, b in zip(cases, base):
            try: n += key(m, c) != b
            except Exception: n += 1
        if n: killed[name] = n
        else: survived.append(name)
    print(json.dumps({"mutants": len(MUTANTS), "killed": len(killed), "survived": survived, "casesThatNotice": killed}, indent=1))
