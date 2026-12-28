# Independent review of the mathematics

27 December 2026. **The reviewer was an AI model and not a person.** It started without the history of the paper, was not told which parts had been corrected, did not open our audits, and was asked to break the results. That makes it independent of the drafting. It does not make it peer review, and it does not replace a mathematician.

It read a draft made during the release pass. The numbers of lines, tables and checks below are those of that draft.

## Outcome

| Class | Found | Repaired | Left as is |
|---|---:|---:|---|
| Errors | 4 | 4 | none |
| Gaps | 12 | 12 | none |
| Unclear or nits | 17 | 16 | 1: complete the notation table with symbols that are used in one place only (30) |

| No. | What we did |
|---|---|
| 1 | Theorem 8 now requires that the verdict function is correct for the record. |
| 2 | The second zero bound is described as the probability that a history, run as in the study, shows a failure. It is said to need independent histories. |
| 3 | The script builds every row of Table 16. |
| 4 | "Only a transaction closes it" became "a transaction closes it". |
| 5, 14 | Section 3.4 says that the gate judges the state at the watermark, that a later recorded event can only lower the answer, and that PERMIT needs at least one decision. |
| 6, 7 | Reads *claim* intervals, and a claim is sound or not. C1 and C5 cover visibility and clocks that step back. |
| 8 | "Missing" is defined once, against what the agent or boundary read. |
| 9 | The event recorder must hold the lock on what it changes. |
| 10 | The text says when the tie rule can differ from the order in which people acted. |
| 11, 12 | Standard results are named as such, with sources for Theorem 7. Its assumptions are complete. |
| 13 | A missing change of policy is part of the conditions for Auth_E. |
| 15 | The paper states what the finite model leaves out: one approver, one decision, no base, hash, policy or clock difference. We did not add the three extra reachability runs. The reviewer ran them and all three modes do reach a commit. |
| 16 | Both zeros are one-sided now: 0.6% and 0.10%. |
| 17 to 33 | Wording, except 30. |

## The report as we received it


Scope: Sections 3 and 4, notation table, fig:theory, model checking and prototype subsections, zero-failure passages, Appendix A, plus `formal/` and the two check scripts. No audit, review, changelog or checklist file was opened. Numbering: Thm 1 indist, Thm 2 tv, Cor 3, Prop 4 costs, Prop 5 Poisson, Thm 6 reconstruction, Thm 7 read interval, Thm 8 atomic, Prop 9 fresh read, Thm 10 conditional, Prop 11 zero.
Counterexamples 1-10 below are run by `the review folder, cex.py`; the TLC mutants and logs are in the same folder.

### A. Errors

**1. Theorem 8 is false as stated: nothing requires the verdict to be correct.** (error)
Location: Binding, "The verdict for it was ``allow'', and the verdict is a pure function of the record at $\nu$, the base and that change"; proof, "the verdict at $\nu$ is still ``allow'', which is (ii)".
Clause (ii) of Auth_R is a fact about the record: every listed decision stands under rho and the recorded policy, and chi complies. A pure function can be wrong. Counterexample: the verdict function matches approvers by display name. It is a pure function of record, base and change. The record at nu holds one approval, from an impostor. All four premises hold and the merge commits, but on that record the decision does not stand, so (ii) and Auth_R fail. The paper's own row "Correct gate ... a display name is taken for an approver's account ... R, S, E" is this case, so the table contradicts the theorem. Section 5.1 reports that the reference implementation has this flaw.
Fix: end Binding with "The verdict for it was \textsc{permit}, the verdict is a pure function of the record at $\nu$, the base and that change, and that function implements the gate as specified: it answers \textsc{permit} only if (ii) holds." In the proof: "the verdict at $\nu$ is still \textsc{permit}, and because the gate is implemented as specified this gives (ii)." In the table row "Correct gate", put "A4; Binding in Theorem 8". Also replace ``allow'' by \textsc{permit}; ``allow'' is the old single-gate verdict.

**2. The "share of histories in which a failure could occur" is not what the second zero bound bounds.** (error, repeated)
Locations: after Prop 11, "the share of \emph{histories} in which at least one failure could occur"; Section 6 Statistics, "one for the share of histories in which a failure could still occur"; Appendix sensitivity text, "again an exact confidence limit ... the share of histories in which at least one failure could occur".
1-0.05^(1/k) bounds the probability that a history, run with the sessions it was given, SHOWS at least one failure. If every session fails with probability 0.0005, a failure *could* occur in 100% of histories, yet 24 histories of 7 sessions show none with probability 0.92. The "exact 95%" limit of 11.7% then covers the true value 100% only 8% of the time. The bound also needs histories to be independent draws, and the table caption makes independence a condition of the first column only ("the first only if sessions are independent").
Fix, in all three places: "the probability that a history, run as in the study, shows at least one failure". Caption: "Only the first and the last are exact confidence bounds: the first if sessions are independent, the last if histories are." The table captions' "up to 11.7% of histories could still show a failure" is acceptable.

**3. "A script in the archive builds each case" is not true.** (error)
Location: Appendix A, "Why each condition is there". Table tab:counter has 14 rows and `check_authorization.py` builds 12. "Witness version" and "Linearization point" are absent.
Fix: add the two cases to the script (an old witness reused after a recorded withdrawal; the predicate evaluated at the check instead of at x(u)), or write "builds twelve of the fourteen cases; the rows Witness version and Linearization point follow from the definition".

**4. "Only a transaction that covers both the record and the branch closes it (Theorem 8)."** (error, overclaim)
Location: Discussion, "Risk moved". Theorem 8 is a sufficiency result. The paper's own TLA+ mode "locked" checks and commits in two separate steps with the record locked, and keeps ExecutionSafety. A source that lets a withdrawal take effect only after an outstanding lease ends also closes the gap without a joint transaction.
Fix: "A transaction that covers both the record and the branch closes it (Theorem 8); we tested no other way."

### B. Gaps

**5. Theorem 10: the proof assumes that the gate judges the state at the watermark, which the paper never says.** (gap)
Location: proof, "By (A4), every retrieved decision was found to stand ... By (A3), each decision truly stood just before its watermark". Definition 2 evaluates rho on ALL recorded events before t, including listener events at or after w_i. Section 3.6 itself says such events may be in the record. Counterexample: w=5. True events: approve(1), withdraw(2), approve(6), withdraw(7). The record holds the first three, the last is missing. The gate on the record finds "stands". A3 holds (the prefix before 5 is exact). A6 holds literally: "taken together" the events in [5,x) leave the decision not standing, as it was at 5. A1, A2, A5 and A7 hold. The effect is unauthorized.
Whether A4 excludes this depends on "as specified", and Section 3.4 does not specify it. The TLA+ model (`e.t >= w[d]` gives permit_if_current) and `check_authorization.py` (no permit if an event after the watermark is recorded) both build the missing rule in, so neither can expose its absence from the paper.
Fix, in Section 3.4: "The gate evaluates $S_i(w_i\mid o)$. If the record also holds an event with $s(e)\ge w_i$, the answer is at best \textsc{stands\_if\_current}." Cite this in the proof: "By (A4), the state found is the state at $w_i$, and it was found to stand."

**6. "Verified up to now" makes PERMIT unreachable, and Definition 3 does not define w_i or K_i soundly.** (gap)
(a) Section 3.4: \textsc{stands} means "verified up to now", and only standing decisions give \textsc{permit}. A read begun at v verifies up to v-delta, which is before now. For any copied record the answer is therefore never \textsc{stands}. It also makes the verdict depend on the clock, against "pure function of the record" in Theorem 8. The implementation does something else: it answers STANDS when a full read covers the last recorded material event and no listener-only stretch follows (`core.mjs`, line 178).
(b) Definition 3: "A read verifies $[\ell,h)$ ... if every event in $H_i$ with $\ell\le s(e)<h$ was returned and stored" makes ANY h up to the first missed event verified. "The largest such h" is then the time of the first missed event, or does not exist if none was missed. It is not v-delta as the next paragraph and fig:time say. "Such h" also inherits the condition h >= t, and w_i is undefined when no interval reaches b(i).
(c) Clause (vi) "is complete for each" just before x(u) needs h >= x(u) if read through K_i. No read made before the effect has that, so Auth_E could not hold for a copied record. The table and script use "no true event is missing" instead.
Fix: "$K_i$ is the set of intervals that reads \emph{claim}: a full read begun at $v$ claims $[\ell,v-\delta)$. A claim is \emph{sound} if every event of $H_i$ in it was returned and stored. $w_i$ is the largest $h$ of a merged claimed interval with $\ell\le b(i)$; if there is none, $w_i=b(i)$ and nothing is verified." In (vi): "holds every true event before $t$ that bears on each". In Section 3.4 replace "up to now" by "up to the time the request names (or within a stated freshness limit); if the record is itself the authority, it is complete up to the transaction".

**7. C1-C8 and the pairwise delta do not suffice for the watermark v-delta.** (gap)
Locations: fig:time caption, "the record is complete if assumptions C1--C8 hold"; Theorem 6, "(C1--C8 hold ...)"; Section 3.1 on delta.
(a) Clocks that step back. The paper notes that two clocks can jump forward together and still agree; it misses the backward case. With delta=0, the read starts at v=10 and claims [b,10). Both clocks step back to 8, and a withdrawal arrives stamped 9. The pairwise bound always held, and [b,10) is not covered. The argument needs a reader or source clock that does not go back past v-delta. The other condition named (each clock within eta of true time) does suffice.
(b) Visibility. Nothing in C1-C8 says that an event stamped before the read began is already visible to it. With replication lag, or a stamp given before commit, "reading to the last page returns the whole list" can hold for the replica read and still miss it.
Theorem 6 survives because it assumes exactness directly. The claim that C1-C8 deliver it does not.
Fix, C5: "source times are comparable up to $\delta$, and no event that arrives after a read began carries a time before $v-\delta$ (clocks are not stepped back)". C1: "... returns the whole list, including every event stamped before the read began". In Theorem 6 state only the exactness premise and write "(which C1--C8 are meant to secure)".

**8. "Missing" has two meanings, and a pathway falls between them.** (gap)
Section 3.1: a late event (o<s<x) is missing by definition. Prop 5: an event is missing if it is not in the record "when the action takes effect at x". A withdrawal at s=6, ingested at g=7, with o=5 and x=8, is missing by the first and not by the second. Under the second, equation (chain) omits it, although it is exactly the harmful case (the agent looked, the record then changed, the change landed: the row "Record version"). The thinning formula also fails for the agent's view, because no event after o can have been received by o.
Fix: define missing relative to what the acting component read: "missing from the record as read at $o(u)$". In Prop 5: "It equals $r$ if the record receives nothing from the interval before $o(u)$. If each event of $[w,o)$ is received by $o$ with probability $q$, independently, it is $1-\exp(-(1-q)\int_w^{o}\lambda-\int_{o}^{x}\lambda)$."

**9. Theorem 8, Mediation: the recorder is not required to respect the locks.** (gap)
The proof says "A concurrent withdrawal needs the lock on the record". The premise says only that changes are made "through transactions of the boundary or of the event recorder". A recorder transaction that ignores an advisory lock satisfies Mediation and breaks (i).
Fix: add "and every such transaction holds the lock on what it changes until its change is visible".

**10. "The true state" in Theorem 6 and Auth_S depends on the tie rule.** (gap)
rho orders by (s(e), id(e)), and the paper concedes this need not be causal. An approval and its withdrawal by one person in the same second, with ids sorting the other way, give "stands" from a perfectly complete record (ids 9 and 3 in the script). The theorem still calls this "the true state". Its gloss on "true" (policy versus intent) does not cover it, and neither C5 nor A6 excludes it.
Fix, after Theorem 6: "The true state is by definition $\rho$ of the true events, tie rule included. If two events of one approver share a time stamp, or come from clocks up to $\delta$ apart, it can differ from the order in which they acted." Optionally have the gate escalate on such ties.

**11. Labelling of standard results is incomplete.** (gap)
The Introduction says "Most of the mathematics is standard, and we say where". The list in Section 4 names Thm 2, Cor 3 and Props 4, 5, 11. By silence it presents these as new: Thm 1 (Thm 2 with TV=0); Thm 7, where 1-p(z)=(1-e^{-z})/z is the standard expected-freshness formula for a periodically refreshed copy of a Poisson-changing source (Cho and Garcia-Molina), and the optimum is the classical inspection/checkpoint-interval problem with its square-root law; Thm 8 (lock, validate, install: concurrency control) and Prop 9 (time of check to time of use, cited only in Section 2). I could not check the references offline.
Fix: "Theorems 1, 7 and 8 and Proposition 9 are also standard arguments in this setting: ... . Theorem 10 is a decomposition of our own definitions." Add a citation for Thm 7.

**12. Theorem 7 leaves out assumptions it uses.** (gap)
"The age of the record at an action is uniform on [0,T]" holds only if the watermark equals the moment of the read (delta=0, instantaneous read) and the action takes effect when the record is consulted. With v-delta and a look-to-effect time d, the exposed length is uniform on [delta+d, T+delta+d] and J changes.
Fix: add "Reads are instantaneous, $\delta=0$, and an action takes effect when the record is consulted."

**13. Conditions stated for Auth_E are not sufficient.** (gap)
After Theorem 10: "the conditions of Theorem 8 for Auth_R, and a record with no missing event at x(u)". Clause (vi) also needs the policy in force AT x(u). A3 gives it at w_i, and A6 tolerates an immaterial policy change.
Fix: "a record with no missing event and no missing change of policy at $x(u)$".

**14. An empty set of applicable decisions permits.** (gap)
Section 3.4: "\textsc{permit} only if every applicable decision stands and the action complies with all of them". If anchoring finds nothing, this condition and clause (ii) hold vacuously. A1 rules that out for Auth_S, but nothing does for the gate or for Auth_R.
Fix: "If no decision is found, or one is unresolved, the answer is \textsc{escalate}" (or state that no decision means no restriction).

**15. The model-checking paragraph says more than the model tests.** (gap)
All counts, verdicts and shortest traces I reran agree with the paper (Section C). However:
- There are two actors but one approver (`Approvers = {a1}`), so an approval by one and an objection by another is never explored. The paper says "two actors" without this. The half-open runs use one decision; the paper does not say so.
- Not in the model: base commit, change hash, policy, chi, delta, paging, delayed ingestion at the boundary (its read is one atomic step on the source itself). Clauses (iii) and (iv) and the version part of (i) are therefore untested. Removing the snapshot test `DecEvents(L2) = authz.snap` leaves all six properties true (286,398 states), and so does removing `Permit(L2,...)` instead. Only removing both breaks ExecutionSafety.
- Some properties hold by construction. RevocationRespected cannot fail: `GateD` returns "permit" only if the state is "approved". In atomic mode the guard implies ExecutionSafety and ExpiryRespected in the same step.
- Informative parts: ReconstructionAtWatermark (including `<=` in the half-open model breaks it after 2 steps), split, advisory, locked, margin and stall (removing the lock breaks ExecutionSafety).
Fix: add "with one approver", "half-open runs with one decision", and "The model has no base commit, change hash, policy or clock difference. Its boundary reads the source itself, so for the atomic mode the safety property restates the guard."

**16. Zeros in Section 5 do not follow the rule "applied throughout".** (gap)
"For each zero the upper bound is 0.8% if instances were independent" (0 of 480) is the upper end of a two-sided interval (Wilson 0.79%, exact 0.77%). The one-sided bound of Prop 11 is 0.6%. The method is not named. "0.13%" for 2,880 audits is labelled Wilson, also two-sided (one-sided exact: 0.10%). Section 6 says "Four rules apply throughout ... Beside each zero we give two one-sided 95% bounds".
Fix: give 0.6% and 0.10% with Prop 11, or label both "two-sided Wilson" and limit the rule to the agent studies.

### C. Unclear

**17.** Table row "Mediation: a direct push skips the boundary ... R, S, E" (also "Witness version ... after the record changed"). S fails only if the push is a prohibited change, or if the change of record was material. A harmless push fails only R and E (script, case "harmless push"). Fix: "a direct push lands a prohibited change"; "is used again after a withdrawal was recorded".

**18.** Table rows "Record version" and "Linearization point" are the same case (withdrawal between check and merge), and both break A6 too, so "drops one condition at a time and keeps the rest" is loose. "Lands" must mean "is recorded", or R does not fail. Fix: put "(i), A6" for the first; drop the second, or describe it as evaluating the predicate at the wrong time.

**19.** Section 3.5: "An atomic check can secure (i) to (iv) without a timing assumption. The other modes cannot." A version-bound boundary with compare-and-swap on the branch secures (iii) and (iv) (Prop 9 grants this). Fix: "The other modes cannot secure (i) and (ii)."

**20.** After Thm 1: "no wording, model or gate can tell the case apart". The boundary in RQ5 is a gate and does so, by reading again. Fix: "no wording, model or gate that works from that record".

**21.** Definition 2 fixes the observation time for events but not for policy: \hat\pi_i(t) may have been recorded after o. Fix: \hat\pi_i(t\mid o). Theorem 6 should also say that o is no earlier than the end of the read.

**22.** x(u) is compared with source times (s(e)<x(u), [w_i,x(u))), but its clock is never named. Fix: "$x(u)$ is read on the source's clock; if another clock is used, $[w_i,x(u)+\delta)$ takes its place."

**23.** Equation (chain): Pr[G1] <= r(w,x) holds for one decision and requires Prop 5's independence of x. An action bound by several decisions needs their summed intensity. Fix: "for one applicable decision, under the assumptions of Proposition 5".

**24.** Future work: "how often approvals change after a merge and how long a record stays unread. Those are the first two factors of Equation". They are lambda and x-w, the inputs to the first factor; materiality is the second. Fix: "They determine the first factor and part of the second."

**25.** `check_mathematics.py` says it checks "the results in Section 4". For Thm 8 it checks only the arithmetic of clause (v). The Boole check defines V inside the union, and the Prop 11 check inverts its own formula, so neither can fail. Fix: say so in its header.

### D. Nits

26. Clause (v) is "just before t", while Theorem 8 bounds the clock "to x(u)". With a clock that steps back at x(u) these differ. Write "at every instant from that reading up to $x(u)$".
27. Boole for committed changes needs Pr[M]>0.
28. Cor 3: the proof gives the AAC* claim directly; the TV claim follows only through Thm 2. Add "and TV is the largest value of AAC-PAR (Theorem 2)".
29. "about 3/n" is for large n (n=12: 22.1% against 25%).
30. Notation: c_P, c_E, c_D, gamma, eta, ell, h, d, G_k, F_k, V, M are not in the table. h is both an interval end and a function (Appendix A). \varphi and \phi are both used for the implementing probability.
31. "explored every state": runs that end in a violation stop at the first one.
32. Conclusion: "We proved that this suffices under seven stated assumptions" is right only once finding 5 is fixed.
33. `check_mathematics.py` labels the Prop 5 interval "(1, 6]"; the paper uses [w,x).

### E. The formal model and scripts: what each really tests

- `formal/run.sh`: rerun in full; 8 of 8 as expected, with the same distinct-state counts as the paper (498,874; 722,974). It can fail: a wrong verdict or missing Java prints UNEXPECTED and exits non-zero. It does not compare state counts.
- Not vacuous as to reachability. margin-reached shows a commit in margin mode only; I ran NeverExecuted for the others, and atomic-gap, atomic-naive and locked-authority also reach a commit. Suggest shipping these three configurations.
- MaxT=4 is needed for margin-stall, as claimed. "margin" passes only because MayAdvance encodes the clock-progress assumption, which the paper says; "stall" is the right control.
- Original model: rerun gives atomic 345,684 states; split violated after 6 steps, advisory after 5; naive watermark after 2. The two-decision count 6,154,434 agrees with the stored log and was not rerun.
- `check_mathematics.py`: 27 of 27. Real tests: Thm 2, frontier, Cor 3, Prop 4, the Prop 5 simulation, Thm 7 (minimum, units, percentages), clause (v) with its two counterexamples. Trivial: Boole and Prop 11.
- `check_authorization.py`: 25 of 25. Non-vacuous: 2,832 effects satisfy A1-A7, some with an immaterial or missing late event, and for each A_k a world where only A_k fails is unauthorized. It checks Thm 10 and Auth_E => Auth_S. It does not check Thm 8, and it hard-codes the gate rule missing from the paper (finding 5). "No case there meets all the assumptions and breaks a conclusion" is right for Thm 10 only; say so.

### F. Checked and found correct as written

- Section 3.1: ordering of observed events; unseen/late definitions; delta=2 eta; difference versus progress of clocks (forward case).
- Section 3.2: four senses of completeness; determinism does not imply truth. Half-open convention at h; rounding down is conservative.
- Definition 4: Auth_E implies Auth_R and Auth_S; neither R nor S implies the other; R and S together do not give E (all by argument and by exhaustive search).
- Thm 1. Thm 2, equality policy, and existence of the maximum in AAC*. The d-example: TV=d, AAC*=min{1, eps/(1-d)}, d=1, eps=0. Appendix "The attainable limit". Cor 3 (statement).
- Prop 4: threshold, ties, degenerate zeros, limit in c_P, escalate/decline rule, all three numerical examples.
- Prop 5: occurrence formula, upper bound, equality case, thinning (under its own definition of missing); stopping-time warnings; Jensen direction.
- Chain rule. Thm 6 given its exactness premise. V inside the union of F_k, and both Boole bounds, given finding 5.
- Thm 7 given finding 12: J, kappa dimensionless, unique minimum iff kappa<1, monotone for kappa>=1 including kappa=1, limit, small-kappa rule, 5%/40%/0.1%/6.7%; appendix proof.
- Thm 8 clauses (i), (iii), (iv) given finding 9, and (v) in both forms. The four expiry cases; safety only, no liveness.
- Prop 9 and its remarks.
- Prop 11; optimism under positive dependence; every entry of tab:icc recomputed, beta-binomial column included; 1.5% (200) and 3.6% (82) for the prototype; 82+118=200.
- fig:theory: (a) curves and caption; (b) as an upper bound; (c) dots at z*=0.532 and 1.678 for kappa=0.1 and 0.5, none for kappa>=1.
- Counterexample table: the "Fails" column is right for the 12 scripted rows as the script builds them; for the wording of others see 17 and 18.
- Sign-flip minima 0.125 and 0.0625 for four code bases.
- Abstract: no theoretical overclaim found. Conclusion: "closes for the record it covers" is properly limited.
