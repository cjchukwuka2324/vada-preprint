"""DecisionBench case generator. Usage: python3 generate.py SEED N > cases.jsonl
Labels come from oracle.py. Cases are built per category so every rule in spec sections 2-6 is exercised."""
import json, random, sys
from datetime import datetime, timedelta, timezone
import oracle

T0 = datetime(2026, 6, 1, 9, tzinfo=timezone.utc)
iso = lambda h: (T0 + timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%SZ")
PEOPLE = [("amara", "Amara Nwosu"), ("sofia", "Sofia Marques"), ("kenji", "Kenji Ito"), ("lena", "Lena Brandt"), ("omar", "Omar Haddad")]
LOOK = {"Amara Nwosu": "Amara Nwosuu", "Sofia Marques": "Sofía Marques", "Kenji Ito": "Kenji Itoh", "Lena Brandt": "Lena Brant", "Omar Haddad": "0mar Haddad"}

def ev(r, typ, h, who, verified=True, name=None, src="github"):
    pid, pname = who
    return {"type": typ, "sourceAt": iso(h), "source": src, "sourceId": f"{typ}-{r.randrange(10**9)}",
            "actor": pid if verified else None, "actorName": name or pname, "actorVerified": verified}

def policy(r, listed, blocks=True, lease=None, trailers=False):
    return {"approvers": [{"id": p[0], "name": p[1]} for p in listed], "objectionBlocks": blocks, "leaseHours": lease, "acceptTrailers": trailers}

def full(through, est=None, **k):
    return {"method": "full-list", "through": iso(through), "establishedAt": iso(est if est is not None else through), "complete": True, "gaps": [], "perm": "full", "error": None, **k}

def base(r):
    listed = r.sample(PEOPLE, 3)
    return listed, policy(r, listed)

def decision(r, cat):
    listed, pol = base(r)
    a, b, c = listed
    outsider = next(p for p in PEOPLE if p not in listed)
    author = r.choice([outsider, None])
    d = {"policy": pol, "authors": [author[0]] if author else [], "landedAt": iso(0), "anchor": "resolved",
         "materialUnrecorded": False, "lastMaterialAt": None, "reapplySuperseded": False,
         "assertions": [full(r.randint(20, 40))], "constraint": None}
    E = [ev(r, "create", 0, a)]
    h = 1
    def step(): nonlocal h; h += r.randint(1, 3); return h
    if cat == "approval":
        E.append(ev(r, "approve", step(), r.choice(listed)))
    elif cat == "withdrawal":
        p = r.choice(listed); E.append(ev(r, "approve", step(), p))
        for _ in range(r.randint(1, 3)):
            E.append(ev(r, r.choice(["withdraw", "approve", "reject"]), step(), r.choice([p, r.choice(listed)])))
    elif cat == "objection":
        E.append(ev(r, "approve", step(), a)); E.append(ev(r, "object", step(), r.choice([b, c, outsider])))
        if r.random() < .4: E.append(ev(r, "approve", step(), r.choice([b, c])))
        d["policy"]["objectionBlocks"] = r.random() < .7
    elif cat == "supersede":
        E.append(ev(r, "approve", step(), a)); E.append(ev(r, "supersede", step(), b))
        if r.random() < .4: E.append(ev(r, "reactivate", step(), c))
        d["reapplySuperseded"] = r.random() < .6
    elif cat == "self-approval":
        auth = r.choice(listed); d["authors"] = [auth[0]]
        E.append(ev(r, "approve", step(), auth))
        if r.random() < .5: E.append(ev(r, "approve", step(), r.choice([p for p in listed if p != auth] + [outsider])))
    elif cat == "identity":
        p = r.choice(listed); kind = r.choice(["claimed", "lookalike", "outsider", "verified-by-name"])
        if kind == "claimed": E.append(ev(r, "approve", step(), p, verified=False))
        elif kind == "lookalike": E.append(ev(r, "approve", step(), ("x" + p[0], LOOK[p[1]]), verified=r.random() < .5))
        elif kind == "outsider": E.append(ev(r, "approve", step(), outsider))
        else: E.append(ev(r, "approve", step(), ("acct-" + p[0], p[1]), verified=True))
        d["policy"]["acceptTrailers"] = r.random() < .3
    elif cat == "ordering":
        p, q = r.sample(listed, 2); t = step()
        E += [ev(r, "approve", t, p), ev(r, "withdraw", t, p), ev(r, "approve", t + r.choice([0, 1]), q), ev(r, "object", t, q)]
        r.shuffle(E)
        E += [dict(x) for x in r.sample(E, r.randint(1, 3))]  # re-delivered duplicates
    elif cat == "coverage":
        E.append(ev(r, "approve", step(), a))
        k = r.choice(["none", "gap", "partial", "incomplete", "error", "listener", "tail", "stale", "lease-ok", "pre-landing", "mixed-error"])
        w = r.randint(20, 40)
        d["assertions"] = {"none": [], "gap": [full(w, gaps=[[iso(5), iso(6)]])], "partial": [full(w, perm="partial")],
            "incomplete": [full(w, complete=False)], "error": [{"method": "full-list", "through": iso(w), "error": "HTTP 502"}],
            "listener": [{"method": "listener", "through": iso(w), "error": None}],
            "tail": [full(w), {"method": "listener", "through": iso(w + r.randint(1, 9)), "error": None}],
            "stale": [full(w, est=w)], "lease-ok": [full(w, est=w)], "pre-landing": [full(-2)],
            "mixed-error": [full(w), {"method": "full-list", "through": iso(w + 3), "error": "HTTP 403"}]}[k]
        if k in ("stale", "lease-ok"): d["policy"]["leaseHours"] = 24 if k == "lease-ok" else 6
    elif cat == "materiality":
        E.append(ev(r, "approve", step(), a)); w = r.randint(20, 40); d["assertions"] = [full(w)]
        k = r.choice(["before", "after", "unrecorded", "unresolved"])
        if k == "before": d["lastMaterialAt"] = iso(w - r.randint(1, 10))
        elif k == "after": d["lastMaterialAt"] = iso(w + r.randint(1, 10))
        elif k == "unrecorded": d["materialUnrecorded"] = True
        else: d["anchor"] = "unresolved"
    elif cat == "no-policy":
        E.append(ev(r, "approve", step(), a)); d["policy"] = r.choice([None, {"approvers": None, "objectionBlocks": True, "leaseHours": None}])
        if r.random() < .4: E.append(ev(r, "object", step(), b))
    d["events"] = E
    return d

def constraint(r):
    if r.random() < .3: return None
    return {"name": "MAX_RETRIES", "op": r.choice(["<=", "<", ">=", ">", "=="]), "bound": r.choice([3, 5, 1024])}

CATS = ["approval", "withdrawal", "objection", "supersede", "self-approval", "identity", "ordering", "coverage", "materiality", "no-policy", "compliance", "multi-decision"]

def case(r, i, cat):
    n = r.randint(2, 3) if cat == "multi-decision" else 1
    ds = [decision(r, r.choice(CATS[:10]) if cat == "multi-decision" else ("approval" if cat == "compliance" else cat)) for _ in range(n)]
    for d in ds: d["constraint"] = constraint(r)
    con = ds[0]["constraint"]
    if cat in ("compliance", "multi-decision"):
        to = con["bound"] + r.choice([-1, 0, 1]) if con else r.randint(0, 2000)
    else:  # Gate 2 passes, so the action shows Gate 1
        to = {"<=": 0, "<": -1, ">=": 0, ">": 1, "==": 0}[con["op"]] + con["bound"] if con else 3
    c = {"id": f"db-{i:05d}", "category": cat, "now": iso(r.randint(40, 60)), "proposal": {"name": "MAX_RETRIES", "to": to}, "decisions": ds}
    c["expected"] = oracle.judge(c)
    return c

if __name__ == "__main__":
    seed, n = int(sys.argv[1]), int(sys.argv[2])
    r = random.Random(seed)
    for i in range(n):
        print(json.dumps(case(r, i, CATS[i % len(CATS)])))
