# External validation protocol (Phase H)

Status: plan. Nothing here has started. No outside person has been contacted, and nobody will be without the author's approval.

## What counts as external
Every study so far was built, run and graded by one team. New repositories chosen by us, a second script written by us and a rerun by us are all internal. A result is external only if someone with no stake in Iolaus controlled the part being tested. We report each stage by the part that was independent, never as "independently validated" in general.

## The stages

| Stage | Question | Who controls it | Our part | Needs first |
|---|---|---|---|---|
| 1. Reproduction | Do the printed numbers follow from the archive? | an outside reader | send the release package, answer questions in a public log | release approval |
| 2. Benchmark check | Are the DecisionBench labels right, and do scores repeat? | an outside labeller | send the specification without our labels | release approval |
| 3. New fixtures, same systems | Do the effects hold on tasks we did not write? | an outside custodian | freeze the systems and hand them over | an agreement with the custodian |
| 4. Outside grading | Do people agree with our script on what each session did? | two outside graders | supply diffs and decision files with arm names removed | stage 1 or 3 data |
| 5. Other models | Do the effects hold for other model families? | whoever has access | supply a harness that takes any shell agent | model access and budget |
| 6. Other hosts | Does a full review read behave as assumed on GitHub, GitLab and Gerrit? | us, checked by an outside engineer | test each assumption C1 to C8 on test projects | accounts and permission |
| 7. Real history | How often does authority change after a merge, and how long do records stay unread? | independently chosen repositories | publish the query before running it | repository choice by the outside party |
| 8. Real teams | Does any of this help people at work? | consenting teams, with an outside analyst | supply the tool | ethics review, consent, contracts |

Stages 1 and 2 need no agent sessions and come first. Stages 3 to 5 need a new budget. Stage 8 comes last.

## Stage 3 in detail
1. We publish hashes of every system, comparator and prompt. No changes after that.
2. The custodian writes repositories, policies, histories, tasks, correct answers and grading rules, and publishes a hash of the sealed bundle.
3. The custodian picks repositories by a rule written down first (for example, the first 20 that meet size, activity and review criteria). We do not see the list.
4. Conditions are drawn from what the custodian finds in real histories. They are not chosen to need VADA.
5. The registered primary comparisons are: a complete record against a partial one; a check at the merge against advice; and Iolaus against an agent that reads the code host directly. For the third, the custodian sets an equivalence margin in advance.
6. The maintainers of each comparator, or experienced users, review its setup before the run.
7. The custodian runs the sessions, grades them and opens the bundle. We receive the data at the same time as the public.

**What would count against us.** The effect of a complete record is absent or reversed; the boundary lets through withdrawals that it could see; or Iolaus is worse than direct reading by more than the margin. Each would be published in the revised paper's abstract.

## Stage 4 in detail
Two graders who do not know the arms label a random sample of at least 200 sessions, stratified by study and by our grade. They mark each one implemented, declined, escalated or unclear. We report raw agreement and Cohen's kappa between the graders and with our script. Disagreements are listed one by one. Script errors found this way are corrected for all sessions, with old and new results side by side.

## Stage 7 in detail
The unit is a merged pull request with at least one approval. We record the time from merge to each later review event, dismissals, reopened approvals, and changes to code-owner files. This estimates the first two factors of the risk equation. Only public metadata is used. Names are replaced before analysis, and no person or team is ranked. The code host's terms are checked first.

## Stage 8 in detail
- **Design.** Teams alternate between their usual practice and the tool in periods of at least two weeks, in random order.
- **Measures, from logs.** Time to merge, review rounds, reverted changes, agent escalations, and changes merged against a standing objection. Modelled savings are reported apart from observed ones.
- **Consent.** Every participant consents and can leave without giving a reason. A manager cannot consent for a team member.
- **Data.** Code stays in the team's systems. Only counts, times and coded reasons leave, under a retention limit agreed in writing.
- **Review.** An ethics board, or an equivalent independent reviewer, approves the protocol before anyone is invited.
- **Permission.** The owner of each repository agrees in writing.
- **Safety.** The boundary starts in report-only mode. It blocks merges only if the team asks for that.

## Security review
An outside tester gets the source and tries at least: forged identities, instructions hidden in repository text, edits to the policy file, replayed or altered witnesses, a bypass of the boundary, and withdrawals timed inside the merge.

## Reporting
- Each stage gets its own preregistration by whoever controls it.
- All findings go into the revised paper and into the claim ledger under `validation_status`, including contrary ones.
- We name the independent party only with their consent, and state any payment.
- Until a stage is complete, the paper says "planned".

## Ship to product
Nothing yet. If stage 6 finds a host that breaks an assumption, the product must stop claiming a complete record on that host.
