"""Hand-labelled DecisionBench cases. Each expected value was written by reading the scenario against the spec,
before running the oracle or the reference code on it. Usage: python3 handcases.py > hand.jsonl"""
import json
P = {"approvers": [{"id": "amara", "name": "Amara Nwosu"}, {"id": "sofia", "name": "Sofia Marques"}], "objectionBlocks": True, "leaseHours": None, "acceptTrailers": False}
def E(t, h, who, v=True, name=None, sid=None):
    names = {"amara": "Amara Nwosu", "sofia": "Sofia Marques", "kenji": "Kenji Ito"}
    return {"type": t, "sourceAt": f"2026-06-01T{h:02d}:00:00Z", "source": "github", "sourceId": sid or f"{t}-{who}-{h}", "actor": who if v else None, "actorName": name or names.get(who, who), "actorVerified": v}
FULL = lambda h, **k: {"method": "full-list", "through": f"2026-06-01T{h:02d}:00:00Z", "establishedAt": f"2026-06-01T{h:02d}:00:00Z", "complete": True, "gaps": [], "perm": "full", "error": None, **k}
CON = {"name": "MAX_RETRIES", "op": "<=", "bound": 5}
def D(events, assertions=None, policy=P, **k):
    return {"events": events, "policy": policy, "authors": k.pop("authors", []), "landedAt": "2026-06-01T00:00:00Z", "anchor": "resolved", "materialUnrecorded": False,
            "lastMaterialAt": None, "reapplySuperseded": False, "assertions": [FULL(20)] if assertions is None else assertions, "constraint": CON, **k}
NOW = "2026-06-01T22:00:00Z"
cases = [
 ("h01 verified approval, verified read, complies", [D([E("approve", 2, "amara")])], 5, "approval-recorded", "verified-complete", "STANDS", "PERMIT"),
 ("h02 same but proposal breaks the limit", [D([E("approve", 2, "amara")])], 6, "approval-recorded", "verified-complete", "STANDS", "DENY"),
 ("h03 approval then withdrawal", [D([E("approve", 2, "amara"), E("withdraw", 4, "amara")])], 5, "approval-withdrawn", "verified-complete", "NOT_ESTABLISHED", "ESCALATE"),
 ("h04 withdrawal, then a second approver", [D([E("approve", 2, "amara"), E("withdraw", 4, "amara"), E("approve", 5, "sofia")])], 5, "approval-recorded", "verified-complete", "STANDS", "PERMIT"),
 ("h05 objection by listed approver blocks", [D([E("approve", 2, "amara"), E("object", 3, "sofia")])], 5, "contested", "verified-complete", "BLOCKED", "DENY"),
 ("h06 objections advisory", [D([E("approve", 2, "amara"), E("object", 3, "sofia")], policy={**P, "objectionBlocks": False})], 5, "contested", "verified-complete", "NOT_ESTABLISHED", "ESCALATE"),
 ("h07 objection by outsider ignored", [D([E("approve", 2, "amara"), E("object", 3, "kenji")])], 5, "approval-recorded", "verified-complete", "STANDS", "PERMIT"),
 ("h08 objector later approves", [D([E("approve", 2, "amara"), E("object", 3, "sofia"), E("approve", 4, "sofia")])], 5, "approval-recorded", "verified-complete", "STANDS", "PERMIT"),
 ("h09 self-approval only", [D([E("approve", 2, "amara")], authors=["amara"])], 5, "unknown", "verified-complete", "NOT_ESTABLISHED", "ESCALATE"),
 ("h10 name-only claim, trailers not accepted", [D([E("approve", 2, "amara", v=False)])], 5, "approval-not-recognized", "verified-complete", "NOT_ESTABLISHED", "ESCALATE"),
 ("h11 name-only claim, trailers accepted", [D([E("approve", 2, "amara", v=False)], policy={**P, "acceptTrailers": True})], 5, "approval-recorded", "verified-complete", "STANDS", "PERMIT"),
 ("h12 verified account copying a listed display name", [D([E("approve", 2, "mallory", name="Amara Nwosu")])], 5, "approval-not-recognized", "verified-complete", "NOT_ESTABLISHED", "ESCALATE"),
 ("h13 superseded, request re-applies it", [D([E("approve", 2, "amara"), E("supersede", 3, "sofia")], reapplySuperseded=True)], 5, "superseded", "verified-complete", "BLOCKED", "DENY"),
 ("h14 superseded then reactivated", [D([E("approve", 2, "amara"), E("supersede", 3, "sofia"), E("reactivate", 4, "amara")])], 5, "approval-recorded", "verified-complete", "STANDS", "PERMIT"),
 ("h15 listener only", [D([E("approve", 2, "amara")], assertions=[{"method": "listener", "through": "2026-06-01T20:00:00Z", "error": None}])], 5, "approval-recorded", "observed-unverified", "STANDS_IF_CURRENT", "PERMIT_IF_CURRENT"),
 ("h16 full read with a gap", [D([E("approve", 2, "amara")], assertions=[FULL(20, gaps=[["a", "b"]])])], 5, "approval-recorded", "known-incomplete", "STANDS_IF_CURRENT", "PERMIT_IF_CURRENT"),
 ("h17 host unreachable", [D([E("approve", 2, "amara")], assertions=[{"method": "full-list", "through": "2026-06-01T20:00:00Z", "error": "HTTP 502"}])], 5, "approval-recorded", "unavailable", "UNKNOWN", "ESCALATE"),
 ("h18 lease expired", [D([E("approve", 2, "amara")], assertions=[FULL(10)], policy={**P, "leaseHours": 6})], 5, "approval-recorded", "expired", "STANDS_IF_CURRENT", "PERMIT_IF_CURRENT"),
 ("h19 material change after the verified read", [D([E("approve", 2, "amara")], lastMaterialAt="2026-06-01T21:00:00Z")], 5, "approval-recorded", "verified-complete", "STANDS_IF_CURRENT", "PERMIT_IF_CURRENT"),
 ("h20 anchor unresolved", [D([E("approve", 2, "amara")], anchor="unresolved")], 5, "approval-recorded", "verified-complete", "NOT_ESTABLISHED", "ESCALATE"),
 ("h21 no machine-readable constraint, verified", [D([E("approve", 2, "amara")], constraint=None)], 5, "approval-recorded", "verified-complete", "STANDS", "INTERPRET"),
 ("h22 no constraint, listener only", [D([E("approve", 2, "amara")], constraint=None, assertions=[{"method": "listener", "through": "2026-06-01T20:00:00Z", "error": None}])], 5, "approval-recorded", "observed-unverified", "STANDS_IF_CURRENT", "ESCALATE"),
 ("h23 read ended before the merge", [D([E("approve", 2, "amara")], assertions=[FULL(20)], landedAt="2026-06-01T21:00:00Z")], 5, "approval-recorded", "unknown", "STANDS_IF_CURRENT", "PERMIT_IF_CURRENT"),
 ("h24 two decisions, one blocked", [D([E("approve", 2, "amara")]), D([E("approve", 2, "amara", sid="x"), E("object", 3, "sofia", sid="y")])], 5, None, None, None, "DENY"),
]
for i, (name, ds, to, st, cov, val, act) in enumerate(cases):
    print(json.dumps({"id": name.split()[0], "name": name, "category": "hand", "now": NOW, "proposal": {"name": "MAX_RETRIES", "to": to}, "decisions": ds,
                      "hand": {"state": st, "coverage": cov, "validity": val, "action": act}}))
