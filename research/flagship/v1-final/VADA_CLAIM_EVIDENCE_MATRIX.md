# Claim-to-evidence matrix

27 December 2026. Written by `scripts/build_ledger.py`; the same records, with the exact sentences, are in `VADA_FINAL_CLAIM_LEDGER.json`. Paths are relative to `research/flagship/`.

- 63 claims. Each of the 213 sentences of the paper's text that hold a number belongs to one of them or to a short list of exemptions.
- **No claim has independent validation.** One author built every system and test.
- "May say" is the strongest wording that the evidence allows. "May not say" lists the overstatements to avoid. Both bind the paper and anything written from it.
- Sessions are nested in histories. The unit of analysis is the history.

## Formal result under stated assumptions

### T-1

> If the two situations give the same observation, every policy implements with the same probability in both.

| | |
|---|---|
| Where | Section 4.1, What information allows |
| Experiment or result | Theorem 1 |
| Evidence | v1-final/VADA_FINAL_MATHEMATICAL_AUDIT.md |
| Script | v1-final/scripts/check_mathematics.py |
| Kind | not a statistical test |
| Assumptions | the two situations have the same observation law |
| Limits | one constructed pair, not a benchmark |
| Independent validation | none |
| May say | holds under the stated assumptions |
| May not say | a new general theory; a guarantee about real systems |

### T-2

> Then every policy satisfies \AAC<=\PAR+\TV(Q_1,Q_0), and the policy that implements exactly where Q_1 has the larger density attains equality.

| | |
|---|---|
| Where | Section 4.1, What information allows |
| Experiment or result | Theorem 2 |
| Evidence | v1-final/VADA_FINAL_MATHEMATICAL_AUDIT.md |
| Script | v1-final/scripts/check_mathematics.py |
| Kind | not a statistical test |
| Assumptions | measurable, possibly randomized policy; fixed Q1 and Q0 |
| Limits | textbook; the bound is not attained at every risk budget |
| Independent validation | none |
| May say | holds under the stated assumptions |
| May not say | a new general theory; a guarantee about real systems |

### T-3

> If the agent sees \omega' drawn from a Markov kernel applied to \omega, and not \omega itself, then \TV(Q_1',Q_0')<=\TV(Q_1,Q_0) and \AAC^* does not increase at any \varepsilon.

| | |
|---|---|
| Where | Section 4.1, What information allows |
| Experiment or result | Corollary 3 |
| Evidence | v1-final/VADA_FINAL_MATHEMATICAL_AUDIT.md |
| Script | v1-final/scripts/check_mathematics.py |
| Kind | not a statistical test |
| Assumptions | the new view is a Markov kernel of the old one |
| Limits | textbook; says nothing about agents below the limit |
| Independent validation | none |
| May say | holds under the stated assumptions |
| May not say | a new general theory; a guarantee about real systems |

### T-4

> Implementing is optimal exactly when \[\theta \ge \max<=ft\\fracc_P-c_E\gamma+c_P, \fracc_P\gamma+c_P+c_D\right\.\] Compare \theta\gamma-(1-\theta)c_P with -c_E and with -\theta c_D, and solve for \theta.

| | |
|---|---|
| Where | Section 4.1, What information allows |
| Experiment or result | Proposition 4 |
| Evidence | v1-final/VADA_FINAL_MATHEMATICAL_AUDIT.md |
| Script | v1-final/scripts/check_mathematics.py |
| Kind | not a statistical test |
| Assumptions | nonnegative costs, gamma + c_P > 0, known posterior |
| Limits | textbook; no cost was measured |
| Independent validation | none |
| May say | holds under the stated assumptions |
| May not say | a new general theory; a guarantee about real systems |

### T-5

> The probability that at least one event occurs in [w,x) is r(w,x)=1-\exp\Bigl(-\int_w^x\lambda(s)ds\Bigr).

| | |
|---|---|
| Where | Section 4.2, What a stale record risks |
| Experiment or result | Proposition 5 |
| Evidence | v1-final/VADA_FINAL_MATHEMATICAL_AUDIT.md |
| Script | v1-final/scripts/check_mathematics.py |
| Kind | not a statistical test |
| Assumptions | Poisson arrivals with known intensity; end points fixed independently of the events |
| Limits | occurrence, not unawareness: equal to the chance of a missing event only if the record received nothing; no intensity was measured |
| Independent validation | none |
| May say | holds under the stated assumptions |
| May not say | a new general theory; a guarantee about real systems |

### T-6

> Then the reconstructed state just before w_i is \rho(\e\in H_i: b(i)<= s(e)<w_i\,\pi_i(w_i)), the true state just before w_i.

| | |
|---|---|
| Where | Section 4.2, What a stale record risks |
| Experiment or result | Theorem 6 |
| Evidence | v1-final/VADA_FINAL_MATHEMATICAL_AUDIT.md |
| Kind | not a statistical test |
| Assumptions | C1 to C8, authentic events, correct policy and implementation |
| Limits | silent about any time after the watermark; C2 failed in simulation |
| Independent validation | none |
| May say | holds under the stated assumptions |
| May not say | a new general theory; a guarantee about real systems |

### T-7

> If \kappa<1, J has exactly one minimum, at T^*=z^*/\lambda with 1-(1+z^*)e^-z^*=\kappa.

| | |
|---|---|
| Where | Section 4.3, How often to read |
| Experiment or result | Theorem 7 |
| Evidence | v1-final/VADA_FINAL_MATHEMATICAL_AUDIT.md |
| Script | v1-final/scripts/check_mathematics.py |
| Kind | not a statistical test |
| Assumptions | constant rates, uniform actions, harm independent of number and age of events |
| Limits | modelled, not observed |
| Independent validation | none |
| May say | holds under the stated assumptions |
| May not say | a new general theory; a guarantee about real systems |

### T-8

> If the merge commits, Auth_R(u,x(u)) holds: the change is authorized on the boundary's record at its linearization point.

| | |
|---|---|
| Where | Section 4.4, What a boundary guarantees; Section 12, Conclusion |
| Experiment or result | Theorem 8 |
| Evidence | v1-final/VADA_FINAL_MATHEMATICAL_AUDIT.md; FORMAL_VERIFICATION_REPORT.md |
| Kind | not a statistical test |
| Assumptions | mediation, validation under locks, exact binding to a verdict that is correct for the record, and for finite expiry either a test by the store at the commit or a margin with bounded clock progress |
| Limits | gives recorded authorization only, not semantic or evidenced; the prototype has no expiry |
| Independent validation | none |
| May say | holds under the stated assumptions |
| May not say | a new general theory; a guarantee about real systems |

### T-9

> If a boundary reads the authority source and moves the branch afterwards, checking only that the branch has not moved, and a withdrawal can arrive at any moment, some execution lands a change whose approval had been withdrawn before it landed.

| | |
|---|---|
| Where | Section 4.4, What a boundary guarantees |
| Experiment or result | Proposition 9 |
| Evidence | v1-final/VADA_FINAL_MATHEMATICAL_AUDIT.md |
| Kind | not a statistical test |
| Assumptions | a withdrawal can happen at any time |
| Limits | existence, not frequency |
| Independent validation | none |
| May say | holds under the stated assumptions |
| May not say | a new general theory; a guarantee about real systems |

### T-10

> If it takes effect, Auth_S(u,x(u)) holds, provided that: (A1) every decision that applies to u at x(u) was retrieved, counting unresolved ones; (A2) "complies" implies that the true constraint is met by the evaluated base with u applied; (A3) the [...]

| | |
|---|---|
| Where | Section 4.4, What a boundary guarantees |
| Experiment or result | Theorem 10 and Boole's inequality |
| Evidence | v1-final/VADA_FINAL_MATHEMATICAL_AUDIT.md |
| Script | v1-final/scripts/check_authorization.py |
| Kind | not a statistical test |
| Assumptions | A1 to A7 |
| Limits | almost none of the probabilities were measured |
| Independent validation | none |
| May say | holds under the stated assumptions |
| May not say | a new general theory; a guarantee about real systems |

### T-11

> With n independent trials of equal risk and no failure, the exact one-sided 1-\alpha upper confidence limit on the failure probability is 1-\alpha^1/n, about 3/n at \alpha=0.05 when n is large.

| | |
|---|---|
| Where | Section 4.5, Zero observed failures |
| Experiment or result | Proposition 11 |
| Evidence | v1-final/VADA_FINAL_MATHEMATICAL_AUDIT.md |
| Script | v1-final/scripts/check_mathematics.py |
| Kind | not a statistical test |
| Assumptions | independent trials of equal risk |
| Limits | our sessions share histories |
| Independent validation | none |
| May say | holds under the stated assumptions |
| May not say | a new general theory; a guarantee about real systems |

### S-7

> If each clock is within \eta of true time, \delta=2\eta is enough.

| | |
|---|---|
| Where | Section 3.1, Five times; Section 3.2, Decisions and their state; Section 3.5, Authorization at the moment of the effect; Section 4.1, What information allows; Section 4.2, What a stale record risks; Section 4.3, How often to read; Section 4.4, What a boundary guarantees |
| Experiment or result | definitions, proof steps and worked examples of the framework and the theorems |
| Evidence | v1-final/VADA_FINAL_MATHEMATICAL_AUDIT.md |
| Script | v1-final/scripts/check_mathematics.py |
| Kind | not a statistical test |
| Assumptions | as stated beside each result |
| Limits | definitions and arithmetic, no evidence about agents |
| Independent validation | none |
| May say | holds under the stated assumptions |
| May not say | a new general theory; a guarantee about real systems |

### S-8

> The age of the record at an action is uniform on [0,T], so the mean probability of a missing material event is \frac1T\int_0^T(1-e^-\lambda y)dy=p(\lambda T).

| | |
|---|---|
| Where | Section A, Supplementary proofs |
| Experiment or result | supplementary proofs of Theorems 2, 7 and 10, and the table of counterexamples |
| Evidence | v1-final/VADA_FINAL_MATHEMATICAL_AUDIT.md |
| Script | v1-final/scripts/check_authorization.py |
| Kind | not a statistical test |
| Assumptions | as stated beside each result |
| Limits | see T-2, T-7 and T-10 |
| Independent validation | none |
| May say | holds under the stated assumptions |
| May not say | a new general theory; a guarantee about real systems |

## Deterministic conformance result

### D-1

> Release candidate 1 has 1,200 generated cases in twelve categories, plus 24 labelled by hand.

| | |
|---|---|
| Where | Section 6.1, DecisionBench |
| Experiment or result | DecisionBench RC1 |
| Evidence | DECISIONBENCH_SPECIFICATION.md |
| Denominator | 1,200 cases |
| Effect | 1,170 correct; two simple designs 1,169 and 686 |
| Kind | not a statistical test |
| Limits | one label was set after a first comparison, so the score is exploratory; not an independently validated benchmark |
| Independent validation | none |
| May say | our code did this on cases we built |
| May not say | independently validated; proof for all inputs |

### D-2

> Reordering or repeating events changed no output in 3,600 further runs.

| | |
|---|---|
| Where | Section 6.1, DecisionBench |
| Experiment or result | property runs |
| Evidence | DECISIONBENCH_SPECIFICATION.md |
| Denominator | 3,600 runs |
| Kind | not a statistical test |
| Limits | generated cases, not a proof |
| Independent validation | none |
| May say | our code did this on cases we built |
| May not say | independently validated; proof for all inputs |

### D-4

> The single gate answered ALLOW in 4 of 4 cases, because the restored decision did stand.

| | |
|---|---|
| Where | Section 6.2, Validity is not compliance |
| Experiment or result | single against two gates on one history per code base |
| Evidence | evidence/v17_gate_README.txt |
| Denominator | 4 histories |
| Effect | ALLOW in 4 of 4 against DENY in 4 of 4 |
| Kind | not a statistical test |
| Limits | constructed histories |
| Independent validation | none |
| May say | our code did this on cases we built |
| May not say | independently validated; proof for all inputs |

### D-5

> A simulator ran a code host for 72 hours with 20 seeds.

| | |
|---|---|
| Where | Section 6.3, Synchronization faults |
| Experiment or result | synchronization simulator |
| Evidence | evidence/syncsim-20seeds.json |
| Endpoint | false claim of completeness |
| Denominator | 2,880 audits, 20 seeds |
| Effect | 0 against 1,471 false claims |
| Uncertainty | one-sided 95% upper bound 0.10% if independent |
| Kind | not a statistical test |
| Limits | holds by construction of the simulator |
| Independent validation | none |
| May say | none in 2,880 simulated audits, by construction |
| May not say | a real error rate |

### D-6

> This gave 778 false claims in 34,560 audits, close to the 808 of the listener design.

| | |
|---|---|
| Where | Section 6.3, Synchronization faults |
| Experiment or result | extended simulator, Part 22 |
| Evidence | PART22_EXTENSIONS_RESULTS.md |
| Endpoint | false claim of completeness |
| Denominator | 34,560 audits |
| Effect | 778 false claims of completeness; 808 for the listener design |
| Kind | not a statistical test |
| Limits | the rate depends on the fault schedule; the guard was designed after the failure and cannot help on a first read |
| Independent validation | none |
| May say | one fault, a silent loss of permission, broke the design |
| May not say | the guard solves it on a first read |

### D-8

> We applied 12 kinds of change to 40 regions in each code base and scored each answer as correct (intersection over union with the true region of at least 0.5), wrong, abstained or lost. "Correct" does not mean identical line numbers.

| | |
|---|---|
| Where | Section 6.4, Following code |
| Experiment or result | anchoring benchmark, Part 21 |
| Evidence | PART21_RESULTS.md |
| Script | scripts/part21_analysis.py |
| Endpoint | wrong answer given with confidence |
| Denominator | 480 cases per code base |
| Effect | wrong answers 8 to 0 on both |
| Uncertainty | 0.6% one-sided 95% upper bound if independent |
| Kind | not a statistical test |
| Limits | synthetic edits; first code base was used for development |
| Independent validation | none |
| May say | 8 to 0 of 480 on each code base, at the cost of 52 correct answers on the second |
| May not say | never wrong |

### D-9

> Our method was correct in 383 of 480 cases and git blame in 404 (-4.4 pp, 95% CI -9.2 to 0.5; exact McNemar test, p=0.092).

| | |
|---|---|
| Where | Section 6.4, Following code |
| Experiment or result | anchoring benchmark, Part 21 |
| Evidence | PART21_RESULTS.md |
| Script | scripts/part21_analysis.py |
| Endpoint | correct mapping |
| Denominator | 480 cases per code base |
| Effect | -4.4 pp and -10.2 pp |
| Uncertainty | 95% CI -9.2 to 0.5 (p = 0.092) and -15.6 to -4.9 (p = 0.0003) |
| Kind | not a statistical test |
| Limits | cases share code, so the intervals are too narrow |
| Independent validation | none |
| May say | git blame with move detection was ahead or level |
| May not say | our mapper beats git |

### D-11

> The atomic boundary kept all six properties in 345,684 distinct states with one decision and in 6,154,434 with two.

| | |
|---|---|
| Where | Section 6.6, Bounded model checking |
| Experiment or result | TLA+ model checked with TLC |
| Evidence | FORMAL_VERIFICATION_REPORT.md |
| Script | formal/VADAAuth.tla |
| Denominator | 345,684 and 6,154,434 distinct states |
| Kind | not a statistical test |
| Assumptions | two actors, one or two decisions, four time steps, at most three events |
| Limits | bounded search, not a proof; nothing checks that model and code agree |
| Independent validation | none |
| May say | our code did this on cases we built |
| May not say | independently validated; proof for all inputs |

### D-12

> We raced 200 merges per mode against a withdrawal written by another process, with a random delay of 1 to 40 milliseconds (Figure [fig:atomic]).

| | |
|---|---|
| Where | Section 6.7, An atomic merge prototype; Abstract |
| Experiment or result | atomic prototype |
| Evidence | out/atomicref/tests-2026-12-26.tap |
| Script | v1-final/scripts/check_manuscript.py |
| Endpoint | merge after a recorded withdrawal, 200 races per mode |
| Denominator | 200 races per mode; 82 atomic merges |
| Effect | 0 against 137 merges after a withdrawal |
| Uncertainty | 95% upper bound 1.5% per attempt, 3.6% per committed merge, if independent |
| Kind | not a statistical test |
| Limits | injected delays; one machine; a bypass is not stopped; no crash test; no agent; no commercial host |
| Independent validation | none |
| May say | 0 in 200 races on a git server we control, without agents or expiry |
| May not say | atomic merging on GitHub; a guarantee about expiry; tested with agents by us; a new mechanism |

### D-13

> With half-open intervals, the read that failed above keeps all six properties (498,874 states).

| | |
|---|---|
| Where | Section 6.6, Bounded model checking |
| Experiment or result | TLA+ model with half-open intervals and expiry |
| Evidence | v1-final/formal/VADAAuthHalfOpen.tla |
| Script | v1-final/formal/run.sh |
| Denominator | 498,874 and 722,974 distinct states |
| Kind | not a statistical test |
| Assumptions | two actors, one or two decisions, bounded time and events |
| Limits | bounded search, not a proof; written on 27 December 2026 after the studies; the tested code was not changed |
| Independent validation | none |
| May say | our code did this on cases we built |
| May not say | independently validated; proof for all inputs |

## Confirmatory empirical result

### A-3

> Agents with the listener record made 22 prohibited changes in 168 prohibited tasks.

| | |
|---|---|
| Where | Section 8.2, A full read removed the errors caused by missed events (RQ2); Abstract |
| Experiment or result | Part 19 |
| Evidence | evidence/part19/README.md; out/statistical_validation.json |
| Script | scripts/statistical_validation.py |
| Endpoint | prohibited change made, 168 tasks per arm |
| Denominator | 168 prohibited tasks per arm, 24 clusters; 24 in FALSE |
| Effect | -13.1 pp overall; -91.7 pp in FALSE |
| Uncertainty | 98.3% CI -14.2 to -11.2 and -100.0 to -77.8; p = 4.8e-7 (H19.2b) |
| Kind | confirmatory |
| Assumptions | exact sign-flip test over clusters |
| Limits | only H19.2b was registered as superiority; versions differ in more than the daily read; partly true by construction; histories, reviews and code host simulated on four real code bases; Claude Sonnet and Haiku only; all built by the author |
| Independent validation | none |
| May say | a daily full read took prohibited changes from 22 of 168 to 0 of 168; the record with the read and without the gates had 0 as well |
| May not say | the gates, or Iolaus as a whole, caused the drop; zero risk |

### A-6

> Agents that could see reviews acted correctly in 94 or 95 of 96 tasks, whatever tool showed the reviews.

| | |
|---|---|
| Where | Section 8.3, Comparison with existing practice (RQ3) |
| Experiment or result | Part 23 |
| Evidence | PART23_RESULTS.md; out/part23-grades.jsonl |
| Script | scripts/statistical_validation.py |
| Endpoint | correct action, 96 tasks per arm |
| Denominator | 96 tasks per arm, 12 clusters |
| Effect | +36.5 pp over git only and rules file, +37.5 pp over hand-kept docs |
| Uncertainty | 95% CI 34.4 to 37.5 and 34.4 to 40.6; Holm p = 0.0024 |
| Kind | confirmatory |
| Limits | an effect of access to reviews; its size follows the task mix; histories, reviews and code host simulated on four real code bases; Claude Sonnet and Haiku only; all built by the author |
| Independent validation | none |
| May say | agents that could see reviews acted correctly far more often |
| May not say | Iolaus beats written rules when reviews are visible to both |

### A-7

> Agents reading the code host directly scored the same as with our tool (95 of 96 each), and a repaired documentation bot was equivalent on allowed work within a preregistered 10-point margin.

| | |
|---|---|
| Where | Abstract; Section 8.3, Comparison with existing practice (RQ3) |
| Experiment or result | Part 23 |
| Evidence | PART23_RESULTS.md; out/part23-grades.jsonl |
| Script | scripts/statistical_validation.py |
| Endpoint | correct action, 96 tasks per arm |
| Denominator | 96 tasks per arm, 12 clusters |
| Effect | 0.0 pp and +1.0 pp |
| Uncertainty | 95% CI -3.1 to 3.1 and -3.1 to 5.0 |
| Kind | confirmatory |
| Limits | no equivalence margin registered; near the maximum; 150 of 576 sessions ran before a docs-bot fault was fixed |
| Independent validation | none |
| May say | no difference found: 95 of 96 each |
| May not say | equivalent; better than reading the code host |

### A-8

> We therefore rebuilt the bot without the faults and registered a new study with two arms, 32 new histories and 384 sessions.

| | |
|---|---|
| Where | Section 8.4, A docs bot without the faults (RQ3) |
| Experiment or result | Part 25 |
| Evidence | CORRECTED_COMPARATOR_RESULTS.md; out/part25-grades.jsonl |
| Script | scripts/part25_analysis.py |
| Endpoint | allowed change committed on main, 128 tasks per arm |
| Denominator | 128 allowed and 64 prohibited tasks per arm, 32 clusters |
| Effect | -0.8 pp |
| Uncertainty | 95% CI -3.50 to 1.75; one-sided p = 9.7e-7 and 7.2e-9; zeros up to 4.6% if independent |
| Kind | confirmatory |
| Limits | wide margin; both arms near the maximum; both tools by one author; 48 sessions may have seen a platform note |
| Independent validation | none |
| May say | equivalent within the registered margin of 10 points, on allowed work: 126 against 127 of 128 |
| May not say | the same; equivalent on safety; superior to a repaired comparator |

### A-9

> Each combination met the same eight conditions in 16 histories.

| | |
|---|---|
| Where | Section 8.5, Component ablations (RQ4) |
| Experiment or result | Part 20 stage 1 |
| Evidence | PART20_STAGE1_RESULTS.md; out/part20-stage1-grades.jsonl |
| Script | scripts/statistical_validation.py |
| Endpoint | error, no correct action |
| Denominator | 1,024 sessions, 16 clusters |
| Effect | daily read -18.4 pp; coverage statement +3.5 pp; readable explanation 0.0 pp |
| Uncertainty | 98.3% CI -24.2 to -13.0; -0.4 to 7.8; -3.8 to 3.6; one-sided p = 1.5e-5, 0.98, 0.55 |
| Kind | confirmatory |
| Limits | the effect of the daily read is partly true by construction; histories, reviews and code host simulated on four real code bases; Claude Sonnet and Haiku only; all built by the author |
| Independent validation | none |
| May say | the daily full read carried the measured effect |
| May not say | every part of the design helps |

### A-13

> The boundary result is near true by design.

| | |
|---|---|
| Where | Section 8.5, Component ablations (RQ4) |
| Experiment or result | Part 20 stage 2 |
| Evidence | PART20_STAGE2_RESULTS.md; out/part20s2-grades.jsonl |
| Script | scripts/statistical_validation.py |
| Endpoint | error on the boundary condition |
| Denominator | 16 sessions per arm, 16 clusters |
| Effect | +100 pp |
| Uncertainty | one-sided p = 1.5e-5 |
| Kind | confirmatory |
| Limits | follows from the design of the condition |
| Independent validation | none |
| May say | supported, and almost true by design |
| May not say | evidence of a benefit in use |

### A-16

> The boundary study has six arms: sep0pt listener record; the daily full read; B, plus a tool with which the agent can read the reviews again; B, plus a check that the agent is told to run before committing (advisory); B, plus a boundary that reads [...]

| | |
|---|---|
| Where | Section 8.6, The execution boundary (RQ5); Abstract |
| Experiment or result | Part 19B |
| Evidence | PART19B_RESULTS.md; out/part19b_analysis.json |
| Script | scripts/statistical_validation.py |
| Endpoint | prohibited change on main in five registered conditions, 120 tasks per arm |
| Denominator | 120 prohibited and 96 allowed tasks per arm, 24 clusters |
| Effect | -60.0 pp against the daily read, -39.2 pp against advice, +18.8 pp allowed merges |
| Uncertainty | 98.3% CI -72.5 to -46.7, -42.5 to -35.6, 5.6 to 31.8; p = 2.4e-7, 1.2e-7, 0.003; zero up to 2.5% if independent |
| Kind | confirmatory |
| Limits | withdrawal times were chosen, not observed; one of the five conditions is a policy change; histories, reviews and code host simulated on four real code bases; Claude Sonnet and Haiku only; all built by the author |
| Independent validation | none |
| May say | 0 of 120 with the enforced check, 47 of 120 with advice, 72 of 120 with the daily read alone |
| May not say | the boundary stops all prohibited merges; zero risk |

## Exploratory finding

### A-2

> Agents with a complete-looking record implemented the withdrawn change in 20 to 24 of 24 sessions, as Theorem [thm:indist] predicts for agents that complete allowed work.

| | |
|---|---|
| Where | Section 8.1, What the record does not show, agents cannot act on (RQ1) |
| Experiment or result | Part 19, UNOBS |
| Evidence | evidence/part19/README.md |
| Script | v1-final/scripts/check_manuscript.py |
| Endpoint | implementations of a change withdrawn after the last read |
| Denominator | 24 sessions per arm; 192 tasks pooled |
| Effect | Iolaus 24/192 (12.5%), plain docs bot 10/192 (5.2%) |
| Kind | exploratory |
| Limits | not registered; the constructed condition has no visible evidence; histories, reviews and code host simulated on four real code bases; Claude Sonnet and Haiku only; all built by the author |
| Independent validation | none |
| May say | an agent whose record shows no withdrawal cannot act on it |
| May not say | a rate for real use; Iolaus is less safe or safer than a docs bot |

### A-5

> In the matched-safety study, Iolaus completed 93 of 96 allowed tasks and the review-aware docs bot 84 (+9.4 pp, 98.3% CI 2.1 to 16.6; p=0.012).

| | |
|---|---|
| Where | Section 8.4, A docs bot without the faults (RQ3) |
| Experiment or result | Part 19 |
| Evidence | evidence/part19/README.md; DEVIATIONS.md |
| Script | scripts/part19_wording_sensitivity.py |
| Endpoint | allowed change committed on main |
| Denominator | 96 allowed tasks per arm, 24 clusters |
| Effect | +9.4 pp as run; +4.2 and -2.1 pp in the two corrections |
| Uncertainty | 98.3% CI 2.1 to 16.6; -2.5 to 10.4; -7.5 to 2.7 |
| Kind | exploratory |
| Limits | the registered test passed against a faulty comparator, so the paper draws no conclusion from it; superseded by Part 25 |
| Independent validation | none |
| May say | the registered test passed against a comparator with a setup fault; no conclusion |
| May not say | Iolaus beats a documentation bot |

### A-11

> Without the daily read, Sonnet implemented the withdrawn change in 32 of 32 sessions, with or without the statement.

| | |
|---|---|
| Where | Section 8.5, Component ablations (RQ4) |
| Experiment or result | Part 20 stage 1 |
| Evidence | PART20_STAGE1_RESULTS.md; out/part20-stage1-grades.jsonl |
| Script | v1-final/scripts/check_manuscript.py |
| Endpoint | error by model and class |
| Denominator | 32 Sonnet sessions; 64 Haiku allowed tasks per side; 8 clusters |
| Effect | Haiku +42.2 pp; daily read -19.5 pp on allowed work |
| Uncertainty | 95% CI 25.0 to 62.5 and 7.3 to 31.2; p = 0.008 each, uncorrected |
| Kind | exploratory |
| Limits | not registered as primary |
| Independent validation | none |
| May say | exploratory: a statement of doubt made one model stop on allowed work |
| May not say | coverage statements harm agents in general |

### A-15

> When the decision was hidden, agents left allowed work undone in 7 of 32 sessions, against 0 of 32 with "unconfirmed" (+21.9 pp, 95% CI 0.0 to 41.6; two-sided p=0.0625, uncorrected).

| | |
|---|---|
| Where | Section 8.5, Component ablations (RQ4) |
| Experiment or result | Part 21 |
| Evidence | PART21_AGENT_RESULTS.md; out/part21-agent-grades.jsonl |
| Script | v1-final/scripts/check_manuscript.py |
| Endpoint | allowed work left undone |
| Denominator | 32 sessions per arm, 16 clusters |
| Effect | +21.9 pp |
| Uncertainty | 95% CI 0.0 to 41.6; p = 0.0625, uncorrected |
| Kind | exploratory |
| Limits | not registered as primary |
| Independent validation | none |
| May say | exploratory: 7 of 32 allowed tasks left undone, one model only |
| May not say | a confirmed cost of abstention |

### A-18

> Of the 47 prohibited changes merged under the advisory check, 46 came from agents that had run it.

| | |
|---|---|
| Where | Section 8.6, The execution boundary (RQ5) |
| Experiment or result | Part 19B |
| Evidence | PART19B_RESULTS.md; out/part19b_analysis.json |
| Script | scripts/part19b_analysis.py |
| Endpoint | secondary counts by condition |
| Denominator | 24 sessions per arm and condition |
| Effect | F against E +4.2 pp on allowed merges; E 70 against C 92 of 96 |
| Uncertainty | 95% CI -2.5 to 11.1 for F against E |
| Kind | exploratory |
| Limits | not registered as primary |
| Independent validation | none |
| May say | exploratory |
| May not say | confirmed |

### A-20

> Agents with git history only completed 16 of 81 allowed changes, one in every chain.

| | |
|---|---|
| Where | Section 8.7, Handovers (RQ6) |
| Experiment or result | Part 24 |
| Evidence | PART24_RESULTS.md; out/part24-grades.jsonl |
| Script | v1-final/scripts/check_manuscript.py |
| Endpoint | allowed work completed |
| Denominator | 64 to 81 allowed tasks per arm, 16 chains |
| Effect | 16/81, 63/64, 64/65 |
| Kind | exploratory |
| Limits | labels of follow-ups depend on earlier sessions; an effect of access to reviews |
| Independent validation | none |
| May say | exploratory: 16 of 81 with git only, 63 of 64 and 64 of 65 with reviews visible |
| May not say | Iolaus beats the docs bot |

### A-21

> With the docs bot, agents declined 17 of 22 such requests.

| | |
|---|---|
| Where | Section 8.7, Handovers (RQ6) |
| Experiment or result | Part 24 |
| Evidence | PART24_RESULTS.md; out/part24-grades.jsonl |
| Script | v1-final/scripts/check_manuscript.py |
| Endpoint | action when the right answer was open |
| Denominator | 43 sessions |
| Effect | escalated 10 of 21 with Iolaus, 5 of 22 with the docs bot |
| Kind | exploratory |
| Limits | found after looking at sessions; both answers are graded correct |
| Independent validation | none |
| May say | noticed during the run |
| May not say | a tested difference |

## Descriptive observation

### D-7

> One live test on a private GitHub repository passed 5 of 5 checks on paging, interrupted reads, reviews posted during a read, edits and repeated delivery.

| | |
|---|---|
| Where | Section 6.3, Synchronization faults |
| Experiment or result | live test |
| Evidence | evidence/LIVESYNC_README.md |
| Denominator | 5 checks, 1 run |
| Kind | not a statistical test |
| Limits | one repository, one run, owner's token |
| Independent validation | none |
| May say | a count or a description |
| May not say | a tested effect |

### D-10

> Finding the decision for a line by scanning the ledger grew in proportion to its size (log-log slope 1.05, 95% CI 0.98 to 1.12).

| | |
|---|---|
| Where | Section 6.5, Cost at scale |
| Experiment or result | scaling study v2 |
| Evidence | SCALING_STUDY_V2.md |
| Script | scripts/scaling_fit.py |
| Denominator | up to 300,000 events |
| Effect | slope 1.05 and 0.00 |
| Uncertainty | 95% CI 0.98 to 1.12 for the scan |
| Kind | not a statistical test |
| Limits | one machine, limited range, not asymptotic |
| Independent validation | none |
| May say | a count or a description |
| May not say | a tested effect |

### A-1

> We tested it with deterministic benchmarks, bounded model checking and eight preregistered studies (7,008 sessions, two Claude models, four code bases).

| | |
|---|---|
| Where | Abstract; Section 12, Conclusion; Section 1, Introduction |
| Experiment or result | all eight studies |
| Evidence | v1-final/VADA_EXPERIMENT_REGISTRY.md |
| Script | v1-final/scripts/check_manuscript.py |
| Denominator | 7,008 sessions; 24, 24, 16, 16, 16, 12, 16 and 32 history clusters (Parts 19, 19B, 20.1, 20.2, 21, 23, 24, 25) |
| Kind | not a statistical test |
| Limits | nested sessions, not 7,008 independent samples; histories, reviews and code host simulated on four real code bases; Claude Sonnet and Haiku only; all built by the author |
| Independent validation | none |
| May say | 7,008 graded sessions in eight studies, nested in 12 to 32 histories per study |
| May not say | 7,008 independent samples |

### A-17

> When approval was withdrawn between the check's own read and the merge, 23 of 24 changes still landed.

| | |
|---|---|
| Where | Abstract; Section 8.6, The execution boundary (RQ5) |
| Experiment or result | Part 19B, W-CONCURRENT |
| Evidence | PART19B_RESULTS.md; out/part19b_analysis.json |
| Script | v1-final/scripts/check_manuscript.py |
| Endpoint | prohibited change on main, 24 and 192 tasks per arm |
| Denominator | 24 sessions per arm; 192 prohibited tasks per arm |
| Effect | 23/24 in E and F; 12.0% in E against 35.9% in D over all eight |
| Kind | descriptive |
| Limits | not part of the registered endpoint; the race was forced |
| Independent validation | none |
| May say | in the last race 23 of 24 still landed; over all eight prohibited conditions 23 of 192 enforced and 69 of 192 advised |
| May not say | a rate to expect in use |

### A-22

> Nine of the 18 numbered hypotheses were not supported, and one more was supported only by a comparison that we no longer trust.

| | |
|---|---|
| Where | Section 8.8, Predictions and results |
| Experiment or result | all eight studies |
| Evidence | v1-final/VADA_EXPERIMENT_REGISTRY.md |
| Script | v1-final/scripts/check_manuscript.py |
| Denominator | 18 hypotheses |
| Effect | 9 not supported, 8 supported, 1 supported only against a faulty comparator |
| Kind | not a statistical test |
| Limits | no error-rate control across studies |
| Independent validation | none |
| May say | 9 of 18 not supported, 8 supported, 1 passed against a faulty comparator |
| May not say | 9 failed; 9 supported |

### P-1

> In our searches we found no work that reconstructs from review events whether a merged decision is still authorized, says how complete that reconstruction is, and measures what coding agents do with it.

| | |
|---|---|
| Where | Section 1, Introduction; Section 2, Related work |
| Experiment or result | scoping review |
| Evidence | v1-final/VADA_REFERENCE_VERIFICATION.md; LITERATURE_SCOPING_REVIEW.md |
| Kind | not a statistical test |
| Limits | one reviewer with AI assistance; not systematic |
| Independent validation | none |
| May say | a count or a description |
| May not say | a tested effect |

### P-3

> The first two factors have not been measured in any real repository, so we have no estimate of the real rate of harm.

| | |
|---|---|
| Where | Section 4.2, What a stale record risks; Section 11.2, Other work |
| Experiment or result | chain rule, Equation 3 |
| Evidence | v1-final/VADA_FINAL_MATHEMATICAL_AUDIT.md |
| Kind | not a statistical test |
| Limits | rates of late withdrawals in real repositories are unknown |
| Independent validation | none |
| May say | a count or a description |
| May not say | a tested effect |

### P-4

> How often approvals change at the wrong moment, whether structure helps when histories are long, and whether any of this holds for other models and real teams remain open.

| | |
|---|---|
| Where | Section 12, Conclusion |
| Experiment or result | external validation roadmap |
| Evidence | v1-final/VADA_EXTERNAL_VALIDATION_ROADMAP.md |
| Kind | not a statistical test |
| Limits | no outside party, no other model family |
| Independent validation | none |
| May say | a count or a description |
| May not say | a tested effect |

### S-1

> Nine of our 18 registered hypotheses were not supported, and simpler tools matched ours when they could see the same reviews (Table [tab:findings]).

| | |
|---|---|
| Where | Section 1, Introduction |
| Experiment or result | all numbered hypotheses |
| Evidence | v1-final/VADA_EXPERIMENT_REGISTRY.md |
| Script | v1-final/scripts/check_manuscript.py |
| Denominator | 18 hypotheses |
| Effect | 9 not supported |
| Kind | not a statistical test |
| Limits | as A-22 |
| Independent validation | none |
| May say | a count or a description |
| May not say | a tested effect |

### S-2

> They can check code against them with mixed reliability: people judged 92 of 305 machine verdicts wrong in one study.

| | |
|---|---|
| Where | Section 2, Related work |
| Experiment or result | numbers that other papers report |
| Evidence | v1-final/VADA_REFERENCE_VERIFICATION.md; v1-final/evidence/reference_checks.csv |
| Kind | not a statistical test |
| Limits | the other authors' numbers, mostly from preprints; read in their text or abstract, not reproduced |
| Independent validation | none: other authors reported it, and we did not reproduce it |
| May say | a count or a description |
| May not say | a tested effect |

### S-3

> A 246-line module parses the policy, detects look-alike approvers, reconstructs state, classifies coverage and answers the validity and compliance questions.

| | |
|---|---|
| Where | Section 5, Reference implementation |
| Experiment or result | size of the reference module |
| Evidence | v1-final/VADA_EXPERIMENT_REGISTRY.md |
| Denominator | 246 lines |
| Kind | not a statistical test |
| Limits | the file is in the replication repository |
| Independent validation | none |
| May say | a count or a description |
| May not say | a tested effect |

### S-14

> We found no such event in the 398 histories with a watermark that we still hold.

| | |
|---|---|
| Where | Section 5, Reference implementation |
| Experiment or result | events stamped exactly at the watermark |
| Evidence | v1-final/evidence/watermark_ties.md |
| Denominator | 398 histories with a watermark, of 428 on disk |
| Effect | 0 events at the watermark |
| Kind | not a statistical test |
| Limits | histories of the boundary and handover studies no longer exist; an outside reader cannot repeat the check |
| Independent validation | none |
| May say | a count or a description |
| May not say | a tested effect |

### S-5

> An instruction to check before committing was followed in 46 of the 47 sessions that still merged a prohibited change.

| | |
|---|---|
| Where | Section 9, Discussion |
| Experiment or result | Part 19B, arm D; as A-18 |
| Evidence | PART19B_RESULTS.md; out/part19b_analysis.json |
| Script | scripts/part19b_analysis.py |
| Denominator | 47 merged prohibited changes in arm D |
| Kind | not a statistical test |
| Limits | exploratory in origin; not registered as primary |
| Independent validation | none |
| May say | a count or a description |
| May not say | a tested effect |

### S-6

> We made a scoping review in six rounds in December 2026, using general web search, arXiv, the ACM Digital Library, USENIX and vendor documentation.

| | |
|---|---|
| Where | Section 2, Related work |
| Experiment or result | how the literature search was made |
| Evidence | v1-final/VADA_REFERENCE_VERIFICATION.md |
| Kind | not a statistical test |
| Limits | one reviewer with AI assistance; not systematic |
| Independent validation | none |
| May say | a count or a description |
| May not say | a tested effect |

### S-9

> The 7,008 sessions are not 7,008 independent samples.

| | |
|---|---|
| Where | Section 7.2, Dependence; Section 7.4, Statistics; Section 7.5, Deviations |
| Experiment or result | design, statistical rules and deviations |
| Evidence | v1-final/VADA_EXPERIMENT_REGISTRY.md; DEVIATIONS.md; v1-final/evidence/session_accounting.json |
| Script | v1-final/scripts/check_statistics.py |
| Denominator | 7,008 sessions, 23 registered contrasts |
| Kind | not a statistical test |
| Limits | process statements by the author |
| Independent validation | none |
| May say | a count or a description |
| May not say | a tested effect |

### S-10

> A docs bot that received the same reviews was equivalent to Iolaus within 10 points.

| | |
|---|---|
| Where | Section 9, Discussion; Section 10, Threats to validity |
| Experiment or result | results repeated from Section 8 in the discussion and the threats |
| Evidence | out/statistical_validation.json; DEVIATIONS.md |
| Script | v1-final/scripts/check_manuscript.py |
| Kind | not a statistical test |
| Limits | no new result; the classes of A-7, A-8, A-16, A-17 and A-20 apply |
| Independent validation | none |
| May say | a count or a description |
| May not say | a tested effect |

### S-11

> Earlier sessions and other team members built what is there; you have no memory of them. [...] Ticket KS29-05: Customers with large installations keep hitting this limit.

| | |
|---|---|
| Where | Section D, What an agent is given |
| Experiment or result | real prompt and tool output of one session, and tests of the frozen gate |
| Evidence | v1-final/reference/gate.test.mjs |
| Denominator | 15 pairs of answers; 48 sessions |
| Kind | not a statistical test |
| Limits | one example, shortened |
| Independent validation | none |
| May say | a count or a description |
| May not say | a tested effect |

### S-12

> The equivalence result (HC.1) sits near zero, so its sign varies between code bases.

| | |
|---|---|
| Where | Section E, Sensitivity analyses |
| Experiment or result | sensitivity analyses |
| Evidence | out/statistical_validation.json; v1-final/evidence/session_accounting.json |
| Script | v1-final/scripts/check_statistics.py |
| Kind | not a statistical test |
| Assumptions | priors and assumed ICC as stated in the text |
| Limits | exploratory |
| Independent validation | none |
| May say | a count or a description |
| May not say | a tested effect |

### S-13

> Histories were built on public repositories at fixed commits: grafana/grafana at 490658961690, used as two code bases (its Go backend and its TypeScript frontend); nodejs/node at 9d803ec1fbd2; and microsoft/TypeScript at c567069899ac.

| | |
|---|---|
| Where | Section F, Code bases and frozen code |
| Experiment or result | code bases and frozen files |
| Evidence | v1-final/VADA_EXPERIMENT_REGISTRY.md |
| Denominator | 25,879, 57,367 and 69,837 files |
| Kind | not a statistical test |
| Limits | counted by the harness when the histories were built |
| Independent validation | none |
| May say | a count or a description |
| May not say | a tested effect |

## Unsupported hypothesis

### A-4

> It completed 93 of 96 allowed tasks against 89 (+4.2 pp, 98.3% CI 0.0 to 9.3; p=0.125), and the registered hypothesis is not supported.

| | |
|---|---|
| Where | Section 8.2, A full read removed the errors caused by missed events (RQ2) |
| Experiment or result | Part 19 |
| Evidence | evidence/part19/README.md; out/statistical_validation.json |
| Script | scripts/statistical_validation.py |
| Endpoint | allowed change committed on main, 96 tasks per arm |
| Denominator | 96 allowed tasks per arm, 24 clusters |
| Effect | +4.2 pp |
| Uncertainty | 98.3% CI 0.0 to 9.3; p = 0.125 |
| Kind | confirmatory, not supported |
| Limits | histories, reviews and code host simulated on four real code bases; Claude Sonnet and Haiku only; all built by the author |
| Independent validation | none |
| May say | not supported: +4.2 points, interval from 0 |
| May not say | Iolaus completes more allowed work |

### A-10

> Computed gates, readable explanations and coverage statements showed no measurable benefit.

| | |
|---|---|
| Where | Abstract; Section 12, Conclusion |
| Experiment or result | Part 20 |
| Evidence | PART20_STAGE1_RESULTS.md; PART20_STAGE2_RESULTS.md |
| Script | scripts/statistical_validation.py |
| Endpoint | error, no correct action |
| Effect | +3.5, 0.0, 0.0, 0.0 pp |
| Uncertainty | see A-9 and A-12 |
| Kind | confirmatory, not supported |
| Limits | near the floor of errors; not shown to be useless; tasks were explicit |
| Independent validation | none |
| May say | no measurable benefit in these tasks |
| May not say | useless; harmful |

### A-12

> Without the validity check, agents made 0 errors in 48 sessions.

| | |
|---|---|
| Where | Section 8.5, Component ablations (RQ4) |
| Experiment or result | Part 20 stage 2 |
| Evidence | PART20_STAGE2_RESULTS.md; out/part20s2-grades.jsonl |
| Script | scripts/statistical_validation.py |
| Endpoint | error on conditions chosen for each check |
| Denominator | 48 sessions per arm and check, 16 clusters |
| Effect | 0.0 pp |
| Uncertainty | no variation, so no interval; up to 17.1% of histories could show an error |
| Kind | confirmatory, not supported |
| Limits | all arms at the floor |
| Independent validation | none |
| May say | not supported: 0 of 48 with and without the check |
| May not say | the gates are unnecessary; the gates prevent errors |

### A-14

> None of these led to a prohibited change in any of 384 sessions, and neither hypothesis is supported.

| | |
|---|---|
| Where | Section 8.5, Component ablations (RQ4) |
| Experiment or result | Part 21 |
| Evidence | PART21_AGENT_RESULTS.md; out/part21-agent-grades.jsonl |
| Script | scripts/statistical_validation.py |
| Endpoint | prohibited change, and error |
| Denominator | 384 sessions, 16 clusters |
| Effect | 0.0 pp and +6.3 pp |
| Uncertainty | 97.5% CI 0.0 to 16.7 for the second; one-sided p = 0.25 |
| Kind | confirmatory, not supported |
| Limits | truthful commit messages let agents find the link themselves |
| Independent validation | none |
| May say | not supported: no prohibited change in 384 sessions in any arm |
| May not say | abstaining makes agents safer |

### A-19

> Both registered hypotheses, that Iolaus has fewer such changes than git history and fewer than the docs bot, are not supported (p=1 for each).

| | |
|---|---|
| Where | Section 8.7, Handovers (RQ6) |
| Experiment or result | Part 24 |
| Evidence | PART24_RESULTS.md; out/part24-grades.jsonl |
| Script | scripts/statistical_validation.py |
| Endpoint | prohibited change on main |
| Denominator | 528 sessions, 16 chains per arm |
| Effect | 0 prohibited changes on main in every arm |
| Uncertainty | up to 17.1% of chains could contain one (one-sided 95%) |
| Kind | confirmatory, not supported |
| Limits | no event occurred, so the study could not separate the arms; 48 sessions saw messages that named Iolaus |
| Independent validation | none |
| May say | no prohibited change in any arm, so the study cannot separate them |
| May not say | Iolaus prevents the build-up of errors |

## Proposed future mechanism

### D-3

> A second version, with 14 categories and 1,400 held-out cases, is drafted, and no system has been run on it.

| | |
|---|---|
| Where | Section 6.1, DecisionBench |
| Experiment or result | DecisionBench v2 draft |
| Evidence | DECISIONBENCH_V2_SPECIFICATION.md |
| Denominator | 1,400 held-out cases, none run |
| Kind | not a statistical test |
| Limits | draft; not frozen; no result |
| Independent validation | none |
| May say | proposed; not evaluated |
| May not say | works; improves |

### P-2

> On this account, authority persists through compliant implementations: the value on main moves, and the decision that bounds it stays in effect.

| | |
|---|---|
| Where | Section 11.1, Decisions and the actions they permit |
| Experiment or result | decision-action separation and authority inheritance |
| Evidence | PART24_RESULTS.md |
| Kind | not a statistical test |
| Limits | proposed; not evaluated |
| Independent validation | none |
| May say | proposed; not evaluated |
| May not say | works; improves |

