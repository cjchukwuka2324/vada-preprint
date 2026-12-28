# Reproducibility guide

27 December 2026, for `VADA_FLAGSHIP_PREPRINT_V1_FINAL.tex`. "Reproduce" can mean three things. They need different material and show different things.

| Level | What you do | What you need | In this archive | What it shows |
|---|---|---|---|---|
| 1, numbers | Recompute every checked number, table and figure from the archived grades | Python; LaTeX for the PDF | **complete** | that the paper follows from the archive |
| 2, deterministic work | Rerun the mathematics, the model checking and the reference rules | Python, Node.js, Java | **complete for these**. DecisionBench, the fault simulators, the anchoring benchmark and the race test need code that is in the replication repository | that the code does what we say |
| 3, agent sessions | Run the studies again with a model | harness, code bases, model access | **not here**: replication repository | whether the effects appear again |

None of the three is independent validation. `VADA_EXTERNAL_VALIDATION_ROADMAP.md` says what that needs.

**Availability.** The archive and the study code are in https://github.com/cjchukwuka2324/vada-preprint. What is left out, and why, is listed below and in `VADA_DATA_DICTIONARY.md`. In this guide, "the replication repository" is that repository, and "this archive" is its folder `research/`, which was also packaged on its own.

## Levels 1 and 2: one command

```
pip install -r requirements.txt
research/flagship/v1-final/reproduce.sh [path/to/tla2tools.jar]
```

It takes one to two minutes on four cores and needs no network and no model key. It checks the file hashes, recomputes everything below, redraws the figures, compiles the PDF and says PASS, FAIL or SKIP for each step.

| Step | Script | Expected |
|---|---|---|
| Registered contrasts | `scripts/statistical_validation.py` | 23 contrasts, `mismatches: none` |
| Session accounting, zero bounds | `v1-final/scripts/check_statistics.py` | 44 of 44 |
| Tables and numbers in the text | `v1-final/scripts/check_manuscript.py --tables FILE` | 115 of 115; FILE gets the recomputed rows (`evidence/regenerated_values.md`) |
| Mathematics | `v1-final/scripts/check_mathematics.py` | 27 of 27 |
| Authorization predicates and their counterexamples | `v1-final/scripts/check_authorization.py` | 27 of 27 |
| Data dictionary | `v1-final/scripts/data_dictionary.py` | 7,008 sessions, 56 fields, all described |
| Figures | `v1-final/scripts/make_figures.py` | six data and theory figures, identical to the packaged ones |
| Claim ledger | `v1-final/scripts/build_ledger.py` | 63 claims, every sentence with a number covered; also writes `VADA_CLAIM_EVIDENCE_MATRIX.md` |
| Coverage rules | `v1-final/reference/coverage.test.mjs` | 9 tests pass |
| Half-open model | `v1-final/formal/run.sh` | 8 configurations as expected |
| PDF | `v1-final/build.sh` | 37 pages |

Without the jar, model checking is skipped. Get `tla2tools.jar` from the TLA+ project's releases.

**Not covered by the number check:** the sizes of the scaling study, the DecisionBench scores and the model-checking counts. They come from the reports named in the claim ledger.

The original model is in `formal/`: `java -cp tla2tools.jar tlc2.TLC -workers 1 -config atomic-TRUE.cfg VADAAuth.tla`.

| Configuration | Expected |
|---|---|
| `atomic-TRUE.cfg` | no violation; 345,684 distinct states |
| `atomic-TRUE-2dec.cfg` | no violation; 6,154,434 distinct states, a few minutes |
| `atomic-FALSE.cfg` | reconstruction violated after 2 steps (naive watermark) |
| `split-TRUE.cfg` | unauthorized execution after 6 steps |
| `advisory-TRUE.cfg` | unauthorized execution after 5 steps |

Use one worker for the last three: with several, TLC may print a run that is not the shortest.

## Environment used

Python 3.13.18 with numpy 2.5.3 and scipy 1.18.1; TeX Live 2023; Node.js 22.23.5; Java 11 or later; Linux on four cores. Python 3.11 or later should do. Random parts use fixed seeds.

## Level 3: agent sessions

The replication repository has the harness, a runner and the comparators that contain no Iolaus code. Its `REPLICATE.md` has the steps. **Only three studies can be run again, in part:** existing practice (git only, code-host reader, rules file), handovers (git only) and uncertain links (all arms). These were set up, run and graded there with **scripted** agents. No model session was repeated.

What a replication must know:

- **Model.** Our sessions used the aliases Claude Sonnet and Claude Haiku in December 2026. The exact snapshots were not recorded and cannot be named. A new run may meet other models, and its counts will differ.
- **Cost.** 7,008 sessions; tokens per session are in `out/*-usage.csv` of the replication repository for four studies.
- **Platform.** Agents had shell and file tools and no web tools. Each session starts fresh and gets only its task.
- **Isolation.** Check before each round that a new session sees no messages from whoever runs the study. Ours sometimes did.
- **Rule.** Never rerun a session because of its result.
- **Iolaus arms.** The Iolaus programs, and the first documentation bot, which contains Iolaus code, are not available in any form. An outside team cannot run those arms again. It can recompute their results from the archived grades, or test a system of its own with `lab/arms/reviews-file.mjs` as a pattern.

## What this archive leaves out, and why

| Left out | Reason |
|---|---|
| Harness, fixture generators, other comparators, boundary code, DecisionBench cases | in the replication repository; `HASHES.txt` lists their hashes |
| Iolaus programs, source and compiled, and the first documentation bot | a commercial product, or code from it. Its author does not release it. `HASHES.txt` and Appendix F give the hashes |
| The held-out set of DecisionBench version 2 | must stay sealed; only hashes exist outside the author's storage |
| Raw session transcripts | they may hold material from the environment that the sessions ran in |
| Grafana, Node.js and TypeScript | public at the commits in Appendix F |
| Session links, message ids, private repository names, folder names of the author's machine | replaced in the copies by the build script. Programs whose hashes were frozen keep their folder names |

## Licences

Code is Apache-2.0, and text and data are CC BY 4.0. The author chose both on 27 December 2026. Iolaus is not included and not licensed. Lines quoted from Grafana (AGPL-3.0), Node.js (MIT) and TypeScript (Apache-2.0) keep their own licences.

## Known limits of the reproduction

- `v1-final/reference/gate.test.mjs` needs `experiments/handover/vada/`, which is in the repository but not in the separately packaged archive.
- The second analysis program has the same author as the first.
- `scripts/statistical_validation.py` prints beta-binomial bounds up to 0.12 points off. `v1-final/scripts/zero_bounds.py` has the finer ones, which the paper uses.
- The check on events at the watermark used build folders that are not archived (`evidence/watermark_ties.md`).
- `check_mathematics.py` looks for counterexamples. It proves nothing. TLC searches a finite model.

## Build the archive again

```
python3 v1-final/scripts/build_package.py <new empty folder>
```

The script needs the author's repository. It copies the files, removes private strings, stops if one is left or if any line of product source is found, writes the hashes, and runs the command above in a copy with a fresh Python environment.
