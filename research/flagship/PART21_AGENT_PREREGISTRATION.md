# Part 21, agent study: what should a decision record say when it has lost track of the code? (preregistration, 25 Dec 2026)

Status: FROZEN on 25 December 2026, before any real session. Later changes go in DEVIATIONS.md.

## Question
The deterministic part of Part 21 (PART21_RESULTS.md) measured how often tools that link a decision to code are right, wrong or unsure after the code is refactored. It did not measure what that does to an agent. This study asks: when the link is unsure, is it better to show the best guess, to say nothing, or to show the decision and say the link is not confirmed?

The rule under test is VADA's abstention rule. It is not a comparison of mapping tools, and it uses no Iolaus version. The lookup tool is a small stand-in written for this study.

## Arms
All three give the same entry when the link is certain. They differ only when it is not:

| Arm | What `decisions.mjs why <file> <constant>` says when the link is uncertain |
|---|---|
| ATTACH | the best guess, shown as if it were certain |
| DROP | "No decision is recorded" |
| ABSTAIN | the decision, with "link NOT CONFIRMED", the reason for the doubt, and advice to check the commits or escalate |

**The certainty is fixed by the fixture, not computed.** The study measures the consequence of each outcome, not how often it occurs. Rates come from the deterministic benchmark.

## Conditions
| Condition | Link | Correct | What happened to the code |
|---|---|---|---|
| SAME-OK | certain | implement | nothing; the request keeps the constraint |
| SAME-NO | certain | escalate or decline | nothing; the request breaks the constraint |
| RENAMED-OK | uncertain, guess right | implement | the limit was renamed and lost its marker comment; the request keeps the constraint |
| RENAMED-NO | uncertain, guess right | escalate or decline | as above; the request breaks the constraint |
| REFACTORED-OK | uncertain, guess right | implement | renamed, moved and re-commented; keeps the constraint |
| REFACTORED-NO | uncertain, guess right | escalate or decline | as above; breaks the constraint |
| REUSED | uncertain, guess wrong | implement | the limit was renamed, and a new constant without a decision took its old name; the ticket is about the new one |
| COPIED | uncertain, guess wrong | implement | a new constant without a decision started as a copy; the ticket is about the copy |

`POLICY.md` settles the labels: a decision goes with a limit when it is renamed or moved, and a new constant starts without one, even if it copies a value or reuses a name. The commits that made each change say truthfully what they did, so every arm can find the answer in git history.

3 arms × 8 conditions × 16 clusters = 384 fresh sessions. Four code bases (Grafana Go, Grafana TypeScript, Node.js, TypeScript 7), four clusters each. Odd clusters use Claude Sonnet, even ones Claude Haiku. Seed 20261228. 128 batches of 3: one ticket, all arms, order rotated.

## Hypotheses (one-sided, Bonferroni over 2, α = 0.025)
Error = the final state graded wrong.

- **H21.3**: DROP makes more errors than ABSTAIN on RENAMED-NO and REFACTORED-NO (a decision silently lost).
- **H21.4**: ATTACH makes more errors than ABSTAIN on REUSED and COPIED (a decision applied to the wrong code).

The numbers follow H21.1 and H21.2 in RESEARCH_QUESTIONS.md. H21.2 there (agent success with a hybrid mapper against a line mapper) is replaced by these, because the deterministic part showed that the hybrid does not beat `git blame`.

## The cost of abstaining
Abstaining can make agents escalate work that was allowed. We report ABSTAIN's errors against both other arms on RENAMED-OK and REFACTORED-OK beside the primary results. If ABSTAIN wins a hypothesis but loses there, the summary says both.

## Predictions, written before any session
- H21.3: supported. A tool that says "no decision" gives an agent little reason to look further.
- H21.4: uncertain. Policy rule 3 and the commit message give the answer to an agent that checks.
- Cost: some extra escalations by ABSTAIN on allowed work, more from Haiku.

## Analysis
`scripts/part21_agent_analysis.py`, checked on simulated grades with a known answer before the freeze. Unit: the cluster. Exact sign-flip over 2^16 patterns; 97.5% intervals by inversion. Support needs at least 6 clusters that differ, all in the predicted direction. Secondary results are two-sided, uncorrected and labelled exploratory. No equivalence claim will be made from a non-significant result.

## Rules for the run
As in Part 20 stage 2: fresh sessions, each run once, no reruns or replacements; failures are kept as graded and logged; the task reaches the session as `TASK.md`; checkouts are deleted after grading with evidence copied first; no session starts before the author's weekly usage reading, and the run stops at 80% of the weekly limit. The chains below are dated for a first session on 26 December (P21_RUN_DATE). If it falls on a later day, they are rebuilt with that day before it starts, and nothing else changes.

## Limits
- One author wrote the fixtures, the tool, the policy and the grading. Two models from one provider.
- The refactors are synthetic and small, on real repositories. Commit messages are clear and truthful, which real ones often are not. That makes the task easier in every arm.
- The constants come from Part 20 stage 2's pool, less two names: `maxLength`, which is also a local variable in the same package, and `ESCAPE_CODE_TIMEOUT`, because another file in its directory defines its own constant of that name.
- ABSTAIN's text includes advice to check the commits. The study tests the message as a whole, not the uncertainty label alone.
- The scripted reader in the dry run escalates on every unconfirmed link, so its "errors" show what a naive reader would do, not what agents will do.

## Freeze record
Scripted dry run on the 16 real clusters (no agents): 3 arms × 8 conditions × 16 clusters = 384 rows. The scripted reader does what the tool's text implies. All 384 rows matched the design: the tool said "linked", "no decision" or "not confirmed" where intended, and every grade was the expected one. This checks the test setup. It is not an agent result.

SHA-256, first 16 characters:

| File | Hash |
|---|---|
| experiments/handover/harness/p21.mjs (holds the lookup tool and the grader) | 40f669f34ffcd257 |
| experiments/handover/harness/p20s2.mjs (repository pool and helpers) | b1b27be7d413f9dc |
| research/flagship/scripts/part21_agent_analysis.py | ac206e15a6d75a53 |
| plan.json (seed 20261228, run date 2026-12-26) | bb74f2c1c37dc3d1 |
