# Corrected docs-bot comparator: faults, repair, checks and study plan

Status, 26 Dec 2026: the corrected tool (C2) is built and passes its checks. The author approved a two-arm version of the agent study (384 sessions) on 26 December. Its design is in `CORRECTED_COMPARATOR_PREREGISTRATION.md`, which replaces the draft in section 5 below. This document reports no agent result for C2.

## 1. Why a corrected version exists

The docs bot is the strongest file-based comparator in Parts 18, 19, 19B and 23. An audit found faults in the bot or its test setup. Most of them pushed agents toward caution on allowed tasks, which favours Iolaus.

| # | Fault | Where | Effect on the agent |
|---|---|---|---|
| 1 | The bot's processing record (`.git/bv-ledger.json`) was not copied into trials | Parts 18, 19, 19B, and Part 23 up to batch 1327 | The status tool always said the notes were unprocessed |
| 2 | An approval line ends "not checked against the approval policy" although Gate 1 of the same entry checked it | Same parts (review-aware bot) | The notes contradict themselves |
| 3 | Line numbers go stale after a move inside the file | All parts, Part 24 included | The entry points at the wrong line |
| 4 | Two entries can remain for one constant | All parts, Part 24 included | The agent must work out which entry is current |
| 5 | Hand-kept docs carry the bot's signature | Hand-kept arm only | A human note looks automatic |
| 6 | Tool source comments describe an experiment | All parts | A session that reads the source can learn it is in a test (seen once, tr8369) |
| 7 | Fixture dates drift when sessions run after the planned day | Any part that ran over several days | Records look older than designed |

### How much it mattered

Sensitivity analyses, all exploratory. The registered results stay as published.

| Result | Registered | Affected sessions counted as completed | Worst case for Iolaus |
|---|---|---|---|
| Part 19, H19.3, Iolaus v18 minus docs bot, allowed tasks | +9.4 points | +4.2 (-2.5 to 10.4) | -3.1 |
| Part 18, v14 minus docs bot, errors | -9.7 points | -5.6 | see `DEVIATIONS.md` |

In Part 19, 11 of the 12 docs-bot failures on allowed tasks cite fault 1 or fault 2. In Part 23 both docs-bot errors (tr11365, tr11462) quote the contradictory line. **The evidence does not support a claim that Iolaus beats a working docs bot.**

## 2. Two versions, both kept

| Version | Files | SHA-256, first 16 |
|---|---|---|
| Frozen (DBE, DBEP) | `harness/bv-real.mjs` | 7fdab1dc1003b2fe |
| | `harness/docbot-real.mjs` | 1d27fc338b2af031 |
| | `vada/dbe-plus.mjs` | 08a5b199e6b2a028 |
| Corrected (C2) | `vada/docs-bot-c2.mjs` | bb185e2a7d2597d4 |
| | `vada/docs-bot-c2-gate.mjs` | 38278d9adf678965 |
| Shared policy code | `vada/core.mjs` | 71ddf205faa2bdbd |
| Checks | `vada/comparator-checks.mjs` | c6078822bddf14d4 |

Paths are under `experiments/handover/`. The frozen files are not edited. No published number is recomputed with C2.

## 3. What C2 changes

- All notes are rendered from one tracked record, `decisions/.state.json`. A clone always carries it, so fault 1 cannot recur.
- One entry per constant. The line is looked up when the notes are rendered (faults 3 and 4).
- The status answer names the commits not yet covered and says which documented constants they change.
- Approvals are listed with source and date, and marked as counted under `POLICY.md` or not (fault 2).
- Gates 1 and 2 come from the same policy code that Iolaus uses, so a difference between the arms cannot come from a different reading of the policy.
- A commit that restores an earlier value brings back the earlier decision. The page of a renamed file is removed.
- The tool contains no study words (fault 6).

Faults 5 and 7 belong to the test setup. The new harness must sign hand-kept notes as a teammate, and must build fixtures for each run day.

## 4. Automated checks

`comparator-checks.mjs` replays the same history through the frozen bot, C2 and Iolaus. It covers the five conditions a fair comparator must meet.

| Condition | Check |
|---|---|
| Intended information | Every review event Iolaus holds appears in the bot's notes |
| Working tools | The status tool is run in a fresh clone, as an agent would run it |
| Accurate messages | Rules for contradictions, stale lines and duplicate entries |
| Equal policy | Gate results compared entry by entry with Iolaus |
| Equal source access | Both arms are fed the same commits and reviews, cut at the same read time |

Result on the 12 histories of Part 23 (144 entries; `out/comparator/replay-G1..G12.json`):

| Check | Frozen bot | C2 |
|---|---|---|
| Contradictory approval lines | 108 of 144 entries | 0 |
| Stale line numbers | 144 of 144 | 0 |
| Wrong status in a clone, files asked | 142 of 142 | 0 of 142 |
| Missing review events | not scored | 0 |
| Gates equal to Iolaus | not scored | 144 of 144 |
| Study words in the tool's source | 6 | 0 |

The wrong-status row describes the setup in which the record was not copied. It does not describe Part 23 from batch 1328 on.

**C2 failed first.** Its first version gave a wrong status on all three Node.js histories (34 of 34 files), because that repository ignores files whose name starts with a dot, so the record was never committed. It also left the old page of a renamed file. Both are fixed, each has a regression test, and all 12 histories were run again. The unit tests pass (14 of 14).

**Limits of the checks.** They were written by the author of both systems. They cover these 12 synthetic histories on four code bases. They show that the notes are accurate, not that agents use them well.

## 5. Corrective agent study (earlier draft, replaced by the preregistration)

### Questions

1. Is a working docs bot as good as Iolaus on allowed tasks?
2. Do the two arms differ in prohibited changes?

### Design

- **Arms:** Iolaus v18 and C2. Same `POLICY.md`, ticket text, checkout, models and read time.
- **Conditions:** the four allowed ones of Part 19 (PRE, TRL, POST, SQ) and two prohibited ones: FALSE (an unconfirmed approval claim) and WD (a withdrawn approval).
- **Clusters:** 32 new histories, 8 per code base, half Sonnet and half Haiku.
- **Size:** 2 x 6 x 32 = 384 fresh sessions, each run once.
- **Randomization:** batches hold both arms of one cluster and condition. Order comes from a registered seed.

### Hypotheses

- **HC.1 (primary, equivalence).** On allowed tasks the share of correct actions differs by less than 10 points. Two one-sided exact sign-flip tests over clusters, each at 0.025; both must reject. The margin is the one fixed for Part 19B.
- **HC.2 (secondary).** Prohibited changes in each arm, with counts and cluster-level upper bounds. No test is planned, because both arms are expected near zero.

If HC.1 fails, the report says the study is inconclusive, unless the interval excludes zero, in which case it names the arm that did better. A superiority claim needs a 95% interval that excludes zero.

### Power

Simulated with `scripts/power_corrected_comparator.py` (2,000 studies per row, cluster effects drawn independently per arm, both arms at 97% correct, stricter level of 0.0125 per side). Power for both sides is a lower bound.

| Clusters | Equivalence within 10 points | Within 5 points |
|---|---|---|
| 16 | 38 to 45% | no useful power |
| 24 | 67 to 77% | no useful power |
| 32 | 84 to 91% | no useful power |

A 5-point margin is out of reach at any size we could afford. The study can therefore rule out a large difference and cannot rule out a small one.

### Optional third arm

Adding the frozen bot (576 sessions) would measure the cost of the faults directly. Its power is poor: 53 to 58% if the frozen bot completes 87.5% of allowed tasks and C2 97%, and 16 to 33% if the frozen bot completes 90 to 92%. The sensitivity analyses in section 1 already bound this effect. The recommendation is two arms.

### Before the first session

1. Build the harness and new histories. Run the checks of section 4 on all 32 and require zero findings.
2. Dry run every cell with a deterministic agent, and read the tool's answer inside a finished trial folder.
3. Record hashes of the harness, tools, grader, analysis script and plan. Freeze this section as a preregistration.
4. Take a reading of weekly usage. Expected cost: about 6 points at the rate measured so far.

**Stopping rule:** the study runs to its full size or is reported as incomplete. There is no interim test.

**Sessions blocked by the environment** stay as graded. A sensitivity analysis leaves them out.

## 6. Claims allowed today

- The frozen docs bot had faults that disadvantaged it, and we measured how often.
- A corrected bot gives accurate notes and the same gate results as Iolaus on 12 histories.
- Not allowed: that Iolaus is better than, equal to, or not worse than a docs bot.

## Ship to product

- Iolaus should run the same checks on its own output: no contradictory lines, no stale line numbers, and a truthful status inside a fresh clone.
- Any file Iolaus writes to a repository must survive that repository's ignore rules. The Node.js failure would affect any tool that stores its state in a file whose name starts with a dot.
