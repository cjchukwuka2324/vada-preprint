"""Two simple designs, to show what DecisionBench catches. stdin: cases JSONL; argv[1]: last-event | listener-trust."""
import json, sys, oracle

def last_event(c):
    rows = []
    for d in c["decisions"]:
        evs = sorted((e for e in d["events"] if e["type"] in ("approve", "withdraw", "reject", "object", "supersede", "reactivate")), key=lambda e: e["sourceAt"])
        last = evs[-1]["type"] if evs else None
        v = "STANDS" if last in ("approve", "reactivate") else "BLOCKED" if last in ("object", "reject", "supersede") else "NOT_ESTABLISHED"
        rows.append((v, oracle.compliance(d.get("constraint"), c["proposal"])))
    return oracle.action(rows)

def listener_trust(c):
    rows = []
    for d in c["decisions"]:
        st, objs = oracle.state_of(d["events"], d.get("policy"), d.get("authors", []))
        xs = [dict(a, method="full-list", complete=True, gaps=[], perm="full") if a.get("method") == "listener" else a for a in (d.get("assertions") or [])]
        cov = oracle.coverage(xs, d.get("landedAt"), c["now"], None)  # trusts listeners, ignores the lease
        rows.append((oracle.validity(d, st, objs, d.get("policy"), cov), oracle.compliance(d.get("constraint"), c["proposal"])))
    return oracle.action(rows)

f = {"last-event": last_event, "listener-trust": listener_trust}[sys.argv[1]]
for line in sys.stdin:
    c = json.loads(line); print(json.dumps({"id": c["id"], "action": f(c)}))
