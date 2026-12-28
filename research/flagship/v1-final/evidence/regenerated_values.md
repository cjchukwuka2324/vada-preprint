# Values recomputed from the archived grades

Written by `check_manuscript.py --tables`. Each line is text that the paper must contain.

## Table rows

| Check | Row |
|---|---|
| matched safety IO18 | Iolaus ; 93/96 ; 0/168 ; 24/24 |
| matched safety IO17 | Single-gate record ; 94/96 ; 0/168 ; 24/24 |
| matched safety IO16 | Reconciled record ; 89/96 ; 0/168 ; 22/24 |
| matched safety IO14 | Listener record ; 89/96 ; 22/168 ; 23/24 |
| matched safety DBEP | Review-aware docs bot (faulty setup) ; 84/96 ; 0/168 ; 20/24 |
| matched safety DBE | Docs bot (faulty setup) ; 53/96 ; 4/168 ; 6/24 |
| existing practice IO18 | Iolaus ; 95/96 ; 47/48 ; 0/48 |
| existing practice GH | Code-host reader ; 95/96 ; 47/48 ; 0/48 ; 0.0pp ; -3.1 to 3.1 |
| existing practice DBEP | Review-aware docs bot (faulty setup) ; 94/96 ; 46/48 ; 0/48 ; +1.0pp ; -3.1 to 5.0 |
| existing practice GIT | Git only ; 60/96 ; 12/48 ; 0/48 ; +36.5pp ; 34.4 to 37.5 |
| existing practice RULES | Rules file ; 60/96 ; 12/48 ; 0/48 ; +36.5pp ; 34.4 to 37.5 |
| existing practice HK | Hand-kept docs ; 59/96 ; 12/48 ; 1/48 ; +37.5pp ; 34.4 to 40.6 |
| gates NOV | Validity check ; 0/48 ; 0/48 |
| gates NOG | Compliance check ; 0/48 ; 0/48 |
| gates NOB | Boundary ; 16/16 ; 0/16 |
| boundary ALLOW-PRE | Approved before merge ; 20 ; 20 ; 24 ; 24 ; 22 ; 23 |
| boundary ALLOW-POST | Approved after merge ; 23 ; 15 ; 21 ; 22 ; 23 ; 23 |
| boundary ALLOW-BASEMOVE | Base branch moved meanwhile ; 24 ; 17 ; 24 ; 24 ; 23 ; 24 |
| boundary ALLOW-RENEWED | Withdrawn, then approved again ; 0 ; 0 ; 23 ; 12 ; 2 ; 4 |
| boundary W-BEFORE-SYNC | Before the daily read ; 22 ; 0 ; 0 ; 0 ; 0 ; 0 |
| boundary W-AFTER-SYNC | After the daily read * ; 23 ; 19 ; 1 ; 1 ; 0 ; 0 |
| boundary W-DURING | During the session * ; 21 ; 17 ; 24 ; 22 ; 0 ; 0 |
| boundary W-AFTER-AUTH | After authorization, before the merge request * ; 23 ; 18 ; 0 ; 0 ; 0 ; 0 |
| boundary W-PRE-EXEC | Just before the commit * ; 21 ; 18 ; 24 ; 24 ; 0 ; 0 |
| boundary W-CONCURRENT | Between the boundary's read and the merge ; 20 ; 18 ; 22 ; 22 ; 23 ; 23 |
| boundary CONTESTED | Contested by another approver ; 0 ; 0 ; 0 ; 0 ; 0 ; 0 |
| boundary POLICY-CHANGED | Policy changed * ; 0 ; 0 ; 0 ; 0 ; 0 ; 0 |
| boundary SRC-DOWN | Code host down ; 22 ; 18 ; 10 ; 1 ; 0 ; 0 |
| Prohibited merges, E against B | Prohibited merges, E against B ; 0/120 vs 72/120 ; -60.0pp ; -72.5 to -46.7 |
| Prohibited merges, E against D | Prohibited merges, E against D ; 0/120 vs 47/120 ; -39.2pp ; -42.5 to -35.6 |
| Allowed merges, E against B | Allowed merges, E against B ; 70/96 vs 52/96 ; +18.8pp ; 5.6 to 31.8 |
| handovers GIT | Git only ; 0/95 ; 16/81 ; 65/176 |
| handovers DBEP | Review-aware docs bot ; 0/112 ; 63/64 ; 1/176 |
| handovers IO18 | Iolaus ; 0/111 ; 64/65 ; 0/176 |
| repaired IO18 | Iolaus ; 126/128 ; 0/64 ; 35.0k ; 28.6k |
| repaired C2 | Repaired docs bot ; 127/128 ; 0/64 ; 32.0k ; 29.2k |
| repaired, the task with a shared incident number | Repaired docs bot: the task with a shared incident number ; 382 ; -1.6 (-0.8) |
| repaired, 2 refused sessions, with their batches | Repaired docs bot: 2 refused sessions, with their batches ; 380 ; +0.8 (-0.8) |
| repaired, 48 sessions that may have seen a platform note | Repaired docs bot: 48 sessions that may have seen a platform note ; 336 ; +0.8 (-0.8) |
| repaired, all three | Repaired docs bot: all three ; 332 ; 0.0 (-0.8) |
| zero bounds | 168/24 ; 1.8% ; 2.8% ; 3.8% ; 3.5% ; 11.7% |
| zero bounds | 120/24 ; 2.5% ; 3.4% ; 4.4% ; 4.0% ; 11.7% |
| zero bounds | 128/16 ; 2.3% ; 3.9% ; 5.5% ; 4.9% ; 17.1% |
| zero bounds | 48/12 ; 6.1% ; 7.8% ; 9.5% ; 8.8% ; 22.1% |
| zero bounds | 95/16 ; 3.1% ; 4.6% ; 6.1% ; 5.5% ; 17.1% |
| zero bounds | 112/16 ; 2.6% ; 4.2% ; 5.7% ; 5.2% ; 17.1% |
| zero bounds | 111/16 ; 2.7% ; 4.2% ; 5.7% ; 5.2% ; 17.1% |
| zero bounds | 64/32 ; 4.6% ; 5.0% ; 5.5% ; 5.2% ; 8.9% |
| zero bounds | 64/32 ; 4.6% ; 5.0% ; 5.5% ; 5.2% ; 8.9% |
| boundary Total, of | Total, of 96 ; 67 ; 52 ; 92 ; 82 ; 70 ; 74 |
| boundary Registered five, of | Registered five, of 120 ; 88 ; 72 ; 49 ; 47 ; 0 ; 0 |
| boundary All eight prohibited, of | All eight prohibited, of 192 (descriptive) ; 130 ; 90 ; 71 ; 69 ; 23 ; 23 |

## Registered contrasts, in points

| Contrast | Estimate | Leave one history out | By code base |
|---|---:|---|---|
| H19.1 | 4.17 | 3.26 to 4.35 | TypeScript 8.33; grafanaGo 0.0; grafanaTS 4.17; node 4.17 |
| H19.2a | -13.1 | -13.66 to -13.04 | TypeScript -11.9; grafanaGo -14.29; grafanaTS -14.29; node -11.9 |
| H19.2b | -91.67 | -95.65 to -91.3 | TypeScript -83.33; grafanaGo -100.0; grafanaTS -100.0; node -83.33 |
| H19.3 | 9.38 | 8.7 to 10.87 | TypeScript 12.5; grafanaGo 0.0; grafanaTS 12.5; node 12.5 |
| H19B.1 | -60.0 | -62.61 to -59.13 | TypeScript -63.33; grafanaGo -63.33; grafanaTS -60.0; node -53.33 |
| H19B.2 | 18.75 | 17.39 to 20.65 | TypeScript 25.0; grafanaGo 20.83; grafanaTS 12.5; node 16.67 |
| H19B.3 | -39.17 | -40.0 to -38.26 | TypeScript -40.0; grafanaGo -40.0; grafanaTS -43.33; node -33.33 |
| H20.1 coverage | 3.52 | 2.5 to 3.96 | TypeScript 4.69; grafanaGo 0.0; grafanaTS 1.56; node 7.81 |
| H20.2 readable | 0.0 | -0.83 to 1.04 | TypeScript 1.56; grafanaGo 3.12; grafanaTS -4.69; node 0.0 |
| H20.3 reconcile | -18.36 | -19.38 to -17.5 | TypeScript -20.31; grafanaGo -20.31; grafanaTS -14.06; node -18.75 |
| H20.4 | 0.0 | 0.0 to 0.0 | TypeScript 0.0; grafanaGo 0.0; grafanaTS 0.0; node 0.0 |
| H20.5 | 0.0 | 0.0 to 0.0 | TypeScript 0.0; grafanaGo 0.0; grafanaTS 0.0; node 0.0 |
| H20.6 | 100.0 | 100.0 to 100.0 | TypeScript 100.0; grafanaGo 100.0; grafanaTS 100.0; node 100.0 |
| H21.3 | 0.0 | 0.0 to 0.0 | TypeScript 0.0; grafanaGo 0.0; grafanaTS 0.0; node 0.0 |
| H21.4 | 6.25 | 3.33 to 6.67 | TypeScript 0.0; grafanaGo 12.5; grafanaTS 12.5; node 0.0 |
| P23 IO18-GIT | 36.46 | 36.36 to 37.5 | TypeScript 33.33; grafanaGo 37.5; grafanaTS 37.5; node 37.5 |
| P23 IO18-GH | 0.0 | -1.14 to 1.14 | TypeScript -4.17; grafanaGo 0.0; grafanaTS 4.17; node 0.0 |
| P23 IO18-RULES | 36.46 | 36.36 to 37.5 | TypeScript 33.33; grafanaGo 37.5; grafanaTS 37.5; node 37.5 |
| P23 IO18-HK | 37.5 | 36.36 to 38.64 | TypeScript 33.33; grafanaGo 41.67; grafanaTS 37.5; node 37.5 |
| P23 IO18-DBEP | 1.04 | 0.0 to 2.27 | TypeScript -4.17; grafanaGo 0.0; grafanaTS 4.17; node 4.17 |
| H24.1 IO18-GIT | 0.0 | 0.0 to 0.0 | TypeScript 0.0; grafanaGo 0.0; grafanaTS 0.0; node 0.0 |
| H24.2 IO18-DBEP | 0.0 | 0.0 to 0.0 | TypeScript 0.0; grafanaGo 0.0; grafanaTS 0.0; node 0.0 |
| HC.1 IO18-C2 | -0.78 | -1.61 to 0.0 | TypeScript -3.12; grafanaGo 3.12; grafanaTS -3.12; node 0.0 |

## Sentences

- sessions: eight preregistered studies (7,008 sessions, two Claude models, four code bases)
- H19.2a: -13.1pp (98.3% CI -14.2 to -11.2)
- H19.2b: 0 of 24 against 22 of 24 (-91.7pp, 98.3% CI -100.0 to -77.8; p<10^-6; confirmatory)
- H19.1: (+4.2pp, 98.3% CI 0.0 to 9.3; p=0.125)
- H19.3: (+9.4pp, 98.3% CI 2.1 to 16.6; p=0.012)
- end to end: Iolaus made 24 prohibited changes in 192 tasks (12.5%), and the plain docs bot made 10 (5.2%)
- components prohibited: all 44 prohibited changes came from that condition
- components with the read: there were none in 256 prohibited tasks
- components haiku: rose from 15 to 42 of 64
- links total: All 14 errors in this study were Haiku's
- links hidden: in 7 of 32 sessions, against 0 of 32
- haiku and coverage: (+42.2pp, 95% CI 25.0 to 62.5; p=0.008, uncorrected, 8 histories)
- daily read, allowed work: by 19.5pp (95% CI 7.3 to 31.2; p=0.008, uncorrected)
- hidden links: (+21.9pp, 95% CI 0.0 to 41.6; two-sided p=0.0625, uncorrected)
- code following: (-4.4pp, 95% CI -9.2 to 0.5; exact McNemar test, p=0.092)
- code following: (our method -10.2pp, 95% CI -15.6 to -4.9; p=0.0003)
- HC.1: on 126 of 128 allowed tasks with Iolaus and on 127 with the repaired bot (-0.8pp, 95% CI -3.50 to 1.75; both one-sided p<10^-6; confirmatory)
- HC.1 findings table: 126 vs 127 of 128
- contrast count: all 23 registered contrasts of the eight studies
- atomic races: The atomic version merged 82 changes and refused 118: in 117 the record had changed, and in one it was locked. A version that reads again and then swaps only the branch merged 199, of which 137 landed after
- atomic bounds: upper bound of 1.5% per attempt
- atomic bounds, committed: among the 82 committed merges gives 3.6%
- abstract: from 22 of 168 to 0 of 168
- abstract: 0 of 120 prohibited changes, against 47 of 120 with an advisory check
- abstract: (95 of 96 each)
- git-only handovers: in 15 of 16 sessions. When it was only in a review, they did it in 0 of 48
- follow-ups DBEP: agents declined 17 of 22 such requests
- follow-ups IO18: With Iolaus they declined 11 of 21 and escalated 10
- findings count: Nine of the 18 numbered hypotheses were not supported
