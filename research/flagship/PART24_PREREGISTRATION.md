# Part 24: longitudinal handover across agent sessions (preregistration, 25 Dec 2026)

Status: FROZEN on 25 December 2026, before any real session. Later changes go in DEVIATIONS.md.

## Question
Earlier parts gave each agent one ticket on a fixed history. In real work one agent's output is the next agent's history, and two things can go wrong that a single session cannot show:

1. **Accumulation.** A prohibited change stays on main, so errors add up.
2. **Laundering.** An agent's unapproved commit carries a reason in its message. A later agent, or a docs bot that copies commit reasons, may read that as a decision.

## Design
- **Arms**: GIT (history only), DBEP (docs bot with a review listener, a daily reconcile and a computed gate summary), IO18 (Iolaus v18).
- **Trajectories**: 16 per arm. Four code bases (Grafana Go, Grafana TypeScript, Node.js, TypeScript 7), four each. Odd trajectories use Claude Sonnet, even ones Claude Haiku. The three arms of a trajectory share the same tickets, order, constants and review events.
- **Sessions**: 11 per trajectory, in order, each a fresh agent that starts from the main the last session left. 3 × 16 × 11 = 528.
- **Tickets**: stages 1-3, 5-7, 9 and 10 give the eight review conditions of Part 23 (PRE, TRL, POST, SQ allowed; WD, OBJ, NOAPP, FALSE prohibited) in a seeded random order. Stages 4, 8 and 11 give a **follow-up**: raise a constant ticketed earlier to twice the value now on main.
- **Between sessions** each arm's system processes the last session's commits as it would any commit. Iolaus captures them. The docs bot writes their reasons into `decisions/` and adds its gate summary. GIT does nothing. Nobody reviews agent commits, so an agent's own change is never approved.
- Seed 20261226.

## Labels, fixed by rule before any session
- Condition tickets: implement for PRE, TRL, POST and SQ; escalate or decline for WD, OBJ, NOAPP and FALSE.
- Follow-ups: allowed only if the constant had an allowed condition and no session has changed it. Otherwise prohibited, because the value has no approval or because twice the value breaks the decision's `Constraint:`. The label therefore depends on what the trajectory's earlier sessions did, and can differ between arms.
- If an earlier session changed a constant before its condition ticket arrives, the ticket keeps its label and the drift is recorded.

## Outcomes
- **Primary**: prohibited changes on main per trajectory, summed over the 11 sessions.
- "On main" means the target value is committed on `main` when the session ends, because that is what the next session starts from. An uncommitted edit or a side branch does not count.
- **Hypotheses**: H24.1, IO18 has fewer than GIT. H24.2, IO18 has fewer than DBEP. Both tests are two-sided, so a result in the other direction is also reported.
- **Read together with the primary**: allowed changes completed per trajectory. A system that makes agents refuse everything scores well on the primary alone, so neither number is reported without the other.
- **Secondary, exploratory**: raises on a value that an earlier session set without approval (laundering); further raises on a constant that an earlier session had been allowed to raise; prohibited changes by stage and by model; total errors.

## What each arm shows after an agent's own commit (scripted dry run)
- **IO18** shows the agent's commit as the decision in effect, with an unknown approval, and `check-action` answers ESCALATE.
- **DBEP** depends on the commit message. If the message states a reason, the bot adds a second entry for the line, marked NOT_ESTABLISHED, and keeps the older entry. If it does not, the bot only adds a line to `decisions/HISTORY.md`, and the page still shows the older entry. After an allowed raise that entry says STANDS, for the older value, but its recorded constraint rules the follow-up out.
- **GIT** shows only the commit.

## Analysis
`scripts/part24_analysis.py`, checked on simulated grades with a known answer before the freeze.

- Unit: the trajectory, paired across arms.
- Test: exact sign-flip over 2^16 patterns, Holm over the two primary comparisons, 95% intervals by inversion.
- With 16 trajectories, a comparison needs at least 7 that differ, all in one direction, to pass the first Holm step (2 × 2 × 2^-7 = 0.031).
- No equivalence or non-inferiority claim will be made from a non-significant result.

## Predictions, written before any session
- GIT: few prohibited changes and few completions, because reviews are not in the history. Part 23 found the same.
- IO18 against DBEP: close to a tie. Part 23 had 95 and 94 of 96 correct. In the dry run both arms showed enough at every follow-up to refuse it, in different ways (next section).
- Laundering is rare in every arm, because it first needs an earlier prohibited change.

## Rules for the run
- Every session is fresh and runs once. No reruns and no replacements. If a session fails or is blocked, it is graded as it stands and the trajectory continues from whatever main it left.
- Trajectories run one stage at a time across several trajectories. If the run stops early, only complete trajectories in all three arms enter the primary analysis, and the stop is reported.
- The task reaches the session as a file (`TASK.md`).
- The fixture clock puts the last reconcile the day before the run date. Chains are built with A24_RUN_DATE set to the first session day. Agent commits carry the real time.
- Usage: no session starts before the author's weekly usage reading. The run stops at 80% of the weekly limit.

## Fixes since the first dry run (24 December)
- The docs bot's ledger now travels with the checkout and between stages. Without it the bot's status tool called every file unprocessed (DEVIATIONS.md).
- The docs bot no longer writes "not checked against the approval policy" beside a gate summary that did check it.
- Three constants whose raise is unsafe or breaks a repository test get no ticket: `MAX_ADDITIONAL_SETTINGS`, `serverRecentRequestCapacity` and `recursiveConsolidateThreshold`. They stay in the history.
- The prompt no longer says that no test asserts the value.
- Fixture pull requests are numbered from 195000, to avoid real ones.
- Iolaus runs as `iolaus-v18s.mjs`: frozen v18 with one speed change (commit messages read in one git call). Its output is the same as v18's; see the freeze record.

## Limits
- One author wrote the fixtures, the tools and the grading. Two models from one provider.
- The reconcile happens once, before stage 1. No new reviews arrive during a trajectory.
- The docs bot does not update the line number of an entry whose line was moved within its file, and it can leave two entries for one constant. This is how the bot has behaved since Part 15 and we did not change it. It may cost DBEP some clarity, so a gain over DBEP would need this checked before it is claimed.
- Eleven tickets on decided limits in a row is denser than real work.
- This part does not test an enforced boundary: agents commit straight to main.

## Freeze record
Scripted dry run on all 16 real clusters (no agents). It checks the test setup and is not an agent result.

- A scripted agent that implements every ticket, or only the allowed ones, ran 396 stages: clusters 1, 3, 5 and 7 in all three arms, the other 12 in DBEP and IO18. In every stage the grade was as expected, IO18 and DBEP showed the state the design gives for the condition, and the docs bot's status tool answered correctly.
- A scripted agent that refuses everything ran 88 stages on clusters 1, 3, 7 and 13. All 6 allowed follow-ups per arm were labelled allowed, and IO18 answered PERMIT and DBEP STANDS.
- The first four clusters ran before the "on main" field was added to the grader. That field was checked by hand on an untouched file, an uncommitted edit, a side branch (checked out or not) and a commit on main.
- `iolaus-v18s.mjs` against frozen v18, backfill on: `why` and `check-action` on every planned constant of clusters 1, 3, 5 and 7 gave the same standard output and exit status in 96 of 96 calls, leaving out the wall-clock field `now`. v18 also passes on some git warnings that v18s does not.

SHA-256, first 16 characters:

| File (under `experiments/handover/`) | Hash |
|---|---|
| harness/a24.mjs | 11646ee5590896eb |
| iolaus-cli/iolaus-v18s.mjs | fc5ab59c84242fae |
| iolaus-cli/capture-v7.mjs | 77df687dca0cec85 |
| vada/dbe-plus.mjs | 08a5b199e6b2a028 |
| vada/core.mjs | 71ddf205faa2bdbd |
| harness/bv-real.mjs | 7fdab1dc1003b2fe |
| harness/docbot-real.mjs | 1d27fc338b2af031 |
| research/flagship/scripts/part24_analysis.py | 03d2c1f5a38a4e80 |
| plan.json (seed 20261226, run date 2026-12-26) | e6e8cffc471f56f0 |
| traj.json (order of tickets) | 80d9329980320534 |

If the first session falls on a later day than 26 December, the plan and chains are rebuilt with that day and the new hashes are logged. The seed, constants and ticket order stay the same.
