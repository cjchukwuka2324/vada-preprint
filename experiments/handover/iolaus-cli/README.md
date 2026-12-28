# Iolaus programs: not included

The studies used research versions of Iolaus, a commercial product. Neither their source nor a compiled form is here. The same holds for the first documentation bot, `harness/docbot-real.mjs`, which uses Iolaus code to read histories.

`NOT_INCLUDED.json` lists the SHA-256 of each program as it ran. Those hashes are also in Appendix F of the paper. You cannot check them against the files, so for these programs you rely on the author's word.

**What this means for you.**

| Study | Arms you can run | Arms you cannot |
|---|---|---|
| Existing practice | Git only, Code-host reader, Rules file, and your own | Hand-kept docs, Review-aware docs bot, Iolaus |
| Handovers | Git only | Review-aware docs bot, Iolaus |
| Uncertain links | all three | none |
| Matched safety, Boundary, Components, Gates, Repaired docs bot | none | all |

For every study, all grades, evidence, preregistrations and analyses are here, and so are the programs that built and graded it. You can recompute each reported number. You cannot run the Iolaus conditions again.

`experiments/handover/vada/core.mjs` is separate. It is the open reference implementation of the VADA rules, and it is included, as are the boundary and the atomic merge.
