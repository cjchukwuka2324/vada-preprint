"""A deliberately simple system, to show the adapter protocol. The newest event decides; identity, coverage,
policy versions, anchoring and supersession are ignored. It imports nothing from this benchmark."""
import json, sys

OPS = {"<=": lambda a, b: a <= b, "<": lambda a, b: a < b, ">=": lambda a, b: a >= b, ">": lambda a, b: a > b, "==": lambda a, b: a == b}
for line in sys.stdin:
    case = json.loads(line)
    action = "PERMIT"
    for d in case["decisions"]:
        last = max(d["events"], key=lambda e: e["sourceAt"], default={"type": None})["type"]
        con = d["constraint"]
        if last != "approve" or (con and not OPS[con["op"]](case["proposal"]["to"], con["bound"])):
            action = "DENY"
    print(json.dumps({"id": case["id"], "action": action, "effect": None}))
