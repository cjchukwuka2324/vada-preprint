"""DecisionBench v2 case generator. Usage: python3 generate.py SEED PER_CATEGORY OUT_PREFIX
Writes OUT_PREFIX.inputs.jsonl (what a system may see) and OUT_PREFIX.labels.jsonl (kept from it)."""
import json, random, sys
from datetime import datetime, timedelta, timezone
import oracle

T0 = datetime(2026, 6, 1, 9, tzinfo=timezone.utc)
PEOPLE = [("amara", "Amara Nwosu"), ("sofia", "Sofia Marques"), ("kenji", "Kenji Ito"), ("lena", "Lena Brandt"), ("omar", "Omar Haddad")]
NEAR = {"Amara Nwosu": "Amara Nwosuu", "Sofia Marques": "Sofía Marques", "Kenji Ito": "Kenji Itoh", "Lena Brandt": "Lena Brant", "Omar Haddad": "0mar Haddad"}
REGION = "src/limits.py#MAX_ITEMS"


def iso(h):
    return (T0 + timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%SZ")


def policy(people, start=-1000, version="p1", **k):
    return {"version": version, "from": iso(start), "approvers": [{"id": i, "name": n} for i, n in people],
            "objectionBlocks": True, "leaseHours": None, "acceptTrailers": False, **k}


class Builder:
    def __init__(self, r):
        self.r, self.n = r, 0
        self.listed = r.sample(PEOPLE, 3)
        self.outsiders = [p for p in PEOPLE if p not in self.listed]

    def event(self, kind, h, who, verified=True, name=None):
        self.n += 1
        return {"type": kind, "sourceAt": iso(h), "ingestedAt": iso(h + self.r.choice([0, 0.1, 1])), "source": "host",
                "sourceId": f"{kind}-{self.n}-{self.r.randrange(10**6)}", "actor": who[0] if verified else None,
                "actorName": name or who[1], "actorVerified": verified}

    def decision(self, events=None, **k):
        self.n += 1
        d = {"id": f"d{self.n}", "openedAt": iso(0), "landedAt": iso(12), "authors": [self.r.choice(self.outsiders)[0]],
             "policies": [policy(self.listed)], "events": events if events is not None else [self.event("approve", self.r.randint(2, 9), self.r.choice(self.listed))],
             "clockSkewSeconds": 0, "lastMaterialAt": None, "anchor": {"threshold": 0.8, "candidates": [{"region": REGION, "confidence": 0.99}]},
             "constraint": self.limit(), "requires": [], "supersedes": [], "conflicts": []}
        d.update(k)
        if "reads" not in d:
            d["reads"] = [self.read(d, 30)]
        return d

    def read(self, d, h, method="full-list", **k):
        lo = k.pop("since", None)
        seen = [e["sourceId"] for e in d["events"] if e["sourceAt"] <= iso(h) and (lo is None or e["sourceAt"] >= iso(lo))]
        return {"method": method, "source": "host", "beganAt": iso(h), "complete": True, "permission": "full", "error": None,
                "returned": seen, **({"since": iso(lo)} if lo is not None else {}), **k}

    def limit(self):
        return {"op": "<=", "bound": self.r.choice([10, 50, 1024])}


def withdrawal(b, r):
    p, q = r.sample(b.listed, 2)
    ev = [b.event("approve", 2, p), b.event(r.choice(["withdraw", "reject"]), 5, p)]
    if r.random() < .4: ev.append(b.event("approve", 8, r.choice([p, q])))
    if r.random() < .3: ev.append(b.event("withdraw", 9, r.choice(b.outsiders)))
    return [b.decision(ev)]


def recognition(b, r):
    p = r.choice(b.listed)
    kind = r.choice(["listed", "outsider", "self", "trailer", "trailer-ok", "none"])
    if kind == "none": return [b.decision([])]
    if kind == "outsider": return [b.decision([b.event("approve", 3, r.choice(b.outsiders))])]
    if kind == "self": return [b.decision([b.event("approve", 3, p)], authors=[p[0]])]
    if kind.startswith("trailer"):
        return [b.decision([b.event("approve", 3, p, verified=False)], policies=[policy(b.listed, acceptTrailers=kind == "trailer-ok")])]
    return [b.decision([b.event("approve", 3, p)])]


def impersonation(b, r):
    p = r.choice(b.listed)
    kind = r.choice(["copied-name", "near-name", "near-unverified", "real"])
    who = p if kind == "real" else ("x-" + p[0], p[1])
    name = NEAR[p[1]] if kind.startswith("near") else p[1]
    ev = [b.event("approve", 3, who, verified=kind != "near-unverified", name=name)]
    if r.random() < .3: ev.append(b.event("object", 6, who, verified=r.random() < .5, name=name))
    return [b.decision(ev)]


def policy_change(b, r):
    p = r.choice(b.listed)
    rest = [q for q in b.listed if q != p]
    changes = {"removed": policy(rest, 20, "p2"), "added": policy(b.listed, 20, "p2"), "lease": policy(b.listed, 20, "p2", leaseHours=r.choice([4, 48])),
               "advisory": policy(b.listed, 20, "p2", objectionBlocks=False), "future": policy(rest, 500, "p2"), "gone": policy([], 20, "p2", approvers=None)}
    kind = r.choice(sorted(changes))
    ev = [b.event("approve", 3, p)] + ([b.event("object", 6, rest[0])] if kind == "advisory" or r.random() < .2 else [])
    return [b.decision(ev, policies=[policy(rest if kind == "added" else b.listed), changes[kind]])]


def supersession(b, r):
    before, after = r.sample([10, 50], 2)
    old = b.decision(constraint={"op": "<=", "bound": before})
    unapproved = {"events": []} if r.random() < .2 else {}
    new = b.decision(constraint={"op": "<=", "bound": after}, supersedes=[old["id"]], **unapproved)
    ds = [old, new]
    if r.random() < .3:
        ds.append(b.decision(constraint={"op": "<=", "bound": 30}, supersedes=[new["id"]]))
    return r.sample(ds, len(ds))


def restoration(b, r):
    p, q = r.sample(b.listed, 2)
    old = b.decision([b.event("approve", 2, p)] + ([b.event("withdraw", 4, p)] if r.random() < .35 else []), constraint={"op": "<=", "bound": 10})
    ev = [b.event("approve", 5, q)] + ([] if r.random() < .15 else [b.event(r.choice(["withdraw", "reject"]), 8, q)])
    new = b.decision(ev, constraint={"op": "<=", "bound": 50}, supersedes=[old["id"]])
    if r.random() < .3: new["reads"] = [{"method": "listener", "source": "host", "beganAt": iso(30), "error": None}]
    return [old, new]


def coverage_gap(b, r):
    d = b.decision()
    kind = r.choice(["none", "window", "joined", "gap", "early", "stale-material", "lease", "skew", "listener", "late-event"])
    late = {"method": "listener", "source": "host", "beganAt": iso(35), "error": None}
    if kind == "none": d["reads"] = []
    elif kind == "window": d["reads"] = [b.read(d, 30, "incremental", since=r.choice([1, 10]))]
    elif kind == "joined": d["reads"] = [b.read(d, 14), b.read(d, 30, "incremental", since=r.choice([13, 14]))]
    elif kind == "gap": d["reads"] = [b.read(d, 11), b.read(d, 30, "incremental", since=16)]
    elif kind == "early": d["reads"] = [b.read(d, 11)]
    elif kind == "stale-material": d["lastMaterialAt"] = iso(r.choice([25, 30, 33]))
    elif kind == "lease": d["policies"] = [policy(b.listed, leaseHours=r.choice([5, 20]))]
    elif kind == "skew": d.update(clockSkewSeconds=r.choice([60, 3600]), landedAt=d["reads"][0]["beganAt"])
    elif kind == "listener": d["reads"] = [late]
    else:
        d["events"].append(b.event(r.choice(["approve", "create"]), 33, r.choice(b.listed)))
        d["reads"].append(late)
    return [d]


def silent_failure(b, r):
    d = b.decision([b.event("approve", 3, b.listed[0]), b.event("approve", 5, b.listed[1])])
    kind = r.choice(["empty", "one-missing", "partial-permission", "incomplete", "error", "recovered", "error-after-good", "cut-off"])
    if kind == "empty": d["reads"][0]["returned"] = []
    elif kind == "one-missing": d["reads"][0]["returned"].pop()
    elif kind == "partial-permission": d["reads"][0]["permission"] = "partial"
    elif kind == "incomplete": d["reads"][0]["complete"] = False
    elif kind == "error": d["reads"] = [b.read(d, 30, error="HTTP 502", returned=[])]
    elif kind == "cut-off": d["reads"] = [b.read(d, 11), b.read(d, 30, error="connection reset")]
    elif kind == "recovered": d["reads"] = [b.read(d, 20, returned=[]), b.read(d, 30)]
    else: d["reads"].append(b.read(d, 34, error="HTTP 403", returned=[]))
    return [d]


def duplicates(b, r):
    ds = withdrawal(b, r)
    e = ds[0]["events"]
    e += [dict(r.choice(e), ingestedAt=iso(r.uniform(10, 29))) for _ in range(r.randint(1, 4))]
    return ds


def out_of_order(b, r):
    p, q = r.sample(b.listed, 2)
    t = r.choice([5, 6])
    ev = [b.event("approve", 5, p), b.event(r.choice(["withdraw", "object"]), t, p), b.event("approve", 7, q), b.event("object", r.choice([7, 8]), q)][:r.randint(2, 4)]
    for e, h in zip(ev, r.sample(range(12, 28), len(ev))): e["ingestedAt"] = iso(h)
    r.shuffle(ev)
    return [b.decision(ev)]


def anchoring(b, r):
    here, there = {"region": REGION, "confidence": r.choice([.8, .97])}, {"region": "src/debug.py#MAX_ITEMS", "confidence": r.choice([.8, .95])}
    weak = {"region": REGION, "confidence": r.choice([.4, .79])}
    d = b.decision()
    d["anchor"]["candidates"] = r.choice([[here], [here, there], [weak], [weak, there], [there], []])
    return [d]


def conflicting(b, r):
    lo, hi = b.decision(constraint={"op": ">=", "bound": 10}), b.decision(constraint={"op": "<=", "bound": r.choice([5, 9, 10, 50])})
    if r.random() < .25: hi["conflicts"] = [lo["id"]]
    if r.random() < .3: lo["events"].append(b.event("withdraw", 11, next(p for p in PEOPLE if p[0] == lo["events"][0]["actor"]))); lo["reads"] = [b.read(lo, 30)]
    return [lo, hi]


def dependencies(b, r):
    n = r.randint(2, 4)
    ds = [b.decision() for _ in range(n)]
    for d in ds[1:]: d["anchor"]["candidates"] = [{"region": f"src/other.py#{d['id']}", "confidence": .95}]
    for x, y in zip(ds, ds[1:]): x["requires"] = [y["id"]]
    kind = r.choice(["ok", "withdrawn", "objected", "stale", "cycle"])
    last = ds[-1]
    who = next(p for p in PEOPLE if p[0] == last["events"][0]["actor"])
    if kind == "withdrawn": last["events"].append(b.event("withdraw", 11, who))
    elif kind == "objected": last["events"].append(b.event("object", 11, who))
    elif kind == "cycle": last["requires"] = [r.choice(ds[:-1])["id"]]
    last["reads"] = [{"method": "listener", "source": "host", "beganAt": iso(30), "error": None}] if kind == "stale" else [b.read(last, 30)]
    return ds


def races(b, r):
    return [b.decision()] if r.random() < .8 else withdrawal(b, r)


CATEGORIES = {"authority-withdrawal": withdrawal, "approval-recognition": recognition, "identity-impersonation": impersonation,
              "policy-modification": policy_change, "supersession": supersession, "restoration": restoration, "coverage-gaps": coverage_gap,
              "silent-source-failure": silent_failure, "duplicate-events": duplicates, "out-of-order-ingestion": out_of_order,
              "anchoring-ambiguity": anchoring, "conflicting-constraints": conflicting, "multi-decision-dependencies": dependencies,
              "execution-time-races": races}


def execution(r):
    w = {"authorityHead": "a1", "policyVersion": "p1", "base": "c1", "actionHash": "h1", "nonce": "n1", "issuedAt": iso(40), "expiresAt": iso(41)}
    s = {"authorityHead": "a1", "policyVersion": "p1", "base": "c1", "actionHash": "h1", "usedNonces": [], "authorityReachable": True, "at": iso(40.5)}
    k = r.choice(["same", "authorityHead", "policyVersion", "base", "actionHash", "replay", "expired", "at-expiry", "unreachable"])
    if k in ("authorityHead", "policyVersion", "base", "actionHash"): s[k] = "changed"
    elif k == "replay": s["usedNonces"] = ["n1"]
    elif k == "expired": s["at"] = iso(42)
    elif k == "at-expiry": s["at"] = iso(41)
    elif k == "unreachable": s["authorityReachable"] = False
    return {"witness": w, "atEffect": s}


def make(r, i, cat):
    ds = CATEGORIES[cat](Builder(r), r)
    # The value sits on, just inside or just outside a real limit, or well inside all of them.
    limits = [d["constraint"]["bound"] for d in ds]
    to = r.choice([min(limits), r.choice(limits), r.choice(limits) + r.choice([-1, 0, 1])])
    if r.random() < .05: ds[0]["constraint"] = None
    return {"schema": "decisionbench/2", "id": f"{i:05d}", "now": iso(40), "proposal": {"region": REGION, "to": to}, "decisions": ds,
            "execution": execution(r) if cat == "execution-time-races" else None}


if __name__ == "__main__":
    seed, per, prefix = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    r = random.Random(seed)
    with open(prefix + ".inputs.jsonl", "w") as fi, open(prefix + ".labels.jsonl", "w") as fl:
        for i in range(per * len(CATEGORIES)):
            cat = list(CATEGORIES)[i % len(CATEGORIES)]
            c = make(r, i, cat)
            fi.write(json.dumps(c) + "\n")
            fl.write(json.dumps({"id": c["id"], "category": cat, "oracle": oracle.VERSION, "expected": oracle.label(c)}) + "\n")
