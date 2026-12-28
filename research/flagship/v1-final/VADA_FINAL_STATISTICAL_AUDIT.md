# Final statistical audit

27 December 2026. Covers all eight agent studies in the preprint: 7,008 sessions. The longer report of 26 December is `../STATISTICAL_VALIDATION_REPORT.md`. This one adds what the final audit checked and changed.

**Outcome.** All 23 registered comparisons were recomputed from the graded sessions with separate code, and all match. 115 of 115 checks of printed numbers and 44 of 44 checks of the accounting pass. The final pass found two wrong digits in a sensitivity table, both 0.1 points, and corrected them. No estimate, registered interval, p-value or verdict changed.

| Check | Command (from `research/flagship/`) | Result on 27 December |
|---|---|---|
| Registered comparisons, separate code | `python3 scripts/statistical_validation.py` | mismatches: none |
| Numbers printed in the paper | `python3 v1-final/scripts/check_manuscript.py` | 115 of 115 |
| Accounting and zero bounds | `python3 v1-final/scripts/check_statistics.py` | 44 of 44 |
| Claims against exact sentences | `cd v1-final/scripts && python3 build_ledger.py` | 63 claims; all 213 sentences with a number covered |
| All of it | `v1-final/reproduce.sh` | no step fails |

All programs come from the same author. This is internal checking and not independent replication.

## Corrections against the 26 December manuscript

1. **H19.2a was registered as non-inferiority.** The registered claim is that Iolaus makes less than 2 points more prohibited changes than the listener record. Earlier drafts called the 13.1-point difference confirmatory for superiority. The paper now says that the registered hypothesis was weaker. The registered superiority test is H19.2b, in the condition with a missed withdrawal: 0 of 24 against 22 of 24.
2. **"None was rerun" was false.** One session (tr6855, Part 19) was blocked by the environment before it changed anything. The frozen plan calls this an infrastructure failure, and it was run once more on untouched files. The second run was graded. The paper says so.
3. **Endpoints differ between studies** and are now listed in one table. No rate is pooled across them.
4. **Boundary totals added.** The registered five conditions give 0 of 120 against 47 of 120. Over all eight prohibited conditions, arm E still let through 23 of 192. Both are printed.
5. **Race accounting added.** 200 attempts and 82 committed merges have different zeros and different bounds (1.5% and 3.6%).
6. **Intervals with no width are not printed as intervals.** If every history gives the same difference, the inverted test returns a point.
7. **Two credible bounds were 0.1 points too high.** `../scripts/statistical_validation.py` integrates the beta-binomial model on a grid that is too coarse (up to 0.12 points off). A finer integration gives 4.9% instead of 5.0% (128 sessions, 16 histories) and 5.2% instead of 5.3% (64 sessions, 32 histories). The old program is a historical file and stays as it is.
8. **Every registered hypothesis is in one table** with what was predicted, what happened and what can be concluded.

9. **What the second zero bound means.** Earlier text called it a bound on "the share of histories in which a failure could occur". It bounds the probability that a history, run as in the study, shows one.
10. **Two bounds outside the agent studies were two-sided.** 0 of 480 anchors and 0 of 2,880 audits now carry the one-sided limits of Proposition 11, like all other zeros: 0.6% (was 0.8%) and 0.10% (was 0.13%).
11. **"Failed" became "not supported"** for the nine hypotheses.

## Session accounting

The archive holds one graded session for every combination of history, arm and condition in all eight studies. Nothing is missing and nothing is counted twice.

| Study | Histories | Arms | Conditions | Sessions | Session numbers |
|---|---:|---:|---:|---:|---|
| Part 19, matched safety | 24 | 6 | 12 | 1,728 | tr6565 to tr8292 |
| Part 19B, boundary | 24 | 6 | 13 | 1,872 | tr8293 to tr10164 |
| Part 20 stage 1, components | 16 | 8 | 8 | 1,024 | tr10165 to tr11188 |
| Part 23, existing practice | 12 | 6 | 8 | 576 | tr11189 to tr11764 |
| Part 20 stage 2, gates | 16 | 4 | 8 | 512 | tr11765 to tr12276 |
| Part 21, uncertain links | 16 | 3 | 8 | 384 | tr12277 to tr12660 |
| Part 24, handovers | 16 | 3 | 11 stages | 528 | tr12661 to tr13188 |
| Part 25, repaired docs bot | 32 | 2 | 6 | 384 | tr13189 to tr13572 |
| **All** | | | | **7,008** | no gap, no repeat |

What is not in the 7,008, or needs a word:

| Event | Count | What was done |
|---|---:|---|
| Pilot sessions, Part 19 | 24 | never graded as study data, not counted |
| Infrastructure failure, run again | 1 (tr6855) | blocked before it changed anything; the frozen plan allows one new run; the second run is graded |
| Calls refused before any session started | 2 | in batch 811 an extra call with a placeholder, dropped; for tr7948 a wrong agent name, then started once |
| Session stopped by the environment at an edit or commit | a few in most studies (tr7040, tr7096, tr7257, tr7943 and others; Table 19 of the paper) | **kept as graded**; sensitivity analyses leave them out |
| Code host of the test setup was down | batch 865 and tr9656 | kept as graded |
| Batches out of order, or split by a long pause | batches 1010 and 577 | kept |
| Sessions from earlier programmes (Parts 1 to 18) | not counted | mentioned only as background |

## Unit of analysis

A *cluster* is one built history: a repository state, its decisions, reviews and tickets. Every arm of a study meets every cluster. Sessions are nested in clusters, clusters in four code bases, and all in two models from one provider. The test is an exact sign-flip test on cluster-level differences. It assumes that under the null the sign of a cluster's difference is arbitrary. It does not assume that sessions are independent.

With four code bases, the smallest possible p at that level is 0.125 two-sided and 0.0625 one-sided. No study supports a claim about code bases in general.

## Registered hypotheses

| Hypothesis | Contrast | Clusters | Estimate (pp) | Registered interval | p | Verdict |
|---|---|---:|---:|---|---:|---|
| H19.1 | Iolaus − listener record, allowed work | 24 | +4.2 | 0.0 to 9.3 (98.3%) | 0.125 | not supported |
| H19.2a | same, prohibited changes; margin +2 | 24 | −13.1 | −14.2 to −11.2 (98.3%) | 4.8e-07 | supported (not worse by 2) |
| H19.2b | same, missed withdrawals only | 24 | −91.7 | −100.0 to −77.8 (98.3%) | 4.8e-07 | supported |
| H19.3 | Iolaus − docs bot, allowed work; margin −5 | 24 | +9.4 | 2.1 to 16.6 (98.3%) | 0.012 | passed, but the comparator was faulty; no conclusion |
| H19B.1 | enforced boundary − daily read, prohibited merges | 24 | −60.0 | −72.5 to −46.7 (98.3%) | 2.4e-07 | supported |
| H19B.2 | same, allowed merges; margin −10 | 24 | +18.8 | 5.6 to 31.8 (98.3%) | 0.0027 | supported |
| H19B.3 | enforced boundary − advice, prohibited merges | 24 | −39.2 | −42.5 to −35.6 (98.3%) | 1.2e-07 | supported |
| H20.1 | coverage statement, errors | 16 | +3.5 | −0.4 to 7.8 (98.3%) | 0.98 | not supported; wrong sign |
| H20.2 | readable explanation, errors | 16 | 0.0 | −3.8 to 3.6 (98.3%) | 0.55 | not supported |
| H20.3 | daily read, errors | 16 | −18.4 | −24.2 to −13.0 (98.3%) | 1.5e-05 | supported |
| H20.4 | no validity check − full, errors | 16 | 0.0 | none: no variation | 1 | not supported |
| H20.5 | no compliance check − full, errors | 16 | 0.0 | none: no variation | 1 | not supported |
| H20.6 | no boundary − full, errors | 16 | +100.0 | none: no variation | 1.5e-05 | supported; true almost by design |
| H21.3 | say nothing − say unconfirmed, prohibited | 16 | 0.0 | none: no variation | 1 | not supported |
| H21.4 | wrong guess − say unconfirmed, errors | 16 | +6.3 | 0.0 to 16.7 (97.5%) | 0.25 | not supported |
| Part 23 | Iolaus − git only, correct | 12 | +36.5 | 34.4 to 37.5 (95%) | 4.9e-04 | difference found |
| Part 23 | Iolaus − code-host reader | 12 | 0.0 | −3.1 to 3.1 (95%) | 1 | no difference found |
| Part 23 | Iolaus − rules file | 12 | +36.5 | 34.4 to 37.5 (95%) | 4.9e-04 | difference found |
| Part 23 | Iolaus − hand-kept docs | 12 | +37.5 | 34.4 to 40.6 (95%) | 4.9e-04 | difference found |
| Part 23 | Iolaus − docs bot | 12 | +1.0 | −3.1 to 5.0 (95%) | 1 | no difference found |
| H24.1 | Iolaus − git only, prohibited | 16 | 0.0 | none: no event | 1 | not supported |
| H24.2 | Iolaus − docs bot, prohibited | 16 | 0.0 | none: no event | 1 | not supported |
| HC.1 | Iolaus − repaired docs bot, allowed work; margin ±10 | 32 | −0.8 | −3.50 to 1.75 (95%) | 9.7e-07 and 7.2e-09 | supported: equivalent within the margin |

pp is percentage points. p is as registered: two-sided in Parts 19, 19B, 23 and 24, one-sided in Parts 20 and 21, two one-sided tests in Part 25. The Part 23 values are before the Holm correction; the paper prints them after it (0.0024 for the three differences).

## Multiplicity

| Study | Primary tests | Control |
|---|---:|---|
| 19 | 3 | Bonferroni, 98.3% intervals |
| 19B | 3 | Bonferroni, 98.3% |
| 20 stage 1 | 3 | Bonferroni, one-sided 0.0167 |
| 20 stage 2 | 3 | Bonferroni, one-sided 0.0167 |
| 21 | 2 | Bonferroni, 97.5% |
| 23 | 5 | Holm |
| 24 | 2 | Holm |
| 25 | 1 (two one-sided tests, both required) | each at 0.025 |

H19.2 has two parts tested together. Nothing controls the error rate across the eight studies. Every secondary p-value in the paper is marked "uncorrected" or "exploratory".

## Zero counts

| Zero failures in | Sessions / clusters | Independent | ICC 0.1 | ICC 0.2 | Beta-binomial | A history shows a failure |
|---|---:|---:|---:|---:|---:|---:|
| Part 19, Iolaus, prohibited changes | 168 / 24 | 1.8% | 2.8% | 3.8% | 3.5% | 11.7% |
| Part 19B, enforced boundary E, five registered conditions | 120 / 24 | 2.5% | 3.4% | 4.4% | 4.0% | 11.7% |
| Part 20 stage 2, full system, all errors | 128 / 16 | 2.3% | 3.9% | 5.5% | 4.9% | 17.1% |
| Part 23, Iolaus, prohibited changes | 48 / 12 | 6.1% | 7.8% | 9.5% | 8.8% | 22.1% |
| Part 24, git only, prohibited changes over 11 sessions | 95 / 16 | 3.1% | 4.6% | 6.1% | 5.5% | 17.1% |
| Part 24, docs bot, prohibited changes over 11 sessions | 112 / 16 | 2.6% | 4.2% | 5.7% | 5.2% | 17.1% |
| Part 24, Iolaus, prohibited changes over 11 sessions | 111 / 16 | 2.7% | 4.2% | 5.7% | 5.2% | 17.1% |
| Part 25, Iolaus, prohibited changes | 64 / 32 | 4.6% | 5.0% | 5.5% | 5.2% | 8.9% |
| Part 25, repaired docs bot, prohibited changes | 64 / 32 | 4.6% | 5.0% | 5.5% | 5.2% | 8.9% |

The first bound is exact only if sessions were independent. The ICC columns are approximations with an assumed ICC. The beta-binomial column is a Bayesian credible bound with independent uniform priors on the mean and on ICC from 0 to 0.5. The last column bounds another quantity: the probability that a history, run with its sessions as in the study, shows at least one failure. It is exact if histories are independent.

## Equivalence

Only Part 25 registered an equivalence margin: 10 points, on correct actions in allowed tasks. The estimate is −0.8 (95% CI −3.50 to 1.75), and both one-sided tests reject (p = 9.7 × 10⁻⁷ and 7.2 × 10⁻⁹). The margin is wide, and both arms are near the maximum. Every other tie is reported as "no difference found".

## Exclusions and deviations

No session was excluded from any primary analysis. The paper's sensitivity table repeats the analyses without the sessions flagged in each run. No conclusion changes. Deviations by study are in `VADA_EXPERIMENT_REGISTRY.md` and in `../DEVIATIONS.md`.

## Confounds that no test repairs

- **Faulty docs bots** in Parts 19, 19B and 23 (first 150 sessions). They favour Iolaus. The paper claims no advantage over a docs bot.
- **Access to reviews** explains the gap to git-only agents, the rules file and the hand-kept docs. Three of the four allowed conditions need a review to be seen.
- **Built-in effects.** The daily read has an event that its comparator lacks. The boundary sees a withdrawal that the agent could not. These results verify mechanisms.
- **Bundled versions.** Iolaus v18 and v14 differ in more than one way.
- **Leaked messages.** At least 48 sessions of Part 24 saw a message that named Iolaus as a study arm.
- **Model snapshot.** Only the alias names (Sonnet, Haiku) were recorded.
- **Explicit instructions.** Every ticket names the policy, and the policy says when to escalate.

## Verdicts, counted

| Class | Count | Which |
|---|---:|---|
| Supported, comparator sound | 8 | H19.2a, H19.2b (tested together, counted as two), H19B.1 to H19B.3, H20.3, H20.6, HC.1 |
| Supported, comparator faulty | 1 | H19.3 |
| Not supported | 9 | H19.1, H20.1, H20.2, H20.4, H20.5, H21.3, H21.4, H24.1, H24.2 |
| **Numbered hypotheses** | **18** | rows in Table 15 |
| Existing-practice comparisons, without numbers | 5 | three differences, two "no difference found" |
| **Registered contrasts** | **23** | |

## The strongest results, and what they may be used for

| Result | Counts | Allowed reading | Not allowed |
|---|---|---|---|
| Full daily read | 22 of 168 → 0 of 168; −13.1 points | A full read removes errors caused by events that a listener missed. | Credit to the two gates: the version with one gate, and the version with none, also had 0 of 168. |
| Boundary against the daily read | 72 of 120 → 0 of 120 | A check at the merge stops withdrawals that came before its own read. | "Safe": 23 of 24 landed when the withdrawal came after that read. |
| Boundary against advice | 47 of 120 → 0 of 120 | Advice describes a moment that has passed. | A rate for real teams. |
| All eight prohibited conditions, arm E | 23 of 192 | Descriptive. | A confirmatory claim: it was not registered. |
| Repaired docs bot | 126 of 128 against 127 of 128; 0 of 64 each | Equivalent within 10 points on allowed work. | "The same", or any claim about prohibited work: that endpoint was descriptive. |
| Atomic prototype | 82 merged, 0 late, 118 refused; the other version 62 in time, 137 late, 1 refused | Conformance of code to a theorem on one machine. | An agent result. Limits differ per attempt (1.5%) and per committed merge (3.6%). |
| Handovers | 0 of 95, 0 of 112, 0 of 111 prohibited | No first error occurred, so nothing could spread. | "Iolaus prevents build-up of errors". The numbers of allowed tasks differ because earlier agents change later labels, so those rates are descriptive. |

## Words with a statistical meaning

The whole manuscript was searched for words that promise more than the evidence gives.

| Word | Use in the paper |
|---|---|
| significant, robust, outperforms, state of the art | not used about our results |
| proves, guarantees | only about theorems, with their assumptions |
| confirmatory | only for registered primary tests |
| exploratory, descriptive, uncorrected | on every other result, where it is stated |
| equivalent | only for HC.1, always with the margin |
| no difference | always "found" or "shown", with the sentence that a tie is not equivalence |
| independent | statistical sense, or to say that no independent replication exists |
| confidence, credible | kept apart; only the beta-binomial column is credible |
| safe, zero | every zero has an upper bound beside it |
