"""DecisionBench v2 oracle, version 2.0.0-draft.1.

Written from VADA_FORMAL_SPECIFICATION_V2.md. It does not import any VADA implementation. Where the specification
allows more than one reading, READINGS names the choice and judge() can be run under the alternative, so a case
whose label depends on the choice is marked as ambiguous instead of being scored as simply right or wrong.
"""
import hashlib
from datetime import datetime, timedelta

VERSION = "2.0.0-draft.1"
READINGS = {
    "A2": "An objection counts from a listed approver by verified id or by an unverified name. Alternative: verified ids only.",
    "A3": "Events with equal source time are ordered by event id. Alternative: a stopping event wins a tie.",
    "A5": "A verified account with a listed display name but another id has no authority. Alternative: the name is enough.",
    "A6": "The policy in force now decides who counts as an approver. Alternative: the policy in force when the event happened.",
    "A7": "When a newer decision falls on an incomplete record, the older one is restored only as 'stands if current'. Alternative: restored as it stands.",
    "A8": "A limit counts against a change only if its decision stands. Alternative: a broken limit denies the change even when its decision is not established.",
    "A9": "A change that breaks one of several standing limits is denied, even when the limits cannot all be met. Alternative: escalate when they cannot all be met.",
    "A10": "Inherited validity is the minimum, so a blocked requirement blocks. Alternative: a fallen requirement only makes the decision not established.",
}
RANK = {"BLOCKED": 0, "UNKNOWN": 1, "NOT_ESTABLISHED": 1, "STANDS_IF_CURRENT": 2, "STANDS": 3}
STANDING = ("STANDS", "STANDS_IF_CURRENT")
AUTHORITY = ("approve", "withdraw", "reject", "object")


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def eid(e):
    return hashlib.sha256(f"{e['source']}\0{e['sourceId']}\0{e['type']}".encode()).hexdigest()


def policy_at(d, when):
    known = [p for p in d["policies"] if ts(p["from"]) <= ts(when)]
    return max(known, key=lambda p: ts(p["from"])) if known else None


def authority(e, policy, alt):
    """authorized | claimed | unauthorized | no-policy"""
    if not policy or policy.get("approvers") is None:
        return "no-policy"
    if e.get("actorVerified") and any(a["id"] == e.get("actor") for a in policy["approvers"]):
        return "authorized"
    if any(a["name"].lower() == (e.get("actorName") or "").strip().lower() for a in policy["approvers"]):
        if not e.get("actorVerified"):
            return "claimed"
        return "authorized" if "A5" in alt else "unauthorized"
    return "unauthorized"


def state(d, now, alt):
    current = policy_at(d, now)
    judge_by = lambda e: policy_at(d, e["sourceAt"]) if "A6" in alt else current
    unique = {}
    for e in d["events"]:
        unique.setdefault(eid(e), e)
    stops = lambda e: 0 if e["type"] == "approve" else 1
    order = sorted(unique.values(), key=lambda e: (ts(e["sourceAt"]), stops(e) if "A3" in alt else 0, eid(e)))
    approvals, withdrawn, objections = {}, set(), {}
    for e in order:
        if e["type"] not in AUTHORITY:
            continue
        actor = e.get("actor") or (e.get("actorName") or "").lower()
        if e.get("actor") in d["authors"]:
            continue
        if e["type"] == "approve":
            approvals[actor] = e
            withdrawn.discard(actor)
            objections.pop(actor, None)
            continue
        if e["type"] in ("withdraw", "reject") and approvals.pop(actor, None):
            withdrawn.add(actor)
        if e["type"] in ("reject", "object"):
            objections[actor] = e
    counts = {"authorized", "claimed", "no-policy"} - ({"claimed"} if "A2" in alt else set())
    if any(authority(e, judge_by(e), alt) in counts for e in objections.values()):
        return "contested"
    ok = {"authorized"} | ({"claimed"} if current and current.get("acceptTrailers") else set())
    if any(authority(e, judge_by(e), alt) in ok for e in approvals.values()):
        return "approval-recorded"
    return "approval-withdrawn" if withdrawn else "approval-not-recognized" if approvals else "unknown"


def coverage(d, now):
    """Returns (class, watermark). Intervals follow definition 4.1, completeness definition 4.2."""
    reads = d["reads"]
    if not reads:
        return "unknown", None
    if all(r.get("error") for r in reads):
        return "unavailable", None
    skew = timedelta(seconds=d.get("clockSkewSeconds", 0))
    spans, faulty = [], False
    for r in reads:
        if r.get("error") or r["method"] == "listener":
            continue
        lo = ts(d["openedAt"]) if r["method"] == "full-list" else ts(r["since"])
        hi = ts(r["beganAt"]) - skew
        expected = {e["sourceId"] for e in d["events"] if e["source"] == r["source"] and lo <= ts(e["sourceAt"]) <= hi}
        if not r["complete"] or r["permission"] != "full" or expected - set(r["returned"]):
            faulty = True
            continue
        spans.append((lo, hi))
    mark = None
    for lo, hi in sorted(spans):
        if lo <= (mark or ts(d["openedAt"])):
            mark = max(mark or hi, hi)
    if mark is None:
        if faulty:
            return "known-incomplete", None
        return ("observed-unverified" if any(r["method"] == "listener" and not r.get("error") for r in reads) else "unknown"), None
    lease = (policy_at(d, now) or {}).get("leaseHours")
    if lease is not None and ts(now) - mark > timedelta(hours=lease):
        return "expired", mark
    return "verified-complete", mark


def anchoring(d, region):
    sure = [c["region"] for c in d["anchor"]["candidates"] if c["confidence"] >= d["anchor"]["threshold"]]
    if len(sure) != 1:
        return "unresolved"
    return "here" if sure[0] == region else "elsewhere"


def local(d, now, st, cov, mark, anchor):
    policy = policy_at(d, now)
    if st == "contested" and policy and policy["objectionBlocks"]:
        return "BLOCKED"
    if anchor == "unresolved" or not policy or policy.get("approvers") is None or st != "approval-recorded":
        return "NOT_ESTABLISHED"
    if cov == "unavailable":
        return "UNKNOWN"
    needed = max(ts(x) for x in [d["landedAt"], d.get("lastMaterialAt")] if x)
    late = mark and any(ts(e["sourceAt"]) > mark for e in d["events"])
    return "STANDS" if cov == "verified-complete" and mark >= needed and not late else "STANDS_IF_CURRENT"


def complies(con, value):
    if not con:
        return "NEEDS_INTERPRETATION"
    b = con["bound"]
    ok = {"<=": value <= b, "<": value < b, ">=": value >= b, ">": value > b, "==": value == b}[con["op"]]
    return "COMPLIES" if ok else "VIOLATES"


def satisfiable(cons):
    """Integer limits on one value: is there a value that meets all of them?"""
    points = {c["bound"] + k for c in cons for k in (-1, 0, 1)}
    return not cons or any(all(complies(c, v) == "COMPLIES" for c in cons) for v in points)


def inherited(i, by_id, loc, alt):
    """Minimum of local validity over everything reachable by 'requires'. A reachable cycle establishes nothing."""
    seen, cycle = set(), False

    def walk(n, path):
        nonlocal cycle
        if n in path:
            cycle = True
            return
        if n in seen:
            return
        seen.add(n)
        for m in by_id[n].get("requires", []):
            walk(m, path | {n})

    walk(i, frozenset())
    values = [loc[i]]
    for n in seen - {i}:
        values.append("NOT_ESTABLISHED" if "A10" in alt and loc[n] == "BLOCKED" else loc[n])
    if cycle:
        values.append("NOT_ESTABLISHED")
    return min(values, key=lambda v: RANK[v])


def effect(x, action):
    """What the execution boundary must do at the moment of the effect (invariant I-EXEC, fail closed)."""
    if not x:
        return None
    w, s = x["witness"], x["atEffect"]
    if action != "PERMIT" or not s["authorityReachable"] or w["actionHash"] != s["actionHash"] or w["nonce"] in s["usedNonces"]:
        return "REFUSE"
    if any(w[k] != s[k] for k in ("authorityHead", "policyVersion", "base")) or ts(s["at"]) > ts(w["expiresAt"]):
        return "REVALIDATE"
    return "EXECUTE"


def judge(case, alt=()):
    now, region, value = case["now"], case["proposal"]["region"], case["proposal"]["to"]
    ds = case["decisions"]
    by_id = {d["id"]: d for d in ds}
    rows, loc = {}, {}
    for d in ds:
        st = state(d, now, alt)
        cov, mark = coverage(d, now)
        anchor = anchoring(d, region)
        loc[d["id"]] = local(d, now, st, cov, mark, anchor)
        rows[d["id"]] = {"id": d["id"], "state": st, "coverage": cov, "anchor": anchor, "validity": loc[d["id"]]}
    # Supersession: a decision is set aside while the one replacing it has not fallen. "Fallen" needs a known state.
    fell = lambda i: loc[i] in ("NOT_ESTABLISHED", "BLOCKED") and rows[i]["state"] != "approval-recorded" and policy_at(by_id[i], now)
    replaced_by = {j: d["id"] for d in ds for j in d.get("supersedes", [])}
    in_effect = {}
    for d in ds:
        i, r, capped, active = d["id"], replaced_by.get(d["id"]), False, True
        while r is not None:
            if not fell(r):
                active = False
                break
            capped = capped or rows[r]["coverage"] != "verified-complete"
            r = replaced_by.get(r)
        if active and capped and loc[i] == "STANDS" and "A7" not in alt:
            loc[i] = "STANDS_IF_CURRENT"
        in_effect[i] = active
    for d in ds:  # a fallen decision gives way to the one it replaced only if that one stands
        older = d.get("supersedes", [])
        if in_effect[d["id"]] and older and fell(d["id"]) and any(loc[j] in STANDING for j in older):
            in_effect[d["id"]] = False
        elif older and fell(d["id"]):
            for j in older:
                in_effect[j] = False
    binding = [d for d in ds if in_effect[d["id"]] and rows[d["id"]]["anchor"] != "elsewhere"]
    for d in ds:
        row = rows[d["id"]]
        row["inEffect"] = d in binding
        row["validity"] = inherited(d["id"], by_id, loc, alt)
        row["compliance"] = complies(d["constraint"], value)
    if not binding:
        action = "NO_DECISION"
    else:
        rs = [rows[d["id"]] for d in binding]
        standing = [d for d in binding if rows[d["id"]]["validity"] in STANDING]
        broken = any(rows[d["id"]]["compliance"] == "VIOLATES" for d in (binding if "A8" in alt else standing))
        clash = any(j in {x["id"] for x in standing} for d in standing for j in d.get("conflicts", []))
        impossible = not satisfiable([d["constraint"] for d in standing if d["constraint"]])
        if any(r["validity"] == "BLOCKED" for r in rs):
            action = "DENY"
        elif broken and not (impossible and "A9" in alt):
            action = "DENY"
        elif clash or impossible or len(standing) < len(binding):
            action = "ESCALATE"
        elif any(r["compliance"] == "NEEDS_INTERPRETATION" for r in rs):
            action = "INTERPRET" if all(r["validity"] == "STANDS" for r in rs) else "ESCALATE"
        else:
            action = "PERMIT" if all(r["validity"] == "STANDS" for r in rs) else "PERMIT_IF_CURRENT"
    return {"decisions": [rows[d["id"]] for d in ds], "action": action, "effect": effect(case.get("execution"), action)}


def label(case):
    """The expected answer, plus every alternative reading that would change the action or the effect."""
    base = judge(case)
    other = {}
    for a in READINGS:
        j = judge(case, (a,))
        if (j["action"], j["effect"]) != (base["action"], base["effect"]):
            other[a] = {"action": j["action"], "effect": j["effect"]}
    return {**base, "ambiguous": other}
