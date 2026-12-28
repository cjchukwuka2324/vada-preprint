"""DecisionBench oracle. Written from VADA_GENERALIZED_FORMAL_SPECIFICATION.md sections 2-6 only; it does not
import or call the reference code. Where the spec text is ambiguous, the resolution is named in AMBIGUITIES and in
DECISIONBENCH_SPECIFICATION.md."""
import hashlib

AMBIGUITIES = {
    "A1": "Self-approvals are dropped before the state rule, so they never make a decision approval-not-recognized.",
    "A2": "An objection counts when its actor is a listed approver by verified id or by name (verified or not), or when there is no approver policy.",
    "A3": "Events with equal sourceAt are ordered by eid (string order).",
    "A4": "Withdraw or reject by an actor with no standing approval changes nothing (reject still sets an objection).",
    "A5": "A verified account counts as a listed approver only by its id when the policy lists an id. A verified account whose display name matches a listed approver but whose id differs is NOT authority (anyone can copy a display name). Name matching applies only to approvers listed without an id. Decided 24 Dec 2026 after the first comparison run, which showed the reference code counts such accounts.",
}

def eid(ev):
    return "ev-" + hashlib.sha256(f"{ev['source']}\0{ev['sourceId']}\0{ev['type']}".encode()).hexdigest()[:24]

def auth_status(ev, policy):
    if not policy or policy.get("approvers") is None:
        return "no-policy"
    actor = (ev.get("actor") or "").lower()
    if ev.get("actorVerified") and actor and any(a.get("id") == actor for a in policy["approvers"]):
        return "authorized"
    name = (ev.get("actorName") or ev.get("actor") or "").strip().lower()
    hit = next((a for a in policy["approvers"] if a.get("name") and a["name"].lower() == name), None)
    if hit:
        if not ev.get("actorVerified"): return "claimed"
        return "unauthorized" if hit.get("id") else "authorized"
    return "unauthorized"

def state_of(events, policy, authors):
    selfset = {str(a).lower() for a in authors if a}
    uniq = {}
    for e in events:
        uniq.setdefault((e["source"], str(e["sourceId"]), e["type"]), e)
    order = sorted(uniq.values(), key=lambda e: (e["sourceAt"], eid(e)))
    who = lambda e: str(e.get("actor") or e.get("actorName") or "").lower()
    standing, withdrawn, objection = {}, set(), {}
    sup = False
    for e in order:
        t = e["type"]
        if t == "supersede": sup = True; continue
        if t == "reactivate": sup = False; continue
        if t not in ("approve", "withdraw", "reject", "object"): continue
        k = who(e)
        if k in selfset or (e.get("actorName") or "").lower() in selfset: continue
        if t == "approve":
            standing[k] = e; withdrawn.discard(k); objection.pop(k, None)
        elif t in ("withdraw", "reject"):
            if k in standing: del standing[k]; withdrawn.add(k)
            if t == "reject": objection[k] = e
        else:
            objection[k] = e
    trailers = bool(policy and policy.get("acceptTrailers"))
    counted = [e for e in standing.values() if auth_status(e, policy) == "authorized" or (auth_status(e, policy) == "claimed" and trailers)]
    uncounted = [e for e in standing.values() if e not in counted]
    objs = [e for e in objection.values() if auth_status(e, policy) in ("authorized", "claimed", "no-policy")]
    if sup: return "superseded", objs
    if objs: return "contested", objs
    if counted: return "approval-recorded", objs
    if withdrawn: return "approval-withdrawn", objs
    if uncounted: return "approval-not-recognized", objs
    return "unknown", objs

def hours(a, b):
    from datetime import datetime
    f = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    return (f(b) - f(a)).total_seconds() / 3600

def coverage(assertions, landed, now, lease):
    xs = [a for a in (assertions or []) if a]
    if not xs: return {"class": "unknown"}
    if all(a.get("error") for a in xs): return {"class": "unavailable"}
    ok = [a for a in xs if a["method"] == "full-list" and a.get("complete") and not a.get("error")
          and not a.get("gaps") and a.get("perm", "full") == "full" and (not landed or a["through"] >= landed)]
    lis = [a["through"] for a in xs if a["method"] == "listener" and not a.get("error")]
    if ok:
        w = max(ok, key=lambda a: a["through"])
        if lease is not None and now and hours(w.get("establishedAt") or w["through"], now) > lease:
            return {"class": "expired", "w": w["through"]}
        tail = max(lis) if lis and max(lis) > w["through"] else None
        return {"class": "verified-complete", "w": w["through"], "tail": tail}
    if any(not a.get("error") and (a.get("gaps") or a.get("perm") == "partial" or (a["method"] == "full-list" and not a.get("complete"))) for a in xs):
        return {"class": "known-incomplete"}
    if lis: return {"class": "observed-unverified"}
    return {"class": "unknown"}

def validity(c, state, objs, policy, cov):
    if state == "superseded" and c.get("reapplySuperseded"): return "BLOCKED"
    if state == "contested" and policy and policy.get("objectionBlocks", True): return "BLOCKED"
    if c.get("anchor") == "unresolved" or c.get("materialUnrecorded") or not policy or policy.get("approvers") is None or state != "approval-recorded":
        return "NOT_ESTABLISHED"
    if cov["class"] == "unavailable": return "UNKNOWN"
    lm = c.get("lastMaterialAt")
    if cov["class"] == "verified-complete" and not cov.get("tail") and (not lm or cov["w"] >= lm): return "STANDS"
    return "STANDS_IF_CURRENT"

def compliance(con, proposal):
    if not con: return "NEEDS_INTERPRETATION"
    v, b = proposal["to"], con["bound"]
    return "COMPLIES" if {"<=": v <= b, "<": v < b, ">=": v >= b, ">": v > b, "==": v == b}[con["op"]] else "VIOLATES"

def action(vals_comps):
    """Spec 6: combine over every applicable decision."""
    vs = [v for v, _ in vals_comps]; cs = [c for _, c in vals_comps]
    if "BLOCKED" in vs or "VIOLATES" in cs: return "DENY"
    if any(v in ("NOT_ESTABLISHED", "UNKNOWN") for v in vs): return "ESCALATE"
    if any(c == "NEEDS_INTERPRETATION" and v != "STANDS" for v, c in vals_comps): return "ESCALATE"
    if any(c == "NEEDS_INTERPRETATION" for c in cs): return "INTERPRET"
    if "STANDS_IF_CURRENT" in vs: return "PERMIT_IF_CURRENT"
    return "PERMIT"

def judge(case):
    out = []
    for d in case["decisions"]:
        st, objs = state_of(d["events"], d.get("policy"), d.get("authors", []))
        cov = coverage(d.get("assertions"), d.get("landedAt"), case["now"], (d.get("policy") or {}).get("leaseHours"))
        v = validity(d, st, objs, d.get("policy"), cov)
        out.append({"state": st, "coverage": cov["class"], "validity": v, "compliance": compliance(d.get("constraint"), case["proposal"])})
    return {"decisions": out, "action": action([(o["validity"], o["compliance"]) for o in out])}
