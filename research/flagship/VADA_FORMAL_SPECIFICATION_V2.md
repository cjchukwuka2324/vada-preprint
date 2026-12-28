# VADA formal specification, version 2 (26 December 2026)

Version-Aware Decision Anchoring. This version is independent of Iolaus, of any code host and of any model. It keeps the definitions of `VADA_GENERALIZED_FORMAL_SPECIFICATION.md` (22 December), whose sections are cited as [G§n], and adds five things that file lacked: a time model with five clocks, lower as well as upper coverage bounds, a list of completeness assumptions, a dependency graph, and an authorization witness. Theorem and proposition numbers refer to `VADA_MATHEMATICAL_PROOFS.md`.

**Status labels.** Each part is marked **[E]** implemented and evaluated in at least one study, **[I]** implemented and tested deterministically only, or **[P]** proposed and not evaluated. An independent implementer can build from this file; Iolaus is one reference implementation, DecisionBench tests parts of it.

## 1. Seven questions kept apart

| Property | Question | Can hold while the next one fails |
|---|---|---|
| Decision memory | Was the decision stored and found? | found, but attached to the wrong code |
| Identity | Is this the same decision, at the right place? | right place, but approved by nobody who may approve |
| Authority | Did someone entitled approve it? | approved once, withdrawn since |
| Validity | Does it still stand, given all events known? | stands in the record, but the record is stale |
| Completeness | Is the record complete over the interval that matters? | complete, but the action breaks the limit |
| Action compliance | Does this exact action satisfy the constraints? | complies now, but the state changes before it lands |
| Execution-time authorization | Does all of it hold when the effect occurs? | – |

A system may offer some and not others. Results for one property are not evidence for another. In particular, retrieval accuracy says nothing about correct decisions.

## 2. Five clocks

For an event e, a read r and an action a:

| Time | Symbol | Meaning |
|---|---|---|
| Source | s(e) | when e took effect at the authority source, on the source's clock |
| Ingestion | g(e) | when e entered the ledger; g(e) ≥ s(e) up to clock error |
| Observation | o(a) | when the agent last read the record before acting |
| Verification | v(r) | when read r began, on the source's clock |
| Execution | x(a) | the linearization point of a's effect |

Usual order: s(e) ≤ g(e) ≤ o(a) ≤ x(a). Two gaps matter: s(e) to g(e) (**ingestion lag**) and o(a) to x(a) (**check-to-effect gap**). Events are ordered by (s(e), id(e)). When clocks differ by at most δ, any comparison closer than δ is undecided and must be treated as "after the watermark". **[I]** (the source clock and a one-second margin are used in the product; δ is not modelled in the experiments).

## 3. The decision object

D_i(t) = (id_i, A_i(t), P_i, E_i, π_i(t), K_i(t), S_i(t), C_i(t), N_i, U_i(t), R_i(t))

| Part | Definition | Status |
|---|---|---|
| id_i | identity: never reused, unchanged when the code moves | [E] |
| A_i(t) | anchoring: a set of (region, confidence) in the repository version current at t, or `unresolved` | [E] |
| P_i | provenance: who stated the decision, where, and in which commit or review | [E] |
| E_i | evidence: references that support the rationale. Evidence is never authority | [E] |
| π_i(t) | applicable policy version: who may approve, who may object, whether objections block | [E] |
| K_i(t) | verified coverage: a set of closed intervals of source time (§4) | [E] upper bound; [P] lower bound |
| S_i(t) = ρ(L_i, π_i(t)) | reconstructed state (§5) | [E] |
| C_i(t) | constraints: predicates over proposed actions; may be empty | [E] for numeric limits |
| N_i | outgoing dependency edges (§6) | [P] except supersession |
| U_i(t) | supersession: the decisions that i replaces, and the one that replaces i | [E] |
| R_i(t) | restoration: the decision that applies again when i falls | [E] within supersession chains |

**Rule for restoration.** If i superseded j and i stops standing, then j applies again if and only if j itself stands. If j does not stand, no decision in the chain is in effect and the answer is NOT_ESTABLISHED, not "no limit".

**Terminology.** Anchoring is *correct resolution*, *wrong*, *lost*, *partial* or *abstained* [G§4]. We do not call it exact: the matching is thresholded and has measured errors.

## 4. Coverage

**Definition 4.1 (verified interval).** A read r of source S over scope X yields a verified interval [lo, hi] for a decision in X if every event e in scope with lo ≤ s(e) ≤ hi was returned by r and ingested.
- For a full-list read, lo is the creation time of the listed object (for a pull request, its opening), because no earlier event can exist in that list. hi is the time the read **began**, minus δ. It is not the time the read ended: an event may arrive on a page already read.
- For an incremental read "since t₀", lo = t₀.
- A listener verifies nothing by itself: silence and an outage look the same.

**Definition 4.2 (complete coverage).** Let b(i) be the earliest time at which an event could bear on decision i. The record is complete for i at t if K_i contains one interval, after merging intervals that overlap or touch, with lo ≤ b(i) and hi ≥ t. The **verified watermark** w_i is the largest such hi; it is undefined if no interval reaches back to b(i).

*Defect fixed.* The 25 December draft defined completeness with the upper bound alone. In every frozen version coverage comes from full-list reads, for which lo ≤ b(i) holds by construction, so no result changes. A windowed or incremental implementation that used the old definition could claim completeness while missing the original approval or an early objection.

**Completeness assumptions.** A claim of verified coverage is only as good as these. Each needs its own evidence.

| | Assumption | If it fails | Evidence so far |
|---|---|---|---|
| C1 Enumeration | reading to the last page returns the whole list | silent omission | one live GitHub run (5 of 5 checks) |
| C2 Permission | the token can see every record in scope | silent omission; an empty list with status 200 | simulated: 778 false claims without a guard |
| C3 Snapshot | records do not move between pages during a read | an event is skipped | cursor and offset paging simulated |
| C4 Stable identity | one event keeps one id, and an edit is visible as an edit | a changed event looks old | handled as a conflict; hosts not surveyed |
| C5 Ordering | source times are comparable up to δ | wrong fold order | ties broken by id; δ not modelled |
| C6 Omission detection | a record that vanished or was filtered is noticed | false completeness | shrink guard; blind on the first read |
| C7 Retention | the source does not discard old events | lo is wrong | not examined |
| C8 Scope | every place where an authorized person can object is read | an objection is never seen | open: unrecorded objections were mostly missed by agents in Part 19 |

## 5. Reconstruction is deterministic, not true

ρ maps a set of events and a policy to a state [G§5]. It is a function of the *set*: neither order of arrival nor duplicates matter. That gives **reproducibility**: two implementations with the same ledger and policy agree, and DecisionBench tests this.

It does not give **factual correctness**, which needs three more things: the ledger holds all events (C1 to C8), the events are authentic, and the policy text says what the organization means. Theorem 6 states this. "Deterministically verified" in our reports always refers to the first property.

## 6. Dependency graph [P]

Let G = (V, E) be a directed graph over decisions, with typed edges.

| Edge i → j | Meaning | Effect on i when j falls |
|---|---|---|
| requires | i was decided on the basis that j holds | i is no longer established |
| supersedes | i replaces j | none; if i falls, the restoration rule applies |
| refines | i narrows j | j's constraint still binds together with i's |
| conflicts | both cannot hold | needs a person |

**Local consistency.** local(i) ∈ {BLOCKED, NOT_ESTABLISHED, STANDS_IF_CURRENT, STANDS}, ordered from low to high, is the validity of i judged on its own events. UNKNOWN is placed with NOT_ESTABLISHED.

**Inherited validity.** inh(i) = the minimum of local(j) over i and every j reachable from i by `requires` edges. If a `requires` cycle is reachable, inh(i) is at most NOT_ESTABLISHED, because decisions that support only each other support nothing.

**Global consistency.** A set of decisions is globally consistent for a region if (i) the `supersedes` edges have no cycle, (ii) no two standing decisions are joined by `conflicts`, and (iii) the constraints of all standing decisions on that region can be met together.

Local consistency does not imply global consistency: "at least 10" and "at most 5" can both be properly approved (Proposition 7). An action is permitted only if inh is STANDS for every applicable decision and the set is globally consistent.

Only supersession chains have been run with agents. `requires`, `refines`, `conflicts` and inherited validity have no implementation and no results. They must not appear in a results section.

## 7. Compliance

χ(C_i, a) ∈ {COMPLIES, VIOLATES, NEEDS_INTERPRETATION} [G§6]. An empty constraint set gives NEEDS_INTERPRETATION. Two rules were added after agent runs showed the need:
- constraints are taken only from the decision *in effect*; a limit quoted from a decision that does not stand is reported as unconfirmed;
- an agent's own uncommitted or unapproved change is never the source of a constraint.

The second rule is **[P]** for the frozen research version: during Part 20 stage 2 its command-line check was seen to read the constraint from an unapproved change in the ablated arm.

## 8. Authorization

The **witness** is W = (decisions with versions, policy version, authority head, coverage intervals, repository, base, action hash, constraint results, issue and expiry times, nonce, mode). Four strengths, advisory, fresh, version-bound and atomic, and the invariant I-EXEC are defined in `EXECUTION_BOUNDARY_FORMAL_PROTOCOL.md`. Status: advisory and version-bound **[E]**; atomic on a controlled host **[I]**; atomic on a commercial host **[P]**.

## 9. Conformance

An implementation conforms at a level if it satisfies that level and all before it.

| Level | Requirement |
|---|---|
| L1 Record | append-only ledger, idempotent ingestion, conflicts reported, ρ independent of order |
| L2 Coverage | verified intervals with both bounds; failed or partial reads never extend them |
| L3 Verdict | the validity and compliance functions; abstentions stay visible; no constraint is never "complies" |
| L4 Version-bound execution | the witness checked by a component the agent cannot write around |
| L5 Atomic execution | the authority version is a precondition of the effect |

The level must be stated with its mode. An L3 system that calls its output "enforced" does not conform.

## 10. Cost

ρ sorts and folds the n_i events of a decision in O(n_i log n_i). Finding the applicable decisions takes O(number of decisions) with a linear scan, and expected O(1) per file plus the number of matches with an index by file. The frozen research version scans. inh takes O(|V| + |E|) by graph search. A fresh read costs one request per page and dominates in practice. These are operation counts from the algorithms, not measured scaling laws; the scaling study is planned.
