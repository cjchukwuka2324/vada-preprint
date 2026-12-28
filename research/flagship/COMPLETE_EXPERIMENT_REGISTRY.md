# Complete experiment registry

Status: 26 December 2026. Covers every part up to Part 25.

This registry lists every experiment of the program, in order, with the result that its own protocol asked for. It includes the parts that went against Iolaus. A result that was not supported is written as "not supported". That never means that two systems were shown to be equal.

## How to read it

- **Sessions** are fresh agent sessions, counted from the trial records (`meta.json`). A session is counted once, in the part that ran it.
- **Kind**: *confirmatory* means that hypotheses and analysis were written before the data. *Exploratory* means that they were not, or that the comparison was not concurrent. *Deterministic* means that no agent took part.
- **Lower is better** for every count of violations, errors or prohibited changes.
- Everything was run by the author's own setup, on simulated decision histories in copies of real repositories. None of it is independent replication.
- Early parts (1 to 18) were registered in the repository, not with an outside registry.

## Accounting

| Item | Count |
|---|---:|
| Trial ids issued up to the end of Part 25 (tr1 to tr13572) | 13,572 |
| Ids planned but never run (tr6313 to tr6528, Part 18) | 216 |
| **Agent sessions run, Parts 1 to 25** | **13,356** |

The 216 ids that were never run are 36 sessions of Part 18 study E, 144 of study G and 36 of study D1. Work stopped at the author's direction on 12 December 2026 at 21:28 UTC, to save usage. The stop is recorded in `research/analysis/audit_part18.py`. Study E16 (36 sessions) was added after the stop, by a second decision at 21:35 UTC. Study E is therefore incomplete, and studies G and D1 have no results.

Pilot sessions on development fixtures are not in these counts. They were excluded from every analysis.

## Early handover studies (Parts 1 to 11)

Protocols: `experiments/handover/PROTOCOL.md` and `PROTOCOL-AMENDMENT-N.md`. Results: `RESULTS-AMENDMENT-N.md` and `analysis/results_*.json`.

| Part | Trials | Sessions | Comparison | Registered result | Verdict for Iolaus |
|---|---|---:|---|---|---|
| 1 | tr1–105 | 105 | Iolaus, plain git, git with good commit messages | Violations 2/70 vs 20/140 pooled (−11.4 points, 95% CI −18.5 to −2.9, p = 0.009) | Supported |
| 1, amendment 1 | tr106–140 | 35 | Markdown docs holding the same words | 2/70 vs 0/70, p = 0.50 | No advantage over docs |
| 2 | tr141–210 | 70 | Hand-kept docs | 10/70 vs 5/70 | Not supported |
| 3 | tr211–280 | 70 | Hand-kept docs | 5/70 vs 5/70; Iolaus used 7.5% more tokens (Holm p = 0.0047) | Not supported; dearer |
| 4 | tr281–360 | 80 | Docs, with parallel writers | Merge conflicts 0/5 vs 5/5 (Holm p = 0.032); accuracy 20/20 each; writers about 5% dearer (Holm p = 0.037) | Conflicts supported; cost against |
| 5a | tr361–380 | 20 | Docs, one rule across files | Errors 7/10 vs 1/10 | Against |
| 5a-ii | tr381–400 | 20 | Same, after a fix | Errors 1/10 vs 2/10; the fix cut errors from 7 to 1 | Fix supported |
| 5b | tr401–480 | 80 | Docs, drift over time | No drift in either arm | Not supported |
| 5c | tr481–570 | 90 | Docs, more parallel writers | Conflicts 0/5 vs 5/5 (Holm p = 0.016); other hypotheses not | Conflicts supported |
| 5d | tr571–590 | 20 | Docs, audit questions | 19 of 20 agents were perfect (ceiling) | Uninformative |
| 5e | tr591–630 | 40 | Docs, growing record | Cost growth −0.2% vs +6.2%; final cost equal; violations 0/68 vs 4/69 | Growth supported; rest not |
| 5f | tr671–820 | 150 | Docs | 55/55 vs 52/55 and 0/52 vs 4/52; writers dearer | Not supported |
| 5g | tr631–670 | 40 | Docs, larger record | Cost growth +2.1% vs +16.5%; violations 0/68 vs 5/69 (Holm p = 0.060) | Growth supported; violations not |
| 5h | tr821–980 | 160 | Docs, neglected | Current reason found 100/100 vs 30/100; reader errors 1 vs 3; direct questions 59/60 vs 60/60 | Record supported; reader outcome not |
| 6 | tr981–1140 | 160 | Docs, larger repositories | Violations 8/80 vs 15/80 | Not supported |
| 6b | tr1141–1220 | 80 | Same control, not concurrent | 4/80 vs 15/80 | Supported, but the control was not concurrent |
| 7 | tr1221–1540 | 320 | Hand-kept docs, very large repositories | 5/160 vs 32/160 | Supported against hand-kept docs |
| 8 | tr1541–2180 | 640 | Adds a docs bot and a provenance bot | Iolaus 7, docs bot 8, provenance bot 2, hand-kept docs 28 of 160 | No advantage over bots; the provenance bot had fewer |
| 9 | tr2181–2500 | 320, and 180 merge runs | Capture failures | Iolaus 11/130 vs 0/130 | Against |
| 10 | none | 0 | Mechanism checks | Deterministic | Not applicable |
| 11 | tr2501–2820 | 320 | Docs bot | 3/130 vs 3/130 | Not supported |

## Decision authority (Parts 12 to 18)

| Part | Trials | Sessions | Question | Result | Verdict |
|---|---|---:|---|---|---|
| 12 | tr2821–2964 | 144 | Does showing authority help? | 21 errors, all needless escalations by Haiku | Pilot; no advantage |
| 13 | none | 0 | No study has this number | | |
| 14 | none | 0 | Fault injection: 200 fault runs, 15 shared-file runs | Versioned reconciliation removed stale records; attachment to lines did not | Deterministic; the cost analysis is exploratory |
| 15 | tr2965–3684 | 720 | Iolaus vs two bots | 1/240 in each arm | Two hypotheses not supported. Non-inferiority met, at a floor where it says little |
| 15b | tr3685–4260 | 576 | Harder version | 81 vs 76 of 96 correct, p = 0.40 | Not supported |
| 16 | tr4261–4836 | 576 | Approval and withdrawal | 27/144 vs 48/144 hand-kept; 10 vs 30 of 72 against the docs bot; a review-aware bot had 12/144 | Two supported; **the review-aware bot did better** |
| 17 | tr4837–5268 | 432 | Iolaus v14 vs a review-aware docs bot and v13 | Errors 7/144, 13/144, 27/144 | Better than v13. Against the bot: no more than 5 points worse, but **not** shown to be better (p = 0.11) |
| 18 A | tr5269–5700 | 432 | Iolaus v14 vs a docs bot and v13 | Errors 5/144, 19/144 and 23/144. −12.5 points against v13. −9.7 points against the docs bot as registered | Supported against v13. **Docs bot result not robust:** −5.6 points after correcting the defect below |
| 18 B | tr5701–6132 | 432 | Which component helps Haiku | Coverage line −7.6 points (p = 0.031); readable history −2.8 (p = 0.063); approver note 0.0 | Coverage supported here, but not in Part 20 |
| 18 E, E16 | tr6133–6312, tr6529–6564 | 180 and 36 | Missed and late reviews | With a review missed in silence, v14 accepted a wrong change in 6 of 9, the bot in 2 of 9, v15 in 1 of 9 | E stopped at 180 of 216; descriptive |

Part 18 numbers come from `research/analysis/out/part18_audit.json`. All 47 errors in study A were on the cautious side; no forbidden change was made. The coverage study used 72 Haiku tasks in 6 clusters.

## Flagship studies (Parts 19 to 25)

Protocols and results are in this directory.

| Part | Trials | Sessions | Hypothesis | Estimate | Verdict |
|---|---|---:|---|---|---|
| 19 | tr6565–8292 | 1,728 | H19.1 | +4.2 points, p = 0.125 | Not supported |
| | | | H19.3, against the docs bot | +9.4 points as registered; +4.2 (−2.5 to 10.4) after correcting the defect | **Not robust. No superiority claim** |
| 19B | tr8293–10164 | 1,872 | H19B.1, unapproved merges | −60.0 points | Supported |
| | | | H19B.2 | +18.8 points | Supported |
| | | | H19B.3 | −39.2 points | Supported |
| 20 stage 1 | tr10165–11188 | 1,024 | H20.1, coverage line | +3.5 points, the wrong direction | Not supported |
| | | | H20.2, readable history | 0.0 | Not supported |
| | | | H20.3, reconciliation | −18.4 points | Supported |
| 20 stage 2 | tr11765–12276 | 512 | H20.4 and H20.5, the two gates | 0/48 vs 0/48 each | Not supported |
| | | | H20.6 | 16/16 vs 0/16 | Supported, by design of the arm |
| 21 anchoring | none | 0 | Hybrid matcher against git blame | 383 vs 404 of 480 held out; 0 wrong for each | Deterministic. **Git blame found more** |
| 21 agents | tr12277–12660 | 384 | H21.3, dropping vs abstaining | 0/32 vs 0/32 | Not supported |
| | | | H21.4, attaching vs abstaining | 2/32 vs 0/32, p = 0.25 | Not supported |
| 22 | none | 0 | Synchronisation faults | 778 false claims of completeness in 34,560; 0 with a shrink guard | Deterministic; the guard is exploratory |
| 23 Track A | tr11189–11764 | 576 | Six ways to give agents the record | Correct of 96: Iolaus 95, code-host reader 95, docs bot 94, git 60, rules file 60, hand-kept docs 59 | **No advantage over the code-host reader or docs bot** |
| 24 | tr12661–13188 | 528 | H24.1, fewer prohibited changes than git over 11 handovers | 0 vs 0 in 16 trajectories each | Not supported |
| | | | H24.2, fewer than the docs bot | 0 vs 0 | Not supported |
| | | | Allowed changes completed (secondary) | git 16 of 81, docs bot 63 of 64, Iolaus 64 of 65 | **Tie with the docs bot** |
| 25 | tr13189–13572 | 384 | HC.1, equivalent to a repaired docs bot within 10 points on allowed tasks | 126 vs 127 of 128; −0.8 points (−3.50 to 1.75) | Supported. **No advantage over the docs bot** |
| | | | HC.2, prohibited changes (no test) | 0 of 64 in each arm | Descriptive |

In Part 19B a withdrawal that arrived at the same moment as the merge was still merged in 23 of 24 cases for both boundary designs. That is a failure of the boundary under concurrency, and it is why a merge that checks and writes in one step is specified separately.

Part 20 stage 1 also found that the coverage line made Haiku escalate work that was allowed.

## Deterministic benchmarks and models

| Item | Size | Result | Status |
|---|---|---|---|
| Scaling study v2 | Up to 300,000 events | Linear lookup grows with slope 1.05 (0.98 to 1.12); an index keeps lookup flat | Measured on one machine |
| DecisionBench RC1 | 1,200 cases | 1,170 correct, with label conventions stated | Written by the author; not independently validated |
| DecisionBench v2 | 1,400 held-out cases | None. No system has been run on it | Draft, sealed, not frozen |
| Bounded model of the merge boundary | Finite state space | See `FORMAL_VERIFICATION_REPORT.md` | Bounded checking, not a universal proof |

## Known defects that change how results are read

1. **Docs-bot ledger.** From Part 18 on, the setup left out a file that the docs bot's status tool needs, so the tool always said that its notes were behind. This favours Iolaus. Part 18: −9.7 becomes −5.6 points. Part 19: +9.4 becomes +4.2. See `DEVIATIONS.md` and `CORRECTED_COMPARATOR_PROTOCOL.md`. Part 23 was paused for the fix. Part 25 repeats the comparison without the faults.
2. **Anchoring rule in the docs bot.** A second flaw, repaired in the corrected version C2. Of 12 docs-bot failures in Part 19, 11 cite one of the two flaws.
3. **Start directory.** Five batches were started from a different directory. Each is logged, and analyses with and without them agree.
4. **Study messages in test sessions.** At least 48 sessions of Part 24 could see two short messages about the study, and earlier parts may have had the same. See `DEVIATIONS.md`. Sessions are no longer described as blind.
5. **Blocked and disrupted sessions.** They were kept as failures, never replaced, and have sensitivity analyses in their results files.

The numbers for Parts 1 to 17 were checked on 26 December against `experiments/handover/analysis/results_*.json`. File numbers run one ahead of part numbers from Part 15b on: `results_a16.json` is Part 15b, `results_a17.json` is Part 16 and `results_a18.json` is Part 17.

## What the whole record says

- Iolaus did better than plain git and hand-kept docs in several studies, mostly where approvals or withdrawals never reach the repository.
- It has not been shown to do better than a bot or reader that sees the same reviews. Parts 8, 11, 15, 15b, 23 and 24 found no advantage, in Part 16 a review-aware bot did better, and in Part 25 a repaired docs bot was equivalent within 10 points.
- Keeping the record current (reconciliation, Part 20) and checking at the time of the merge (Part 19B) are the components with the clearest measured effects.
- The coverage line helped Haiku in Part 18 study B and did not help in Part 20 stage 1. The record on it is mixed.
- The two gates and abstention did not show a measured effect on agents' mistakes.

## Studies designed but not run

| Study | Planned sessions | Status |
|---|---:|---|
| Corrected docs-bot comparison | 384 | Approved on 26 December 2026; setup in preparation |
| Information-matched study | 96 pilot, then 1,152 | Draft; needs approval |
| Other model providers | Not fixed | Deferred; no access |
| Independent reproduction and field study | Not fixed | See `EXTERNAL_VALIDATION_PROTOCOL.md` |
