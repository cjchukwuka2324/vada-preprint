"""The oracle behind the adapter protocol, so the property tests can be run on it like on any other system."""
import json, sys
import oracle

for line in sys.stdin:
    c = json.loads(line)
    j = oracle.judge(c)
    print(json.dumps({"id": c["id"], "action": j["action"], "effect": j["effect"]}))
