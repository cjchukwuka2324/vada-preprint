# Reproducibility report

27 December 2026. What was run for this release, where, and what came out. Every run was done by the author's side. **None of it is independent replication.**

| Level | Run | Where | Result |
|---|---|---|---|
| Numerical | `reproduce.sh` on the unpacked archive, new Python environment | empty folder | every step passes; every regenerated file equals the packaged one |
| Numerical | `./check.sh`, 14 checks | new build of the replication repository | 14 of 14 |
| Registered analyses | `lab/registered.py`, 12 analyses of eight studies | same | 12 of 12 equal the archived results |
| Formal | half-open model, 8 configurations | same | 8 of 8 as expected; 722,974 states in the largest |
| Formal | original model, 4 configurations | same | 4 of 4. The two-decision run (6,154,434 states) was not repeated today |
| Deterministic | tests of core, boundary, atomic merge and simulators; DecisionBench regenerated and scored | in `check.sh` | pass |
| Mathematics | 27 checks of the results, 27 of the authorization predicates | both | pass |
| Experimental | `lab/selftest.mjs`: all eight studies set up, run and graded with **scripted** agents | replication repository | 8 of 8 |
| Experimental | a study repeated with a model | not run | **not reproduced** |
| Document | `check_layout.py`: references, numbering, fonts, links, metadata | author's repository | 14 of 14 |
| arXiv source | compiled alone in an empty folder | empty folder, TeX Live 2023 | text equals the packaged PDF |

## Numbers compared with the paper

115 printed numbers, 44 accounting and bound checks and 23 registered contrasts agree with the archive. Not covered by a program: sizes in the scaling study, DecisionBench scores as printed, and model-checking counts. Each traces to a named output file through the claim ledger. The model-checking counts were compared with today's runs.

## What an outsider cannot do

- **Meet the same models.** Sessions recorded the aliases Claude Sonnet and Claude Haiku and no snapshot. This cannot be repaired.
- **Read the Iolaus arms.** They are compiled. Their output can be compared, and their logic cannot be inspected. An arm without Iolaus code is included.
- **Check what an agent did on the way.** Transcripts are withheld. The final repository state and the agent's decision file are there.
- **Repeat the search for events at the watermark** in the boundary and handover studies. Those build folders no longer exist.
- **Get the files at all**, until the author releases them.

So we call the numbers and the deterministic work reproducible from the archive, and the agent studies *prepared for replication*, not reproducible.

## Tested environment

Python 3.13 with the pinned packages in `requirements.txt`; Node.js 22 on x64; Java; TeX Live 2023; Linux with four cores. Not tested on another person's machine, on macOS or on Windows.
