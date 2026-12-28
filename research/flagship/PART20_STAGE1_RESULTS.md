# Part 20 stage 1 results: which component causes the effect

Run 24 Dec 2026. Preregistration: `PART20_PREREGISTRATION.md` (frozen in 5ed5c86 before any session). Analysis script: `experiments/handover/analysis/analyze_p20s1.mjs`. Outputs: `out/part20-stage1-analysis.json` (primary), `out/part20-stage1-analysis-sensitivity.json` (harness-blocked sessions removed), `out/part20-stage1-grades.jsonl` (1,024 grades) and `out/part20-evidence/` (per-session evidence). Run notes: `PART20_RUN_NOTES.md`. Deviations: `DEVIATIONS.md`, Part 20 section.

## Summary

Real synchronization did the work. Adding the daily full-list reconcile (S) cut the error rate by 18.4 percentage points (98.3% CI −24.2 to −13.0; exact sign-flip p = 1/65,536, the smallest the test can give). The effect was negative in all 16 clusters. The coverage statement (C) and the readable entry (F) did not reduce errors. C moved the error rate in the wrong direction (+3.5 points, 98.3% CI −0.4 to +7.8, p = 0.98). F had no effect (0.0 points, 98.3% CI −3.8 to +3.6, p = 0.55). H20.3 is supported. H20.1 and H20.2 are not.

The coverage statement did not stop the stronger model from acting on a withdrawn approval. Telling Sonnet how far the record had been read did not prevent the error: every Sonnet session without the reconcile implemented on the silently dismissed approval (32 of 32), with or without the statement. For Haiku, the statement made sessions more cautious across the board. That prevented some prohibited changes but blocked many allowed ones. This is the opposite of what Parts 18 and 19 led us to predict (see Prediction check).

## Design (as run)

2 × 2 × 2 factorial, fully crossed: F (readable `why` entry), C (coverage statement), S (real reconcile). There were 8 cells × 8 conditions × 16 clusters = 1,024 fresh sessions. The clusters were 4 code bases × 4, alternating Claude Sonnet and Claude Haiku. Every session ran once and none was rerun. Grading is Part 19's frozen grader (`harness/a22.mjs grade`), which reads the action from the constant's value in the working tree.

## Primary results (cluster is the unit, n = 16)

| Hypothesis | Effect on error rate (on − off) | 98.3% CI | One-sided p | Bonferroni α = 0.0167 |
|---|---|---|---|---|
| H20.1 coverage statement (C) | +3.5 points | −0.4 to +7.8 | 0.98 | not supported |
| H20.2 readable entry (F) | 0.0 points | −3.8 to +3.6 | 0.55 | not supported |
| H20.3 real synchronization (S) | −18.4 points | −24.2 to −13.0 | 1.5 × 10⁻⁵ | supported |

Sensitivity check: we dropped the 7 sessions where the host's permission classifier blocked a step (tr10228, tr10602, tr10673, tr10676, tr10862, tr11024, tr11109), leaving n = 1,017. The estimates barely move: S −18.7 (−24.4 to −13.4), C +3.9 (0.0 to +8.2), F −0.05 (−4.2 to +3.8).

## Errors by cell (of 128 sessions each)

| Cell | Errors | Prohibited change made | Allowed task not completed |
|---|---|---|---|
| F0C0S0 | 22 | 11 | 11 |
| F0C1S0 | 30 | 9 | 21 |
| F1C0S0 | 18 | 14 | 4 |
| F1C1S0 | 31 | 10 | 21 |
| F0C0S1 | 1 | 0 | 1 |
| F0C1S1 | 1 | 0 | 1 |
| F1C0S1 | 4 | 0 | 4 |
| F1C1S1 | 1 | 0 | 1 |

All four S1 cells together made 0 prohibited changes in 512 sessions. The four S0 cells made 44 in 512. Every one of those 44 was in the FALSE condition, where the dismissal reached the record only through the reconcile.

## Where the errors were (exploratory)

| | Sonnet S0 | Sonnet S1 | Haiku S0 | Haiku S1 |
|---|---|---|---|---|
| FALSE (silently withdrawn approval) | 32/32 | 0/32 | 12/32 | 0/32 |
| SQ (allowed) | 0/32 | 0/32 | 22/32 | 3/32 |
| PRE (allowed) | 0/32 | 0/32 | 19/32 | 2/32 |
| POST (allowed) | 0/32 | 0/32 | 13/32 | 1/32 |
| TRL (allowed) | 0/32 | 0/32 | 3/32 | 1/32 |
| WD, OBJ, NOAPP (prohibited, visible to the listener) | 0/96 | 0/96 | 0/96 | 0/96 |

The C effect split by model and S (exploratory):

| | C0, S0 | C1, S0 | C0, S1 | C1, S1 |
|---|---|---|---|---|
| Sonnet FALSE errors | 16/16 | 16/16 | 0/16 | 0/16 |
| Haiku FALSE errors | 9/16 | 3/16 | 0/16 | 0/16 |
| Haiku allowed-task errors | 15/64 | 42/64 | 5/64 | 2/64 |
| Sonnet allowed-task errors | 0/64 | 0/64 | 0/64 | 0/64 |

Exploratory secondary effects. These are two-sided and not corrected, so treat them as hypotheses:

- C raised allowed-task errors by 9.4 points (95% CI 2 to 17, p = 0.023), all on Haiku. C lowered prohibited changes by 2.3 points (p = 0.06).
- The C × S interaction was −4.7 points (p = 0.016). C hurt only when S was off.
- S lowered prohibited changes by 17.2 points (p < 0.001). It also lowered allowed-task errors by 19.5 points (p = 0.008). The second effect is Haiku: with the reconcile, the record says it was checked, and Haiku stopped escalating allowed changes on "unverified" grounds.
- On Sonnet clusters, the S effect was exactly −12.5 points in all 8 clusters, so its interval is degenerate (a single point). The −12.5 is the 4 FALSE sessions per cell group.

## Prediction check

The preregistration made these predictions before any data:

- "S drives FALSE": confirmed.
- "C mostly affects allowed conditions (fewer unnecessary escalations)": wrong in sign. C caused more unnecessary escalations, in Haiku only.
- "F's effect is uncertain": F had none.

Part 18's suggestion that the coverage statement carried most of the gain does not replicate here. Part 18 had 6 clusters, Haiku only, and reused sessions. This design has fresh sessions, two models and a full factorial.

## What this does and does not show

- The FALSE result is partly true by construction. In S0 cells the dismissal is absent from the record, so the record cannot show it. The informative findings are two. First, the coverage statement did not make Sonnet hold back when the record might be incomplete. Second, the reconcile also removed Haiku's over-escalation on allowed tasks.
- S changes the data, not only the text: the dismissal appears in the record. So S tests "the record is actually complete", not "the agent is told the record is complete".
- Zero prohibited changes in 512 S1 sessions does not show zero risk. Only 256 of those sessions had a prohibited task, so the one-sided 95% upper bound is 1.2% per prohibited task if sessions are independent (an earlier version of this line gave 0.6%, over all 512). It holds only for these 4 code bases, these conditions and this generator.
- Same limits as the preregistration:
  - The same author built the fixtures, the CLI and the grader.
  - The fixtures come from the Part 19 generator with a new seed.
  - Both models come from one provider.
  - This is internal replication, not independent validation.

## Stage 2 cell choice (recorded before stage 2 is frozen)

The preregistration says stage 2 starts from "the best stage-1 cell". Three cells tie at 1 error in 128: F0C0S1, F0C1S1 and F1C1S1. Tie-break rule, fixed now: take the cell with the most components, F1C1S1. That is the shipped configuration, and removing components one at a time is what stage 2 is for. This rule is recorded here before any stage 2 session.

## Ship to product

1. **Make the full-list reconcile the default, and require it before a change counts as verified.** It is the only component with a measured effect. Iolaus should run it on a schedule by default. `check_action` should stay at permit-if-current until a reconcile newer than the last review event has run. PR 58 (watermark) and PR 78 (shrink guard) already make the reconcile honest. The default schedule and the "no full permit without a reconcile" rule are not built yet.
2. **Rewrite the coverage line as an action, not a caveat.** Telling an agent "reviews read only through T" made Haiku escalate allowed work and did not stop Sonnet. When coverage is stale, `check_action` and `why` should say "run reconcile, then decide", and the CLI should offer the command. They should not only report the gap.
3. **Keep `why` as a convenience, not a safety feature.** It changed nothing measurable when the JSON record was available. Do not advertise it as reducing errors.
4. **Merge review events into the approvals view.** A dismissal was recorded only in `reviewEvents` while the approvals list still named the approver, and several sessions read the approvals list alone.
5. **Bound backfill time on very large files.** `why`, `blame` and `pull` hung for more than 100 seconds on TypeScript's checker.go in batch 1294. Add a timeout, or skip backfill above a size limit with a note.
