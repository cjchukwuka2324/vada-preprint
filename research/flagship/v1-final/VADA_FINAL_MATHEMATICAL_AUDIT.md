# Final mathematical audit

27 December 2026. Covers every formal result in `VADA_FLAGSHIP_PREPRINT_V1_FINAL.tex`. The statement in the paper is the one that counts. This report says what changed against the 26 December manuscript, and why.

**Outcome.** All 11 numbered results stay: Theorems 1, 2, 6, 7, 8 and 10, Corollary 3, and Propositions 4, 5, 9 and 11. Two rounds of correction were needed on 27 December. The first changed four statements. The second, for the release, found that three statements were still wrong as written: Proposition 5 and Theorems 8 and 10. It also found a flaw in our own finite model of expiry. All are repaired. No result of an experiment depends on any of them. **No outside mathematician has read the proofs.**

## What the release pass changed

| # | Defect | Correction |
|---|---|---|
| 1 | **Theorem 10** concluded that the record is complete at the effect. Its premise A6 excludes only *material* later events, so one harmless late event satisfied every premise and falsified the conclusion. | Definition 4 has three predicates: recorded (Auth_R), semantic (Auth_S) and evidenced (Auth_E). Theorem 10 concludes Auth_S. Auth_E implies the other two. Neither of those implies the other, and both together do not give Auth_E. |
| 2 | **Proposition 5** gave the chance that an event *occurs* after the watermark and called it the chance of an *unseen* event. A listener may have recorded it. | Occurring and missing are two quantities. The formula is the first and an upper bound on the second, with equality only if nothing was received. A thinning formula covers partial capture. |
| 3 | **Theorem 8, expiry.** The proof bounded the clock at the commit by the reading plus τ. The bound δ compares two clocks at one moment and says nothing about how far they advance. | Two forms of the condition: the store tests expiry as part of the commit, or the margin c + δ + τ holds together with a named clock-progress assumption. |
| 4 | **Theorem 8, verdict.** A pure function can be wrong. A gate that takes a display name for an account met every premise. | The function must be correct for the record: it answers PERMIT only if condition (ii) of Definition 4 holds. |
| 5 | **Our expiry model** passed the margin configuration only because the run was too short for a permission to run out. One time step more broke it, because one action let the clock pass the margin. | The clock-progress guard now covers that action, and the run is longer. The margin holds in 722,974 states. A new configuration without the guard fails, as it should. |

An independent reader found 4 and most of 2's detail: see `release/VADA_INDEPENDENT_MATHEMATICAL_REVIEW.md`.

## What the first pass changed

These are corrections to the manuscript. The code that ran the studies was not touched, and nothing here suggests that a corrected version was used in them.

| # | Defect in the frozen version | Correction | Effect on the experiments |
|---|---|---|---|
| 1 | Coverage was the closed interval [b, w]. The naive form of that interval is the one in which the model checker finds a violation: an event can carry the time at which a read begins and still arrive after it. | Coverage is half-open, [ℓ, h). It is complete at t if h ≥ t. A state is taken *just before* t. The watermark is the start of the read less δ, rounded down. | The studied code counts an event stamped exactly at the watermark as covered. None of the 398 histories still on disk with a watermark holds such an event (`evidence/watermark_ties.md`). The histories of the boundary and handover studies are gone, so for them this is unknown. |
| 2 | Theorem 8 tested expiry "inside the transaction". A lock stops the record, not the clock, so a merge that tests and then commits can land after the permission has expired. | An authorization predicate with validity while t < t_W. The transaction aborts unless c + δ + τ < t_W, with clock reading c, clock error δ and longest commit time τ. | The boundary study tested expiry before the merge, with no margin. The atomic prototype has no expiry at all, so for it the clause is empty. The paper says both. |
| 3 | Proposition 4 was described as if escalation always sat between implementing and declining. | Worked examples show when escalation is never best. | none |
| 4 | Theorem 2's worked example left d = 1 out. | d < 1 is stated for the formula, and d = 1 is treated on its own: the bound of 1 is reached at zero risk. | none |

The research specification of 26 December still has the closed interval. It is a historical file and stays as it was. `VADA_SPECIFICATION_ERRATA.md` lists the differences.

| Check | What it covers | Result |
|---|---|---|
| Proof read again, line by line | all 11 | done, by the author's side with AI assistance |
| Independent review | Sections 3 and 4, Appendix A, models and scripts, by an AI reader that had not written the paper and was asked to break it | 4 errors, 12 gaps and 17 smaller points; all errors and gaps repaired |
| `scripts/check_authorization.py` | Definition 4 and Theorem 10 in a small world, searched completely; every row of Table 16 built as a case | 27 of 27 pass |
| `scripts/check_mathematics.py` | random search for counterexamples, worked examples, units, numerical identities and a simulation of Proposition 5, 27 checks | 27 of 27 pass |
| `../scripts/risk_model.py` | the older statements, separate code | all pass |
| TLC on `../formal/` | ordering, watermark, split and atomic merge in a finite model | same verdicts and state counts as before, shorter counterexamples; a bounded search, not a proof |
| TLC on `formal/VADAAuthHalfOpen.tla` | half-open coverage and expiry, 8 configurations | all as expected (below) |
| `reference/coverage.test.mjs` | the half-open rules as executable code, with events before, at and after the boundary, equal times, coarse time stamps and clock error | 9 tests pass |

## Notation that changed

The 26 December paper used some letters twice. The new names are: action *u* (was *a*, now only the action rate); observation laws *Q₁, Q₀* (were *P₁, P₀*); expected events per interval *z* (was *x*, now only the execution time); pathway events *G₁–G₄* (were *E₁–E₄*); costs *γ, c_P, c_E, c_D* (were *b, c, e, m*); belief *θ* (was *p*); policy *φ* (was *z*); record version *ν* (was *h*, now only the end of a verified interval). The intraclass correlation is written ICC.

## Time ordering

- **Original.** "The usual order is" s ≤ g ≤ o ≤ x.
- **Ambiguity.** That order holds only for an event the agent has observed. It is false for exactly the events that matter.
- **Corrected.** The order is stated for observed events, up to clock error δ. An *unseen* event has s ≤ o and was not ingested by o. A *late* event has o < s ≤ x. Comparisons closer than δ are undecided.
- **Ties.** Ordering by (time, identity) makes replay deterministic. It does not make the order causal, and the paper says so.

## Theorem 1, indistinguishable pair

| Field | |
|---|---|
| Original statement | If an allowed and a prohibited situation give the same observation, every policy, randomized or not, implements with the same probability q in both. On that pair, AAC = q = PAR. |
| Ambiguity | None in the statement. AAC and PAR had been defined only in words. |
| Corrected statement | If Q₁ = Q₀, every policy has AAC = PAR **on that pair**. |
| Proof | The two integrals are the same integral. |
| Assumptions | equal observation laws; the policy sees only the observation |
| Domain | one allowed and one prohibited situation |
| Counterexample outside | A benchmark with half its pairs distinguishable can have AAC = 0.5 and PAR = 0. |
| Existing mathematics | indistinguishability in distributed systems (Halpern and Moses); immediate |

## Theorem 2, autonomy bound

| Field | |
|---|---|
| Original statement | Every policy satisfies AAC ≤ PAR + TV, with TV as a sum over a finite set, "and some policy attains equality". |
| Ambiguity | "Attains equality" could be read as attained at every risk budget. That is false. The sum form covers only countable observations. |
| Corrected statement | For measurable, possibly randomized policies and TV defined as a supremum over events, AAC ≤ PAR + TV(Q₁, Q₀). The policy that implements where q₁ > q₀ attains equality. The best value at PAR ≤ ε is the Neyman–Pearson frontier AAC*(ε), which can lie well below min(1, ε + TV). |
| Proof | ∫φ(q₁ − q₀) ≤ ∫(q₁ − q₀)⁺ = TV. |
| Assumptions | fixed Q₁ and Q₀; a dominating measure, for which Q₁ + Q₀ serves |
| Domain | any measurable observation space |
| Counterexample outside | A record that shows a withdrawal with probability d: TV = d, but AAC*(ε) = min{1, ε/(1 − d)}. At ε = 0 the bound says d and the best policy completes nothing. This holds for d < 1. At d = 1 the two laws do not overlap, and AAC* = 1 at ε = 0. |
| Existing mathematics | Neyman–Pearson and the variational form of total variation. No novelty claimed. |

## Corollary 3, presentation

| Field | |
|---|---|
| Original statement | If the agent sees only a function of the observation, TV cannot increase. |
| Ambiguity | It covered deterministic views only, and spoke of TV without the frontier. |
| Corrected statement | If the new view is a Markov kernel of the old one, TV does not grow and AAC* does not grow at any ε. An agent below the limit may still gain or lose from the wording. |
| Proof | A policy on the new view induces one on the old view with the same rates. |
| Assumptions | the kernel does not depend on whether the action is allowed |
| Counterexample outside | A "rewording" that adds a fresh read is a new observation and can raise TV from 0 to 1. |
| Existing mathematics | data processing inequality; Blackwell order. No novelty claimed. |

## Proposition 4, costs

| Field | |
|---|---|
| Original statement | Implementing is optimal exactly when p ≥ max{(c − e)/(b + c), c/(b + c + m)}. |
| Ambiguity | The signs of the costs and the zero case were not stated. |
| Corrected statement | With nonnegative costs and γ + c_P > 0, implementing is optimal exactly when θ ≥ max{(c_P − c_E)/(γ + c_P), c_P/(γ + c_P + c_D)}. |
| Proof | compare expected values |
| Assumptions | known belief θ; linear costs |
| Which action wins below the threshold | Escalating beats declining when θc_D > c_E. With γ = 1, c_P = 9, c_E = 1 and c_D = 2: implement from θ = 0.8, escalate from 0.5 to 0.8, decline below 0.5. With c_P = 99 only the first number moves, to 0.98. With c_P = 9 and c_E = 3 escalation is never best: implement from 0.75, decline below. All are checked by direct comparison. |
| Meaning | The threshold rises with the harm of a prohibited action. It says when the evidence is too weak to act. It does not say that escalating is then right. |
| Counterexample outside | If γ = c_P = 0, the first ratio is undefined. |
| Existing mathematics | Chow's reject rule with a second alternative. No novelty claimed. |

## Proposition 5, events after the watermark, and the chain rule (Equation 3)

| Field | |
|---|---|
| Statement before the release pass | The probability of at least one *unseen* event in [w, x) is 1 − exp(−∫λ). |
| Defect | The formula counts events that occur. An event that a listener recorded has occurred and is not missing. |
| Corrected statement | r(w, x) = 1 − exp(−∫λ) is the probability that an event **occurs**. The probability that one is **missing** from the record as consulted at o is at most r, equals r if nothing was received, and is 1 − exp(−(1−q)∫_w^o λ − ∫_o^x λ) if each event before o was received with probability q, independently. |
| Six things kept apart | an event occurs; the record holds it; the interval is verified; the event is material; the agent implements; the change takes effect without authorization |
| Chain rule | Equation 3 multiplies conditional probabilities of "missing", "material", "implements" and "takes effect", for one decision and one pathway. Its first factor is at most r. |
| Proof | void probability of a Poisson process; independent thinning |
| Assumptions | independent increments given λ; locally integrable intensity; w, o and x fixed independently of the process |
| Counterexamples outside | An agent that acts right after the first event always has one in its interval. With intensity 0.1 or 0.9 at even odds, the formula with the mean gives 0.78 over three units and the truth is 0.60 (Jensen). |
| What it leaves out | wrong identity, missed retrieval, policy errors, wrong anchors, wrong constraint evaluation, a path around the boundary. The paper lists them. |
| Measured? | Only the third factor, and the effect of the boundary on the fourth, on histories that we built. The first two have never been measured in a real repository. |
| Checked by | exact sums and a simulation with thinning in `check_mathematics.py` |
| Existing mathematics | textbook. No novelty claimed. |

## Theorem 6, reconstruction

| Field | |
|---|---|
| Original statement | If the ledger holds exactly the true events from b to w, ρ is implemented as specified and the policy text is the true policy, the reconstructed state at w is the true state at w. |
| Ambiguity | The date of the policy was left open, and the state was not separated from the time of observation. |
| Corrected statement | If the ledger on [b, w) holds exactly the true events and the policy is the one in force just before w, the reconstructed state just before w is the true state **just before w**. The theorem says nothing about an event at w. |
| Proof | both sides apply one function to one set |
| Assumptions | C1 to C8, authentic events, correct implementation, correct policy |
| Counterexample outside | A token loses permission and the host answers with an empty list and a success code. C2 fails, and the system claims a completeness it lacks. This happened in 778 of 34,560 simulated audits. |
| Four statements kept apart | complete history; consistent ledger; deterministic reconstruction; true answer. The first three together do not give the fourth without the premises. |
| Existing mathematics | event sourcing and completeness statements for databases. The application is ours. |

The watermark must exclude the instant at which the read began. The model checker finds a violation after 2 steps otherwise. With half-open intervals the same read keeps all six properties. The model has one approver and one decision. It has no base commit, change hash, policy or clock difference, so those parts of Theorem 8 rest on the proof alone.

| Configuration of the half-open model | Expected | Distinct states |
|---|---|---:|
| `atomic-naive` | passes | 498,874 |
| `atomic-gap`, watermark one tick early | passes | 285,876 |
| `locked-authority`, lock but no expiry margin | the record is respected | 289,032 |
| `margin`, expiry with the margin and clock progress, one time step longer | passes | 722,974 |
| `margin-stall`, the margin without clock progress | commits after expiry: violated | shortest run found |
| `locked-expiry`, expiry tested once | commits after expiry: violated | shortest run found |
| `split-gap`, read and then move | violated, as Proposition 9 says | shortest run found |
| `margin-reached` | shows that the margin version does commit | shortest run found |

**Correction to the model-checking counts.** Drafts gave 3, 8 and 7 "steps" for the naive watermark, the split boundary and the advisory check. Those numbers counted states, with the initial one, and came from four-worker runs, which need not print the shortest run. With one worker the shortest runs have 2, 6 and 5 steps after the initial state. The verdicts and the counts of distinct states do not change.

## Theorem 7, cost of a read interval

| Field | |
|---|---|
| Original statement | The same J and the same T* for κ < 1. For κ ≥ 1, "periodic reading never pays". |
| Ambiguity | Constant rates, uniform arrival of actions and positivity were not all stated. The last phrase sounds like advice. |
| Corrected statement | Under constant rates, uniform actions, and harm that does not depend on the number or age of missed events, J has one minimum if κ < 1. If κ ≥ 1, J falls towards aβC_v and has no finite minimum. That is a property of the objective and no recommendation. |
| Proof | the sign of h(z) − κ with h(z) = 1 − (1 + z)e^{−z}, strictly increasing from 0 to 1 |
| Domain | all of a, λ, β, C_v, c_r positive; β ≤ 1; T > 0 |
| Units | c_r and C_v are costs, a and λ are rates per hour, β is a probability. J is a cost per hour and κ has no unit. Checked by rescaling time and money at 500 random points. |
| Uniqueness | h is strictly increasing and continuous, so h(z) = κ has exactly one root for κ < 1 and none for κ ≥ 1. The sign of J′ changes from minus to plus there, so the root is the global minimum. |
| Approximation | T* ≈ √(2c_r/(aβC_vλ)) as κ → 0: 5% too short at κ = 0.01, 40% too short at κ = 0.5, with a cost 0.1% and 6.7% above the minimum |
| Counterexample outside | If harm grows with the number of missed events, long intervals become arbitrarily costly and a finite optimum returns for κ ≥ 1. |
| Status of savings | Any saving from J is modelled. No study measured λ, β or C_v, and the paper prints no saving as observed. |
| Existing mathematics | the square-root rule for inspection and ordering. Choosing when to refresh a copy of a changing source is a known problem (Cho and Garcia-Molina 2000; Ling and Mi 2004). We claim no novelty. |

## Theorem 8, atomic merge

| Field | |
|---|---|
| Statement in the frozen version | Under mediation, locking and pure evaluation, "with expiry tested inside the transaction", the verdict on the record at the linearization point is "allow". |
| Defects, in the order found | (1) No lock holds the clock, so a test before the commit can be overtaken by expiry. (2) The margin that repaired this assumed silently that the clock advances by at most τ. (3) The verdict function was pure but not required to be right. |
| Corrected statement | If (Mediation) record, policy and branch change only through the boundary or the event recorder, each holding the lock on what it changes; (Validation) the merge verifies the named versions under both locks and installs before it lets go; (Binding) the change has the witnessed hash, and its PERMIT comes from a pure function that is correct for the record; and (Expiry) one of the two forms below holds, then a merge that commits satisfies **Auth_R(u, x(u))**. |
| Expiry, first form | The store itself refuses the commit unless the clock that defines t_W reads less than t_W at x(u). |
| Expiry, second form | The transaction reads a clock after taking the locks. The reading c is within δ of the clock that defines t_W. It aborts unless c + δ + τ < t_W, and **clock progress** holds: that clock advances by at most τ from the reading up to x(u). |
| Proof | Locks give version, policy and base at x(u). Binding gives the change and, with correctness, condition (ii). The clock reads at most c + δ + τ < t_W at x(u). |
| What δ does not give | Two clocks can jump ahead together, or the process can be paused. The difference stays within δ and the permission still runs out. τ needs its own evidence. |
| Conclusion is about the record | It gives neither Auth_S nor Auth_E. If the authority lives on an external host and the record is a copy, the lag of the copy remains. |
| Checked by | TLC: `locked-expiry` and `margin-stall` break the clause, `margin` keeps it. 20,000 random clocks: none lands late with margin and progress, some do without either. |
| What our prototype shows | Conditions on record and branch only. Its permissions never expire. One machine, no crash test. |
| Safety only | Nothing promises that a merge succeeds. |
| Reuse of a version | If the record returned to an earlier value, the verdict would still be right, because it depends only on the value. |
| Existing mathematics | conditional writes, serializable transactions, leases (Gray and Cheriton). Santos-Grueiro (arXiv:2607.10487) already checks the grant and the target in one git reference transaction, with coding agents. The paper credits this. No novelty claimed for the mechanism. |

## Proposition 9, a fresh read is not atomic

| Field | |
|---|---|
| Original statement | Unchanged: if a boundary reads the source and moves the branch afterwards, comparing only the branch, some execution lands a change whose approval was withdrawn before it landed. |
| Proof | place the withdrawal between the read and the move |
| Assumptions | a withdrawal can happen at any time |
| Limit | existence, not frequency |
| Existing mathematics | check-then-use races (Bishop and Dilger) |

## Theorem 10, conditional authorization, and Boole's inequality

| Field | |
|---|---|
| Statement in the frozen version | Seven conditions imply an authorized effect with a complete record at x(u) (Auth\*). |
| Defect | A6 excludes only material events. A second approval that arrives after the read satisfies every premise, and the record is then incomplete. |
| Corrected statement | The seven conditions imply **Auth_S(u, x(u))**: every decision that truly applies stands under the policy in force, and the change meets its true constraints. A record with a harmless missing event is allowed. |
| Why not Auth_E | That would need no missing event at all and no unrecorded change of policy, plus the conditions of Theorem 8. |
| Expiry | Not part of this theorem. It belongs to the permission and not to the truth about the decision. |
| Proof | A7 and A5 give that this action was judged on this base. A4 and A3 give the true state at each watermark. A2 gives the constraint. A6 carries both to x(u). A1 leaves no decision out. |
| Boole's inequality | The space is single attempted actions. V ⊆ ∪F_k, so Pr[V] ≤ ΣPr[F_k]. Among committed changes, with Pr[M] > 0, Pr[V \| M] ≤ ΣPr[F_k]/Pr[M]. Independence is **not** needed. |
| Counterexamples | One for every condition, in Table 16 of the paper, each built by `check_authorization.py` |
| Checked by | a complete search of a small world: 2,832 effects meet all seven conditions and all are authorized; for each condition there is a world where only that one fails and the effect is not authorized |
| Limit | It organizes risk. Almost none of the terms has been measured. |

## Proposition 11, zero observed failures

| Field | |
|---|---|
| Original statement | With n independent trials of equal risk and no failure, the one-sided 95% limit is 1 − 0.05^{1/n}. |
| Ambiguity | Correct as stated. It needs care beside clustered sessions. |
| Corrected statement | Exact only for independent trials of equal risk. The paper says "not valid in general" for dependent trials, and "too optimistic" only for positive correlation. For our sessions the paper prints beside it a bound on another quantity: the probability that a history, run with its sessions as in the study, shows at least one failure. It needs independent histories. An earlier wording, "the share of histories in which a failure could occur", was wrong: if every session failed with probability 0.0005, a failure *could* occur in every history. |
| Counterexample outside | If all sessions in a history succeed or fail together, 168 sessions in 24 histories carry the information of 24 trials: 11.7%, not 1.8%. |
| Sensitivity | ICC 0.1 and 0.2 (approximation) and a beta-binomial **credible** bound with independent uniform priors on the mean and on ICC from 0 to 0.5. It depends on those priors. The first program integrated on a coarse grid and was up to 0.12 points off. Two printed values changed by 0.1 (5.0 to 4.9 and 5.3 to 5.2). |
| Existing mathematics | Clopper and Pearson. No novelty claimed. |

## The limit of four code bases

An exact sign-flip test over four code bases has 16 patterns. The smallest possible p is 0.125 two-sided and 0.0625 one-sided. So no study here can support a claim about code bases in general at the 5% level.

## Dropped or kept out

- The replacement chain across several dependent decisions is described as defined and not evaluated. The paper states no theorem for it.
- No modelled saving is reported as observed.
