# Scoping review: decision authority for coding agents

Date: 26 December 2026. This is Phase F of the flagship programme. It extends `NOVELTY_MATRIX.md`, and it wins where the two differ.

## 1. Main findings

1. **Every mechanism in VADA has prior art.** This includes verified coverage, which our matrix had listed as possibly new. A coverage statement is a table-completeness statement from database theory (Motro 1989; Levy 1996; Nutt and Razniewski 2012), applied to review events.
2. **Checking authority at the moment of the effect is also prior art.** Santos-Grueiro (2026) states it, proves it in Lean 4 and tests it with five models. We may not present the execution boundary as our contribution.
3. **One narrow gap remains.** We found no published system or controlled study that rebuilds, from code-host review events, whether a past code decision is still in effect after merge, and says how complete its event record is. This is what our searches showed. It does not prove that no such work exists.
4. **Several results count against strong claims for a system like Iolaus.** Written rules alone help a great deal. Handover interfaces often fail to show a benefit on replication. A full record can match a memory system. Section 5 lists them.

## 2. Method

**Question.** What exists for recording, finding, dating, checking and enforcing decisions that constrain software changes by autonomous agents, and what evidence supports it?

**Searches.** We searched in four rounds: 13, 15, 24 and 26 December 2026. Sources were general web search, arXiv, the ACM Digital Library through Crossref and DBLP, USENIX and vendor documentation. We also followed references from the closest papers. We did not search Scopus or Web of Science.

**Topics.** Decision-oriented programming; architecture decision records; design rationale; requirements traceability; coding-agent memory; agent context files; selective prediction; temporal databases; data completeness; event sourcing; distributed authorization and leases; runtime policy enforcement; commit-time authorization; revocable authority; code history and anchoring; human oversight; multi-agent handover; partial observability.

**Included.** Work that defines a mechanism VADA uses, a system that overlaps with a VADA part, or an experiment on agents facing rules, stale information, approvals or handovers. **Excluded.** Work on functional code quality alone, and pages with no identifiable author.

**Reading depth.** The note above each entry in `manuscript/references.bib` says how it was checked. For most 2026 agent papers, an automated reader extracted answers from the full text to fixed questions. A person has not yet read them line by line.

**Limits.** This is a scoping review with one reviewer working with AI assistance. There was no second screener, no screening count per query and no quality score. It is not a systematic review and must not be called one. Most of the 2026 papers are preprints, so their numbers are the authors' own.

## 3. What each field contributes

| Topic | Key works | What it already provides | What VADA takes or adds |
|---|---|---|---|
| Design rationale and decision records | Burge 2008; Tang 2006; Nygard 2011; Buchgeher 2023; Su 2026 | Why a choice was made, and status fields such as "superseded" | VADA takes the rationale record. It derives status from review events instead of a hand-kept field. |
| Traceability | Gotel and Finkelstein 1994 | Links from a requirement to its artefacts | Anchors are trace links. |
| Code history | Servant 2017; Grund 2021; Jodavi 2022; Hasan 2024; Islam 2025; git blame | Following code through edits and moves | Nothing new. On our held-out cases `git blame` with move detection scored 404 of 480 and our hybrid 383 (p = 0.092). |
| Temporal data and event sourcing | Snodgrass 1999; Overeem 2021 | Separate valid and recorded time; state as a replay of events | VADA replays review events. Its reconstruction theorem holds under stated assumptions about the event log. |
| Data completeness | Motro 1989; Levy 1996; Nutt and Razniewski 2012; Akidau 2015 | Formal statements that part of a database is complete; stream watermarks | Verified coverage is such a statement over review events. The application is ours. The concept is not. |
| Authorization | Bishop and Dilger 1996; Gray and Cheriton 1989; Schneider 2000; Zanzibar 2019; Cedar 2024 | Time-of-check races, leases, enforceable policies, snapshot-bound checks | The action check is ordinary policy evaluation. |
| Commit-time authority for agents | Santos-Grueiro 2026; Zheng Z. 2026; Shu 2026; Zhu and Wang 2026; Zhang 2026; Chen 2026 (Cordon) | A current justification bound to the effect; guards that name the failed clause; quiescence after revocation; approval of effects instead of calls | Part 19B tests the same principle in code review. |
| Runtime enforcement for agents | FORGE; AgentSpec; ActPlane; AIRGuard; Winston 2026; Beno 2026; Madatha 2026; Wu 2026 (Caper) | Policy checks on tool calls or on observed effects | These take the policy as given and current. |
| Decision capture for agents | Aporia 2026; Lore 2026; Wang T. 2026; Dillon and Varanasi 2026 | Decisions stored and shown to agents, some as tests or commit trailers | None derives current authority from reviews with a completeness statement. |
| Repository rules for agents | Chatlatanagulchai 2025; Lulla 2026; Khatri 2026; Zhu H. 2026; RepoNorm; ContextCov; Ling 2026; Tengku and Nabilah 2026 | What context files contain and how often agents follow them | They measure compliance with rules assumed to be current. |
| Memory under change | STALE; LEDGER; TEPA; Hu 2026; Malo 2026 | Detecting outdated facts, validity intervals, revocation | They concern facts and do not model who may approve or withdraw a decision. |
| Handover | Chen 2026; Liu 2026; KC and Budathoki 2026; Dente 2026; Orlanski 2026 | Loss between sessions and decay over long work | Part 24 adds decision state across sessions. |
| Oversight and reliance | Parasuraman and Riley 1997; Yu 2026; Yang 2026; Bronder 2026; Liu 2026 (AgentAbstain) | Habituation, over-reliance, abstention | "Calibrated autonomy" is selective prediction (Chow 1970) with a risk limit. |

## 4. Closest work compared

Yes, part or no refers to what the paper reports. "Post-merge" means the system says whether an approval still holds after the change was merged.

| Work | Decision record | Who approved | Withdrawal | Completeness stated | Code anchor | Post-merge | Checked at the effect | Agent experiment |
|---|---|---|---|---|---|---|---|---|
| Aporia | yes | no | no | no | part (tests) | no | no | people, n = 14 |
| Lore | yes | no | no | part (coverage command) | commit | no | no | no |
| Wang T., Agentic Consensus | yes | yes (asserted) | part (superseded) | no | part | no | no | people, n = 10 |
| Dillon and Varanasi | yes | no | no | no | no | no | no | yes, 48 runs, 1 repository |
| Bashi (field audit) | no | yes | part (dismissed reviews) | no | no | audit only | merge gate | field data, 786 merged PRs |
| GitHub protected branches | no | yes | yes, before merge | no | no | no | merge gate | no |
| FORGE | no | yes (facts) | no | assumed | no | no | yes | yes |
| Santos-Grueiro, CTA | no | yes (grants) | yes | assumed | no | n/a | yes, atomic | yes, 5 models |
| Zhu and Wang | no | yes | yes | yes ("indeterminate") | no | n/a | yes | no model runs |
| VADA with Iolaus | yes | yes | yes | yes | yes, may abstain | yes | study boundary only; the product check is advisory | yes, Claude models only |

**How to read the last row.** VADA has more "yes" cells partly because we chose the columns. The table shows overlap. It does not rank quality. CTA has an atomic sink and machine-checked proofs. VADA has neither on GitHub.

## 5. Evidence that counts against us

- **Plain written rules may be enough.** Zhu H. et al. raised joint success from 0 of 120 to 117 of 120 with one rule in the agent's native instruction file. Our Part 23 agrees in part: an agent that could read the code host's reviews scored 95 of 96, the same as Iolaus.
- **Handover formats often make no difference.** In the preregistered study by Chen et al., most handover-interface effects did not replicate, and the single-context baseline was never dominated.
- **The full record can match a memory system** (Liu 2026).
- **Version checks alone are blunt.** Zheng Z. et al. measured 74.4% safe completion with a predicate guard and 38.1% with a version guard. Refusing because something changed is costly.
- **A generic refusal is weak advice.** In the same paper, agents recommitted in 48.2% of cases after a generic notice, and in 1.6% when told which clause failed. The refusal in Iolaus should name who withdrew approval and why.
- **Rules in view are still broken.** Tengku and Nabilah found 32.8% violations for a distant rule and 1.7% for one restated just before the task. Ling et al. found that agents followed 38.4% to 52.5% of process rules. Our agents made no prohibited change in Part 21 or so far in Part 24, so our tasks may be easier: they are short, and each names `POLICY.md`.
- **An approval record does not show who decided.** Bashi found that 71 of 263 gated merges rested only on an approval that an agent session submitted from the lead's account. VADA would accept those approvals as valid.
- **A vendor study of the same kind has a large effect and a weak design.** Dillon and Varanasi report 46% against 95% compliance. They designed the decisions, the tasks and the product. We have the same conflict of interest, so we need outside replication.

## 6. The gap we can claim

> Prior work records decisions, checks actions against policies assumed to be current, or binds authority to an effect at commit time. We found no work that reconstructs, from code-host review events, whether a merged decision over moving code is still authorized, states how complete that reconstruction is, and measures how coding agents act on it.

We may claim:

- a formal description of that problem, with conditions under which reconstruction is correct;
- controlled experiments on it, including the null results;
- an open evaluation format (DecisionBench), once released.

We may not claim:

- a new mechanism for coverage, policy checks, anchoring or commit-time authorization;
- an unprecedented integration, because the search was not systematic;
- superiority over reading reviews directly or over a docs bot.

## 7. Open items

- Read the closest eight papers line by line before submission: CTA, FORGE, Aporia, Nutt and Razniewski, Bashi, Zheng Z., Wang T., Zhu and Wang.
- Add missing page details to three older entries (Doyle, Kaelbling, Halpern and Moses).
- Ask an outside researcher to check the gap statement.

## 8. Ship to product

- A refusal should name the reviewer, the date and the withdrawn clause (supported by Zheng Z. et al.).
- The review record should flag approvals submitted by an automated session (supported by Bashi). Whether the code host exposes this reliably has not been checked.
- Restate the decision in effect just before the edit instead of only at session start (supported by Tengku and Nabilah).
