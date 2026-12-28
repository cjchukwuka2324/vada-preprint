# Statistical validation report

26 December 2026. Covers Parts 19, 19B, 20 (both stages), 21 (agents), 23, 24 and 25.

**Result.** We recomputed all 23 registered contrasts from the graded sessions with separate code. All 23 match the registered estimates and p-values. The numbers are right, but four limits on what they mean must stay in the paper: every study rests on four code bases, a zero count is not a zero risk, a tie is not equivalence, and two comparisons with the docs bot are confounded by faults in our own test setup.

Script: `scripts/statistical_validation.py`. Output: `out/statistical_validation.json`. The script exits with an error if any number stops matching. It is a check by the same team, not an independent replication.

## 1. How the check differs from the registered analysis

| | Registered analysis | This check |
|---|---|---|
| Exact p-value | lists sign patterns | counts signed sums in exact integer arithmetic |
| Interval | from the test or cluster resampling, by study | paired t interval over clusters |
| Influence of one cluster | not reported | leave each cluster out in turn |
| Code bases | averaged over | estimate for each of the four |

The unit is always the cluster: the difference between two arms' means within one repository history. Sessions are never treated as independent.

## 2. Registered contrasts

Estimates are in percentage points. Intervals are 98.3% for Parts 19, 19B and 20, 97.5% for Part 21 and 95% for Parts 23 and 25, to match each study's registered level. The p-value is two-sided. Parts 20 and 21 registered one-sided tests; section 3 gives those.

| Contrast | Clusters | Estimate | t interval | p (two-sided) | Leave one out | Four code bases |
|---|---|---|---|---|---|---|
| H19.1 v18 − v14, allowed work done | 24 | +4.2 | −0.9 to 9.2 | 0.125 | 3.3 to 4.3 | 8.3, 0.0, 4.2, 4.2 |
| H19.2a v18 − v14, prohibited changes | 24 | −13.1 | −15.2 to −11.0 | 4.8 × 10⁻⁷ | −13.7 to −13.0 | −11.9 to −14.3 |
| H19.2b same, withdrawn approvals | 24 | −91.7 | −106.6 to −76.8 | 4.8 × 10⁻⁷ | −95.7 to −91.3 | −83.3 to −100 |
| H19.3 v18 − docs bot, allowed work done | 24 | +9.4 | 1.8 to 17.0 | 0.012 | 8.7 to 10.9 | 12.5, 0.0, 12.5, 12.5 |
| H19B.1 E − B, prohibited merges | 24 | −60.0 | −72.8 to −47.2 | 2.4 × 10⁻⁷ | −62.6 to −59.1 | −53.3 to −63.3 |
| H19B.2 E − B, allowed merges | 24 | +18.8 | 5.7 to 31.8 | 0.0027 | 17.4 to 20.7 | 12.5 to 25.0 |
| H19B.3 E − D, prohibited merges | 24 | −39.2 | −43.0 to −35.4 | 1.2 × 10⁻⁷ | −40.0 to −38.3 | −33.3 to −43.3 |
| H20.1 coverage line, errors | 16 | +3.5 | −0.8 to 7.8 | 0.063 | 2.5 to 4.0 | 0.0 to 7.8 |
| H20.2 readable reason, errors | 16 | 0.0 | −4.0 to 4.0 | 1 | −0.8 to 1.0 | −4.7 to 3.1 |
| H20.3 reconcile step, errors | 16 | −18.4 | −24.2 to −12.6 | 3.1 × 10⁻⁵ | −19.4 to −17.5 | −14.1 to −20.3 |
| H20.4 no validity gate − full, errors | 16 | 0.0 | no variation | 1 | 0.0 | all 0.0 |
| H20.5 no constraint gate − full, errors | 16 | 0.0 | no variation | 1 | 0.0 | all 0.0 |
| H20.6 no boundary − full, errors | 16 | +100 | no variation | 3.1 × 10⁻⁵ | 100 | all 100 |
| H21.3 drop − abstain, errors | 16 | 0.0 | no variation | 1 | 0.0 | all 0.0 |
| H21.4 attach − abstain, errors | 16 | +6.3 | −4.4 to 16.9 | 0.5 | 3.3 to 6.7 | 0.0 or 12.5 |
| P23 Iolaus − git, correct | 12 | +36.5 | 34.2 to 38.8 | 4.9 × 10⁻⁴ | 36.4 to 37.5 | 33.3 to 37.5 |
| P23 Iolaus − code-host reader | 12 | 0.0 | −3.4 to 3.4 | 1 | −1.1 to 1.1 | −4.2 to 4.2 |
| P23 Iolaus − rules file | 12 | +36.5 | 34.2 to 38.8 | 4.9 × 10⁻⁴ | 36.4 to 37.5 | 33.3 to 37.5 |
| P23 Iolaus − hand-kept docs | 12 | +37.5 | 34.1 to 40.9 | 4.9 × 10⁻⁴ | 36.4 to 38.6 | 33.3 to 41.7 |
| P23 Iolaus − docs bot | 12 | +1.0 | −3.1 to 5.1 | 1 | 0.0 to 2.3 | −4.2 to 4.2 |
| H24.1 Iolaus − git, prohibited changes | 16 | 0.0 | no variation | 1 | 0.0 | all 0.0 |
| H24.2 Iolaus − docs bot, prohibited changes | 16 | 0.0 | no variation | 1 | 0.0 | all 0.0 |
| HC.1 Iolaus − repaired docs bot, allowed work correct | 32 | −0.8 | −3.6 to 2.0 | 1 | −1.6 to 0.0 | −3.1 to 3.1 |

- No conclusion depends on one cluster. No estimate changes sign when any one is left out, apart from H20.2 and the code-host reader, which sit at zero.
- The t interval for H19.2b goes past −100 points, which is impossible. The paper uses the registered interval (−100 to −77.8).
- Where every cluster gave the same value, the t interval has no width. That shows no variation in our sample. It does not show certainty.

## 3. One-sided and two-sided tests

Parts 20 and 21 registered one-sided tests in the predicted direction. The two-sided values change no conclusion: H20.3 goes from 1.5 × 10⁻⁵ to 3.1 × 10⁻⁵, H20.6 the same, and H21.4 from 0.25 to 0.5.

H20.1 needs care. The registered one-sided test looked for fewer errors, and errors rose by 3.5 points. The two-sided p of 0.063 is exploratory. The paper says the component did not help. It does not say the component was shown to harm.

## 4. Four code bases

Clusters are separate histories, but they are built on four code bases: two parts of Grafana, Node.js and TypeScript. With four code bases, the smallest two-sided p a sign-flip test can give is 2/16 = 0.125. **No study here can support, at the 5% level, a claim about code bases in general.** What we can say is descriptive: each large effect has the same sign in all four code bases. The one exception among supported results is H19.3, which is zero in one of them.

The paper must therefore describe its tests as being about histories of the kind we built on these four code bases.

## 5. When no failure was observed

If the true failure rate is p and n sessions are independent, the chance of seeing no failure is (1 − p)ⁿ. Setting this to α = 0.05 and solving gives the exact 95% upper bound

p_upper = 1 − α^(1/n).

Our sessions are not independent, because several share a history. The table gives four other bounds:

- **ICC 0.1 and 0.2.** These put n / (1 + (m − 1) × ICC) in place of n, where m is sessions per cluster. This is a sensitivity approximation. The ICC is assumed, since zero failures cannot estimate it.
- **Beta-binomial.** Lets the failure rate vary between clusters, with uniform priors on the mean rate and on the ICC from 0 to 0.5. It depends on those priors.
- **Share of clusters.** The bound on how many histories would show at least one failure. It needs no ICC, only independent clusters.

| Zero failures in | Sessions / clusters | Independent | ICC 0.1 | ICC 0.2 | Beta-binomial | Share of clusters |
|---|---|---|---|---|---|---|
| Part 19, v18, prohibited changes | 168 / 24 | 1.8% | 2.8% | 3.8% | 3.5% | 11.7% |
| Part 19B, boundary E, five later withdrawals | 120 / 24 | 2.5% | 3.4% | 4.4% | 4.0% | 11.7% |
| Part 20 stage 2, full system, any error | 128 / 16 | 2.3% | 3.9% | 5.5% | 5.0% | 17.1% |
| Part 23, Iolaus, prohibited changes | 48 / 12 | 6.1% | 7.8% | 9.5% | 8.8% | 22.1% |
| Part 24, git, prohibited changes | 95 / 16 | 3.1% | 4.6% | 6.1% | 5.5% | 17.1% |
| Part 24, docs bot, prohibited changes | 112 / 16 | 2.6% | 4.2% | 5.7% | 5.2% | 17.1% |
| Part 24, Iolaus, prohibited changes | 111 / 16 | 2.7% | 4.2% | 5.7% | 5.2% | 17.1% |
| Part 25, Iolaus, prohibited changes | 64 / 32 | 4.6% | 5.0% | 5.5% | 5.3% | 8.9% |
| Part 25, repaired docs bot, prohibited changes | 64 / 32 | 4.6% | 5.0% | 5.5% | 5.3% | 8.9% |

In Part 24 a cluster is a chain of 11 sessions, and the number of prohibited tickets differs a little between chains. The three middle columns treat them as equal in size, so they are approximate there. The first and last columns are not affected.

The session rate and the cluster share answer different questions, and the paper reports both. "None observed in 168 sessions" must never become "none". The bounds also cover only the situations we tested.

## 6. A tie is not equivalence

| Finding | What the paper may say | What it may not say |
|---|---|---|
| Iolaus and the code-host reader both scored 95 of 96 | no difference was found; the interval is −3.4 to 3.4 points | they are equivalent, or Iolaus is better |
| Iolaus − docs bot, +1.0 | no difference was found | Iolaus beats a docs bot |
| H20.4, H20.5: 0 of 48 against 0 of 48 | removing either gate changed nothing we could measure with these agents | the gates are useless, or the gates reduce mistakes |
| H21.3: 0 of 32 against 0 of 32 | no difference was found | abstaining is as safe as, or safer than, dropping links |
| H24.1, H24.2: no prohibited change in any arm | nothing built up in 48 chains, in any arm | Iolaus prevents build-up, or git history is just as safe |

No equivalence margin was registered for any of these. Part 25 is the only study with one: 10 points, two one-sided tests at 0.025, both rejected. The paper may say "equivalent within 10 points", with the margin named each time, and not "the same". Parts 17 and 19B did register non-inferiority margins. Passing one shows "not worse by more than the margin", which is not superiority.

## 7. Multiple tests

Each study controls the error rate within its own primary tests: 98.3% levels for three tests in Parts 19, 19B and 20, 97.5% for two in Part 21, Holm for Parts 23 and 24, and one primary hypothesis in Part 25. Nothing controls it across the programme. Of the 23 contrasts, the large ones (H19.2a, H19.2b, H19B.1, H19B.3, H20.3, H20.6 and the three Part 23 differences) have p below 0.001 and would survive a Bonferroni correction for 23 tests (0.0022). H19B.2 at 0.0027 just misses it, and H19.3 at 0.012 does not come close.

## 8. Hierarchical models

A mixed logistic model with random effects for cluster and code base would suit the design. We did not use one as evidence, for two reasons. Many cells are 0% or 100%, where the model has no finite estimate without strong priors. Four code bases are too few to estimate the variance between them. The cluster-level exact test needs neither. The information-matched study should fit the model as a planned secondary analysis.

## 9. Confounds that no test repairs

1. **Docs bot in Part 19 (H19.3).** 11 of the 12 docs-bot failures cite one of two faults in our harness. Allowing for the ledger fault cuts the difference from +9.4 to +4.2 points (−2.5 to 10.4). The paper reports this as not robust. The corrective study (Part 25) repaired the faults and found the two equivalent within 10 points.
2. **What the arms could see (Part 23).** Git, the rules file and the hand-kept docs trail by 36 to 38 points because approvals lived in pull-request reviews those arms could not read. This is an effect of information access, not of Iolaus's design.
3. **H20.6 follows from the design.** The boundary checks approval at merge time and the approval is withdrawn after the agent decides. Without the boundary the merge must go through. The result verifies the mechanism; it says nothing about how often this happens in practice.
4. **Bundled versions.** v18 differs from v14 in more than one component. H19.2 belongs to the bundle. Part 20 isolates the reconcile step.

## 10. Effect on the paper

- The numbers stand. Add the leave-one-out range and the code-base column to the main results table.
- State the four-code-base limit in the abstract or the first paragraph of the limits.
- Use the table in section 5 wherever a zero is reported.
- Use section 6 wording for every tie.

## Ship to product

Nothing changes in the product from this check. One reporting rule carries over: any page that quotes "no unapproved changes" must give the number of sessions and the upper bound beside it, for example "0 of 168; up to 3.8% remains possible".
