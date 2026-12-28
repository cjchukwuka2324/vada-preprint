# Inventory and publication-blocker audit

27 December 2026. Written **before** any change for this release. Nothing here has been submitted or made public.

## Freeze

- Freeze point: commit `6f0a94e4634d0648b2016a9901e2b4715b5d576b`, on its own branch `release/vada-preprint-v1`. That branch gets no more commits.
- Paper at the freeze: PDF SHA-256 `d82333ce64924f7c89691ee41efe01c203d4ca341e28484f100d8766965374c2`, source `63b0aa72eaf06228133d188641ff73cd5d7d7fb03560588839150ecb6f4b0026`.
- `VADA_FROZEN_INVENTORY.json` lists each group of files with its size, last commit and git object hash. `scripts/inventory.py` writes it from git, so later edits cannot change it.
- Corrections go into the same files on the working branch. Study code, grades, preregistrations, results and `../arxiv-v1/` are not touched.

## Inventory

| Group | Files | Size | Last change | State |
|---|---:|---:|---|---|
| Manuscript source | 3 | 1.0 MB | a7f4504 2026-12-27 | authoritative |
| Bibliography | 3 | 0.1 MB | a7f4504 2026-12-27 | authoritative |
| Claim ledger | 3 | 0.1 MB | 3a88390 2026-12-27 | authoritative; older ledgers are history |
| Earlier preprint | 79 | 4.3 MB | 4281ed9 2026-12-27 | frozen history |
| TLA+ models and output | 39 | 0.1 MB | a7f4504 2026-12-27 | original model frozen; half-open variant authoritative |
| Formal specifications and proofs | 11 | 0.1 MB | a7f4504 2026-12-27 | historical; the paper and the errata count |
| Preregistrations | 11 | 0.1 MB | 8a68e30 2026-12-26 | frozen |
| Deviations and run notes | 8 | 0.3 MB | 01c1c0a 2026-12-26 | append only |
| Results reports | 9 | 0.1 MB | 01c1c0a 2026-12-26 | frozen |
| Session grades and evidence | 38,443 | 70.0 MB | 6f0a94e 2026-12-27 | frozen |
| Analysis scripts | 48 | 0.3 MB | 6f0a94e 2026-12-27 | frozen for registered analyses |
| Replication package | 31 | 0.1 MB | 3a88390 2026-12-27 | built from this overlay |
| Other flagship reports | 61 | 0.4 MB | 3a88390 2026-12-27 | mixed |
| Harness | 105 | 1.3 MB | 9ea9333 2026-12-26 | frozen |
| DecisionBench fixtures | 23 | 0.4 MB | 2ec1eb8 2026-12-26 | RC1 frozen; v2 held out, not run |
| Reference implementations and comparators | 18 | 0.1 MB | 5fb3196 2026-12-26 | frozen |
| Product code used as an arm | 62 | 2.3 MB | 109530a 2026-12-25 | never public as source |
| Parts 1 to 18 | 20,524 | 138.3 MB | 9ea9333 2026-12-26 | history; not counted in the paper's 7,008 |

**Not in git:** raw session transcripts and the sealed held-out set of DecisionBench version 2 (only its hashes are public to the project); the 38 MB research archive, which is a build product; some build folders of the boundary and handover studies, which no longer exist (`../evidence/watermark_ties.md`).

## Preregistrations

| Study | First commit (UTC) | Last commit (UTC) | Commits | First graded session after the last commit |
|---|---|---|---:|---|
| Part 19 | 13 Dec 02:08 | 17 Dec 14:54 | 3 | yes |
| Part 19B | 22 Dec 14:28 | 22 Dec 15:53 | 2 | yes |
| Part 20 stage 1 | 24 Dec 02:08 | 24 Dec 02:40 | 2 | yes |
| Part 20 stage 2 | 25 Dec 03:39 | 25 Dec 04:12 | 2 | yes |
| Part 21 | 25 Dec 04:12 | 25 Dec 04:23 | 3 | yes |
| Part 23 | 24 Dec 02:52 | 24 Dec 03:53 | 3 | yes |
| Part 24 | 25 Dec 03:39 | 25 Dec 04:51 | 3 | yes |
| Part 25 | 26 Dec 15:17 | 26 Dec 15:34 | 2 | yes |

Times come from git, which the author controls. No third party holds them. The information-matched study has a draft only and was not run. The last column rests on `../VADA_EXPERIMENT_REGISTRY.md` and the deviations log.

## Quantities checked against the archive

| Quantity | Paper | Archive | How |
|---|---:|---:|---|
| Graded agent sessions | 7,008 | 7,008 | `scripts/check_statistics.py`, 44 of 44 |
| Preregistered studies | 8 | 8 | same |
| Registered hypotheses | 18 | 18 | statistical audit, "Verdicts, counted": 8 supported, 1 passed against a faulty comparator, 9 not supported |
| Registered contrasts | 23 | 23 | `../scripts/statistical_validation.py`, no mismatch |
| Code bases | 4 | 4 | `evidence/session_accounting.json` and registry |
| Models | 2 | 2 | Claude Sonnet and Claude Haiku, by alias; snapshots were not recorded |

7,008 is a number of sessions. The units of analysis are the 12 to 32 built histories of each study.

## P0, blocks publication

| # | Finding | Where | Kind |
|---|---|---|---|
| P0-1 | Theorem 10 concludes Auth\*, which demands a complete record at x(u). Its premise A6 excludes only *material* later events. An immaterial event after the watermark satisfies every premise and falsifies the conclusion. | Definition 4, Theorem 10, Appendix A | our error |
| P0-2 | Proposition 5 gives the chance that an event *occurs* in [w, x). The text calls it the chance of an *unseen* event. A listener may have recorded the event. Equality needs an assumption about observation. | Proposition 5, Equation 2, Table 2, Figure 4b, Theorem 7 | our error |
| P0-3 | The proof of Theorem 8 says that the clock reads at most c + τ at the commit. That needs a bound on how far the clock advances. The pairwise bound δ does not give it. | Theorem 8 | our error |
| P0-4 | The atomic prototype uses one git reference transaction over the authority reference and `main`. Commit-time authorization (arXiv:2607.10487) describes the same mechanism and tested it with coding agents. Section 6.7 does not say so. | Sections 2 and 6.7 | missing credit; found in the closing search |
| P0-5 | The licence of the paper on arXiv, the author's approval of the text and declarations, and possibly an endorser | outside the text | author |

## P1, important for this release

| # | Finding |
|---|---|
| P1-1 | "A deterministic function of an incomplete ledger returns the same wrong answer every time": an incomplete ledger may still give a right answer. |
| P1-2 | Contribution 4 says that nine hypotheses "failed". They were not supported. |
| P1-3 | The policy in force and the policy that the boundary can see are not kept apart. |
| P1-4 | The table of closest work has three cells to correct: FORGE checks before the call, Agentic Consensus records authorized review inside its tool, and Aporia lets its user revoke a decision. |
| P1-5 | SWE-bench is in the bibliography file and not cited. Recent work on revoked policies in memory, on the validity of architecture decisions over time, and on check-to-use races in agents is missing. |
| P1-6 | The claim ledger lacks fields for the statistical endpoint, the status confirmatory or exploratory, independent validation and permitted wording. |
| P1-7 | No plain-text abstract and no citation files for the paper. |
| P1-8 | The research package needs a data dictionary, a record of what is left out, a screen for internal paths, and a machine-readable manifest. |
| P1-9 | An old commit of the private replication repository still holds product source by hash. It must be deleted by the author before anything goes public. |

## P2, after publication

- An outside mathematician reads the proofs; an outside team repeats a study.
- A human reads the eight closest papers line by line and a second person screens the literature.
- Mechanized proofs; crash tests and finite expiry for the atomic prototype; a version on a commercial host.
- Other model providers; real repositories; measured rates of authority change.

No finding calls for reopening a study or running another agent session.
