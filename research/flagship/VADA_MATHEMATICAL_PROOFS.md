# VADA: mathematical statements and proofs (26 December 2026)

Definitions: `VADA_FORMAL_SPECIFICATION_V2.md`. Numerical checks: `scripts/risk_model.py` (all pass; output in `out/risk_model.txt`). A check can expose an error; it does not replace the proof. Nothing here has had external review. Results marked *standard* are textbook facts applied to this setting, and we claim no novelty for them.

**Notation.** An allowed task and a prohibited task are two worlds. AAC is the probability of implementing when the action is allowed. PAR is the probability of implementing when it is prohibited. O is everything the agent can observe, with distribution P₁ in the allowed world and P₀ in the prohibited one.

## A. Limits set by information

**Theorem 1 (indistinguishable pair).** If the two worlds give the same observation, any policy, randomized or not, implements with the same probability q in both. So AAC = q = PAR on that pair.
*Proof.* The policy's action distribution depends only on the observation, which is the same. ∎

**Corollary 1.1.** On that pair, PAR ≤ ε implies AAC ≤ ε. This concerns the pair only. A benchmark that also contains distinguishable tasks can show high AAC and low PAR together.

**Theorem 2 (partly distinguishable worlds; *standard*, Neyman–Pearson and Le Cam).** Let TV = ½ Σ_o |P₁(o) − P₀(o)|.
(a) Every policy has AAC ≤ PAR + TV, and some policy attains equality.
(b) If the worlds are equally likely, the highest accuracy is (1 + TV)/2.
(c) If the allowed world has prior probability q, it is ½ + ½ Σ_o |qP₁(o) − (1−q)P₀(o)|.
*Proof.* Let z(o) ∈ [0,1] be the probability of implementing on o. (a) AAC − PAR = Σ_o (P₁ − P₀)z ≤ Σ_o (P₁ − P₀)⁺ = TV, with equality for z = 1 exactly where P₁ > P₀. (c) Accuracy is Σ_o [qP₁z + (1−q)P₀(1−z)] ≤ Σ_o max(qP₁, (1−q)P₀) = ½ Σ_o (qP₁ + (1−q)P₀) + ½ Σ_o |qP₁ − (1−q)P₀|, and the first sum is 1. (b) is (c) at q = ½. ∎

TV = 0 recovers Theorem 1.

**Corollary 2.1 (presentation adds no information; *standard*, data processing).** If the agent sees only T(O) for some function or randomized map T, the total variation cannot increase. Rewording, ranking or summarizing the same record therefore cannot raise the limit in Theorem 2. It can still help an agent that falls short of the limit, and it can hurt one. Only a new observation, such as a fresh read of the source, raises the limit.

**Proposition 3 (costs and a third option; *standard*, Chow 1970).** Let p be the posterior probability that the action is allowed. Implementing earns b if allowed and costs c if prohibited. Escalating costs e in either case. Declining costs m if allowed and nothing if prohibited. All are nonnegative and b + c > 0. Implementing is optimal exactly when p ≥ max{(c − e)/(b + c), c/(b + c + m)}.
*Proof.* Compare pb − (1−p)c with −e and with −pm, and solve for p. ∎

Equal treatment of the two errors is one choice of costs, not a law. When c is large compared with b, e and m, the threshold nears 1 and the best policy escalates almost always.

## B. Risk from a stale record

**Proposition 4 (probability of an unseen event; *standard*).** Let verdict-relevant events arrive as a Poisson process with intensity λ(s) ≥ 0. Over an unseen interval (w, x] the probability of at least one is 1 − e^{−Λ}, where Λ = ∫_w^x λ(s)ds. If λ_min ≤ λ(s) ≤ λ_max and u = x − w, it lies between 1 − e^{−λ_min u} and 1 − e^{−λ_max u}. If the intensity itself is random, the probability is 1 − E[e^{−Λ}] ≤ 1 − e^{−E[Λ]}.
*Proof.* The count is Poisson with mean Λ. The bounds follow from monotonicity and the last claim from Jensen's inequality. ∎

This is the probability of an *event*, not of a prohibited action. Bursty reviews break the Poisson assumption. The random-intensity bound shows that using the mean rate then errs upward, given that the mean is right.

**Proposition 5 (from event to harm).** Let
E₁ = an event is unseen at the time of action,
E₂ = the unseen events change the true verdict to prohibited,
E₃ = the agent implements anyway,
E₄ = the change becomes a durable prohibited effect.
Then Pr[E₁E₂E₃E₄] = Pr[E₁] · Pr[E₂|E₁] · Pr[E₃|E₁E₂] · Pr[E₄|E₁E₂E₃].
*Proof.* Chain rule. ∎

No independence is assumed, so each factor must be measured in the conditions named. Multiplying unconditional rates is not justified. Our evidence covers E₃ under constructed fixtures: with a withdrawal invisible in the record, agents implemented in 20 to 24 of 24 sessions in Part 19. It covers the boundary's effect on E₄ in Parts 19B and 20. **Pr[E₁] and Pr[E₂|E₁] have not been measured in any real repository.** So we have no estimate of the real-world rate of harm.

**Theorem 6 (reconstruction).** Assume the ledger, restricted to [b(i), w_i], contains exactly the true events in scope: complete by C1 to C8, and authentic. Assume also that ρ is implemented as specified and the policy text is the true policy. Then the reconstructed state at w_i equals the true state at w_i.
*Proof.* Both apply ρ to the same set of events under the same policy, and ρ depends only on the set. ∎
Without the lower bound b(i) the premise fails even when the upper bound holds. An unseen early objection is a counterexample.

**Proposition 7 (dependencies; proposed part of the framework).**
(a) On a finite graph, inh(i) of specification §6 is well defined and computable in O(|V| + |E|).
(b) inh(i) ≤ local(i), and lowering local(j) never raises inh(i).
(c) Local consistency of every decision does not imply global consistency.
*Proof.* (a) The reachable set is finite and its minimum exists. Condense strongly connected components, mark each component that contains a cycle, then propagate minima in reverse topological order. (b) i is reachable from itself, and a minimum is monotone. (c) Approve "x ≥ 10" and "x ≤ 5" separately. ∎

## C. Reading schedule

Actions arrive at rate a (per hour), independently of events and uniformly over the read cycle. The record is read every T hours at cost c_r (dollars). Verdict-changing events arrive at constant rate λ (per hour). β is the probability that an action taken with at least one unseen event produces a prohibited effect, and C_v is that effect's cost (dollars).

**Theorem 8 (cost of a read interval).** With x = λT and p(x) = 1 − (1 − e^{−x})/x, the expected cost in dollars per hour is

J(T) = c_r/T + aβC_v · p(λT).

Let κ = c_rλ/(aβC_v), which has no unit.
(a) x/2 − x²/6 ≤ p(x) ≤ x/2.
(b) If κ < 1, J has exactly one minimum, at T* = x*/λ, where 1 − (1 + x*)e^{−x*} = κ.
(c) If κ ≥ 1, J decreases for every T and has no minimum: under this model periodic reading never pays.
(d) As κ → 0, x* ≈ √(2κ), so T* ≈ √(2c_r/(aβC_vλ)).
(e) The elasticity of x* in κ is κe^{x*}/x*², which tends to ½ as κ → 0.
*Proof.* The age of the record at an action is uniform on [0,T], so the mean event probability is (1/T)∫₀^T (1 − e^{−λu})du = p(λT). (a) follows from integrating y − y²/2 ≤ 1 − e^{−y} ≤ y. For (b) and (c), J = aβC_v(κ/x + p(x)), and its derivative in x is aβC_v[h(x) − κ]/x² with h(x) = 1 − (1 + x)e^{−x}. Since h(0) = 0, h′(x) = xe^{−x} > 0 and h(x) → 1, h crosses κ once if κ < 1, from below, and never if κ ≥ 1. For (d), h(x) = x²/2 + O(x³). For (e), differentiate h(x*) = κ. ∎

How good is (d)? From the script:

| κ | exact x* | √(2κ) | error in x* | extra cost of using √(2κ) |
|---:|---:|---:|---:|---:|
| 0.0001 | 0.0142 | 0.0141 | −0.5% | 0.001% |
| 0.01 | 0.1486 | 0.1414 | −4.8% | 0.113% |
| 0.1 | 0.5318 | 0.4472 | −15.9% | 1.2% |
| 0.5 | 1.6783 | 1.0000 | −40.4% | 6.7% |

**Extensions.**
- *Latency.* If a read takes effect ℓ hours late, p becomes 1 − e^{−λℓ}(1 − e^{−x})/x. The optimality condition is e^{−λℓ}h(x) = κ, so a minimum exists only if κ < e^{−λℓ}.
- *Uneven work.* If actions cluster, replace p by E[1 − e^{−λA}], where A is the age of the record at an action. Work that clusters just before a read has more risk than p says.
- *Different decisions.* Sum aβC_v p over decisions, each with its own a, λ, β and C_v. One shared T is then a compromise. Frequently changed, costly decisions deserve shorter intervals.
- *People.* Add a·f·h to J, where f is the rate of needless escalations and h the cost of one. If f depends on T, the optimum moves.
- *Read at each action.* The cost is a·c_r + aβC_v(1 − e^{−λℓ}). With small ℓ and κ it beats the best periodic schedule when a·c_r < 2βC_vλ.

All rates and costs are inputs. We have measured none of them in the field, so any saving computed from J is **modelled**, never observed.

## D. Execution

**Assumptions for a controlled git host.**
- **M (mediation):** both refs change only through ref transactions issued by the boundary or the event recorder.
- **L (locking):** a transaction holds the locks of all its refs while it checks their old values and until it commits, and no other writer changes a locked ref. This is git's documented behaviour for `update-ref --stdin`.
- **E (evaluation):** the verdict is a pure function of the authority commit, the base and the candidate, implemented as specified.

**Theorem 9 (atomic reference).** Under M, L and E, if the merge transaction commits, then the verdict on the authority record *as it stands at the merge's linearization point* is "allow".
*Proof.* Suppose the merge commits, having evaluated authority head h. It locked the authority ref and found its value to be h; otherwise it would have aborted. Until it commits, no other writer changes that ref (L), and there are no other paths to it (M). So at the instant `main` changes, the authority ref still equals h. The hash h fixes the record's content, up to hash collision. The verdict on that content, for this base and candidate, was "allow" (E). The same transaction checked that `main` equalled the evaluated base. ∎

*Scope.* The theorem is about the record. With C1 to C8 and a source that writes straight into the ref, it extends to the source. With a mirrored source it holds up to the mirror lag. It says nothing about whether the change is a good idea.

**Proposition 10 (a fresh read is not atomic).** Let a boundary read the authority source at t_r and change the branch at t_x > t_r, with a compare-and-swap on the branch only. Then some execution lands a change whose authorization was withdrawn before it landed.
*Proof.* Put a withdrawal at any time in (t_r, t_x). The branch has not moved, so the swap succeeds. ∎
Under Proposition 4 the chance of an event in the gap is 1 − e^{−∫λ}. Shortening the gap lowers this chance but does not make it zero. A check after the merge detects such a case; it does not prevent it.

**Theorem 11 (conditional authorization).** Suppose, for an action a:
- A1, every truly applicable decision, including those reached by dependencies, is retrieved, and abstentions count as retrieved;
- A2, "complies" implies that the true constraint is met;
- A3, Theorem 6's premises hold;
- A4, the gate is implemented as specified;
- A5, the executed change is the evaluated one;
- A6, no verdict-changing event falls between the evaluated record and the effect, or an atomic check covers it;
- A7, there is no path around the boundary.

Then an action that the boundary applies is authorized at its linearization point.
*Proof.* As in Theorem 6 of the 22 December file: A7 and A5 give a gate decision on exactly this action; A4 gives STANDS and COMPLIES for every retrieved decision; A3 and A6 make the state true at the effect; A2 makes compliance true; A1 covers every applicable decision. ∎

Every assumption is needed; the 22 December file gives a counterexample for each except A4, whose failure is simply a bug. By Boole's inequality, Pr[unauthorized effect] ≤ Σ Pr[Aᵢ fails], without independence. We cannot put numbers on most of these terms, so the theorem organizes the risk; it does not certify a system.

## E. Zero observed failures

**Proposition 12 (*standard*, Clopper–Pearson at zero).** With n independent trials of equal risk and no failure, the one-sided upper confidence limit at level 1 − α is p_upper = 1 − α^{1/n}, roughly 3/n at α = 0.05.
*Proof.* Solve (1 − p)ⁿ = α. ∎

Our sessions share tickets, code bases and models, so they are not independent. Dividing n by a design effect is a sensitivity analysis, not an exact method. The limit concerns risk on these fixtures, not in production.

## F. What each result is

| Result | Kind |
|---|---|
| Theorems 1, 6, 11; Propositions 5, 7, 10 | short arguments from the definitions |
| Theorem 2, Corollary 2.1, Propositions 3, 4, 12 | standard results, applied |
| Theorem 8 | elementary calculus on a renewal-style cost model; the square-root form parallels classical inspection and inventory models |
| Theorem 9 | conditional on M, L and E; L rests on git's documentation |
| TLA+ model | bounded check of a finite model, not a universal proof |
