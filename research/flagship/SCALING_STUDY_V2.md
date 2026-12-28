# Decision lookup and judging: how cost grows

Date: 26 December 2026. Exploratory, deterministic measurement on one machine. No agent sessions.
Code: `experiments/handover/decisionbench/scaling-v2.mjs` (measurement), `scripts/scaling_fit.py` (slopes).
Data: `out/scaling/scaling-v2.json`, `out/scaling/scaling-v2-fit.json`.

## Result

The reference code finds a decision's events by scanning the whole ledger, so lookup time grows in proportion to ledger size: 1.0 microsecond at 100 events and 3.6 milliseconds at 300,000. An index by decision keeps lookup at about 0.2 microseconds over the same range. Both return the same events on every query checked.

The weak point the index does not remove is loading: reading the ledger file from cold took 1.3 seconds at 300,000 events.

## Design

| Sweep | Varied | Held fixed |
|---|---|---|
| Ledger size | 100 to 300,000 events (8 points) | 10 events per decision, 40% authority changes |
| History length | 1 to 3,000 events per decision (8 points) | 30,000 events, 40% authority changes |
| Churn | 0% to 80% authority changes (6 points) | 30,000 events, 10 per decision |

Each point is the median of 15 repeats. The indexed ledger is a separate class; the frozen reference code was not changed.

## Fitted slopes

The slope is from a straight-line fit on log-log axes, with a 95% t interval. A slope of 1 means time grows in proportion; 0 means flat.

| Sweep | Measure | Slope | 95% interval |
|---|---|---|---|
| Ledger size | Linear lookup | 1.05 | 0.98 to 1.12 |
| Ledger size | Indexed lookup | 0.00 | -0.05 to 0.05 |
| Ledger size | Judging one decision | 0.01 | -0.04 to 0.06 |
| Ledger size | Cold load | 1.14 | 1.05 to 1.23 |
| History length | Linear lookup | 0.01 | -0.04 to 0.06 |
| History length | Indexed lookup | 0.75 | 0.58 to 0.92 |
| History length | Judging one decision | 0.93 | 0.82 to 1.05 |

Storage was 421 to 428 bytes per event throughout, so it grows in proportion to events. The churn sweep showed no consistent trend.

## How to read this

- These slopes describe the measured range on one machine. They are not asymptotic claims. The code gives the reason for each: a scan touches every event, a hash index does not, and judging replays every event of the one decision.
- The intervals treat the sizes as independent points around a line. They do not cover other machines or runtimes.
- A lookup of a few milliseconds is small beside an agent session of one to six minutes. The index matters for servers that answer many queries, not for the study results.
- Not measured here: reconstruction cost from git as a repository grows, number of concurrent agents, dependent decisions, number of handovers, error rates and prohibited changes. The first can be measured without sessions. The error measures need agent sessions and belong to the information-matched study.

## Ship to product

- Index review events by decision. The product should confirm that its ledger table has an index on the decision key.
- Load only the events of the decision being judged, not the whole ledger.
- Cap or snapshot very long decision histories only if one ever passes about 1,000 events. Judging 3,000 events took 1.3 milliseconds, so this is not urgent.
