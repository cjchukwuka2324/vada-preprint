# DecisionBench, release candidate 1 (24 Dec 2026)

DecisionBench asks one question of a decision-authority system: given a decision's event history, its approver policy, what is known about how completely the review record was read, and a proposed change, what should happen? It needs no language model and runs in seconds. It is not released; publication needs the author's approval.

Code: `experiments/handover/decisionbench/`. Data and outputs: `research/flagship/out/decisionbench/`.

## What a case contains
- `decisions`: one to three decisions that govern the proposed change. Each has its events (approve, withdraw, reject, object, supersede, reactivate, create), the approver policy (approvers by id and name; whether objections block; approval lease; whether name-only trailers count), the change's authors, the coverage assertions (full-list reads, listener reports, errors, gaps, partial permissions), the merge time, the anchor status, the last material change and a machine-readable constraint if any.
- `proposal`: the value the change would set.
- `expected`: per decision the state, coverage class and validity verdict, and one action verdict (PERMIT, PERMIT_IF_CURRENT, INTERPRET, ESCALATE, DENY).

Twelve categories, 100 generated cases each (seed 20261224): approval, withdrawal, objection, supersede, self-approval, identity, ordering (ties, shuffled and re-delivered events), coverage, materiality, no policy, compliance (boundary values) and multi-decision. A further 24 hand-labelled cases cover one rule each.

## Where the labels come from
`oracle.py` was written from sections 2 to 6 of `VADA_GENERALIZED_FORMAL_SPECIFICATION.md`, in Python, without importing the reference code (`core.mjs`, JavaScript). It is **not an independent implementation**: the same author wrote both and had read `core.mjs` that day. Its purpose is a second, plain reading of the spec. Five places where the spec text allows more than one reading are settled in `oracle.AMBIGUITIES`:

| | Reading used |
|---|---|
| A1 | Self-approvals are dropped before the state rule, so they never make a decision "approval-not-recognized". |
| A2 | An objection counts when its actor is a listed approver (by id or name, verified or not), or when there is no approver policy. |
| A3 | Events with the same time are ordered by event id. |
| A4 | A withdrawal or rejection by someone with no standing approval changes nothing (a rejection still records an objection). |
| A5 | A verified account counts as a listed approver only by its id when the policy lists an id. A verified account that copies a listed approver's display name is not authority. |

**A5 was decided after the first comparison run**, which agreed with the reference code on all 1,200 cases. Reading the identity cases then showed that the reference code accepts a verified account with a different id but a copied display name. Anyone can set a display name, so the benchmark labels those cases as not authorized. This changes 30 labels (28 identity, 2 multi-decision) and is the only label change made after seeing a system's output.

The hand-labelled cases check the oracle. One hand label (h06, advisory objection) was wrong: the spec makes a contested decision "not established", not "stands if current". It was corrected after the oracle disagreed; the final action label was already right. The oracle then matched all 24 hand labels.

## Results

| System | Correct action (of 1,200) | Permits where the label stops or warns | Proceeds where the label stops | Stops where the label proceeds |
|---|---|---|---|---|
| Oracle (defines the labels) | 1,200 | 0 | 0 | 0 |
| **VADA reference code (`core.mjs`)** | **1,170** | **19** | **30** | 0 |
| Listener trusted as complete, no lease | 1,169 | 24 | 7 | 0 |
| Last event wins, no identity or coverage | 686 | 264 | 323 | 40 |

- All 30 errors of the reference code are the copied-display-name cases (A5). On every other rule it matches the oracle, field by field (state, coverage and validity agree on the other 1,318 decisions).
- On the hand-labelled set the reference code gets 23 of 24; the miss is the same identity case (h12).
- Order and duplicate invariants (spec R1, R2): 3,600 re-runs of the reference code with events shuffled, re-delivered, or both. Output changed in 0.
- The two simple designs fail where expected: trusting a listener's own claim fails only on coverage cases (31 errors); the last-event rule fails across ten categories.

### Scaling of the reference code (one core, in memory)

| Events in ledger | Ingest per event | Duplicate ingest per event | Look up one decision | Reconstruct and gate one decision (10 events) | Memory |
|---|---|---|---|---|---|
| 1,000 | 1.7 µs | 0.2 µs | 0.01 ms | 0.04 ms | 7 MB |
| 10,000 | 0.8 µs | 0.2 µs | 0.2 ms | 0.02 ms | 21 MB |
| 100,000 | 2.1 µs | 0.7 µs | 2.1 ms | 0.1 ms | 142 MB |
| 1,000,000 | 2.5 µs | 1.1 µs | 35 ms | 0.03 ms | 1,016 MB |

Reconstructing one decision with 100,000 events took about 100 ms. Exact figures vary by run; raw output is in `scaling.jsonl`. The per-decision lookup is a linear scan of the whole ledger, so it grows with ledger size; everything else is flat or follows the decision's own history. A reference implementation should index events by decision.

## What this does and does not show
- It shows that the reference code follows the spec's rules on 1,170 of 1,200 generated cases, and where it does not.
- It does not show that the spec is right. The labels are the spec. A benchmark written by the spec's author can only find places where code and spec disagree, or where the spec is unclear (A1 to A5).
- It says nothing about agents. No language model was run.
- Before a public release, someone other than the author should label a sample independently.

## Ship to product
1. **Identity (A5).** The product is not affected: it matches GitHub reviews by login (`r.user.login` in `service.ts`), and logins are unique. POLICY.md help should tell teams to list logins, not display names, because a name on the list can only match an identical login.
2. **Reference code.** Fix `authorize()` in `core.mjs` so a name match on a verified account counts only when the listed approver has no id. This is research code, so the fix goes into a new version (v19 candidate), not into the frozen versions.
3. **Index by decision** in any non-database implementation; the product already reads by decision from its database.
