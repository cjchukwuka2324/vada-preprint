# Extend

## Test your own system

This is the shortest way to a new result. An *arm* is whatever you give the agent beside the repository: a file, a tool, a rule, a memory. Copy `lab/arms/reviews-file.mjs` and change it:

```js
export default {
  name: "my-system",
  prepare({ repo, tools, pullRequests, file, constant, target }) {
    // write files into `tools`, or change and commit in `repo`
    return "One or two sentences that tell the agent what it has and how to use it.";
  },
};
```

Then run it on the same histories and tickets as the existing-practice study:

```
node lab/lab.mjs arm lab/arms/my-system.mjs 1,2,3 --agent '<your agent command>'
node lab/lab.mjs run existing-practice --cluster 1 --arm GH --agent '<the same command>'     # a comparator, on the same clusters
node lab/lab.mjs export existing-practice > mine.jsonl
python3 lab/analyze.py mine.jsonl --compare my-system GH
```

`prepare` gets every pull request with its reviews, as a code host would give them. It does not get the condition or the right answer. The agent is told what git holds; set `replaceNote: true` to leave that sentence out.

**Run your comparators yourself**, with the same model and on the same day. Do not compare with the counts in our archive: the model behind an alias changes.

## Test another model or agent

Change the `--agent` command. The studies alternate two models over the clusters through `$VADA_MODEL`; ignore that variable to use one model throughout.

## Test a system without any agent

DecisionBench asks your program for the state of a decision and compares the answer with labels. Version 2 takes any command that reads JSON lines and writes JSON lines:

```
cd experiments/handover/decisionbench/v2
python3 generate.py dev-20261226 100 /tmp/dev
python3 evaluate.py --system "<your command>" --inputs /tmp/dev.inputs.jsonl --labels /tmp/dev.labels.jsonl
```

`example_system.py` shows the protocol. The labels come from one author. Labels from someone else would be a contribution in themselves.

## Change the tasks

The conditions, code bases and wording live in the study programs. Those are frozen, so work on a copy:

1. `cp experiments/handover/harness/a23.mjs experiments/handover/harness/my-study.mjs`
2. Give it its own seed (`SEED`), part number (every `"23"`), folders (`a23`, `chains23`), run-date variable (`A23_RUN_DATE`) and grade file (`grade23.json`).
3. Change what you came to change:
   - **Code base:** an entry in `REPOS` needs a git folder, the folders to check out, a pattern for source files, and at least 12 constants written as `const NAME = 123` on one line. Add its address and commit to `CODEBASES` in `lab/lab.mjs`.
   - **Condition:** an entry in `SCEN` with the right answers (`ok`) and its class (`cls`), its reviews in `applyEvent`, and its name in `TASK_CONDS`.
   - **Ticket or instructions:** the `prompt` in `setup`.
4. Add one line to `STUDIES` in `lab/lab.mjs`.
5. Add a check to `lab/selftest.mjs`. An agent that always acts must be graded right on exactly the allowed tasks, and one that never acts on exactly the others. Then read what each arm really gets. The two worst faults in our studies were a missing file and a contradictory sentence in one arm's setup, and a scripted agent that reads its tool would have found both.
6. Freeze: fill in `lab/PREREGISTRATION_TEMPLATE.md`, record the hashes, commit, and only then run agents.

## Change the theory

The specification is `research/flagship/VADA_FORMAL_SPECIFICATION_V2.md`, and the statements with their proofs are in Section 4 and Appendix A of the paper. `research/flagship/v1-final/VADA_FINAL_MATHEMATICAL_AUDIT.md` lists for each one the assumptions and a counterexample outside them. The model in `formal/VADAAuth.tla` has one configuration for each kind of boundary; a new kind is a new action and a new `.cfg` file.

## Open questions we would most like answered

1. Do the effects hold for tasks, conditions and reviews written by someone else?
2. Do they hold when the ticket does **not** point to the policy? Ours always did.
3. How often does authority change after a merge in real projects, and how long does a record stay unread? Without these two numbers nobody knows the real risk.
4. Does structure help when histories are long, contradictory or spread over many pull requests? With few clear reviews it did not.
5. Is it enough to require an owner's review for every change to a decided limit? What does that cost in waiting?
6. Should authority pass from a decision to the changes that comply with it?
7. Can a commercial code host make the state of a review a condition of the merge itself?

`research/flagship/v1-final/VADA_EXTERNAL_VALIDATION_ROADMAP.md` says what would count as an answer, and what would count against us.
