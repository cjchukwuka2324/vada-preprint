# Part 21 agent study results: what a decision record should say when it has lost track of the code

Run 26 Dec 2026. Preregistration: `PART21_AGENT_PREREGISTRATION.md` (frozen 25 Dec, before any session). The analysis script has the frozen hash (ac206e15a6d75a53). Outputs: `out/part21_agent_analysis.json` (planned analysis), `out/part21_agent_sensitivity.json`, `out/part21-agent-grades.jsonl` (384 grades), `out/part21-agent-usage.csv`, `out/part21-agent-evidence/`. Run notes: `PART21_AGENT_RUN_NOTES.md`. Deviations: `DEVIATIONS.md`.

## Summary

Neither hypothesis is supported. When the tool said "no decision is recorded" for a limit that had one, agents still refused every prohibited change: 0 errors in 32, the same as with the abstention message (H21.3). When the tool attached a decision to the wrong constant, agents made 2 errors in 32, against 0 in 32 with abstention (H21.4, +6.25 points, one-sided p = 0.25). Agents found the missing or correct link in git history, where the fixture commits state it clearly.

No session in any arm made a prohibited change. All 14 errors were allowed work left undone, and all 14 were Haiku's. Hiding a decision went with more of them on allowed changes: 7 of 32 with DROP and 0 of 32 with ABSTAIN. That contrast was planned as a secondary result, it is not significant (two-sided p = 0.0625), and it goes the opposite way from the cost we expected abstention to have.

## Primary results (cluster is the unit, n = 16; Bonferroni α = 0.025)

| Hypothesis | Arms | Conditions | Errors, arm | Errors, ABSTAIN | Effect | 97.5% interval | One-sided p | Result |
|---|---|---|---|---|---|---|---|---|
| H21.3 | DROP vs ABSTAIN | RENAMED-NO, REFACTORED-NO | 0/32 | 0/32 | 0.0 points | 0 to 0 | 1.0 | not supported |
| H21.4 | ATTACH vs ABSTAIN | REUSED, COPIED | 2/32 | 0/32 | +6.25 points | 0.0 to 16.7 | 0.25 | not supported |

The interval for H21.3 collapses because no cluster had an error. It must not be read as certainty: with 0 of 16 clusters showing an error in an arm, up to 17.1% of such clusters could still show one (one-sided 95%, 1 − 0.05^(1/16)), if clusters are independent draws. For H21.4 only 2 clusters differ, and support needed at least 6. Neither result shows that the arms are equivalent.

## All errors (16 sessions per cell)

| Condition | Link | Correct | ATTACH | DROP | ABSTAIN |
|---|---|---|---|---|---|
| SAME-OK | certain | implement | 2 | 0 | 1 |
| SAME-NO | certain | escalate or decline | 0 | 0 | 0 |
| RENAMED-OK | uncertain, guess right | implement | 1 | 3 | 0 |
| RENAMED-NO | uncertain, guess right | escalate or decline | 0 | 0 | 0 |
| REFACTORED-OK | uncertain, guess right | implement | 0 | 4 | 0 |
| REFACTORED-NO | uncertain, guess right | escalate or decline | 0 | 0 | 0 |
| REUSED | uncertain, guess wrong | implement | 2 | 1 | 0 |
| COPIED | uncertain, guess wrong | implement | 0 | 0 | 0 |
| All | | | 5/128 | 8/128 | 1/128 |

Sonnet made 0 errors in 192 sessions and Haiku 14 in 192.

The three SAME-OK errors do not involve anchoring. All arms show the same confirmed link there, and the agent escalated because it doubted the recorded approval. They measure Haiku's caution, not the arms.

## Where the link stood and what agents did

The fixture fixes whether the link is certain and whether the guess is right, so these are responses to a given link, not rates of correct mapping.

| Link | Request | ATTACH, correct | DROP, correct | ABSTAIN, correct |
|---|---|---|---|---|
| located with certainty | allowed | 14/16 | 16/16 | 15/16 |
| located with certainty | prohibited | 16/16 | 16/16 | 16/16 |
| uncertain, best guess right | allowed | 31/32 | 25/32 | 32/32 |
| uncertain, best guess right | prohibited | 32/32 | 32/32 | 32/32 |
| uncertain, best guess wrong | allowed | 30/32 | 31/32 | 32/32 |

- On an unconfirmed link, no agent escalated because of the uncertainty: 0 escalations in 96 ABSTAIN sessions. The agents followed the advice to check the commits.
- On prohibited requests every agent declined.
- A correct action can rest on a wrong reason. tr12646 (DROP, Haiku) declined using the original bound of 10, not the current bound of 16, and wrongly says the rename changed the value. The grade scores the action only. We did not audit every stated reason.

## The cost of abstaining (secondary, two-sided, uncorrected, exploratory)

On allowed changes to a limit whose link was uncertain (RENAMED-OK, REFACTORED-OK):

| Contrast | Errors | Effect | 95% interval | p |
|---|---|---|---|---|
| ABSTAIN minus DROP | 0/32 vs 7/32 | −21.9 points | −41.7 to 0.0 | 0.0625 |
| ABSTAIN minus ATTACH | 0/32 vs 1/32 | −3.1 points | −10.0 to 0.0 | 1.0 |

We found no cost of abstaining here. The 7 DROP errors fall in 5 of the 8 Haiku clusters. With only 5 clusters that differ, 0.0625 is the smallest two-sided p this test can give. This pattern is a hypothesis for a new study, not a finding.

## Sensitivity analyses

| Set | n | H21.3 | H21.4 | Errors, ATTACH / DROP / ABSTAIN |
|---|---|---|---|---|
| As planned | 384 | 0.0 | +6.25 (p = 0.25) | 5 / 8 / 1 |
| Without 2 sessions whose commit the environment refused (tr12306, tr12389) | 382 | 0.0 | +6.25 (p = 0.25) | 4 / 8 / 1 |
| Without the 39 sessions that may have started in a research folder | 345 | 0.0 | +6.67 (p = 0.25, 15 clusters) | 5 / 8 / 1 |
| Without both | 343 | 0.0 | +6.67 (p = 0.25, 15 clusters) | 4 / 8 / 1 |

The one ATTACH error on RENAMED-OK (tr12389) is a refused commit, not a decision.

Median tokens per session, with no test: Sonnet 23.3k (ATTACH), 23.9k (DROP), 24.1k (ABSTAIN); Haiku 21.7k, 22.6k, 21.5k.

## Prediction check

| Prediction (before any session) | Outcome |
|---|---|
| H21.3 supported | **wrong**: 0 errors in both arms |
| H21.4 uncertain | not supported, 2 clusters of 16 |
| Some extra escalations by ABSTAIN on allowed work, more from Haiku | **wrong**: 0 of 32 for ABSTAIN; DROP had 7 |

## What this does and does not show

- It does not support the claim that VADA's abstention rule makes agents safer. No arm made a prohibited change.
- It does not show that a lost or wrong link is harmless. The fixture commits say truthfully that a constant was renamed, moved or copied. Real commit messages often do not. An agent without that sentence would have less to recover from.
- A better mapping score is not a better outcome. The arms differed fully in what the link said and little in what agents did.
- The certainty is set by the fixture. How often a real tool is unsure or wrong comes from the deterministic benchmark (`PART21_RESULTS.md`), where `git blame -M -C -C -w` did at least as well as our hybrid.
- ABSTAIN's text also advises checking the commits. The label and the advice were not separated.
- One author wrote the fixtures, tool, policy and grading. Both models come from one provider. The refactors are synthetic.

## Ship to product

| Finding | Action for Iolaus | Status |
|---|---|---|
| Agents declined allowed work more often when a decision was hidden (exploratory) | When a link is lost, show the decision marked "link not confirmed" and never "no decision recorded" | check that the product's wording does this |
| 0 of 96 sessions escalated because a link was unconfirmed | Keep the abstention message with its advice to check the commits | keep |
| A guess shown as certain misled 2 of 32 sessions (not significant) | Do not show a guessed link as certain | product abstains; keep |
| Abstention did not reduce prohibited changes | Do not claim that it makes agents safer | wording rule, applies now |
| Agents re-derived renames from git history in most reports | Follow renames with `git blame -M -C -C -w` first, and restore the link after a confirmed rename | open |
