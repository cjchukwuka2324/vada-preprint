# Final internal review

27 December 2026, on the text of 34 pages, and updated for the release version of 37 pages.

> **This is a simulated review.** It was written inside the project, with an AI model reading the manuscript from five points of view. No outside person took part. The five readers are roles and not people. This is not peer review and not an endorsement.

It replaces the review of the first complete draft, kept in `../arxiv-v1/VADA_INTERNAL_PEER_REVIEW.md`, with the answers in `../arxiv-v1/VADA_RESPONSE_TO_REVIEWERS.md`. Each point has one of four classes:

- **Blocking**: the paper must not go out like this.
- **Major, disclosed**: a real weakness that editing cannot repair, and the paper states it.
- **Minor**: worth fixing or knowing.
- **Future research**.

**Result: no blocking scientific point is open.** Six were found in the first pass or carried in from the author's review of the earlier version. This review then missed four more, B7 to B10, which the release audit and a separate mathematical review found. All ten are repaired. That it missed them is a reason to want an outside reader.

## Blocking points, all repaired

| # | Reader | Point | Repair |
|---|---|---|---|
| B1 | theory, distributed systems | Verified coverage was a closed interval, although the paper's own model checker shows that the instant at which a read begins cannot be trusted. | Half-open intervals in every definition, theorem and figure. New model configurations, executable rules and tests at the boundary. |
| B2 | distributed systems | Theorem 8 allowed a commit after the permission had expired, because a lock does not stop the clock. | Authorization predicate and margin in the theorem. The model breaks the old form and keeps the new one. |
| B3 | theory | Proposition 4 was explained as if a high cost of harm always led to escalation. | Worked cases, one of them with no room for escalation. |
| B4 | agents | Appendix D showed a limit from a withdrawn decision as if it bound the agent, against the paper's own rule. | Section 3.4 separates an explanatory answer from a permission. The appendix names it a defect in what the tool prints. The verdict was right, tested for all 15 pairs of answers. The frozen tool is unchanged. |
| B5 | statistics | Confidence limits, approximations and credible limits stood in one table without a clear difference. | Column heads and caption name each one, with the priors. Two values corrected by 0.1. |
| B6 | software engineering | Commercial source code was in the replication repository. | Taken out. The programs are compiled and give the same output on 1,002 recorded commands. |
| B7 | theory | Theorem 10 concluded a complete record from premises that allow a harmless missing event. | Three predicates. The theorem concludes the semantic one. |
| B8 | theory | Proposition 5 called an event that occurs an unseen event. | Two quantities, a bound and an equality case. |
| B9 | distributed systems | Theorem 8 used a bound on clock progress without naming it and allowed a wrong verdict function. Our model hid the first by a run that was too short. | Assumption named, second form added, function must be correct, model repaired and extended. |
| B10 | software engineering | The mechanism of the atomic prototype had been published, and the paper did not say so. | Credited in Sections 2 and 6.7. |

## Major points that stay, all disclosed

| # | Reader | Point | Where the paper says it |
|---|---|---|---|
| M1 | software engineering | One person built the systems, the comparators, the fixtures and the graders, and sells one of the systems. | abstract; Sections 7.1 and 10; declarations |
| M2 | software engineering | Faults in the setup handicapped the documentation bots in three studies. A reader cannot rule out another. | Sections 7.5, 8.4 and 10; daggers in tables and figures |
| M3 | software engineering | Histories, reviews and hosts are simulated. Nobody has measured how often approvals change after a merge. | abstract; Sections 4.2 and 10 |
| M4 | statistics | Four code bases cannot support a claim about code bases in general. | Sections 7.2, 7.4 and 10 |
| M5 | statistics | Eight studies and 23 contrasts without a shared error rate. | Sections 7.4 and 10 |
| M6 | statistics | Many cells are at 0 or 100%, and the 10-point margin is wide for arms at 98%. | Sections 8.4 and 10 |
| M7 | agents | One provider, two models, alias names only. The exact snapshots cannot be named. | Sections 7.1 and 10 |
| M8 | agents | Every task is one numeric limit, and the policy says when to escalate. | Sections 7.1 and 10; Appendix D |
| M9 | agents | Test sessions could receive short messages from the author. | Sections 7.5 and 10; Table 19 |
| M10 | distributed systems | The atomic merge ran on one machine, without agents and without a crash test. No commercial host offers it. | abstract; Sections 4.4 and 6.7 |
| M11 | theory | Most results are textbook, and no outside reader has checked the proofs. | Section 4, first paragraph |
| M12 | software engineering | The literature search had one reviewer with AI assistance and is not systematic. Most 2026 sources are preprints. | Section 2 |
| M13 | software engineering | A simple owner-review rule was never tested as an alternative. | Section 10 |

## Minor points

| # | Reader | Point | Decision |
|---|---|---|---|
| m1 | distributed systems | Theorem 8 gives safety, not progress. | stated after the proof |
| m2 | distributed systems | The studied tools count an event at the watermark as covered. No history we still have contains one; those of two studies are gone. | stated in Section 5 |
| m3 | theory | The best policy at zero risk differs from the bound for d < 1. | stated beside Theorem 2 |
| m4 | statistics | Intervals assume a constant shift, which is doubtful near 0 or 100%. | stated in Section 7.4 |
| m5 | statistics | Two-sided intervals stand beside one-sided tests. | stated in Section 7.4 |
| m6 | agents | The name VADA covers parts that showed no benefit: gates, explanations, coverage statements. | abstract, Sections 8.5, 9 and 12 |
| m7 | agents | "Calibrated autonomy" is a goal in the title. No study varied a risk budget. | Sections 1 and 10 |
| m8 | software engineering | 37 pages, 21 tables. A venue version would need cuts. | kept for a preprint |
| m9 | all | The specification of 26 December still has the old interval. | `VADA_SPECIFICATION_ERRATA.md`; the old file is history and stays |

## Future research

Outside replication; other model families; real rates of late withdrawals; tasks that are not numeric limits; decisions apart from the actions they permit; an atomic merge on a commercial host; crash tests; labels for DecisionBench by people who did not write it. `VADA_EXTERNAL_VALIDATION_ROADMAP.md` has the order.

## Claims of novelty

Five readers, one question: does the paper claim more than it found? It claims a combination, says that its searches found no work with it, and adds that this does not prove that none exists. It names commit-time authorization, leases, total variation, Poisson exposure, data processing and event sourcing as prior work. No reader found an unsupported claim of being first.
