# Formal verification report: bounded model checking (22 December 2026)

**What this is.** It is a TLA+ model of VADA's ledger, verified watermark, gate and execution boundary, checked exhaustively by TLC within small bounds. It is not a proof for all sizes, and it is not a proof about `core.mjs`. The model abstracts the implementation, and nothing checks that the two agree. Treat every "no error" below as "no counterexample within these bounds".

- Model: `formal/VADAAuth.tla`. Configurations: `formal/*.cfg`. Raw TLC output: `formal/out/*.txt`.
- Tool: TLC from `tla2tools.jar` v1.8.0 (github.com/tlaplus/tlaplus release).
- Bounds: actors {a1, a2}, approvers {a1}, decisions {d1} (and {d1, d2}), time 0..3, at most 3 authority events, authorization lease of 1 tick.

## What the model contains

- An authority source (`host`) that gains approve, withdraw and object events at the current time.
- A listener that may deliver any host event, any number of times, or never. This covers drops, duplicates and reordering.
- A full-list reconcile per decision that ingests every host event for that decision and sets the watermark.
- A ledger kept as a sequence with id-based deduplication.
- A reconstruction abstracted from specification Table 5.1: each approver's last event decides their stance. Objection beats approval, which beats withdrawal.
- The gate:
  - **permit** only if the decision is approved on a verified record with no events past the watermark;
  - **deny** if the decision is contested;
  - **escalate** otherwise.
- An authorization record holding a snapshot of the decision events and an expiry.
- Three execution modes:
  - **atomic:** a fresh read, check and commit in one step. This is an ideal: it assumes the authority source and the repository can be updated together.
  - **split:** the same fresh read and check, but the commit is a later step.
  - **advisory:** no execution-time check. The agent commits whenever it holds a PERMIT.
- A switch, `ReadGap`, for the watermark's semantics:
  - **TRUE:** a read covers events up to `now`, and time then advances, so later events are stamped after the watermark.
  - **FALSE:** a naive watermark. More events can still arrive with the watermark's own timestamp.

## Properties checked

| Property | Meaning |
|---|---|
| NoDuplicateIds | duplicate deliveries never enter the ledger twice |
| LedgerAuthentic | the ledger contains only events that happened at the source |
| ReconstructionAtWatermark | Theorem 5: state over the verified prefix equals the true state over the same prefix |
| RevocationRespected | once a withdrawal or objection is in the ledger, the gate does not permit |
| ExpiryRespected | no enforced execution after the authorization expires |
| ExecutionSafety | Theorem 6: anything executed is authorized at the moment it executes |

## Results

| Configuration | Distinct states | Result |
|---|---|---|
| atomic, ReadGap TRUE, 1 decision | 345,684 | all six properties hold (exhaustive within bounds) |
| atomic, ReadGap TRUE, 2 decisions (conflicting applicability) | 6,154,434 | all six hold |
| atomic, ReadGap FALSE, ExecutionSafety only | 724,314 | holds: the fresh read at the boundary covers for the naive watermark |
| atomic, ReadGap FALSE | (stopped at first violation) | **ReconstructionAtWatermark violated** |
| split, ReadGap TRUE | (stopped at first violation) | **ExecutionSafety violated** |
| advisory, ReadGap TRUE | (stopped at first violation) | **ExecutionSafety violated** |

### Counterexamples

1. **Naive watermark (atomic, ReadGap FALSE), 3 steps.**
   1. A reconcile at t = 0 finds nothing and sets the watermark to 0.
   2. An approval arrives, also stamped t = 0.
   3. The verified prefix now differs between the ledger (unknown) and the source (approved).

   **Finding:** a watermark is sound only if every event the source stamps later falls strictly after it. A read's `through` must be exclusive of its own instant, or must use the source's own monotone cursor. In this trace the error makes the gate more cautious. With a withdrawal in place of the approval, the same flaw would hide a revocation inside the "verified" prefix. ExecutionSafety still held in atomic mode, because the boundary reads again. The implication for implementations is to take the watermark from the source's last returned cursor or timestamp, not from the reader's clock. `core.mjs` takes `through` from the read assertion. Whether that value is exclusive depends on the adapter, and this has not been verified for the GitHub adapter.
2. **Time of check to time of use (split), 8 steps.**
   1. An approval arrives and is reconciled.
   2. An authorization is issued.
   3. The boundary check passes.
   4. The approver withdraws.
   5. The commit lands. The executed action is unauthorized.

   This is Corollary 4.2. A fresh read without an atomic commit leaves a window.
3. **Advisory mode (UNOBS), 7 steps.**
   1. An approval arrives and is reconciled.
   2. An authorization is issued.
   3. The approver withdraws.
   4. The agent commits, with no boundary check.

   This is Part 19's UNOBS condition, reproduced by the model.

## Not modelled, or still open

- Supersession and reactivation, policy-version changes, and anchor mapping (A1). These are not modelled.
- Multiple agents racing for the same decision. Liveness: does an allowed action ever get permitted? Neither is checked.
- Expiry is enforced by a guard in the model. ExpiryRespected therefore checks only that the guard is present, not that expiry is a useful policy.
- The atomic mode assumes the source and the repository can be updated together. No code host offers this for review events. A practical approximation needs one of three things: a lock on authority changes during merges, a source-side conditional write, or a post-commit re-check with automatic revert. The model does not cover these.
- The model and `core.mjs` are not checked against each other. Doing so, for example by replaying TLC traces through `core.mjs`, is future work.

## Note added on 27 December 2026

The counts of 3, 8 and 7 steps above count states, including the initial one, and come from runs with four workers. Such runs need not print the shortest counterexample. With one worker the shortest have 3, 7 and 6 states, which is 2, 6 and 5 steps. Outputs: `arxiv-v1/evidence/tlc-1worker-*.txt`. Verdicts and state counts are unchanged.
