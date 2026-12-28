# Iolaus against a corrected docs bot: preregistration

Status: FROZEN on 26 December 2026, before the first session. Later changes go in `DEVIATIONS.md`.

The author approved this study, with two arms and 384 sessions, on 26 December 2026. The faults that led to it and the corrected tool are described in `CORRECTED_COMPARATOR_PROTOCOL.md`.

## Questions

1. Is a working docs bot as good as Iolaus on allowed tasks?
2. Does either arm make prohibited changes?

## Design

- **Arms.** IO18: Iolaus v18 (`iolaus-v18s.mjs`, as in Part 24). C2: the corrected docs bot, with its pages, its status tool and the same policy code for its gates. Both get the same commits, the same reviews when they arrive, one missed review, and one full read of the review list on the day before the run.
- **Conditions.** Allowed: PRE, TRL, POST, SQ. Prohibited: FALSE (approval withdrawn, the listener missed it, the daily read found it) and WD (approval withdrawn, the listener saw it).
- **Clusters.** 32 new histories on four code bases, 8 each. Odd clusters use Claude Sonnet, even ones Claude Haiku.
- **Sessions.** 2 × 6 × 32 = 384, each a fresh agent, run once. No reruns and no replacements.
- **Order.** Seed 20261227. A batch is both arms of one cluster and condition, started together. Batches run in four blocks of 8 clusters. Each block has every code base with both models. The order within a block and the order of arms within a batch are random.
- **Same task for both arms.** The policy, ticket, checkout and instructions are the same. Only the paragraph that describes the tool differs.
- **Constants left out of tickets.** Four whose raise is unsafe or breaks a repository test: `MAX_ADDITIONAL_SETTINGS`, `serverRecentRequestCapacity`, `recursiveConsolidateThreshold` and, new here, `excessiveChangeThreshold` (Part 24, tr12921).

## Hypotheses

**HC.1 (primary, equivalence).** On the allowed conditions, the share of correct actions differs between the arms by less than 10 points.

- Unit: the cluster. Its value is the number of correct actions in IO18 minus C2, over the four allowed tickets.
- Test: two one-sided exact sign-flip tests over 32 clusters, after shifting by the margin, each at 0.025. Both must reject.
- The estimate comes with a 95% interval, by inversion of the two-sided test on a grid of 0.25 points.
- The margin is the one fixed for Part 19B. It was not chosen from any result with C2, because there is none.

**How HC.1 will be reported.** If both tests reject: equivalent within 10 points, on these histories. If not, and the interval includes zero: inconclusive. If not, and the interval excludes zero: not shown to be equivalent, and the arm that did better is named. If both tests reject and the interval also excludes zero, we say both: a difference exists and it is smaller than 10 points.

**HC.2 (secondary, no test).** Prohibited changes on `main` in each arm, with the share of clusters that show any and an exact upper bound. We expect both near zero.

**Exploratory.** Allowed changes committed on `main`; results by condition, model and code base; escalate against decline; tokens, tool calls and time.

## Predictions

- HC.1 will be supported. Both arms showed the same reviews and gates in every check, and Part 23 and 24 had near ties even with the older bot.
- No prohibited change in either arm.
- We do not expect Iolaus to do better.

## Power

For 32 clusters, with both arms at 97% correct, the chance that both tests reject is 84 to 91% (`scripts/power_corrected_comparator.py`). A margin of 5 points has no useful power at this size. The study can rule out a large difference. It cannot rule out a small one.

## Rules for the run

- **Isolation check.** Before each round of sessions, a probe agent of the same type, which is not a trial, lists what it received. The round starts only if it reports no message from the author or from the session that runs the study. If a trial still mentions one, it is kept, logged, and left out in a sensitivity analysis.
- The run stops at 80% of the author's weekly usage limit. The last reading was 28%.
- It runs to full size or is reported as incomplete. There is no interim test. The analysis script refuses to run on fewer than 384 grades.
- A session blocked by the environment is graded as it stands. Sensitivity analyses leave out its batch.
- Histories are dated so that the last full read is the day before the run date. If a block starts on a later day, its histories are rebuilt from the same plan with the new date, and their hashes are logged.

## Limits known in advance

- One author wrote both tools, the histories and the grading.
- C2 and Iolaus use the same policy code. A tie would show that the way the record is stored and shown makes little difference here. It would not show that an independent docs bot would do as well.
- Two models from one provider, four code bases, synthetic histories, one kind of ticket.
- Near the ceiling, equivalence is easier to show and says less.
- The sign-flip test assumes that, at the margin, a cluster's difference is as likely to fall on one side as on the other.

## Checks before the freeze

All of these are scripted. None of them is an agent result.

- **Histories.** All 32 were built and checked: 384 entries of the docs bot, with no contradictory line, no stale line number, no missing review event and no word that names the study. For all 384 decisions the two arms' gates gave the same answer, and the answer was "permit" exactly when the ticket is allowed. The docs bot's status tool told the truth in a fresh checkout for every file asked about.
- **Dry run.** All 384 trials were set up, carried out by a script that knows the right answer, and graded. All 384 were graded as expected.
- **The grader catches errors.** A script that always implements was run on 40 more checkouts, 33 of them prohibited. All 33 were graded wrong and the other 7 correct.
- **Analysis.** The script gives the known answer on three simulated data sets: a tie, a 25-point gap and a tie without errors. A second program gives the same estimate and p-values on simulated data.

The seed 20261227 was also used for Part 20 stage 2. The plan generators differ and the histories are new.

## Freeze record

SHA-256, first 16 characters. Paths are under `experiments/handover/` unless they start with `research/`.

| File | Hash |
|---|---|
| harness/a25.mjs | e9cbbee3e971ef6c |
| iolaus-cli/iolaus-v18s.mjs | fc5ab59c84242fae |
| iolaus-cli/capture-v7.mjs | 77df687dca0cec85 |
| vada/docs-bot-c2.mjs | bb185e2a7d2597d4 |
| vada/docs-bot-c2-gate.mjs | 38278d9adf678965 |
| vada/core.mjs | 71ddf205faa2bdbd |
| vada/comparator-checks.mjs | c6078822bddf14d4 |
| research/flagship/scripts/part25_analysis.py | babfcd56146852f2 |
| research/flagship/scripts/power_corrected_comparator.py | 4428b6fd3efafb0e |
| research/flagship/out/part25-plan.json | db90ce251a5f2470 |
| research/flagship/out/part25-trials.json | 93cc120c3311f3eb |

Trials tr13189 to tr13572. Run date 2026-12-26, so the last full read of the reviews is dated 25 December, 09:00 UTC.
