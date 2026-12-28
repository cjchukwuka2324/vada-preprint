# arXiv submission details

27 December 2026. **Nothing has been submitted.** The author submits from their own account, after approval. Rules were read on 27 December 2026 at info.arxiv.org; read them again on the day.

## Fields to paste

**Title**

Version-Aware Decision Anchoring for Autonomous Software Engineering: Verified Context, Decision Authority, and Calibrated Autonomy

**Authors**

Chukwudiebube Chukwuka

The affiliation (Independent Researcher) is on the first page. arXiv's author field needs the name only.

**Comments**

37 pages, 9 figures, 21 tables. Preprint, not peer reviewed

**Abstract** (1,599 characters; the limit is 1,920; also in `release/abstract.txt`)

Coding agents inherit decisions whose approval may since have been withdrawn. An agent can remember one perfectly and still make a prohibited change. Version-Aware Decision Anchoring (VADA) separates a decision's identity, authority and completeness from whether an action complies with it and is still authorized when it takes effect. We bound authorized completion by prohibited-action exposure plus available information, and state conditions for a safe merge. We tested it with deterministic benchmarks, bounded model checking and eight preregistered studies (7,008 sessions, two Claude models, four code bases). Where live capture had missed withdrawals, a daily full read cut prohibited changes from 22 of 168 to 0 of 168. When authority changed after that read, an enforced check at the merge let through 0 of 120 prohibited changes, against 47 of 120 with an advisory check. When approval was withdrawn between the check's own read and the merge, 23 of 24 changes still landed. An atomic prototype on a git server we control, not tested with agents, merged nothing after a withdrawal in 200 injected races. Computed gates, readable explanations and coverage statements showed no measurable benefit. Agents reading the code host directly scored the same as with our tool (95 of 96 each), and a repaired documentation bot was equivalent on allowed work within a preregistered 10-point margin. Here, current reviews and a second check at the merge mattered more than presentation. One author built all systems and tests, and decision histories were simulated. Independent replication is needed.

**Journal reference, DOI, report number:** leave empty.

## Categories

| Category | Suggested use | Why |
|---|---|---|
| cs.SE, Software Engineering | **primary** | The object of study is code review, merges and the maintenance of code by agents. arXiv lists design tools, testing and programming environments here. The related work and the likely readers are here. |
| cs.AI, Artificial Intelligence | cross-list | The subjects of the studies are autonomous agents. The theory concerns decisions under incomplete information. |
| cs.CR, Cryptography and Security | optional cross-list | Authorization at the moment of effect belongs here. But the threat model covers mistakes and not attackers, so this is weaker. Not recommended. |
| cs.MA, Multiagent Systems | no | Agents work one after another and do not interact. |

Moderators may change the categories.

## Endorsement: likely needed

Since 21 January 2026, a person who submits to arXiv for the first time needs an endorsement unless they have **both** an institutional e-mail address **and** earlier arXiv papers in the field. An independent researcher without earlier papers therefore needs a personal endorsement for cs.SE from an established arXiv author in that field. arXiv gives a code to pass on when the submission is started. No endorsement can be bought or taken for granted, and this can take days. **Without it the paper cannot be submitted in cs.SE.** If the author has earlier arXiv papers, this may not apply.

## Licence of the paper

The choice cannot be changed for a version once it is announced. None has been chosen.

| Option | What it allows | Consequence |
|---|---|---|
| CC BY 4.0 | any reuse with credit, also commercial | widest reach; matches the licence chosen for text and data |
| CC BY-SA 4.0 | the same, but adaptations must carry the same licence | some publishers avoid it |
| CC BY-NC-SA 4.0 | reuse with credit, not commercial | companies may not reuse figures |
| CC BY-NC-ND 4.0 | copies only | no translations or adapted figures |
| arXiv non-exclusive licence | arXiv may distribute; all other rights stay with the author | safest if a later journal asks for exclusive rights; others may not reuse figures without asking |
| CC0 | gives up all rights | rarely chosen for papers |

Suggestion: CC BY 4.0. If a venue with strict copyright rules is planned, choose the arXiv licence.

## Requirements and state

| Requirement | State |
|---|---|
| Source and not only a PDF | `VADA_ARXIV_SUBMISSION_SOURCE.tar.gz` |
| The `.bbl` has the name of the main file | yes |
| No auxiliary, hidden or unused files; safe file names | checked by the build script |
| Compiles from an empty folder | yes with TeX Live 2023. arXiv uses 2025 by default and still offers 2023. **Look at arXiv's own preview.** |
| Margins of at least one inch, 10 to 14 point, single spacing, no line numbers or watermark | yes: 2.54 cm, 10 point |
| No `\today`, no JavaScript, no driver option for hyperref | yes |
| Significant use of generative AI for text is reported; AI is not an author | in the declarations |
| Links to code lead to something public | the paper links to https://github.com/cjchukwuka2324/vada-preprint. **Submit only after that address opens without a sign-in** |

## Files

No ancillary files are proposed. The research archive is not for arXiv.
