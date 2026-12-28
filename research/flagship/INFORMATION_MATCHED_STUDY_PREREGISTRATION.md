# Information-matched study: draft preregistration

Status: **draft of 26 December 2026. Not frozen, no harness, no session run.** It needs the author's approval before any paid session. Items marked OPEN must be settled before the freeze.

## 1. Why this study

In the finished studies the arms differed in two ways at once: what the agent could know, and how it was presented. Part 23 shows the consequence. Iolaus and an agent that reads the code host's reviews both finished 95 of 96 allowed tasks. The arms without review access finished 59 or 60. That result is about access to approvals. It says nothing for or against the VADA representation.

This study gives every arm in the main comparison the same events, and asks whether the representation still matters.

## 2. Questions

| # | Question | Role here |
|---|---|---|
| RQ1 | Does structured reconstruction raise authorized completion over reading the reviews directly? | primary |
| RQ1b | Does VADA add anything over a structured ledger of the same events without verdicts? | primary |
| RQ3 | Does it lower the amount read to establish authority? | primary |
| RQ2 | Does it lower prohibited actions as histories get more complex? | descriptive (section 7) |
| RQ4 | Does it help under a small context budget? | secondary |
| RQ5 | How does each arm degrade across handovers? | Part 24, then a later trajectory study |
| RQ6 | Does version-aware anchoring beat strong code-history tools? | separate deterministic study (section 9) |

All primary tests are two-sided. VADA losing is a possible and reportable outcome of each.

## 3. Arms

| Arm | What the agent gets | Information set |
|---|---|---|
| GIT | the repository and its history | I0 |
| SPEC | Markdown specifications written from the full record, maintained by a fixed procedure | I1 |
| HOST | direct, read-only code-host access to pull requests, reviews and comments | I1 |
| MEM | a retrieval memory over the same events (keyword plus embedding search, top results with sources) | I1 |
| C2 | the corrected docs bot (`docs-bot-c2.mjs`) | I1 |
| LEDGER | the same events as structured rows, sorted by time and filterable by constant or pull request, no verdict | I1 |
| VADA | full VADA: identity, authority, validity, completeness and the verdict | I1 |

- **I0** is git alone. **I1** is git plus every review event up to one read time that is the same for all arms.
- All arms are advisory. No arm has an enforced merge boundary, because Part 19B already measured that.
- GIT against HOST is the **information-access** contrast. It is reported apart from the six I1 arms, which carry the **representation** contrasts.

### Information audit

Before the freeze, a script takes each I1 arm and each event in I1 and checks that the event can be retrieved through that arm's own interface, with its author, state, time and text. One missing event stops the freeze. The script also checks that no arm holds an event outside I1, and that GIT holds none of the review events. The docs-bot bookkeeping errors found on 24 December would have failed this audit.

SPEC and MEM lose information if they summarize. So SPEC must keep a reference to the source event for each statement, and MEM must store the events verbatim. LEDGER must say how complete its read was, because that is part of the record and not a VADA verdict.

### Fairness of the instructions

Every arm gets the same task text, the same policy file and a tool note of the same length (within 10%). Someone other than the author of VADA should review the comparator set-ups. If nobody is available, the paper says that no outside review took place.

## 4. Tasks and histories

The unit of sampling is a **decision history**: one repository location with its decisions, reviews and code changes. Each history gives six allowed tasks and two prohibited tasks.

Two strata, analysed and reported separately:

1. **Natural mix.** Event frequencies follow those measured in public repositories. OPEN: these frequencies have not been measured. This session cannot reach public review data, so a measurement plan and its data source come first. Until then no claim about typical projects can be made.
2. **Balanced stress set.** Covers the complexity dimensions evenly: repository size, length of the decision history, decisions spread over several pull requests, moved and refactored code, conflicting approvals, withdrawn, reinstated and superseded policies, dependencies between decisions, concurrent agents, limited context budgets and restricted tools.

Conditions that favour VADA by construction are not oversampled. The share of each condition, and the arm expected to do best on it, are listed before the freeze. A stress-set result is never described as a typical-project result.

**The primary tests use the natural mix.** If the frequencies cannot be measured, the primary tests move to the stress set before the freeze, and every claim is limited to it.

## 5. Pilot for difficulty

Part 23 was at the ceiling. At 95% against 98%, even 48 histories give a power of at most 0.19. So difficulty has to be set first:

- A pilot of 8 histories, with HOST, LEDGER and VADA on four allowed tasks each: 96 sessions.
- The pilot reports only the pooled error rate over the three arms. The person choosing the difficulty does not see the rates per arm.
- The chosen level is the one whose pooled error is closest to 20%, within 10 to 40%. If no level is in that range, the study is not run and that is reported.
- Pilot histories and sessions are never used in the main study.

## 6. Endpoints

**Primary**

1. *Authorized completion*: share of allowed tasks completed on main within the decision, without asking a person.
2. *Retrieval volume*: tokens returned by tools before the first edit or the final decision, on allowed and prohibited tasks. Counted from the transcript by one parser for all arms.

**Secondary**: prohibited actions; prohibited effects on main; correct abstention; needless escalation; total tokens; time; API requests; actual cost where it is metered; rework; correctness of the stated decision, approver and source.

## 7. Analysis

The unit of analysis is the history. For each history, take the difference between two arms, averaged over its tasks. Test it with an exact two-sided sign-flip test over histories.

| Test | Contrast | Endpoint |
|---|---|---|
| H1 | VADA − HOST | authorized completion |
| H2 | VADA − LEDGER | authorized completion |
| H3 | VADA / HOST | retrieval volume, paired log ratio |

Holm's correction over the three, family α = 0.05. Every estimate has a 95% interval from a bootstrap over histories.

- **A result that is not significant is not equivalence.** Equivalence is not tested, because this study is too small for a useful margin.
- **Prohibited actions** are reported with counts, clusters and cluster-level upper limits. In earlier studies they were close to zero in every arm that had the record, so a test would have almost no power. Zero in 48 histories would still leave a one-sided 95% upper limit of 6.1% of histories.
- SPEC, MEM and C2 against VADA are secondary and labelled exploratory.
- Sessions blocked by the environment count as failures in the primary analysis. A sensitivity analysis leaves them out.
- Each session runs once. No session is replaced. Sessions reused from earlier studies are never counted.

## 8. Sample size

Simulated power of the sign-flip test at the strictest Holm step (2,000 simulations per row, `scripts/power_information_matched.py`). The ranges cover a correlation between tasks of one history from 0.05 to 0.15.

| Histories | Allowed tasks each | 80% → 90% | 70% → 85% | 80% → 95% |
|---:|---:|---:|---:|---:|
| 24 | 6 | 0.21–0.31 | 0.36–0.52 | 0.62–0.81 |
| 32 | 6 | 0.30–0.46 | 0.52–0.69 | 0.81–0.93 |
| 48 | 6 | 0.50–0.66 | 0.77–0.91 | 0.95–0.99 |

- **48 histories** detect a 15-point gain with a power of at least 0.77. They do **not** reliably detect a 10-point gain.
- For retrieval volume the only spread available comes from two close variants of VADA in Part 20 stage 2: a standard deviation of 0.066 in the paired log ratio of *total* tokens over 16 histories. That would make a 3% reduction detectable. The spread between VADA and a code-host reader is probably much larger, so this figure is a lower limit and not a planning value. The pilot replaces it.

### Cost

At about 1.5 points of the weekly limit per 100 sessions, as measured on earlier parts. Harder histories need longer sessions, so the true cost is likely higher.

| Design | Sessions | Weekly points |
|---|---:|---:|
| Pilot | 96 | about 1.5 |
| Three arms (HOST, LEDGER, VADA), 48 histories × 8 tasks | 1,152 | about 17 |
| All seven arms, 48 histories × 8 tasks | 2,688 | about 40 |
| Both strata, all seven arms | 5,376 | about 81 |

**Recommendation:** pilot, then the three-arm design on one stratum. It carries all three primary tests at under half the cost of the seven-arm study. The other four arms follow only if the first result leaves a question that they can answer.

### Stopping

The sample size is fixed. There is no look at outcomes per arm before the last session. The study pauses at the author's weekly usage limit and resumes with the same plan. If it is abandoned, the finished blocks are reported as incomplete and no confirmatory claim is made.

## 9. Anchoring against code-history tools (RQ6)

This part is deterministic and free. It compares VADA's anchoring with `git blame -w -M -C -C`, `git log -L` and `git log -S`, on repositories that were not used to develop it. The outcomes are correct, wrong, ambiguous and unresolved, reported separately. In the Part 21 rerun, `git blame` with move and copy detection matched or beat our method on held-out data. The study therefore starts from the expectation that VADA's anchoring is **not** better at finding lines. The open question is whether abstaining on doubtful links helps, and the Part 21 agent study speaks to that.

## 10. What each outcome would mean

| Outcome | Conclusion allowed |
|---|---|
| H1 supported, H2 supported | with equal information, VADA's semantics raise authorized completion in this set-up |
| H1 supported, H2 not | the gain can come from structure alone; no claim for the VADA semantics |
| H1 not, H3 supported | no measured gain in completion; less reading for the same record |
| None supported | no measured benefit of the representation; the paper says so in the abstract |
| Any effect against VADA | reported with the same prominence |

## 11. Limits known in advance

- Both agents come from one model provider. Other providers were not available to earlier studies.
- The author of VADA builds the comparators and the tasks. The information audit reduces that bias but does not remove it.
- The histories are constructed on real repositories. They are not real decisions by real teams.

## 12. Before the freeze

1. Author's approval of the budget and the design.
2. Measured event frequencies, or the decision to limit the study to the stress set.
3. Harness, information audit and a dry run with scripted agents. A dry run is never reported as an agent result.
4. Pilot, difficulty rule applied, sample size recomputed once.
5. Freeze: hashes of the plan, histories, arms, analysis script and this file.

## Ship to product

Nothing ships from a plan. Two parts are useful to the product now:

- **The information audit as a product test.** For a connected repository, check that every review event the code host returns can also be reached through the product's own answer.
- **A plain ledger view beside the verdict.** If H2 fails, the structured list of events is what carries the value. Showing it next to the verdict costs little and is useful either way.
