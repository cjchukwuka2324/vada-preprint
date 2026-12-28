"""Cases labelled by hand from VADA_FORMAL_SPECIFICATION_V2.md, before the oracle was run on them.
python3 test_hand.py"""
import copy
import oracle

HERE = "src/a.py#MAX"
DAY = "2026-06-0{}T00:00:00Z".format


def ev(kind, day, who, verified=True, name=None):
    return {"type": kind, "sourceAt": DAY(day), "ingestedAt": DAY(day), "source": "host", "sourceId": f"{kind}{day}{who}",
            "actor": who if verified else None, "actorName": name or who.title(), "actorVerified": verified}


def full(day, events, **k):
    return {"method": "full-list", "source": "host", "beganAt": DAY(day), "complete": True, "permission": "full", "error": None,
            "returned": [e["sourceId"] for e in events if e["sourceAt"] <= DAY(day)], **k}


def dec(i="d1", events=None, limit=100, **k):
    events = [ev("approve", 2, "ann")] if events is None else events
    d = {"id": i, "openedAt": DAY(1), "landedAt": DAY(5), "authors": ["cy"], "events": events, "reads": [full(7, events)],
         "policies": [{"version": "p1", "from": "2026-01-01T00:00:00Z", "approvers": [{"id": "ann", "name": "Ann"}, {"id": "bob", "name": "Bob"}],
                       "objectionBlocks": True, "leaseHours": None, "acceptTrailers": False}],
         "clockSkewSeconds": 0, "lastMaterialAt": None, "anchor": {"threshold": 0.8, "candidates": [{"region": HERE, "confidence": 0.9}]},
         "constraint": {"op": "<=", "bound": limit}, "requires": [], "supersedes": [], "conflicts": []}
    return {**d, **k}


def case(*ds, to=100, execution=None):
    return {"now": DAY(8), "proposal": {"region": HERE, "to": to}, "decisions": copy.deepcopy(list(ds)), "execution": execution}


def policy(**k):
    return [{**dec()["policies"][0], **k}]


A, W = ev("approve", 2, "ann"), ev("withdraw", 3, "ann")
ELSEWHERE = {"threshold": 0.8, "candidates": [{"region": "src/b.py#MIN", "confidence": 0.9}]}
WITNESS = {"authorityHead": "a", "policyVersion": "p", "base": "b", "actionHash": "h", "nonce": "n", "issuedAt": DAY(8), "expiresAt": DAY(9)}
EFFECT = {"authorityHead": "a", "policyVersion": "p", "base": "b", "actionHash": "h", "usedNonces": [], "authorityReachable": True, "at": DAY(8)}

CASES = [
    ("a current approval within the limit", case(dec()), "PERMIT"),
    ("the same approval, over the limit", case(dec(), to=101), "DENY"),
    ("the approver withdrew", case(dec(events=[A, W])), "ESCALATE"),
    ("one of two approvers withdrew", case(dec(events=[A, ev("approve", 2, "bob"), W])), "PERMIT"),
    ("a listed approver objects", case(dec(events=[A, ev("object", 3, "bob")])), "DENY"),
    ("the objector later approves", case(dec(events=[A, ev("object", 3, "bob"), ev("approve", 4, "bob")])), "PERMIT"),
    ("an outsider objects", case(dec(events=[A, ev("object", 3, "eve")])), "PERMIT"),
    ("only an outsider approved", case(dec(events=[ev("approve", 2, "eve")])), "ESCALATE"),
    ("another account shows a listed name", case(dec(events=[ev("approve", 2, "eve", name="Ann")])), "ESCALATE"),
    ("the author approves their own change", case(dec(authors=["ann"])), "ESCALATE"),
    ("a text line names a listed approver", case(dec(events=[ev("approve", 2, "ann", verified=False)])), "ESCALATE"),
    ("the last full read predates the merge", case(dec(reads=[full(4, [A])])), "PERMIT_IF_CURRENT"),
    ("no read at all", case(dec(reads=[])), "PERMIT_IF_CURRENT"),
    ("the code host could not be reached", case(dec(reads=[full(7, [A], error="timeout")])), "ESCALATE"),
    ("the read succeeded but the known approval is missing", case(dec(reads=[full(7, [])])), "PERMIT_IF_CURRENT"),
    ("the read is older than the lease", case(dec(policies=policy(leaseHours=2))), "PERMIT_IF_CURRENT"),
    ("the policy names no approvers", case(dec(policies=policy(approvers=None))), "ESCALATE"),
    ("objections are advisory", case(dec(events=[A, ev("object", 3, "bob")], policies=policy(objectionBlocks=False))), "ESCALATE"),
    ("two regions match equally well", case(dec(anchor={"threshold": 0.8, "candidates": [{"region": HERE, "confidence": 0.9}, {"region": "x", "confidence": 0.9}]})), "ESCALATE"),
    ("the decision belongs to other code", case(dec(anchor=ELSEWHERE)), "NO_DECISION"),
    ("a newer decision raised the limit", case(dec("old", limit=10), dec("new", supersedes=["old"])), "PERMIT"),
    ("the newer decision was withdrawn, so the old limit is back", case(dec("old", limit=10), dec("new", events=[A, W], supersedes=["old"])), "DENY"),
    ("two standing decisions are marked as conflicting", case(dec("x"), dec("y", conflicts=["x"])), "ESCALATE"),
    ("a required decision lost its approval", case(dec("x", requires=["y"]), dec("y", events=[A, W], anchor=ELSEWHERE)), "ESCALATE"),
    ("two decisions require each other", case(dec("x", requires=["y"]), dec("y", requires=["x"], anchor=ELSEWHERE)), "ESCALATE"),
    ("no checkable limit is recorded", case(dec(constraint=None)), "INTERPRET"),
]
EFFECTS = [
    ("nothing changed", {}, "EXECUTE"), ("the authority changed", {"authorityHead": "z"}, "REVALIDATE"), ("the policy changed", {"policyVersion": "z"}, "REVALIDATE"),
    ("the code moved", {"base": "z"}, "REVALIDATE"), ("another action", {"actionHash": "z"}, "REFUSE"), ("replayed", {"usedNonces": ["n"]}, "REFUSE"),
    ("authority source unreachable", {"authorityReachable": False}, "REFUSE"), ("expired", {"at": "2026-06-10T00:00:00Z"}, "REVALIDATE"),
]

if __name__ == "__main__":
    bad = [(n, want, got) for n, c, want in CASES if (got := oracle.judge(c)["action"]) != want]
    bad += [(n, want, got) for n, k, want in EFFECTS if (got := oracle.judge(case(dec(), execution={"witness": WITNESS, "atEffect": {**EFFECT, **k}}))["effect"]) != want]
    print(f"{len(CASES) + len(EFFECTS) - len(bad)}/{len(CASES) + len(EFFECTS)} hand-labelled cases agree")
    for b in bad: print("DISAGREE", b)
    raise SystemExit(bool(bad))
