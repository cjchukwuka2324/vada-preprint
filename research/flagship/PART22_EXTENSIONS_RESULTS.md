# Part 22 extensions: synchronization failure modes (24 Dec 2026)

Deterministic simulator `experiments/handover/vada/syncsim2.mjs` (the first simulator, `syncsim.mjs`, is unchanged). 20 seeds × 72 simulated hours per scenario and design; 12 decisions per repository, audited every 30 minutes. Raw output: `out/part22/syncsim2-20seeds-72h.json`. No agent sessions; no network.

A *false completeness claim* is an audit at which the coverage statement says "every review up to T was read" while an approval, withdrawal or objection from before T is missing from the ledger. *Availability* is the share of audits with any verified-complete claim.

| Scenario | Design | False completeness claims | State errors in claimed span | Availability |
|---|---|---|---|---|
| Permission lost, host says so (403) | VADA as built | **0** / 34,560 | 0 | 0.949 |
| | listener mark taken as complete | 131 | 6 | 0.973 |
| **Permission lost silently (200, empty list)** | **VADA as built** | **778** / 34,560 | **252** | 0.949 |
| | VADA + shrink guard | 0 | 0 | 0.949 |
| | listener mark taken as complete | 808 | 259 | 0.978 |
| Offset pagination while comments are deleted | VADA as built | 0 (12 authority events skipped by pages, all caught by the listener) | 0 | 0.950 |
| | VADA + cursor pagination | 0 (0 skipped) | 0 | 0.949 |
| | listener mark taken as complete | 64 | 22 | 0.977 |
| Three repositories, one reconcile failing half the time | VADA (per-repository scope) | 0 | 0 | 0.924 |
| | one mark for all repositories | 251 | 105 | 0.949 |
| Reconciler crashes part-way through a read | VADA (claim written only after the last page) | 0 | 0 | 0.948 |
| | mark written when the read starts | 128 | 32 | 0.948 |

## What this shows
- **A real failure of the design as built.** If the code host silently returns an empty or filtered list after a permission change (HTTP 200, no error), the reconcile reads every page "successfully" and VADA claims completeness it does not have: 778 false claims and 252 wrong decision states in 20 runs. The formal model (Theorem 6) assumes the source reports what it cannot show (assumption A-src); this scenario breaks that assumption, and the guarantee goes with it.
- A cheap guard closes it in this simulator: treat a read as incomplete when it returns fewer authority events for a pull request than the ledger already holds from that span. It cannot catch a silent loss on a pull request with no earlier events, so it narrows the risk but does not remove it. The guard was designed after seeing this failure, so its result is exploratory.
- Offset pagination can skip items when the list changes during a read (12 authority events skipped in 20 runs). Here the listener had all of them, so no false claim followed; with a weaker listener it would have. Cursor pagination by ascending id skipped none.
- Scoping coverage per repository and writing the claim only after the last page are what keep the multi-repository and crash cases at zero. Both are already in the design; the comparisons show what goes wrong without them.

## Ship to product
1. Shrink guard on every full-list reconcile (fewer authority events than already recorded for a pull request → incomplete, with a reason).
2. Cursor (or `since`) pagination for review lists; never offset pages on a list that can change.
3. Treat a repository whose list suddenly returns no reviews at all, after earlier reads returned some, as a permission problem, not as "nothing new".

## Limits
Simulated host, faults and rates chosen by the author; the guard and cursor variants were added after the first failing run. The live GitHub check of 21 Dec covered five checks on one repository and none of these faults.
