# Errata to the research specification

27 December 2026. `../VADA_FORMAL_SPECIFICATION_V2.md` and `../VADA_MATHEMATICAL_PROOFS.md` are historical files of 26 December and are not edited. Where they differ from the paper, the paper counts.

| Place | The file says | The paper says | Did the studied code follow the file? |
|---|---|---|---|
| Specification 4.1 and 4.2, coverage | closed interval, up to and including the watermark | half-open: the instant of the watermark is not covered | yes, closed; see `evidence/watermark_ties.md` for why no result we can check turns on it |
| Specification, boundary protocol | expiry is tested before the merge | either the store tests expiry as part of the commit, or the test needs the margin c + δ + τ < t_W **and** a bound τ on how far the clock advances until the commit | yes: tested without a margin in the boundary study; the atomic prototype has no expiry |
| Specification 7, output rules | a limit from a decision that is not in effect must be marked as unconfirmed | the same (Section 3.4) | **no**: the frozen tool prints such a limit under "Gate 2" without the mark. The verdict is right: only STANDS with COMPLIES gives PERMIT, tested for all 15 pairs. Appendix D shows the case and says so |
| Specification, completeness | "complete" is used for a verified record | a verified interval holds every event only under assumptions C1 to C8 | naming only |
| Specification and proofs, "authorized" | one predicate, or Auth and Auth\* | three: recorded (Auth_R), semantic (Auth_S), evidenced (Auth_E). Theorem 8 gives the first, Theorem 10 the second | naming only |
| Proofs, conditional authorization | the conclusion includes a complete record | it does not: a harmless missing event is allowed | not applicable |
| Proofs, Poisson formula | chance of an unseen event | chance that an event occurs; only an upper bound on a missing one | not applicable |
| Proofs, atomic merge | the verdict is a pure function of the record | it must also be correct for the record | the reference gate accepts a copied display name; Section 6.1 of the paper reports the 30 cases |
| Specification, policy | one policy π | the policy in force π and the policy as recorded are kept apart | the studies had one fixed policy file |
| Proofs, numbering | order of 26 December | Theorems 1, 2, 6, 7, 8, 10; Corollary 3; Propositions 4, 5, 9, 11 | not applicable |

`reference/coverage.mjs` holds the corrected coverage rules as code. It was written on 27 December. **No study used it.**
