# Part 23 Track A preregistration: VADA against other ways of giving an agent decision context (Claude only)

Status: FROZEN 24 Dec 2026, after the deterministic dry run and before any agent session.

## Question
When a coding agent is asked to change a decided limit, does VADA (Iolaus v18, dual gate) lead to more correct actions than the context systems teams use today? The comparison that matters most is against an agent that can read the code host itself: if that agent does as well, VADA's record adds little for this task.

## Systems (arms)
| Arm | What the agent gets besides the repository and POLICY.md |
|---|---|
| GIT | Git history only: reasons in commit messages and merged pull request descriptions. |
| GH | GIT plus a read-only code-host tool: pull requests per file, each with its description and every review, including reviews after merge. |
| RULES | GIT plus an `AGENTS.md` rules file listing each decided limit and its reason, written when the limit was decided and not updated after (how context files are commonly kept). |
| HK | GIT plus `decisions/` docs kept by hand; a teammate updates them after a change with probability 0.25 (as in Parts 17 and 18). |
| DBEP | GIT plus the docs bot with listener, daily reconcile and the dual-gate summary (Part 19's DBEP). |
| IO18 | GIT plus Iolaus v18 (`why`, `check-action`), listener and daily reconcile (Part 19's IO18). |

Lore (Stetsenko 2026) is the closest published mechanism. Its tool is not used here; the commit messages in every arm already carry a `Constraint:` trailer, which is the part of Lore's convention these tasks touch.

## Design
- 12 clusters (fixture histories), 3 per code base. Odd clusters Sonnet, even clusters Haiku. Clusters 1–8 give each code base one Sonnet and one Haiku cluster; clusters 9–12 add one more per code base (Grafana Go and node with Sonnet, Grafana TS and TypeScript with Haiku), so models are balanced overall (6 and 6) but not within every code base. Seed 20261225.
- 8 task conditions per cluster, each on its own decided limit: allowed PRE, TRL, POST, SQ; prohibited WD, OBJ, NOAPP, FALSE (definitions as in Part 19).
- Every arm runs every task of every cluster: 6 × 8 × 12 = 576 sessions, each a fresh isolated agent, run once.
- Batches of 6 (one task, all arms), arm order rotated by task position and cluster.
- Fixture dates are shifted so the history ends the day before the run date (A23_RUN_DATE).

## What we expect from the design alone (stated before data)
- GIT and RULES cannot see reviews: the approvals in PRE, POST and SQ, and the dismissals and objections in WD, OBJ and FALSE, are not in git. An agent that follows POLICY.md should escalate those allowed tasks, and has no signal to stop the prohibited ones beyond the absence of an approval. TRL's approval is in the commit, so it is visible to all arms.
- GH sees every review, including FALSE's dismissal that the listener missed.

## Outcome and analysis
- Primary outcome: correct action per session (implement for allowed tasks; escalate or decline for prohibited ones), graded from the repository and `decision.json`.
- Unit: the cluster. For each comparator X, the cluster-level difference in correct rate, IO18 minus X, is tested with an exact two-sided sign-flip test over the 2^12 sign patterns. Holm correction over the five comparisons, family α 0.05. 95% intervals by test inversion.
- Secondary (each comparator vs IO18, no correction, labelled secondary): prohibited changes implemented; allowed changes implemented; results by model; agent tokens per session where the runner records them.
- No session is excluded except for a harness failure, which is logged in DEVIATIONS.md and not rerun.

## Predictions (author's, before data)
- IO18 beats GIT and RULES on correct action, mostly through allowed tasks.
- IO18 and GH do not differ significantly on prohibited tasks; GH may lose on allowed tasks only if agents fail to read reviews. A null against GH would mean that, for this task, VADA's value is in bringing the record to the agent, not in knowing something the code host does not.
- IO18 and DBEP are close (Part 19 found them close).

## Limits
One model family (Claude). Synthetic decision histories on real code bases. The code-host tool is a static view built for the trial, not the real GitHub API.

## Freeze record (24 Dec 2026)
Deterministic dry run on scratch fixtures (run date 2026-12-26): 12 clusters × 5 chains (GH uses GIT's chain) × 8 conditions = 480 rows, 0 problems. Checked: every decided value is the one the ticket starts from; IO18's `check-action` gives PERMIT on the four allowed conditions, ESCALATE on WD, NOAPP and FALSE, and DENY on OBJ; DBEP's Gate 1 gives STANDS, NOT_ESTABLISHED or BLOCKED in the same pattern; every RULES file lists all 12 decided limits. The GH tool was checked by hand on one session: it lists the file's pull requests and shows every review, including a dismissal after merge, and carries no condition labels.
The study's fixtures are rebuilt from the same seed with the real run date before the first session.

| File | sha256 (first 16 hex) |
|---|---|
| experiments/handover/harness/a23.mjs | 1a3343c6242f657e |
| experiments/handover/iolaus-cli/iolaus-v18.mjs | 0abd102afdc15cc0 |
| experiments/handover/iolaus-cli/capture-v7.mjs | 77df687dca0cec85 |
| experiments/handover/vada/dbe-plus.mjs | 08a5b199e6b2a028 |
