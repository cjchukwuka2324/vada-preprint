# Closing literature search

Date of search: 27 Dec 2026. Paper checked: `VADA_FLAGSHIP_PREPRINT_V1_FINAL.tex`, Sections 1-3, Table `tab:matrix`, and `references.bib`. No repository file was edited.

## 1. Queries (WebSearch, standard mode, exact text)

1. `"Authorization Revocation for Long-Running AI Agents" Root-Scoped Quiescence arXiv`
2. `"Evaluating Large Language Models for Detecting Architectural Decision Violations" arXiv`
3. `Zanzibar: Google's Consistent, Global Authorization System USENIX ATC 2019`
4. `Cedar: A New Language for Expressive, Fast, Safe, and Analyzable Authorization OOPSLA 2024`
5. `commit-time authorization LLM agents approval revoked before effect atomic check arXiv 2026`
6. `time-of-check time-of-use vulnerabilities LLM agents arXiv`
7. `coding agents superseded architecture decision records benchmark outdated decisions authority arXiv 2026`
8. `pull request approval revoked or dismissed after merge code review coding agent governance empirical study arXiv 2026`
9. `runtime policy enforcement AI agents temporal logic privilege control tool calls arXiv 2025 2026`
10. `agent memory provenance authority revocation bitemporal event-sourced memory LLM agents arXiv 2026`
11. `decision memory for coding agents who approved decision validity git history benchmark arXiv 2026`
12. `multi-agent coordination failure taxonomy why do multi-agent LLM systems fail handoff arXiv`
13. `bitemporal database valid time transaction time completeness watermarks stream processing out-of-order formal semantics paper`
14. `benchmark long-horizon autonomous software engineering agents evolving codebase policy compliance organizational constraints arXiv 2026`
15. `selective prediction abstention LLM coding agents escalate to human risk coverage arXiv 2026`
16. `traceability links architecture decisions to code LLM agents decision-to-code traceability arXiv 2026`

Four named works were opened directly by the arXiv number in `references.bib` (2310.06770, 2603.15566, 2602.16708, 2607.10487).

## 2. Named works

| Work | Exact title; authors; year | Venue; id; version | Cited? | What it says that matters here | Is the paper's sentence accurate? |
|---|---|---|---|---|---|
| SWE-bench | *SWE-bench: Can Language Models Resolve Real-World GitHub Issues?* Jimenez, Yang, Wettig, Yao, Pei, Press, Narasimhan; 2024 (v1 Oct 2023) | ICLR 2024 (arXiv comment); arXiv:2310.06770, v3, 11 Nov 2024 | **No.** The entry `jimenez2024` is in the .bib, but the text never cites it | 2,294 issues from 12 Python repositories; the task is to edit the code so the issue is resolved | No sentence to check. The related work has no paragraph on software-engineering benchmarks |
| Lore | *Lore: Repurposing Git Commit Messages as a Structured Knowledge Protocol for AI Coding Agents*; Ivan Stetsenko; 2026 | Preprint; arXiv:2603.15566, v1, 16 Mar 2026; page also shows DOI 10.5281/zenodo.19051840 | Yes, `stetsenko2026` | Nine optional trailers (Constraint, Rejected, Confidence, Scope-risk, Reversibility, Directive, Tested, Not-tested, Related); a proposed `lore stale` command; no approval or reviewer field; no empirical evaluation yet | **Accurate.** "Completeness: partly" is generous: the paper does not discuss completeness directly; the nearest thing is `Not-tested` |
| Formal Policy Enforcement | *Formal Policy Enforcement for Agentic Systems* (the current title has no "Real-World"; the search listed v1 as *Policy Compiler for Secure Agentic Systems*); Palumbo, Choudhary, Choi, Amir, Chalasani, Dillig, Jha; 2026 | Preprint; arXiv:2602.16708, v4, 12 Oct 2026 | Yes, `palumbo2026` | FORGE checks Datalog policies over an event graph that includes approvals. It assumes complete mediation and faithful observation | **Text accurate. One table cell is misleading** (section 4, item 2) |
| Temporary Authority | *Temporary Authority, Permanent Effects: Commit-Time Authorization for LLM Agents*; Igor Santos-Grueiro; 2026 | Preprint; arXiv:2607.10487, v2, 3 Nov 2026 | Yes, `santosgrueiro2026` | A complete, current justification must authorize the exact effect at its atomic commit point. Lean 4 proofs, five models. It includes a Git sink used with coding agents | **Accurate but incomplete, and the omission matters** (section 4, item 1) |
| Authorization Revocation | *Authorization Revocation for Long-Running AI Agents: Root-Scoped Quiescence under Delegation and Asynchronous Execution*; Genliang Zhu, Chu Wang; 2026 | Preprint; arXiv:2609.21284, v1, 18 Sep 2026 | Yes, `zhu2026revocation` | A certificate that no protected action under retired authority can occur after a cut, relative to a bounded manifest; barriers at each sink; 17-case suite | **Accurate.** "Completeness: yes" holds only relative to its manifest, and manifest completeness is itself an assumption (A6) |
| ADR violations | *Evaluating Large Language Models for Detecting Architectural Decision Violations*; Su, Bakhtin, Ahmad, Esposito, Lenarduzzi, Taibi; 2026 | arXiv:2602.07609, v1, 7 Feb 2026. **Also at ICSA 2026**, research track, as *...Architectural Design Rules Violations*, Distinguished Paper Award. ICSA DOI: not confirmed | Yes, `su2026` | 980 ADRs, 109 repositories. People checked 305 outputs and found 92 wrong. Good on explicit decisions, weak on deployment and implicit ones | **Accurate** (92 of 305). The entry should record the ICSA version |
| Zanzibar | *Zanzibar: Google's Consistent, Global Authorization System*; Pang, Caceres, Burrows, Chen, Dave, Germer, Golynski, Graney, Kang, Kissner, Korn, Parmar, Richards, Wang; 2019 | USENIX ATC 2019, pp. 33-46; no DOI shown | Yes, `pang2019` | Decisions respect the causal order of user actions, giving external consistency as access lists and contents change | **Accurate** at the level of the abstract page; full text not re-read |
| Cedar | *Cedar: A New Language for Expressive, Fast, Safe, and Analyzable Authorization*; Cutler, Disselkoen, Eline, He, Headley, Hicks, Hietala, Ioannidis, Kastner, Mamat, McAdams, McCutchen, Rungta, Torlak, Wells; 2024 | PACMPL 8 (OOPSLA1), 670-697; doi:10.1145/3649835; preprint arXiv:2403.04651 (v2 listed by search) | Yes, `cutler2024` | A policy language and decision engine | Bibliographic entry **accurate** against Crossref. The sentence (it decides from facts it is given) was not re-checked against the full text |

## 3. Works worth adding (8, in order of priority)

Every field below was seen on the page named above the entry.

### 3.1 Validity of architecture decisions over time (most important)
Page: https://arxiv.org/abs/2601.21116 (text: https://arxiv.org/html/2601.21116)
```bibtex
@misc{gilda2026,
  author = {Gilda, Sankalp and Gilda, Shlok},
  title = {{AI}-Assisted Engineering Should Track the Epistemic Status and Temporal Validity of Architectural Decisions},
  year = {2026}, howpublished = {arXiv:2601.21116}, note = {Position paper}}
```
Why: it argues, before this paper, that a recorded decision can stop being valid. It ties validity to the expiry of evidence, not to approval, and tests no agents. A reviewer will probably know it.
Sentence: "Gilda and Gilda argue that architecture decisions need an expiry on their evidence, and found stale evidence behind 14 of 62 decisions in two of their own projects; they track evidence, where we track approval."

### 3.2 Revoked policies in agent memory
Page: https://arxiv.org/abs/2609.08258 (v2, 8 Dec 2026)
```bibtex
@misc{shen2026revoked,
  author = {Shen, Yi Ting and Toyoda, Kentaroh and Leung, Alex},
  title = {Revoked but Still Authoritative: An Empirical Study of Revocation Enforcement in Agent-Memory Systems},
  year = {2026}, howpublished = {arXiv:2609.08258}}
```
Why: the closest behavioural result. It varies whether a *policy* is revoked, which weakens the contrast "they vary facts, we vary approvals". No code, repository or pull request is involved.
Sentence: "When a memory store returned a revoked policy beside its replacement, models took the unsafe action in 44% of trials on one system, and filtering revoked records at the store removed the failures."

### 3.3 Policy compliance of coding agents
Page: https://arxiv.org/abs/2610.06193 (v1, 5 Oct 2026)
```bibtex
@misc{truong2026swecc,
  author = {Truong, Hai Dang and Goh, Rayner and Le-Cong, Thanh and Huo, Yintong},
  title = {Correct Code, Broken Contributions? {SWE-CC}: Benchmarking Repository Policy Compliance for Coding Agents},
  year = {2026}, howpublished = {arXiv:2610.06193}}
```
Why: extends SWE-bench Verified with repository policies. Policies are fixed, so it does not cover changing authority. It fills the missing benchmark paragraph together with `jimenez2024`.
Sentence: "Benchmarks of software-engineering agents score whether an issue is resolved \cite{jimenez2024}; a recent extension also scores repository policies and finds 43.1% of applicable ones violated, with policies that do not change during the task."

### 3.4 Stored approvals that outlive their context
Page: https://arxiv.org/abs/2609.33910 (v1, 27 Sep 2026)
```bibtex
@misc{zhang2026consent,
  author = {Zhang, Zhihao and Wang, Chao and Li, Rujia and Wang, Qingze and Sun, Xiaoyan and Dai, Jun},
  title = {When Consent Outlives Context: Residual Authority Replay in Long-Lived Agents},
  year = {2026}, howpublished = {arXiv:2609.33910}}
```
Why: shows in real coding agents that an old approval can authorize a later action. The approval is for tool use, not for a design decision.
Sentence: "Coding agents that store a user's approval may reuse it for a later action in a different context."

### 3.5 Cancelled commitments
Page: https://neurips.cc/virtual/2026/173068
```bibtex
@misc{ye2026lifecycle,
  author = {Ye, Lihe},
  title = {Why Action Verification Is Not Enough: Lifecycle Authorization for Stale Commitment Execution in {LLM} Agents},
  year = {2026}, howpublished = {Poster, NeurIPS 2026 Workshop ``Who Verifies the Agents? Toward Reliable Agent Development''}}
```
Why: makes the same split as this paper, whether the commitment still stands versus whether the action is right. Only the abstract page was read.
Sentence: "Ye separates checking an action from checking whether the commitment behind it was later cancelled, and reports that the first cannot replace the second."

### 3.6 Check-to-use races in agents
Page: https://arxiv.org/pdf/2508.17155 (v1, 23 Aug 2025). The abstract page was not opened.
```bibtex
@misc{lilienthal2025,
  author = {Lilienthal, Derek and Hong, Sanghyun},
  title = {Mind the Gap: Time-of-Check to Time-of-Use Vulnerabilities in {LLM}-Enabled Agents},
  year = {2025}, howpublished = {arXiv:2508.17155}}
```
Why: the paper cites only the 1996 file-system work for this race. This one studies the race in language-model agents. The search also lists it on the NeurIPS 2025 site; track not confirmed.
Sentence: "The same race has been measured in language-model agents, where fusing the check and the use into one tool shortened the window."

### 3.7 Stateful authorization of delegated effects
Page: https://arxiv.org/abs/2608.21159 (v1, 24 Aug 2026)
```bibtex
@misc{tong2026aidguard,
  author = {Tong, Yingzhe and Dai, Leyu and Guo, Songhui},
  title = {{AID-Guard}: Stateful Authorization for Delegated Agent Effects},
  year = {2026}, howpublished = {arXiv:2608.21159}}
```
Why: a second atomic design. It says what holds when the provider offers no shared transaction, which is this paper's situation on a commercial code host.
Sentence: "AID-Guard puts the authority check and the effect in one transaction where the provider allows it, and otherwise states the weaker guarantee that remains."

### 3.8 Meaning of a watermark
Page: https://vldb.org/pvldb/vol14/p3135-begoli.pdf
```bibtex
@article{akidau2021,
  author = {Akidau, Tyler and Begoli, Edmon and Chernyak, Slava and Hueske, Fabian and Knight, Kathryn and Knowles, Kenneth and Mills, Daniel and Sotolongo, Dan},
  title = {Watermarks in Stream Processing Systems: Semantics and Comparative Analysis of {Apache Flink} and {Google Cloud Dataflow}},
  journal = {Proceedings of the VLDB Endowment}, volume = {14}, number = {12}, pages = {3135--3147}, year = {2021}, doi = {10.14778/3476311.3476389}}
```
Why: gives the formal meaning of a watermark (a bound below which no further event is expected), closer to "verified watermark" than the 2015 paper.
Sentence: "A stream watermark asserts that no event with an earlier time stamp is still to come \cite{akidau2021}; ours makes the same kind of claim, supported by a full read."

**Seen and not recommended:** TOKI (arXiv:2606.06240), a bitemporal memory with no approval model; MemDev-Bench (arXiv:2610.27524), memory over repository histories, no approvals or superseded decisions found in the part read.

## 4. Sentences and cells to correct

1. **Commit-time authorization already has an atomic Git version, tested with coding agents. The paper does not say so. (Fix before release.)** Section 2 says "Our boundary study applies its principle to code review" and calls that work "stronger on enforcement", which is fair but too general. Section 6.6 (`sec:atomic`) presents the atomic git prototype without citing it. The source (v2, sections 4.1 and 5.2) says its Git sink checks the grant reference and the target's old value in one reference transaction. That is the same mechanism as "one transaction verifies it and moves main". It ran with OpenHands agents (80 executions over five models): on GPT, Fable and Sonnet, the unprotected path applied all 12 revoked production writes and the protected path none, with all 12 clean writes allowed. No Git-specific race trial was found, so the 200 races remain a difference, as do review events as the source of authority.
   Suggested: "The same mechanism, a single Git reference transaction over the grant and the target, was built and tested with coding agents by Santos-Grueiro \cite{santosgrueiro2026}. We add a race test and a record derived from reviews." The abstract's "not tested with agents" should not suggest that nobody has done so.
2. **FORGE, column "Checked at the effect": "yes".** The source checks *before* the action runs, then blocks or proceeds. In the part read it describes no second check between verdict and effect. The cell puts it level with the commit-time systems. Suggested: "before the call". This also matches the paper's own prose, which separates checking an action from binding authority at commit.
3. **Agentic Consensus, "asserted" and "proposes a versioned model".** This undersells v2 (13 Oct 2026). A review workflow is implemented. Decision records bind a proposal to an authorized actor, policy and rationale, reviewers can reject or roll back, and evidence can be marked stale. It does not merge pull requests, and the study is small (10 participants; 60 responses). Suggested cell: "yes, inside its own tool"; suggested verb: "proposes and prototypes".
4. **Aporia, "Approval, withdrawal": "no".** Its Figure 2 caption says decisions "can be edited or revoked" by the user. There is no separate approver. Suggested: "author can revoke".
5. **"These studies vary whether a fact is current. We vary whether an approval is."** True of the studies cited there, but incomplete without 3.2 (revoked policies). Likewise "None of these tracks who may approve or withdraw a decision" should stay limited to the works it cites.
6. **"The combination" claim (Sections 1 and 2).** Nothing found contradicts it: no source reconstructs authority from review events after merge, states completeness, and measures coding agents. It is safer with 3.1 and 3.2 cited beside it.
7. **`su2026`:** add the ICSA 2026 version. Not an error, but the paper calls most 2026 works preprints and this one is peer reviewed.
8. **Unused entries.** The text cites 84 works; the .bib holds 93 entries. Never cited: `gilbert2002`, `greshake2023`, `hong2024`, `jimenez2024`, `kaelbling1998`, `lamport1978`, `malo2026`, `moreau2013`, `yang2024`. PROJECTMEM (`malo2026`), an event-sourced memory for coding agents, and SWE-bench are the two most worth citing.

## 5. Limits of this search

- One pass by one AI assistant: 16 queries, first page of results only. Not systematic. ACM, IEEE and Scopus were not searched directly.
- Pages were read through a tool that summarizes them, often from a stored copy (dates from Oct to Dec 2026). A newer version may exist. Short quotations come from that tool and should be checked against the PDF before use in print.
- For long papers only the first 100,000 characters were read: FORGE, commit-time authorization, Zhu and Wang, SWE-CC, TOKI, MemDev-Bench. "Not found" means not found in that part.
- For Zanzibar and Cedar, only bibliographic or abstract pages were opened. For Ye 2026, only the workshop page.
- Selective prediction, traceability and multi-agent handover got one query each. Results were seen as titles and none was opened, so gaps there are possible.
- The other table rows (GitHub branch rules, CodeShovel) and the other cited works were not re-checked.
