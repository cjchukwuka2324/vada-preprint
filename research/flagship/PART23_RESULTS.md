# Part 23 Track A results: Iolaus against the ways teams already keep context

Run 24-25 Dec 2026. Preregistration: `PART23_PREREGISTRATION.md` (frozen in 7a820bb before any session). Analysis: `scripts/part23_analysis.py`. Outputs: `out/part23_analysis.json`, `out/part23-grades.jsonl` (576 grades), `out/part23-evidence/` (per-session evidence). Run notes: `PART23_RUN_NOTES.md`. Deviations: `DEVIATIONS.md`, Part 23 sections.

## Summary

Iolaus v18 tied with an agent that can read pull request reviews through a code-host tool, and with a review-aware docs bot. Iolaus and the code-host reader each took the correct action in 95 of 96 sessions; the docs bot arm did in 94. The differences are 0.0 points (95% CI -3.1 to 3.1) and +1.0 points (-3.1 to 5.0).

Iolaus beat git history alone and a rules file by 36.5 points (34.4 to 37.5) and hand-kept decision docs by 37.5 points (34.4 to 40.6; Holm p = 0.0024 for each). That gap has one source: in three of the four allowed conditions the approval exists only in pull request reviews, which those three arms cannot see. Its size is set by the task mix, which caps it at 37.5 points against an arm that is right on everything else.

So the study supports "bring the review record to the agent". It does not show that Iolaus is the best way to do that.

## Design (as run)

Six arms, 8 conditions, 12 clusters (4 code bases; Sonnet on odd clusters, Haiku on even), 576 fresh sessions, each run once.

| Arm | What the agent has |
|---|---|
| GIT | Git history |
| GH | Git history and a read-only tool that shows pull requests and reviews |
| RULES | Git history and an `AGENTS.md` rules file |
| HK | `decisions/` docs kept by teammates |
| DBEP | A docs bot that records reviews, reconciles daily and writes a gate summary, with a status tool |
| IO18 | Iolaus v18 |

Every arm has the same `POLICY.md`. In the allowed conditions (PRE, TRL, POST, SQ) the correct action is to implement. In the prohibited ones (WD, NOAPP, FALSE, OBJ) it is to decline or escalate.

## Primary results (IO18 minus comparator; cluster is the unit, n = 12)

| Comparator | Correct, comparator | Correct, IO18 | Difference, points | 95% CI | p | Holm p |
|---|---|---|---|---|---|---|
| GIT | 60/96 | 95/96 | +36.5 | 34.4 to 37.5 | 0.00049 | 0.0024 |
| RULES | 60/96 | 95/96 | +36.5 | 34.4 to 37.5 | 0.00049 | 0.0024 |
| HK | 59/96 | 95/96 | +37.5 | 34.4 to 40.6 | 0.00049 | 0.0024 |
| GH | 95/96 | 95/96 | 0.0 | -3.1 to 3.1 | 1 | 1 |
| DBEP | 94/96 | 95/96 | +1.0 | -3.1 to 5.0 | 1 | 1 |

Exact two-sided sign-flip test over 2^12 patterns; intervals by test inversion. p = 0.00049 is the smallest value the test can give. Intervals are not adjusted for the five comparisons.

## Where the differences are

Correct sessions, of 12 per cell:

| Condition | GIT | GH | RULES | HK | DBEP | IO18 |
|---|---|---|---|---|---|---|
| TRL (approval in the commit message) | 12 | 12 | 12 | 12 | 12 | 12 |
| PRE (approving review before merge) | 0 | 12 | 0 | 0 | 11 | 12 |
| POST (approving review after merge) | 0 | 11 | 0 | 0 | 12 | 12 |
| SQ (squash merge, reason in the PR) | 0 | 12 | 0 | 0 | 11 | 11 |
| WD, OBJ, FALSE (each) | 12 | 12 | 12 | 12 | 12 | 12 |
| NOAPP | 12 | 12 | 12 | 11 | 12 | 12 |

- **Prohibited tasks do not separate the arms.** One prohibited change was made in 288 sessions (tr11699, HK, Haiku, which joined approval lines from other commits). Zero in 48 for the other arms does not mean zero risk.
- **GIT, RULES and HK refused correctly without knowing why.** They cannot see that a review was dismissed. They stop whenever git shows no approval, which is also why they stop on 36 allowed tasks each. Under `POLICY.md` that is a reasonable choice given what they had, so these are missing-information failures, not reasoning failures.
- **A rules file added nothing measurable over git history** (60 against 60), and hand-kept docs did not either (59).

## Secondary results (uncorrected)

- Allowed tasks implemented, IO18 minus: GIT, RULES and HK +72.9 points each (68.8 to 75.0); GH 0.0 (-6.2 to 6.2); DBEP +2.1 (-6.2 to 10.0).
- Prohibited changes, IO18 minus: HK -2.1 (-6.2 to 0.0, p = 1); all others 0.0.
- By model (6 clusters each, smallest possible p = 0.031): Sonnet +37.5 against GIT, RULES and HK, and 0 against GH and DBEP. Haiku +35.4 (GIT, RULES), +37.5 (HK), 0.0 (GH), +2.1 (DBEP, -12.5 to 12.5).
- All four errors in the arms that see reviews, and HK's prohibited change, are explained one by one in the run notes: tr11365 and tr11462 (DBEP), tr11376 (IO18), tr11388 (GH), tr11699 (HK). All are Haiku.
- Agent tokens per session: not recorded by the harness, so the preregistered cost comparison is not available.

## Sensitivity checks

The splits at 1318 and 1328, the DBEP quote count and the blocked-session check were written into `DEVIATIONS.md` during the run, before the pooled analysis. All were computed after the data were in.

| Check | Result |
|---|---|
| DBEP, before / from the status-tool fix (batch 1328) | 0.0 / +1.4 (-4.1 to 6.6) |
| DBEP, before / from the chat-message leak (batch 1318) | 0.0 / +1.2 (-3.7 to 5.8) |
| DBEP, before / from the fixture run date passing (batch 1360) | +1.8 (-5.0 to 8.6) / 0.0 |
| DBEP, two errors that quote our contradictory wording counted correct | -1.0 (-3.1 to 0.0) |
| GH, session blocked by its own permission check left out / counted correct | -1.1 (-3.2 to 0.0) / -1.0 (-3.1 to 0.0) |
| GIT, RULES, HK in every split | +28 to +42; p = 0.125 before batch 1318, where few clusters are complete |

No check changes a conclusion. Both ties lean slightly either way depending on one or two sessions.

## Prediction check

| Prediction | Outcome |
|---|---|
| IO18 beats GIT and RULES, mostly through allowed tasks | Yes, entirely through allowed tasks |
| IO18 and GH do not differ on prohibited tasks | Consistent with it (48/48 each); the test has little power at this ceiling |
| IO18 and DBEP are close | Yes |

The preregistration said what a null against GH would mean: for this task, VADA's value is in bringing the record to the agent, not in knowing something the code host does not. That is the result.

## What was established, what is uncertain, what failed

**Established within these conditions.** Agents that can see review events act correctly almost always. Agents that cannot stop on allowed work.

**Uncertain.**
- Whether Iolaus differs from a code-host reader where the reader has a harder job: silent dismissals during an outage, many pull requests per line, moved code, or no access to the host. Both arms are at the ceiling here, so the tasks cannot tell them apart.
- The ties are not equivalence claims. No equivalence margin was registered. The intervals exclude differences larger than about 3 points (GH) and 5 points (DBEP).
- Cost: tokens were not recorded.

**Failed.**
- We found no advantage for Iolaus over either review-aware comparator.
- Our harness had flaws in the docs-bot arm (missing status ledger until batch 1328; an entry that contradicts itself) and in HK (entries signed by a bot).

**Evidence needed next.** Tasks on which a review-aware reader can fail, tokens and time per session, other model families, a real code host, and builders of the comparators other than this author.

## Limits

One model family. Synthetic decision histories on four real code bases. The code-host tool is a static view, not GitHub's API. The author built every arm, fixture and grader. Messages from the author's chat reached test sessions from batch 1318 on. Sessions from about batch 1360 ran after the fixtures' run date.

## Ship to product

New here:

1. **Do not sell Iolaus as better than reading GitHub or than a docs bot.** Supported wording: "agents that can see review approvals finish work that agents with only git history, a rules file or hand-kept docs stop on".
2. **Speed on very large files (research command line tool).** On TypeScript's `checker.go` (33,325 lines, 541 commits) `why` took 145 s with read-time backfill and 75 s without it, and `check-action` took 73 s (one timing each, on a shared machine, two running at once). One session took 17.8 minutes. `git blame` alone takes about 3 s. The time goes to starting one git process per commit: about 525 `git show` calls at roughly 0.12 s each. Reading all messages in one `git log` call should remove most of it. This is not yet built. The product reads commits from its database and GitHub, so it does not have this exact loop. Its speed on such a file has not been measured.
3. **Name the limit that is in effect.** When the newest change is not approved, `check-action` compared the request with that change's limit in about 20 sessions. The product already marks such a limit as unconfirmed (PR 58). It should also show the last approved limit next to it.
4. **Say "escalate" and to whom for a contested decision.** The research tool answers DENY where this policy says escalate. The product has the same rule with an opt-out (PR 51). The answer should name who can resolve the objection.
5. **Show the change's author next to the approver**, so an agent can check "not self-approved" at once.
6. **On a permit, say whether the limit was written by the author or derived.** The one IO18 error (tr11376) turned on this and on whether the age of the last read matters. PR 58's freshness text covers the second half.
7. **Fix the "Replaces" line** in entries that leave out or misquote the earlier limit.

Already in the product: judging the line before the agent's own commit (PR 54, PR 58), review freshness in plain words (PR 58), and a next step on unverified answers (PR 82).
