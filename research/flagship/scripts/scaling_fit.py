#!/usr/bin/env python3
"""Log-log slopes for out/scaling/scaling-v2.json. A slope near 1 means time grows in proportion; near 0, flat.

The interval is a t interval on the slope over the measured points. It describes the measured range only and is not
an asymptotic claim.
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "..", "out", "scaling")
T975 = {4: 2.776, 5: 2.571, 6: 2.447}
rows = json.load(open(os.path.join(PATH, "scaling-v2.json")))["rows"]


def fit(sweep, x, y):
    pts = [(r[x], r[y]["median"]) for r in rows if r["sweep"] == sweep]
    lx, ly = np.log10([p[0] for p in pts]), np.log10([p[1] for p in pts])
    b, a = np.polyfit(lx, ly, 1)
    resid = ly - (a + b * lx)
    se = np.sqrt((resid ** 2).sum() / (len(pts) - 2) / ((lx - lx.mean()) ** 2).sum())
    h = T975[len(pts) - 2] * se
    return {"sweep": sweep, "x": x, "y": y, "points": len(pts), "range": [pts[0][0], pts[-1][0]], "slope": round(float(b), 2),
            "ci95": [round(float(b - h), 2), round(float(b + h), 2)], "r2": round(float(1 - (resid ** 2).sum() / ((ly - ly.mean()) ** 2).sum()), 3)}


out = [fit("ledger", "events", y) for y in ("linearLookupUs", "indexedLookupUs", "judgeUs", "coldLoadMs")]
out += [fit("history", "perDecision", y) for y in ("linearLookupUs", "indexedLookupUs", "judgeUs")]
json.dump(out, open(os.path.join(PATH, "scaling-v2-fit.json"), "w"), indent=1)
for r in out:
    print(r)
