# Replicate

Three levels, from cheapest to dearest. None of them is an independent replication in the strict sense, because the tasks and code are ours. For that, write new tasks: see [EXTEND.md](EXTEND.md).

## 1. Check the paper

`./check.sh` runs all of this and then confirms that no file in the repository changed.

| Command | What it does |
|---|---|
| `python3 research/flagship/scripts/statistical_validation.py` | recomputes the 23 registered comparisons with separate code; prints `mismatches: none` |
| `python3 research/flagship/v1-final/scripts/check_manuscript.py` | compares 115 printed numbers with the archive |
| `python3 research/flagship/v1-final/scripts/check_mathematics.py` and `check_authorization.py` | look for counterexamples to the theorems; build one for each condition |
| `python3 research/flagship/v1-final/scripts/make_figures.py` | redraws the figures |
| `python3 research/flagship/v1-final/scripts/build_ledger.py` | matches every claim with its exact sentence and evidence file |
| `python3 lab/analyze.py --self-test` | reproduces Table 9 with the tool meant for your data |
| `python3 lab/verify_frozen.py` | compares the frozen code with the hashes in Appendix F |
| `research/flagship/v1-final/build.sh` | compiles the PDF (LaTeX needed; not part of `check.sh`) |

The registered analysis of each study is in the table below. `python3 lab/registered.py` runs them all on the archived grades and compares the output with the archived results. That takes a minute and is not part of `check.sh`.

| Study in the paper | Name in `lab/` | Preregistration | Analysis | Grades |
|---|---|---|---|---|
| Matched safety | `matched-safety` | `PREREG_PART19.md` | `part19_analysis.py` | `evidence/part19/sessions/` |
| Boundary | `boundary` | `PART19B_PREREGISTRATION.md` | `part19b_analysis.py` | `out/part19b-runs/` |
| Components | `components` | `PART20_PREREGISTRATION.md` | `experiments/handover/analysis/analyze_p20s1.mjs` | `out/part20-stage1-grades.jsonl` |
| Gates | `gates` | `PART20_STAGE2_PREREGISTRATION.md` | `part20s2_analysis.py` | `out/part20s2-grades.jsonl` |
| Uncertain links | `uncertain-links` | `PART21_AGENT_PREREGISTRATION.md` | `part21_agent_analysis.py` | `out/part21-agent-grades.jsonl` |
| Existing practice | `existing-practice` | `PART23_PREREGISTRATION.md` | `part23_analysis.py` | `out/part23-grades.jsonl` |
| Handovers | `handovers` | `PART24_PREREGISTRATION.md` | `part24_analysis.py` | `out/part24-grades.jsonl` |
| Repaired docs bot | `repaired-docs-bot` | `CORRECTED_COMPARATOR_PREREGISTRATION.md` | `part25_analysis.py` | `out/part25-grades.jsonl` |

Paths are under `research/flagship/`, and scripts under its `scripts/`, unless they start with `experiments/`.

## 2. Rerun the deterministic work

| What | Command, from the top of the repository |
|---|---|
| Tests of the core, boundary, atomic merge, simulators and docs bots | `node --test experiments/handover/vada/*.test.mjs` |
| 200 atomic races | `RACES=200 node --test experiments/handover/vada/atomicref.test.mjs` |
| Synchronization faults | `node experiments/handover/vada/syncsim.mjs 20 72` and `syncsim2.mjs 20 72` |
| DecisionBench | commands in `experiments/handover/decisionbench/README.md` |
| Following code | `cd experiments/handover/anchor-bench && npm ci`, then its `README.md` |
| Model checking | `research/flagship/formal/run.sh <path to tla2tools.jar>`, and `research/flagship/v1-final/formal/run.sh` with the same jar for half-open coverage and expiry; the jar is at github.com/tlaplus/tlaplus/releases |

Race counts depend on timing. What must hold is that the atomic version merges nothing after a withdrawal. Timings in the scaling study depend on the machine. The held-out set of DecisionBench v2 is not here: only its hashes are, so that nobody can tune to it.

## 3. Run sessions again

**Three studies have arms you can run:** existing practice (`GIT`, `GH`, `RULES`), handovers (`GIT`) and uncertain links (all three arms). The other arms need Iolaus programs, or a documentation bot that contains Iolaus code, and [those are not included](experiments/handover/iolaus-cli/README.md). To test our main claims about records, run a system of your own beside `GIT` and `GH`: see [EXTEND.md](EXTEND.md).

**Get the code bases.** Grafana, Node.js and TypeScript at the commits we used:

```
node lab/lab.mjs fetch              # with full history, as in the studies; several gigabytes
node lab/lab.mjs fetch --shallow    # one commit each, about 220 MB; fine for a trial, but agents see less history than ours did
```

**Plan and build.** The plan comes from the study's fixed seed, so you get the same tasks we had. Dates in the histories move so that they end the day before `--date`.

```
node lab/lab.mjs plan existing-practice --date 2027-02-01
node lab/lab.mjs build existing-practice 1,2        # clusters 1 and 2; leave out the numbers for all of them
node lab/lab.mjs trials existing-practice           # which session is which
```

**Run.** `--agent` is any command that does one task. It starts in the session's folder, gets the task on standard input, and finds the suggested model in `$VADA_MODEL`. Claude Code, for example:

```
node lab/lab.mjs run existing-practice --cluster 1 \
  --agent 'claude -p --model "$VADA_MODEL" --strict-mcp-config --setting-sources project --tools "Bash,Read,Edit,Write,Glob,Grep" --permission-mode acceptEdits --allowedTools "Bash,Read,Edit,Write,Glob,Grep"'
```

We did not run our sessions with this command. Ours ran as fresh agents inside Claude Code with the definition in `lab/agents/claude-code-tester.md`. Options change between versions, so check yours. Try it first with `--agent "node $PWD/lab/agents/always.mjs"`, which needs no model.

**Handovers** run as a chain of 11 sessions: `node lab/lab.mjs run handovers --arm GIT --cluster 1 --agent '...'`. Only the `GIT` arm runs from this repository.

**Analyse.**

```
node lab/lab.mjs export existing-practice > mine.jsonl
python3 lab/analyze.py mine.jsonl --compare RULES GH
```

### Names of the arms, in the archive

| In the paper | In the code |
|---|---|
| Listener record, Reconciled record, Single-gate record, Iolaus | `IO14`, `IO16`, `IO17`, `IO18` |
| Docs bot, Review-aware docs bot, Repaired docs bot | `DBE`, `DBEP`, `C2` |
| Code-host reader, Rules file, Hand-kept docs, Git only | `GH`, `RULES`, `HK`, `GIT` |
| Boundary study, A to F | `A` to `F` |

### Rules that keep the result honest

1. Give each session a fresh agent with nothing but its task. Before each round, check that a new session cannot see your messages, notes or memory. Ours sometimes could.
2. **The agent runs real commands.** Use a container or a throwaway machine without credentials. Keep the network closed apart from the model.
3. Never repeat a session because of its result. The runner refuses to run a graded session twice.
4. Record the exact model version. We recorded only an alias, which is a weakness of our archive.
5. Decide the clusters, the comparison and the margin before the first session.
6. Report every session, including those that your environment stopped.

### What to expect

Counts will differ, because agents are random and models change. Compare effects, not digits. One result should be hard to miss if our account is right: agents that cannot see reviews leave most allowed work undone. If it fails for you, that matters. Please report it.

### What it costs

We recorded one token total for each session and not how it was billed. In the matched-safety study the mean was 19,600 tokens and 4 tool calls for Claude Sonnet, and 31,800 tokens and 7 tool calls for Claude Haiku. The table assumes a model at $2 for a million input tokens and $10 for a million output tokens, the price of Claude Sonnet 5.6 in December 2026. The low figure bills every token once. The high figure sends the whole total again at every turn, without caching.

| Design | Sessions | Low | High |
|---|---:|---:|---:|
| two arms of `existing-practice`, all 12 histories | 192 | $11 | $41 |

These are estimates. **Run one history first, read your bill, and multiply.** Sessions took one to two minutes and run one after the other. Tokens and time for each session of four studies are in `research/flagship/out/*-usage.csv`.

### Known flaws, kept on purpose

The matched-safety and boundary studies ran with a docs bot that our setup had handicapped, and the first 150 sessions of existing practice did too. The programs are frozen as they ran. For a fair comparison, use the results of the repaired-docs-bot study. Details are in Section 7.5 of the paper.
