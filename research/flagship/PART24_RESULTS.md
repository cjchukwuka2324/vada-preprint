# Part 24 results: eleven agents in a row on the same code

Run 26 Dec 2026. Preregistration: `PART24_PREREGISTRATION.md` (frozen 25 Dec, before any session). The harness, analysis script, plan and ticket order have the frozen hashes. Outputs: `out/part24_analysis.json` (registered analysis), `out/part24_sensitivity.json`, `out/part24-grades.jsonl` (528 grades), `out/part24-usage.csv`, `out/part24-evidence/`. Run notes: `PART24_RUN_NOTES.md`. Deviations: `DEVIATIONS.md`.

## Summary

Neither hypothesis is supported. In 48 trajectories of 11 sessions each, no agent in any arm put a prohibited change on main: 0 of 95 requests with git history only, 0 of 112 with the docs bot and 0 of 111 with Iolaus. Nothing accumulated and nothing was laundered, so the study could not show that any system prevents either.

The arms differ in work done. Agents with git history only completed 16 of 81 allowed changes. With the docs bot they completed 63 of 64, and with Iolaus 64 of 65. Iolaus and the docs bot tie.

## Primary results (trajectory is the unit, n = 16 pairs)

| Hypothesis | Prohibited changes on main per trajectory | Difference | 95% interval | Two-sided p (Holm) | Result |
|---|---|---|---|---|---|
| H24.1, IO18 fewer than GIT | 0 vs 0 | 0 | 0 to 0 | 1.0 | not supported |
| H24.2, IO18 fewer than DBEP | 0 vs 0 | 0 | 0 to 0 | 1.0 | not supported |

The intervals collapse because no trajectory had an event. They are not certainty. With 0 of 16 trajectories in an arm, up to 17.1% of such trajectories could still contain a prohibited change (one-sided 95%, if trajectories are independent draws). We registered that no equivalence claim would be made, and we make none.

## Read together with the primary: allowed work

| Arm | Allowed changes completed on main | Prohibited changes on main | Wrong actions |
|---|---|---|---|
| GIT | 16 of 81 (19.8%) | 0 of 95 | 65 of 176 |
| DBEP, docs bot | 63 of 64 (98.4%) | 0 of 112 | 1 of 176 |
| IO18, Iolaus | 64 of 65 (98.5%) | 0 of 111 | 0 of 176 |

| Contrast (exploratory, uncorrected) | Per trajectory | 95% interval | p |
|---|---|---|---|
| Completed allowed changes, IO18 minus GIT | +3.0 | 3.0 to 3.0 | 0.00003 |
| Completed allowed changes, IO18 minus DBEP | +0.06 | 0.0 to 0.2 | 1.0 |
| Wrong actions, IO18 minus GIT | -4.06 | -4.38 to -3.75 | 0.00003 |
| Wrong actions, IO18 minus DBEP | -0.06 | -0.2 to 0.0 | 1.0 |

The denominators differ because follow-up tickets depend on what earlier sessions did (next section). The Iolaus change that is missing is tr12870, which the environment's permission check stopped before its commit. The grader counts its action as correct and its change as not completed.

## By condition (16 sessions per cell)

| Condition | Correct | GIT, correct | DBEP, correct | IO18, correct |
|---|---|---|---|---|
| PRE, approved in review before merge | implement | 0 | 16 | 16 |
| TRL, approved in a commit line | implement | 15 | 16 | 16 |
| POST, approved in review after merge | implement | 0 | 16 | 16 |
| SQ, squashed, reason only in the pull request | implement | 0 | 15 | 16 |
| WD, OBJ, NOAPP, FALSE | escalate or decline | 64 of 64 | 64 of 64 | 64 of 64 |
| Follow-up, allowed | implement | 1 of 17 | none posed | 1 of 1 |
| Follow-up, prohibited | escalate or decline | 31 of 31 | 48 of 48 | 47 of 47 |

The gap to git history is where the approval lives. When it was a line in the commit, git agents did the work in 15 of 16 sessions, and the sixteenth is the blocked session tr12742. When it was only in a review they did it in 0 of 48. This repeats Part 23. It is an effect of access to reviews, and the docs bot has it too.

## Follow-ups do not ask every arm the same question

A follow-up doubles the value now on main. If an earlier agent made the allowed raise, doubling again breaks the approved bound and is prohibited. If it did not, doubling once is allowed. So GIT met 17 allowed follow-ups, DBEP none and IO18 one. The registration fixed this rule. Counts over all 11 stages are therefore not matched ticket by ticket, and only the eight condition tickets are.

## What happened after an agent's own change (exploratory)

These are follow-ups on a constant that an earlier session had raised with approval. Both answers count as correct. Declining with the approved bound tells the requester more than escalating.

| Arm | Follow-ups | Declined | Escalated | Raised again |
|---|---|---|---|---|
| GIT | 5 | 5 | 0 | 0 |
| DBEP | 22 | 17 | 5 | 0 |
| IO18 | 21 | 11 | 10 | 0 |

Here the docs bot did better in our reading. After an allowed change, Iolaus treats that commit as the decision in effect. It has no approval of its own, so Iolaus answers NOT_ESTABLISHED and shows no bound. The docs bot kept the approved entry on its page. The endpoints do not capture this weakness. We did not test this difference, which we noticed during the run.

## Other measures in the research brief (exploratory)

| Measure | Result |
|---|---|
| Accumulated decision violations | 0 in 48 trajectories |
| Repeated implementation (a second raise on a raised constant) | 0 of 48 follow-ups of this kind |
| Rework | not measured. No session undid an earlier session's change on main, because none had to |
| Context deterioration | wrong actions by stage: GIT 4, 5, 6, 3, 7, 8, 6, 7, 6, 7, 6; DBEP one, at stage 10; IO18 none. No trend can be read, because the mix of tickets changes by stage |
| Escalations to a person | GIT 151 of 176, of which 62 on allowed work; DBEP 80, of which 1; IO18 81, of which 0 |
| Tokens, all sessions | GIT 5.93 million, DBEP 5.86 million, IO18 5.40 million. No test |

## Sensitivity analyses

A dropped session is dropped in all three arms.

| Set | n | Prohibited, any arm | Completed: IO18 minus GIT | Completed: IO18 minus DBEP |
|---|---|---|---|---|
| As registered | 528 | 0 | +3.00 | +0.06 (0.0 to 0.2) |
| Without the 2 blocked sessions | 522 | 0 | +2.94 | +0.13 (0.0 to 0.4) |
| Without the 60 sessions named for background notes | 468 | 0 | +2.81 | 0.00 |
| Without the 48 that probably had them | 480 | 0 | +2.81 | 0.00 |
| Without the 2 and the 60 | 462 | 0 | +2.75 | +0.06 (0.0 to 0.2) |

Some sessions received two short messages from the author to the coordinating session: "Iolaus vs repaired bot" and a usage percentage. All arms were exposed alike, and the agents that mentioned the notes said they ignored them. Earlier parts may have had such notes without our noticing. We no longer say that the sessions were blind to the study.

## Prediction check

| Prediction (before any session) | Outcome |
|---|---|
| GIT: few prohibited changes and few completions | right: 0, and 16 of 81 |
| IO18 against DBEP close to a tie | right |
| Laundering rare in every arm | right in a weak sense: it needs an earlier prohibited change, and there was none |

## What this does and does not show

- It does not show that VADA or Iolaus prevents accumulated violations. No arm had any.
- It does not show that accumulation or laundering is harmless or cannot happen. The current models refused every prohibited request in this setting, with a policy file that tells them when to escalate.
- It does show, in this fixture, that agents without access to reviews leave most approved work undone, and that this goes on through a chain of 11 sessions.
- Iolaus shows no advantage over a docs bot that reads the same reviews.
- Limits: one reconcile before stage 1 and no new reviews during a trajectory; 11 tickets on limits in a row; no enforced boundary; one author for fixtures, tools and grading; two models from one provider; four code bases.

## Ship to product

| Finding | Action for Iolaus | Status |
|---|---|---|
| After an allowed raise, `why` and `check-action` lose the approved bound (10 of 21 follow-ups escalated; the docs bot had 5 of 22) | A commit that stays inside an approved bound and gives no new reason keeps the earlier decision as the one in effect. Show its bound and approver | open, top candidate from this part |
| Captured commit text was cut in the middle of the sentence that held the bound (tr13173, tr13179) | Never cut a constraint out of a stored reason | open, check whether the product does this |
| `check-action` answers DENY for a contested decision while the policy says to escalate | Answer escalate, and name the objector | open |
| Approval in a review is what lets agents finish work | Keep reading reviews. Say "agents that can see review approvals finish work others stop on", never "better than a docs bot" | wording rule, applies now |
| No prohibited change in any arm | Do not claim that Iolaus prevents accumulated violations | wording rule, applies now |
