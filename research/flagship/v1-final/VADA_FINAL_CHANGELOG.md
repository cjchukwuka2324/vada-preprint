# Changelog of the final version

27 December 2026. From the version frozen earlier the same day (`../arxiv-v1/VADA_ARXIV_V1.tex`, 33 pages, PDF hash starting `22f939dc`) to `VADA_FLAGSHIP_PREPRINT_V1_FINAL.tex` (37 pages). There were two passes on the same day. Items 1 to 21 are the first, up to commit `6f0a94e`, which is frozen on the branch `release/vada-preprint-v1`. The release pass follows them.

**What did not change:** the title, the thesis, every experiment, every registered hypothesis, every session grade, every estimate, registered interval, p-value and verdict. No study was run, rerun or regraded. The frozen version, the preregistrations, the study code and all earlier manuscripts are untouched.

Everything under "Manuscript" corrects the paper. Nothing there says that a study used a corrected version.

## Manuscript: mathematics

1. Verified coverage is half-open, [ℓ, h), in Definitions 2 and 3, the notation, Figure 2, Proposition 5, Theorem 6 and Theorem 10. A state is defined just before a time. The watermark is the start of the read less the clock error, rounded down.
2. Theorem 8 has an authorization predicate that includes expiry, and a margin for clock error and commit time. The paper says that the atomic prototype has no expiry and that the boundary study tested it without a margin.
3. Two predicates are kept apart: authorized on the boundary's record (Auth), and authorized in the world (Auth*). Theorem 10 concludes the second. *Replaced by item 22.*
4. Proposition 4 has worked cases for implementing, escalating and declining, one of them where escalating is never best.
5. The case d = 1 is stated beside Theorem 2.
6. For repeated sessions the exact zero bound is "not valid in general", and "too optimistic" only when failures cluster.
7. New model-checking results for half-open coverage and expiry (498,874 distinct states in the largest run).

## Manuscript: framework and claims

8. Section 3.4 separates an explanatory answer from a permission. Only a decision that stands can supply the limit behind a PERMIT.
9. Appendix D says that the frozen tool prints a limit of a withdrawn decision without marking it as provisional, that this is a defect in the output, and that the verdict was right.
10. "Complete" now means complete under the stated assumptions about the source. "Every event was returned" became "every event that the source returned".
11. The separation of decisions from the actions they permit is future work, with no result claimed.
12. Section 5 says that the studied tools count an event at the watermark as covered, and what we could check.

## Manuscript: numbers

13. Two credible bounds in Table 18: 5.0% to 4.9% and 5.3% to 5.2%. The old program integrated on too coarse a grid.
14. Table 18 names which columns are confidence limits, approximations and credible limits, with the priors.

## Manuscript: availability, references, layout

15. Data and code availability: the tools that contain the commercial product are compiled programs without source. Nothing is said to be public.
16. DOIs added to five references. All 84 checked again.
17. Margins of one inch, as arXiv asks. Table 15 moved beside its section. Abstract 248 words.

## Reproduction package

18. One command, `reproduce.sh`, for all numbers, tables, figures, checks and the PDF.
19. New checks: session accounting (44) and mathematics (24, was 17). The number check still has 115 items.
20. `reference/`: the coverage rules as code, with tests at the boundary. Written after the studies and used in none.

## Replication repository

21. All Iolaus source is out. The compiled versions gave identical output on 1,002 recorded commands. Files that quoted the source are out too.

## Release pass: mathematics

22. Definition 4 has three predicates: recorded, semantic and evidenced. Theorem 8 concludes the first and Theorem 10 the second. The old Theorem 10 concluded more than its premises give.
23. Proposition 5 separates an event that occurs from one that the record misses. The old text used one for the other. Equation 2 is now the Poisson formula and Equation 3 the chain rule.
24. Theorem 8 names the clock-progress assumption, offers a second form in which the store tests expiry, and requires a verdict that is correct for the record.
25. The expiry model had a flaw of ours: the margin run passed only because it was too short. Repaired, run longer (722,974 states), and joined by a run without clock progress that fails.
26. New Table 16 with a counterexample for each condition; new script `check_authorization.py`.
27. The policy in force and the recorded policy have different symbols. Theorem 7 states all its assumptions and cites known work.
28. What the second zero bound means is corrected. The zeros of Sections 6.3 and 6.4 use one-sided limits: 0.10% (was 0.13%) and 0.6% (was 0.8%).

## Release pass: claims and references

29. The atomic mechanism is credited to earlier work. Nine references were added, now 93. Three cells of Table 1 were corrected.
30. "The same wrong answer every time" became "an answer that is repeatable, not right". "Failed" became "not supported".
31. The claim ledger has a readable form, `VADA_CLAIM_EVIDENCE_MATRIX.md`, with endpoint, status, and wording that is and is not allowed.

## Release pass: package

32. New: data dictionary, record of what is left out, security audit, layout map, governance and security files, machine-readable release manifest, plain abstract and citation files.
33. Folder names of the author's machine are replaced in the copies of evidence and reports.

## Public repository

34. The availability section links to the public repository and names what is left out. It said that the archive was private. No result, count or claim changed.
35. The author decided on 28 December not to release the Iolaus programs in any form. Items 15 and 21 are superseded. The availability section says so, and says which studies can and cannot be run again. The sentence about compiled programs and its claim (S-4) are gone with them.

## Not repaired, on purpose

- The unmarked limit in the frozen tool (item 9). Changing it would change a studied artifact.
- The closed interval in the specification of 26 December. See `VADA_SPECIFICATION_ERRATA.md`.
