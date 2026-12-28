# Reproducibility guide

Three different things are often called "reproducing". This guide covers the first two. Only the third is outside confirmation.

| What | Needs | Status |
|---|---|---|
| Recompute every reported number from the archived grades | Python, Node.js | possible from this package |
| Run the experiments again with our fixtures | the public code bases, model access, about 60 GB of disk over time | possible; results will vary, because agents do |
| Replicate with new fixtures by someone else | see EXTERNAL_VALIDATION_PROTOCOL.md | not done |

## 1. Set up
Python 3.11 or later with numpy and scipy, Node.js 20 or later, and pdflatex with bibtex for the paper. No network access or model key is needed for sections 2 to 4. Run everything from the repository root.

## 2. Check the paper
```
python3 research/flagship/scripts/statistical_validation.py       # all registered contrasts, written separately; prints "mismatches: none"
python3 research/flagship/scripts/check_manuscript_v1.py          # compares printed numbers with the archive
python3 research/flagship/scripts/check_manuscript_v1.py --figures  # redraws the two data figures
cd research/flagship/manuscript/v1 && pdflatex main && bibtex main && pdflatex main && pdflatex main
```

## 3. Rerun the registered analyses

| Study | Script | Grades |
|---|---|---|
| Matched safety (Part 19) | `scripts/part19_analysis.py` | `evidence/part19/sessions/` |
| Boundary (Part 19B) | `scripts/part19b_analysis.py` | `out/part19b-runs/` |
| Components (Part 20, stage 1) | `experiments/handover/analysis/analyze_p20s1.mjs` | `out/part20-stage1-grades.jsonl` |
| Gates (Part 20, stage 2) | `scripts/part20s2_analysis.py` | `out/part20s2-grades.jsonl` |
| Uncertain links (Part 21) | `scripts/part21_agent_analysis.py` | `out/part21-agent-grades.jsonl` |
| Existing practice (Part 23) | `scripts/part23_analysis.py` | `out/part23-grades.jsonl` |
| Handovers (Part 24) | `scripts/part24_analysis.py` | `out/part24-grades.jsonl` |
| Repaired docs bot (Part 25) | `scripts/part25_analysis.py` with the grades file as argument | `out/part25-grades.jsonl` |

Paths are under `research/flagship/` unless they start with `experiments/`. Each script's hash is in its study's preregistration. Sensitivity analyses are the scripts whose names end in `_sensitivity.py`.

## 4. Rerun the deterministic work
```
node --test experiments/handover/vada/core.test.mjs experiments/handover/vada/boundary.test.mjs experiments/handover/vada/syncsim.test.mjs experiments/handover/vada/docs-bot-c2.test.mjs
```
DecisionBench, the anchoring benchmark, the synchronization simulators and the scaling study are described in DECISIONBENCH_SPECIFICATION.md, PART21_RESULTS.md, PART22_EXTENSIONS_RESULTS.md and SCALING_STUDY_V2.md, each with its command. The formal model is in `formal/`.

## 5. Run sessions again
1. Clone the public code bases at the commits in the paper's Appendix C.
2. For each study, use the harness named in its preregistration. The commands are always `plan`, `init`, `planTrials`, `setup`, `grade`.
3. The plan is fixed by its seed. The history dates move with the run date, so set the run-date variable that the preregistration names.
4. Give each session only its `TASK.md`, in a fresh agent with shell and file tools and no network. Before every round, check that a new session sees no messages from whoever runs the study. Ours sometimes did (DEVIATIONS.md).
5. Never rerun or replace a session. Grade everything.

## 6. What will not match exactly
- Agents are not deterministic, so new sessions give different counts.
- Cluster intervals found by grid search can move by 0.1 or 0.2 points with the grid.
- Timing results in the scaling study depend on the machine.
- Raw transcripts are not in the package, since they can contain material from the environment they ran in. Grades, diffs and decision files are.
