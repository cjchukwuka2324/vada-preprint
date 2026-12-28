# VADA: Version-Aware Decision Anchoring

Research repository for the preprint *Version-Aware Decision Anchoring for Autonomous Software Engineering: Verified Context, Decision Authority, and Calibrated Autonomy* by Chukwudiebube Chukwuka. [Read the paper](research/flagship/v1-final/VADA_FLAGSHIP_PREPRINT_V1_FINAL.pdf). It is not peer reviewed.

**The question.** A coding agent finds a recorded decision, such as "this batch size may be raised to 4,000, approved by the platform lead". Is that approval still standing? If it was withdrawn last week, an agent with a perfect memory of the decision still makes a prohibited change.

**What is here.** The paper, the proofs, a model-checked specification, the grades and evidence of 7,008 agent sessions in eight preregistered studies, the code that built and graded them, the comparators that contain no Iolaus code, and a benchmark. You can check our numbers, run part of our studies again, or test a system of your own on the same tasks. The Iolaus programs are not here, so [five of the eight studies cannot be run again](experiments/handover/iolaus-cli/README.md), only recomputed from their grades.

## Start here

You need Python 3.11+, git and Node.js 20+.

```
pip install -r requirements.txt
./check.sh                  # recompute the paper's numbers from the archive, and test the code. About a minute.
python3 lab/registered.py   # run the registered analysis of every study on its grades. About a minute.
node lab/selftest.mjs       # set up, run and grade three studies with scripted agents. About a minute.
```

Neither needs a model, a key or a network. `node lab/lab.mjs doctor` tells you what is missing.

| I want to | Read | Cost |
|---|---|---|
| check the paper against its data | [REPLICATE.md, part 1](REPLICATE.md#1-check-the-paper) | free |
| rerun the simulations, benchmark and model checker | [REPLICATE.md, part 2](REPLICATE.md#2-rerun-the-deterministic-work) | free |
| run a study again with real agents | [REPLICATE.md, part 3](REPLICATE.md#3-run-sessions-again) | model access |
| test my own system, model or code base | [EXTEND.md](EXTEND.md) | free to build, model access to run |
| know what the evidence does not show | Section 10 of the paper, [DEVIATIONS.md](research/flagship/DEVIATIONS.md) | |

## What we found, in short

- Reading the full review list once a day removed the prohibited changes that a gap in live capture had caused (22 of 168 to 0 of 168).
- A check enforced at the merge stopped every withdrawal it could see (0 of 120, against 47 of 120 with advice), but not one that arrives after its own last read (23 of 24 got through).
- Computed gates, readable explanations and coverage statements showed no measurable benefit.
- Agents that could read the code host directly did as well as agents with our tool, and a repaired documentation bot was equivalent within 10 points on allowed work.

One author built all of it and has a commercial interest in Iolaus, one of the systems compared. All agents were Claude models, and the review histories were simulated. That is why this repository exists.

## Map

| Path | Contents |
|---|---|
| `lab/` | the runner, scripted agents, an example arm, and the analysis tool for new data. **New code goes here.** |
| `research/flagship/v1-final/` | the paper, its checks, the claim ledger, the audits and the experiment registry |
| `research/flagship/*.md` | specification, proofs, preregistrations, results of each study, deviations |
| `research/flagship/out/`, `evidence/` | grades and evidence for each session |
| `research/flagship/scripts/` | the registered analyses |
| `research/flagship/formal/` | the TLA+ model |
| `experiments/handover/harness/` | the frozen programs that built and graded each study |
| `experiments/handover/vada/` | the framework's core, the boundary, the atomic merge, the simulators and the docs bots |
| `experiments/handover/iolaus-cli/` | hashes of the Iolaus programs used as study arms. **The programs are not included** |
| `experiments/handover/decisionbench/` | the benchmark |
| `experiments/handover/anchor-bench/` | the benchmark for following code |
| `MANIFEST.sha256`, `RELEASE_MANIFEST.json` | hashes of the archive; versions, commands and expected results for programs to read |

If you look for a usual folder name:

| Usual name | Here |
|---|---|
| paper, documentation | `research/flagship/v1-final/` |
| specifications, preregistrations | `research/flagship/*.md` |
| formal-verification | `research/flagship/formal/` and `research/flagship/v1-final/formal/` |
| datasets | `research/flagship/out/` and `research/flagship/evidence/`, explained in [DATA.md](DATA.md) |
| experiments, comparators | `experiments/handover/harness/`, `vada/` and `iolaus-cli/` |
| analysis | `research/flagship/scripts/` and `lab/analyze.py` |
| reproduction | `check.sh`, `lab/` and [REPLICATE.md](REPLICATE.md) |
| research integrity | `research/flagship/DEVIATIONS.md` and the audits in `research/flagship/v1-final/` |

We kept the folders in which the studies ran, because the frozen programs and their hashes depend on them.

Files under `experiments/` and the preregistrations are **frozen**. `lab/verify_frozen.py` compares them with the hashes printed in the paper. Copy a file before you change it.

## Terms of use

Code is Apache-2.0, and text and data are CC BY 4.0. See [LICENSE.md](LICENSE.md). To cite, see [CITATION.cff](CITATION.cff). To contribute or report a failed replication, see [CONTRIBUTING.md](CONTRIBUTING.md). How the repository is run, and how the author's conflict of interest is handled, is in [GOVERNANCE.md](GOVERNANCE.md). Read [SECURITY.md](SECURITY.md) before you run agents.
