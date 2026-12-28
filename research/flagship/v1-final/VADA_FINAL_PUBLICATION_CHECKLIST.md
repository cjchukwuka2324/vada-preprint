# Final publication checklist

27 December 2026. **Nothing has been submitted or released.** PASS means that the evidence in the last column was looked at for this version. FAIL means not done or not confirmed, including items that only the author can do. No item was marked without a check.

**47 of 51 items pass. Four fail, all waiting for the author. None is a known scientific fault.** Updated for the release pass; eight items are new.

## Mathematical integrity

| Item | State | Evidence |
|---|---|---|
| Temporal coverage boundary corrected | PASS | Definitions 2 and 3; `VADA_FINAL_MATHEMATICAL_AUDIT.md`, change 1; `formal/out/summary.txt`; `reference/coverage.test.mjs` |
| Reconstruction semantics consistent | PASS | Theorem 6 and its audit entry; same half-open rule in Figure 2, Proposition 5 and Theorem 10 |
| Theorem 8 expiry issue resolved | PASS | Theorem 8 with two forms of the condition and a named clock-progress assumption; configurations `locked-expiry` and `margin-stall` fail, as they should, and `margin` passes |
| Theorem 10 concludes no more than its premises give | PASS | three predicates in Definition 4; `check_authorization.py`, 27 of 27, complete search of a small world |
| Occurrence and missing events kept apart | PASS | Proposition 5; simulation in `check_mathematics.py` |
| Independent review of the mathematics | PASS | `release/VADA_INDEPENDENT_MATHEMATICAL_REVIEW.md`: 4 errors and 12 gaps found and repaired. The reviewer was an AI model |
| Atomic execution assumptions verified | PASS | each assumption is stated in the theorem and tied to what the prototype did or did not test (Sections 4.4 and 6.7). The commit-time limit τ is an assumption, not a measurement |
| Proposition 4 interpretation corrected | PASS | worked cases in the paper; two checks in `check_mathematics.py` |
| Total variation bound verified | PASS | four checks in `check_mathematics.py`; audit entry for Theorem 2 |
| Attainable autonomy frontier verified | PASS | frontier, d < 1 and d = 1 in `check_mathematics.py`; Appendix A |
| Synchronization optimization theorem verified | PASS | seven checks (mean, units, averaging, minimum, κ ≥ 1, two error figures); audit entry for Theorem 7 |
| Statistical dependence terminology corrected | PASS | Proposition 11 and Table 18; `VADA_FINAL_STATISTICAL_AUDIT.md` |
| Appendix D inconsistency resolved | PASS | Section 3.4 and Appendix D; `reference/gate.test.mjs`, all 15 pairs of answers |

No outside mathematician has read the proofs. The paper says so.

## Research integrity

| Item | State | Evidence |
|---|---|---|
| Original research artifacts preserved | PASS | `../arxiv-v1/` and the study code are unchanged since the freeze; changelog |
| All eight studies accounted for | PASS | `VADA_EXPERIMENT_REGISTRY.md` |
| All 7,008 graded sessions accounted for | PASS | `check_statistics.py`, 44 of 44; `evidence/session_accounting.json` |
| All registered hypotheses accurately classified | PASS | Table 15; statistical audit, "Verdicts, counted" (8, 1 and 9) |
| Negative results retained | PASS | abstract; Sections 8.5, 8.7 and 8.8 |
| Comparator defects disclosed | PASS | Sections 7.5, 8.4 and 10; daggers in tables and figures |
| Evidence and claim ledger consistent | PASS | `build_ledger.py`: 63 claims, all 213 sentences with a number covered |
| No fabricated or unsupported results | PASS | 115 of 115 numbers recomputed from grades; every ledger entry names its file |

## Literature

| Item | State | Evidence |
|---|---|---|
| All 93 references audited | PASS | `VADA_REFERENCE_VERIFICATION.md`: 64 records opened, 29 older works confirmed by a listing |
| Prior work credited for the atomic mechanism | PASS | Sections 2 and 6.7; `release/VADA_LITERATURE_UPDATE.md` |
| Related-work matrix verified | PASS | Table 1; same file |
| Novelty claims appropriately qualified | PASS | Sections 1 and 2: "in our searches"; failure to find is not proof |
| No invalid or misleading citations | PASS | no invented or withdrawn work found; quoted numbers read in their source |

The author has not yet read the eight closest papers. That is advised before defending the statement of novelty.

## Reproducibility

| Item | State | Evidence |
|---|---|---|
| Numerical reproduction package complete | PASS | `VADA_RESEARCH_ARTIFACT.zip`; `reproduce.sh` |
| Deterministic reproduction package prepared | PASS | mathematics, model checking and coverage rules in the archive; benchmark, simulators and race test in the replication repository |
| Agent-study replication requirements documented | PASS | `VADA_REPRODUCIBILITY_GUIDE.md`, Level 3 |
| Figures regenerate from archived evidence | PASS | `build_package.py`: regenerated files identical |
| Data dictionary and record of omissions | PASS | `VADA_DATA_DICTIONARY.md`; the script stops at a field without a description |
| Security and privacy screen | PASS | `release/VADA_SECURITY_AUDIT.md`; the build stops at a finding |
| Artifact hashes verified | PASS | `MANIFEST.sha256`, checked before and after the run |
| Clean-environment reproduction tested | PASS | unpacked in an empty folder with a fresh Python environment on the author's cloud machine. Not tested on another person's computer |
| Public artifact accessibility verified or honestly marked pending | PENDING | the paper links to https://github.com/cjchukwuka2324/vada-preprint, which must open without a sign-in before submission |
| Research licensing approved by the author | PENDING | Apache-2.0 and CC BY 4.0 were chosen on 27 December 2026. Iolaus is not released. The arXiv licence is open |

## Manuscript quality

| Item | State | Evidence |
|---|---|---|
| Final manuscript written | PASS | `VADA_FLAGSHIP_PREPRINT_V1_FINAL.tex` |
| Abstract verified | PASS | 248 words; covers theory, results, negative results, repaired comparator, scope of the prototype and limits |
| Mathematical notation consistent | PASS | Table 2; mathematical audit, "Notation that changed" |
| Tables and figures correct | PASS | tables checked by `check_manuscript.py`, figures drawn from the grades |
| Limitations adequately disclosed | PASS | Section 10; 13 disclosed points in `VADA_FINAL_INTERNAL_REVIEW.md` |
| Author declarations confirmed | **FAIL** | written from what the author said earlier (independent researcher, no external funding, founder of Iolaus, AI assistance). The author must read and confirm the final wording |
| PDF compiled and visually inspected | PASS | 37 pages, each looked at; no undefined reference; two lines run over by 1.4 and 4.2 points, not visible |
| References, numbering, fonts and links checked by a program | PASS | `check_layout.py`, 14 of 14; both links opened |
| Claim matrix with allowed and forbidden wording | PASS | `VADA_CLAIM_EVIDENCE_MATRIX.md`, 63 claims |

## Submission readiness

| Item | State | Evidence |
|---|---|---|
| Current official arXiv requirements verified | PASS | read on 27 December 2026; `VADA_ARXIV_METADATA.md` |
| Submission metadata prepared | PASS | same file |
| Submission source archive complete | PASS | `VADA_ARXIV_SUBMISSION_SOURCE.tar.gz`, 9 files |
| Archive independently compiles | PASS | `build_package.py`, empty folder, TeX Live 2023; the text equals the packaged PDF. arXiv's 2025 version was not available here |
| Publication blockers resolved | **FAIL** | cs.SE endorsement for a first submission, licence of the paper, and the three items above and below |
| Author's final approval obtained | **FAIL** | pending |

## What the author must do

1. Read the paper and approve it, with the declarations.
2. Choose the licence of the paper on arXiv.
3. Find an endorser for cs.SE, unless earlier arXiv papers and an institutional address make that unnecessary.
4. Decide whether your own messages quoted in `DEVIATIONS.md` may be released.
5. Make https://github.com/cjchukwuka2324/vada-preprint public (the author chose on 28 December 2026 to link the paper to a public repository), and check that a stranger can open it, before the paper is submitted.
6. Submit from your own account and read arXiv's preview.
