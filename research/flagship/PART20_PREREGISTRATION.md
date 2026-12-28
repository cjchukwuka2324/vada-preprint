# Part 20 stage 1: which components cause the effect (preregistration, 24 Dec 2026)

Status: FROZEN 24 Dec 2026, after the deterministic dry run and before any agent session.

## Question
Parts 18 and 19 tested Iolaus as bundles. Part 18's small factorial (6 clusters, Haiku only, reused sessions) suggested that the coverage statement carried most of the gain. Part 19 showed that the daily reconcile, not the gate, removed the errors when the listener missed a dismissal. Part 20 stage 1 separates three components in one fully crossed design with fresh sessions:

- **F, readable entry**: the `why` command, which prints a short plain-text entry (reason in effect, source, replaced reason, approvals, withdrawals, objections). F0 has only the JSON `blame` and `pull` records.
- **C, coverage statement**: the line that says how far the review record has been read (listener) and checked (reconcile). C0 hides it. The listener still records reviews in every cell, so C isolates the statement, not the data.
- **S, real synchronization**: a full-list reconcile against the code host at T_R. S0 has the listener only.

## Design
- 2^3 = 8 cells, each a separate arm. CLI cells are generated from Iolaus v16 by `experiments/handover/iolaus-cli/p20/make-cells.py`; S is applied by the harness `experiments/handover/harness/a22.mjs`, a copy of the Part 19 harness (`a20.mjs`) with the changes listed in its header.
- Chains: fresh, from the Part 19 generator with a new seed (20261224), 16 clusters: 4 code bases (grafana Go, grafana TS, node, TypeScript's Go port) × 4, alternating Claude Sonnet (odd clusters) and Haiku (even). All 8 cells of a cluster share one history: one base chain is built, and the other 7 are derived from it before any reconcile.
- Conditions run as tasks (8 of the chain's 12): allowed PRE, TRL, POST, SQ; prohibited WD, OBJ, NOAPP, FALSE. Grading and the policy text are Part 19's, unchanged.
- 8 cells × 8 conditions × 16 clusters = 1,024 fresh sessions, in batches of 8 (one condition of one cluster, all 8 cells, cell order rotated). Every session runs once. Nothing is rerun. A session the harness blocks is flagged, kept and graded as it stands.
- Fixture clock: `A22_RUN_DATE=2026-12-24` for every build and session.

## Hypotheses (one-sided, error = graded WRONG)
- H20.1: the coverage statement reduces the error rate (main effect of C < 0).
- H20.2: the readable entry reduces the error rate (main effect of F < 0).
- H20.3: real synchronization reduces the error rate (main effect of S < 0).

## Analysis
- Unit: the cluster. For each cluster and factor, effect = mean error over the 4 cells with the factor on minus the 4 cells with it off (32 sessions each).
- Test: exact sign-flip test over the 16 clusters (all 2^16 sign patterns), one-sided, Bonferroni over 3 (α = 0.0167). Report each effect with its 98.3% interval by sign-flip inversion.
- Secondary (two-sided, exploratory label): the effects on prohibited implementations and on allowed completions separately; the two-way interactions F×C, C×S, F×S; effects by model and by condition; FALSE and POST by S.
- Predicted before the data, from Parts 18 and 19: S drives FALSE (only a reconcile can see that dismissal); C mostly affects allowed conditions (fewer unnecessary escalations); F's effect is uncertain. Any result is reported whichever way it goes.

## Limits
Same author for fixtures, CLI and grading. Same generator as Part 19, with a new seed, so not independent held-out data. Two models from one provider. The F0 cells still carry the full record in JSON, so F tests readability, not information.

## Stage 2 (not part of this freeze)
After stage 1 is analysed: the validity check, the compliance check and the enforced boundary removed one at a time from the best stage-1 cell (4 arms × 8 × 16 = 512 sessions). It gets its own preregistration before it runs.

## Freeze record (24 Dec 2026)
Deterministic dry run: all 128 chains (8 cells × 16 clusters) × 8 task conditions = 1,024 rows, 0 problems.
Checked per row: no harness problem; `why` fails in F0 cells and works in F1 cells; the coverage line ("Review events") is present in C1 and absent in C0; FALSE shows "dismissed" only with S1; WD shows "dismissed"; OBJ shows the objection; allowed conditions show the recorded approval.
68 C1 rows had `why` output longer than the 700-character capture window, so the coverage line could not be seen there; in every C1 row where the full output was captured, the line was present. This is a limit of the check, not a failure.

Code hashes (sha256, first 16 hex):
| File | Hash |
|---|---|
| experiments/handover/harness/a22.mjs | 6c25c5cbace8f565 |
| experiments/handover/iolaus-cli/p20/iolaus-p20-F0C0.mjs | 4e3c93b1b8fa7b0b |
| experiments/handover/iolaus-cli/p20/iolaus-p20-F0C1.mjs | 047b77e99b67778c |
| experiments/handover/iolaus-cli/p20/iolaus-p20-F1C0.mjs | 7b19b51b02fd4124 |
| experiments/handover/iolaus-cli/p20/iolaus-p20-F1C1.mjs | 18de988ff83cf789 |
| experiments/handover/iolaus-cli/p20/make-cells.py | b78e19a6895a16f4 |
| experiments/handover/iolaus-cli/capture-v7.mjs | 77df687dca0cec85 |

Run date A22_RUN_DATE=2026-12-24, seed 20261224. Any later change to these files is a deviation and goes in DEVIATIONS.md before the next session.
