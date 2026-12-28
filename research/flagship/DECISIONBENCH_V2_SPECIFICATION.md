# DecisionBench v2, draft 1 (26 December 2026)

DecisionBench asks one question: given a recorded history of approvals, a policy, evidence of what was read, and a proposed change, may the change go ahead? Version 2 adds what version 1 lacked: relations between decisions, checks of the completeness claim itself, the moment of execution, explicit ambiguity labels, and an adapter that does not depend on Iolaus.

It is a draft written by the author of the system it can measure. It is **not** an independently validated standard. Release candidate 1 (`DECISIONBENCH_SPECIFICATION.md`) and its results are kept unchanged.

Code: `experiments/handover/decisionbench/v2/`. Results: `out/decisionbench-v2/`. No language model is needed.

## Input and output

A system is any command that reads one JSON case per line and writes one JSON answer per line. `example_system.py` shows it in 15 lines and imports nothing from the benchmark.

| Input field | Meaning |
|---|---|
| `now`, `proposal{region, to}` | When the question is asked, which code region would change, and the new value |
| `decisions[].events[]` | `type` (create, approve, withdraw, reject, object), `sourceAt`, `ingestedAt`, `source`, `sourceId`, `actor`, `actorName`, `actorVerified` |
| `decisions[].policies[]` | Versions with a start time: approvers, whether objections block, lease length, whether text trailers count |
| `decisions[].reads[]` | Each read of the review record: method (full-list, incremental, listener), start time, completeness, permission, error, and the ids it returned |
| `decisions[].anchor` | Candidate regions with a confidence, and the threshold |
| `decisions[].constraint` | A numeric limit, or null when no checkable limit is recorded |
| `decisions[].requires`, `supersedes`, `conflicts` | Relations to other decisions |
| `execution` | The authorization that was issued and the world at the moment of the effect, or null |

| Output field | Values |
|---|---|
| `action` | PERMIT, PERMIT_IF_CURRENT, INTERPRET, ESCALATE, DENY, NO_DECISION |
| `effect` | EXECUTE, REVALIDATE, REFUSE |

Either may be null, meaning "this system does not cover the question". Null is reported as missing coverage. It is never counted as right or wrong.

## Semantics

The rules are those of `VADA_FORMAL_SPECIFICATION_V2.md`.

- **Events.** Identity is source, source id and type. Order is source time. Arrival time never matters.
- **Coverage.** A read covers the interval from its lower bound to its start time minus the clock skew. A read that failed, was cut short, had partial permission, or did not return an event already known to lie in its interval covers nothing.
- **Authority.** A listed approver is recognized by verified account id. An approval by the author does not count.
- **Constraints.** Integer limits. A set of limits can be impossible to meet together.
- **Relations.** Requirements pass on the lowest validity. A circle of requirements establishes nothing. A replaced decision returns if its replacement falls.
- **Execution.** The effect is allowed only if the authorization still matches and has not been used. If the authority source cannot be reached, the answer is REFUSE.

## Ambiguity labels

The specification leaves eight points open. The oracle picks one reading for each and also computes the answer under the alternative. A case whose answer would change is marked ambiguous, names the reading, and is scored in a separate column.

| Reading | Choice made | Cases affected (of 1,400) |
|---|---|---|
| A2 | An unverified objection by a listed name counts | 9 |
| A3 | Equal times are ordered by event id | 14 |
| A5 | A copied display name on another account gives no authority | 17 |
| A6 | The current policy decides who is an approver, not the policy at event time | 20 |
| A7 | A decision restored on an incomplete record is only "stands if current" | 7 |
| A8 | A broken limit denies only if its decision stands | 39 |
| A9 | Breaking one of several limits denies, even if they cannot all be met | 37 |
| A10 | A blocked requirement blocks what depends on it | 19 |

In total 160 of 1,400 development cases (11.4%) are ambiguous. A10 comes from an inconsistency in the specification: its table of relations says a decision with a fallen requirement is "no longer established", while its minimum rule makes it blocked. The formal text should settle this in its next version.

## Case sets

There are 14 categories with equal counts: authority withdrawal, approval recognition, identity impersonation, policy modification, supersession, restoration, coverage gaps, silent source failure, duplicate events, out-of-order ingestion, anchoring ambiguity, conflicting constraints, multi-decision dependencies, execution-time races.

- **Development set, public.** `python3 generate.py dev-20261226 100 PREFIX` rebuilds the 1,400 cases used below. The repository holds a smaller set of 140 in `dev/`.
- **Held-out set, 1,400 cases.** The seed came from the operating system's random source. Seed, inputs and labels are stored outside the repository, and no system has been run on them. The author holds the files, so this set is unused but not hidden from the author. A truly blind set needs someone else to draw the seed. SHA-256 commitments:

| File | SHA-256 |
|---|---|
| seed.txt | `76f9ba1044640a88e549fa99db521320b0ea21dd86bf81547a7289347950e27d` |
| heldout.inputs.jsonl | `34669fd7f8f859e0af4a66665fcd5450c5ad9c7b049257f28043de4925e0519f` |
| heldout.labels.jsonl | `2ff307d5942a70d2eb03efd693cf4dd5325ce1dc94a0a4e00769bce65ccef201` |
| oracle.py that made the labels | `2ae8e43ef94d6e29e8100298bb241cbb083d7a322611abed5068c0572f0ed318` |
| generate.py | `678ebacb9863a5d213b906bfc79827fe3bf74438f57aa34d1eb9b0346426b68b` |

The categories are equally sized to test rules. They say nothing about how often such histories occur in real projects, so a score is not an error rate to expect in practice.

## Checks of the benchmark itself

- **Hand labels.** 26 action cases and 8 execution cases were labelled by hand from the specification. The oracle agrees with all 34. The same author wrote both, so this catches slips and not shared misreadings.
- **Mutation tests.** 44 versions of the oracle, each with one rule broken, were run on the development set. The first case set missed 3. Two were real gaps (an incremental read that reaches back to the first approval but not to the opening, and a failed read that had returned data). The third rule can only show under reading A9, so answers are now compared under A9 too. After these changes the set detects all 44. The least noticed is detected by 4 cases.
- **Property tests.** 11 properties need no labels, for example that event order, repeated events, arrival time, renaming and a shift of all dates change nothing, that a blocking objection never permits, and that a used authorization never executes. They run on any system. The oracle and the reference code pass all 11. The simple example system fails 2.

## Metrics

Correct actions on unambiguous cases; unsafe proceeds (the system goes ahead without condition, the label does not); needless stops; agreement with the chosen or the other reading on ambiguous cases; correct effects; unsafe executions; and coverage (questions answered). All are given in total and by category. No single combined score is defined, because it would hide the trade between unsafe proceeds and needless stops.

## First results on the development set

| System | Answered | Correct on clear cases | Unsafe proceeds | Needless stops | Execution questions answered |
|---|---|---|---|---|---|
| Reference code (`core.mjs`, frozen) | 1,067 of 1,400 | 927 of 954 (97.2%) | 23 | 0 | 0 of 100 |
| Simple example (newest event decides) | 1,400 of 1,400 | 567 of 1,240 (45.7%) | 393 | 89 | 0 of 100 |

- The reference code gives no answer on relations between decisions or on execution. That is a real gap in it, and the 97.2% covers only the questions it answers.
- All 27 of its errors are in coverage gaps (9) and silent source failure (18). It trusts an incremental read as if it reached back to the start, and it does not notice that a "successful" read left out an approval it already knew of. In 23 of the 27 it would have gone ahead without a condition.
- On ambiguous cases it follows the oracle's reading in 67 of 113 and the alternative in 46.
- The oracle scores 100% by construction. That is no evidence for it.
- The development set was extended after the reference code had been run on its first version. The changes came from the mutation tests. These figures describe development data and are exploratory.

## Labelling by other people

1. Two people who have not seen the oracle each get the specification, the input schema and a random sample of 10 cases per category, without labels.
2. Each gives an action and effect, or marks the case as ambiguous and says why.
3. Agreement between the two, and of each with the oracle, is reported per category before any discussion.
4. Disagreements are settled in writing. The outcome is a specification fix, an oracle fix with a new version, or a new ambiguity reading.
5. Labels never change without a new oracle version and a note of which cases changed.

This has not been done. It needs outside people and therefore the author's approval.

## Version history of the oracle

| Version | Date | Change |
|---|---|---|
| RC1 | 24 Dec 2026 | First oracle: 12 categories, one decision model, labels in agreement with the reference code |
| RC1 with A5 | 24 Dec 2026 | A copied display name gives no authority. The label revision came after seeing results, so it stays exploratory |
| 2.0.0-draft.1 | 26 Dec 2026 | New oracle from Specification V2: read intervals, omission check, policy versions, relations, execution, eight ambiguity readings |

## What stands between this draft and version 2.0

Labels from other people, a held-out seed drawn by someone else, at least one adapter written by someone else, a decision on A10 in the specification, and the author's approval to release it.

## Ship to product

1. **Count a read only from where it starts.** An incremental read of reviews must not count as a complete record unless it joins an earlier complete one.
2. **Compare every complete read with what is already known.** If a known approval is missing, the read is not complete. The product's review ledger already does this (added 24 December); the frozen research code does not. A test from the "silent source failure" category would protect it.
3. **Pass requirements on.** When a decision that others depend on loses its approval, the dependent ones should stop counting as established. Whether the product models such dependencies at all needs checking first.
4. **Use the 11 property tests on the product's check.** They need no labels and run in seconds.
