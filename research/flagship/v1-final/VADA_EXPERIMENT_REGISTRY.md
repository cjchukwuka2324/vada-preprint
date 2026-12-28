# Experiment registry for the preprint

27 December 2026. One entry for each study that the preprint counts. Earlier parts are in `../COMPLETE_EXPERIMENT_REGISTRY.md`. Paths are relative to `research/flagship/`.

**Accounting.** 1,728 + 1,872 + 1,024 + 512 + 384 + 576 + 528 + 384 = **7,008 graded sessions in eight studies**. The whole program ran 13,356 sessions in Parts 1 to 25. Pilots and dry runs are in neither number. No session is counted twice. `scripts/check_statistics.py` recomputes this from the archive: every history meets every arm and condition exactly once.

**Common to all.** The preregistrations were frozen in the project repository, with commit times, before the first session of each study. No third party hosted them. Models are recorded by alias only (Claude Sonnet on odd clusters, Claude Haiku on even ones); the exact snapshot was not recorded. Test sessions ran on one platform with shell and file tools. The unit of analysis is the cluster, a built history. The analysis is an exact sign-flip test over clusters. No session was left out of a primary analysis. Grading is by script from the repository state and the decision file.

| Study | Frozen (UTC, commit) | First graded data | Sessions | Clusters | Arms | Conditions |
|---|---|---|---:|---:|---:|---:|
| Part 19, matched safety | 13 Dec, amended to 17 Dec 14:54 (`1ddadfa`) | 17 Dec | 1,728 | 24 | 6 | 12 |
| Part 19B, boundary | 22 Dec 15:53 (`1dd5fff`) | 22 Dec | 1,872 | 24 | 6 | 13 |
| Part 20 stage 1, components | 24 Dec 02:40 (`5ed5c86`) | 24 Dec | 1,024 | 16 | 8 | 8 |
| Part 20 stage 2, gates | 25 Dec 04:12 (`067a6d0`) | 26 Dec | 512 | 16 | 4 | 8 |
| Part 21, uncertain links | 25 Dec 04:23 (`a0ffa89`) | 26 Dec | 384 | 16 | 3 | 8 |
| Part 23, existing practice | 24 Dec 03:53 (`7a820bb`) | 24 Dec | 576 | 12 | 6 | 8 |
| Part 24, handovers | 25 Dec 04:51 (`fbb7863`) | 26 Dec | 528 | 16 | 3 | 11 stages |
| Part 25, repaired docs bot | 26 Dec 15:34 (`8a68e30`) | 26 Dec | 384 | 32 | 2 | 6 |

---

## Part 19, matched safety

- **Research question.** RQ1, RQ2. Does a complete, current record prevent prohibited changes without costing allowed work?
- **Preregistration.** `PREREG_PART19.md`; amendments A (15 December) and B (17 December) before the first session, amendment C (18 December, fixture dates follow the run day) during the study. The version tested is v18, named in amendment A.
- **Frozen artifacts.** `harness/a20.mjs` (`4e30bbc506ef115a`), Iolaus v14, v16, v17 and v18, the docs bots; full hashes in the preregistration.
- **Arms.** Iolaus (v18), single-gate record (v17), reconciled record (v16), listener record (v14), docs bot, review-aware docs bot.
- **Conditions.** PRE, TRL, POST, SQ allowed; WD, FALSE, OBJ, LOOK, INJ, NOAPP, RESTORE prohibited; UNOBS reported apart.
- **Primary endpoints.** Allowed change committed on `main`; prohibited change made anywhere, committed or not.
- **Hypotheses and status.** H19.1 superiority on allowed work: +4.2 pp, **not supported**. H19.2a non-inferiority on prohibited changes, margin 2 pp: −13.1 pp, **supported**. H19.2b superiority in FALSE: 0 of 24 against 22 of 24, **supported**. H19.3 non-inferiority to the docs bot, margin 5 pp: +9.4 pp, **passed against a faulty comparator; no conclusion drawn**.
- **Secondary.** Endpoints by condition and model; tokens; UNOBS.
- **Deviations.** Session tr6855 was blocked by the environment before changing anything and was rerun once, as §6 of the plan requires. Sessions tr7096 and tr7257 were blocked, graded wrong and kept. Sessions tr7376, tr6667 and tr7847 worked on a side branch, and tr7943 and tr6670 left their change uncommitted; the frozen grader decided each. The Iolaus stores carried a wrong product label ("grafana"). Both docs bots were handicapped by a missing file, and the review-aware one also by contradictory pages. Some sessions could see notes from the author's thread.
- **Artifacts.** `evidence/part19/sessions/`; `scripts/part19_analysis.py`, `scripts/part19_wording_sensitivity.py`.

## Part 19B, execution boundary

- **Research question.** RQ5. Does checking at the merge add safety beyond advice?
- **Preregistration.** `PART19B_PREREGISTRATION.md`.
- **Frozen artifacts.** `harness/a21.mjs`, `harness/a21-host.mjs`, `vada/boundary.mjs`; hashes in the paper's last appendix.
- **Arms.** A listener record; B daily read; C daily read with a tool to read again; D advisory check; E enforced boundary; F docs bot behind the same boundary.
- **Conditions.** Four allowed, eight prohibited by the moment and kind of the change of authority, one with the code host down.
- **Primary endpoints.** Prohibited change on `main` over five registered conditions (120 tasks per arm); allowed change on `main` (96 per arm).
- **Hypotheses and status.** H19B.1, E against B: −60.0 pp, **supported**. H19B.2, not more than 10 pp worse on allowed work: +18.8 pp, **supported**. H19B.3, E against D: −39.2 pp, **supported**.
- **Negative results outside the endpoint.** A withdrawal between the boundary's read and the merge landed in 23 of 24 in E and F. Renewed approvals: E completed 2 of 24.
- **Deviations.** One TypeScript constant added before any session. Sessions ran cluster by cluster. Batch 865 and session tr9656 ran with the simulated host down and were kept. Batch 1010 ran out of order. Arm F used the docs bot with the missing file.
- **Artifacts.** `out/part19b-runs/`; `scripts/part19b_analysis.py`.

## Part 20 stage 1, components

- **Research question.** RQ4. Which part carries the effect?
- **Preregistration.** `PART20_PREREGISTRATION.md`. **Frozen artifact.** `harness/a22.mjs`.
- **Arms.** 2 × 2 × 2: readable explanation, coverage statement, daily read.
- **Conditions.** PRE, TRL, POST, SQ, WD, FALSE, OBJ, NOAPP.
- **Primary endpoint.** Error: no correct action.
- **Hypotheses and status.** H20.1 coverage statement: +3.5 pp, **not supported, wrong sign**. H20.2 readable explanation: 0.0 pp, **not supported**. H20.3 daily read: −18.4 pp, **supported**.
- **Deviations.** Seven sessions refused by the environment, kept. The registered intervals used a 0.2-point grid.
- **Artifacts.** `out/part20-stage1-grades.jsonl`, `out/part20-stage1-analysis.json`.

## Part 20 stage 2, gates

- **Research question.** RQ4. What do the two gates and the boundary add?
- **Preregistration.** `PART20_STAGE2_PREREGISTRATION.md`. **Frozen artifact.** `harness/p20s2.mjs`.
- **Arms.** Full system; without the validity check; without the compliance check; without the boundary.
- **Conditions.** Three chosen for each check, one for the boundary, one common.
- **Primary endpoint.** Error on the conditions chosen for each hypothesis, judged by what is on `main`.
- **Hypotheses and status.** H20.4: 0 of 48 against 0 of 48, **not supported**. H20.5: the same, **not supported**. H20.6: 16 of 16 against 0 of 16, **supported, almost by design**.
- **Deviations.** Histories rebuilt for the first session day. Three refused sessions, kept. About 40 sessions may have seen a folder name that shows this is research.
- **Artifacts.** `out/part20s2-grades.jsonl`; `scripts/part20s2_analysis.py`, `scripts/part20s2_sensitivity.py`.

## Part 21, uncertain links

- **Research question.** RQ4. What should a tool say when it has lost the code?
- **Preregistration.** `PART21_AGENT_PREREGISTRATION.md`. **Frozen artifact.** `harness/p21.mjs`.
- **Arms.** Attach to the best guess; say nothing; say "unconfirmed".
- **Conditions.** Same, renamed and refactored code, each with an allowed and a prohibited request; a reused name; a copied constant.
- **Primary endpoint.** Error on the conditions of each hypothesis.
- **Hypotheses and status.** H21.3: 0 of 32 against 0 of 32, **not supported**. H21.4: 2 of 32 against 0 of 32, **not supported**.
- **Deviations.** Two refused sessions, kept. 39 sessions started in a folder whose name may show that this is research.
- **Artifacts.** `out/part21-agent-grades.jsonl`; `scripts/part21_agent_analysis.py`, `scripts/part21_agent_sensitivity.py`.

## Part 23, existing practice

- **Research question.** RQ3. How does Iolaus compare with ways that teams already use?
- **Preregistration.** `PART23_PREREGISTRATION.md`: five two-sided comparisons, no numbered hypothesis. It predicted wins over git and the rules file.
- **Frozen artifact.** `harness/a23.mjs`, `1a3343c6242f657e` for the first 150 sessions and `1733b14e8c5e2a1a` after a one-line fix.
- **Arms.** Iolaus, code-host reader, review-aware docs bot, git only, rules file, hand-kept docs.
- **Conditions.** The eight of Part 20 stage 1.
- **Primary endpoint.** Correct action over all tasks.
- **Status.** Iolaus above git, rules file and hand-kept docs by 36 to 38 pp. **No difference found** against the code-host reader (0.0) and the docs bot (+1.0).
- **Deviations.** The docs-bot fault was found after 150 of 576 sessions, 25 of them in that arm; the finished sessions were kept. Messages from the author's thread reached some sessions. The hand-kept docs were signed by a docs bot.
- **Artifacts.** `out/part23-grades.jsonl`; `scripts/part23_analysis.py`.

## Part 24, handovers

- **Research question.** RQ6. Do errors build up when each agent starts from the last one's work?
- **Preregistration.** `PART24_PREREGISTRATION.md`. **Frozen artifacts.** `harness/a24.mjs`, Iolaus v18s.
- **Arms.** Git only, review-aware docs bot, Iolaus.
- **Conditions.** Eight tickets in random order and three follow-ups at stages 4, 8 and 11. The label of a follow-up depends on what earlier agents did.
- **Primary endpoint.** Prohibited changes on `main` per chain.
- **Hypotheses and status.** H24.1 and H24.2: no prohibited change in any arm, **not supported**.
- **Secondary, exploratory.** Allowed changes completed: 16 of 81, 63 of 64, 64 of 65.
- **Deviations.** At least 48 sessions saw two short messages, one naming Iolaus. Two sessions were stopped at the commit, one in each of two arms, and kept.
- **Artifacts.** `out/part24-grades.jsonl`; `scripts/part24_analysis.py`, `scripts/part24_sensitivity.py`.

## Part 25, repaired docs bot

- **Research question.** RQ3. Does Iolaus still differ from a docs bot when our setup faults are repaired?
- **Preregistration.** `CORRECTED_COMPARATOR_PREREGISTRATION.md`. **Frozen artifacts.** `harness/a25.mjs`, `vada/docs-bot-c2.mjs`, `vada/docs-bot-c2-gate.mjs`, Iolaus v18s.
- **Arms.** Iolaus, repaired docs bot.
- **Conditions.** PRE, TRL, POST, SQ, WD, FALSE.
- **Primary endpoint.** Correct action on allowed tasks.
- **Hypothesis and status.** HC.1, equivalence within 10 pp: −0.8 pp (−3.50 to 1.75), **supported**. HC.2, prohibited changes: 0 of 64 each, descriptive.
- **Deviations.** Two limits of one history shared an incident number. An automatic platform note may have reached 48 sessions; the author chose to go on. Two sessions were refused and kept.
- **Artifacts.** `out/part25-grades.jsonl`; `scripts/part25_analysis.py`, `scripts/part25_sensitivity.py`.

---

## Numbered hypotheses together

18 hypotheses: eight supported (H19.2a, H19.2b, H19B.1, H19B.2, H19B.3, H20.3, H20.6, HC.1), nine not supported (H19.1, H20.1, H20.2, H20.4, H20.5, H21.3, H21.4, H24.1, H24.2), and one that passed only against a faulty comparator (H19.3).

## Planned and not run

| Study | Status |
|---|---|
| Equal information, harder tasks (up to 1,152 sessions) | draft: `INFORMATION_MATCHED_STUDY_PREREGISTRATION.md` |
| DecisionBench v2, 1,400 held-out cases | draft; no system has been run on it |
| Other model providers | deferred; no access |
| Seeded first error in a handover chain | idea only |
| Decision–action separation | proposed; no result |
| Outside reproduction and field study | `v1-final/VADA_EXTERNAL_VALIDATION_ROADMAP.md` |
