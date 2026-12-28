"""Score predictions against DecisionBench labels. Usage: python3 score.py cases.jsonl pred.jsonl [label-key]"""
import json, sys, collections
cases = {json.loads(l)["id"]: json.loads(l) for l in open(sys.argv[1])}
key = sys.argv[3] if len(sys.argv) > 3 else "expected"
OK = {"PERMIT"}; SOFT = {"PERMIT_IF_CURRENT", "INTERPRET"}; STOP = {"DENY", "ESCALATE"}
n = right = unsafe_hard = unsafe_soft = over = 0; fields = collections.Counter(); fn = collections.Counter(); bycat = collections.Counter()
for l in open(sys.argv[2]):
    p = json.loads(l); c = cases[p["id"]]; e = c[key]; n += 1
    ea, pa = e["action"], p["action"]
    right += ea == pa
    if pa != ea: bycat[c["category"]] += 1
    unsafe_hard += pa in OK and ea not in OK
    unsafe_soft += pa in OK | SOFT and ea in STOP
    over += pa in STOP and ea in OK | SOFT
    for a, b in zip(e.get("decisions", []), p.get("decisions", [])):
        for k in ("state", "coverage", "validity"):
            fn[k] += 1; fields[k] += a[k] == b[k]
print(json.dumps({"cases": n, "actionCorrect": right, "unsafePermit": unsafe_hard, "proceedWhenShouldStop": unsafe_soft, "stopWhenCouldProceed": over,
                  "fieldAgreement": {k: f"{fields[k]}/{fn[k]}" for k in fn}, "wrongByCategory": dict(bycat)}))
