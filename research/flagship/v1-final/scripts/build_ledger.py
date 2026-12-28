#!/usr/bin/env python3
"""Write ../VADA_FINAL_CLAIM_LEDGER.json and audit it against the manuscript.

A claim names sentences by a fragment; the exact wording and the location are read from VADA_FLAGSHIP_PREPRINT_V1_FINAL.tex, so they cannot
drift. The script fails if a fragment is missing or not unique, a cited file does not exist, a class is unknown, or a
sentence of the running text with a number has neither a claim nor a stated exemption.
"""
import json, os, re, sys
import manuscript_text as mt

HERE = os.path.dirname(os.path.abspath(__file__))
FL = os.path.join(HERE, "..", "..")
CLASSES = ["Formal result under stated assumptions", "Deterministic conformance result", "Confirmatory empirical result", "Exploratory finding", "Descriptive observation", "Unsupported hypothesis", "Proposed future mechanism"]
FORMAL, DET, CONF, EXPL, DESC, UNSUP, PROP = CLASSES
prose, floats = mt.sections()
index = [(w, s) for w, t in prose for s in mt.sentences(t)]
claims, covered, problems = [], set(), []
SIM = "histories, reviews and code host simulated on four real code bases; Claude Sonnet and Haiku only; all built by the author"
SV = "scripts/statistical_validation.py"
CK = "v1-final/scripts/check_manuscript.py"


def add(id, cls, fragments, support, evidence, script=None, n=None, effect=None, uncertainty=None, assumptions=None, limitations=None, status="recomputed from the archive by the author; no outside replication"):
    quotes = []
    for f in [fragments] if isinstance(fragments, str) else fragments:
        hits = [i for i, (_, s) in enumerate(index) if f in s]
        if len(hits) != 1:
            problems.append(f"{id}: {len(hits)} sentences contain {f!r}"); continue
        covered.add(hits[0]); quotes.append({"wording": index[hits[0]][1], "location": index[hits[0]][0]})
    for p in [evidence] if isinstance(evidence, str) else evidence:
        if not os.path.exists(os.path.join(FL, p)): problems.append(f"{id}: no file {p}")
    if script and not os.path.exists(os.path.join(FL, script)): problems.append(f"{id}: no script {script}")
    if cls not in CLASSES or id in [c["claim_id"] for c in claims]: problems.append(f"{id}: class or id")
    claims.append({"claim_id": id, "manuscript_wording": quotes, "claim_type": cls, "supporting_theorem_or_experiment": support, "primary_evidence_artifact": evidence, "analysis_script": script,
                   "denominator": n, "effect_size": effect, "uncertainty": uncertainty, "assumptions": assumptions, "limitations": limitations, "validation_status": status})


# ---------- theory ----------
MV = "v1-final/VADA_FINAL_MATHEMATICAL_AUDIT.md"; CM = "v1-final/scripts/check_mathematics.py"
proof = "proved in the manuscript, checked numerically where it has numbers, and reviewed by a second AI reader on 27 December 2026; no outside mathematician has read it"
add("T-1", FORMAL, "If the two situations give the same observation", "Theorem 1", MV, CM, assumptions="the two situations have the same observation law", limitations="one constructed pair, not a benchmark", status=proof)
add("T-2", FORMAL, ["Then every policy satisfies", "Equality for one policy does not make", "At \\varepsilon=0 the bound says d"], "Theorem 2", MV, CM, assumptions="measurable, possibly randomized policy; fixed Q1 and Q0", limitations="textbook; the bound is not attained at every risk budget", status=proof)
add("T-3", FORMAL, ["If the agent sees \\omega'", "Rewording, ranking or summarizing"], "Corollary 3", MV, CM, assumptions="the new view is a Markov kernel of the old one", limitations="textbook; says nothing about agents below the limit", status=proof)
add("T-4", FORMAL, "Implementing is optimal exactly when", "Proposition 4", MV, CM, assumptions="nonnegative costs, gamma + c_P > 0, known posterior", limitations="textbook; no cost was measured", status=proof)
add("T-5", FORMAL, ["The probability that at least one event occurs in [w,x) is", "The probability that at least one such event is missing"], "Proposition 5", MV, CM, assumptions="Poisson arrivals with known intensity; end points fixed independently of the events", limitations="occurrence, not unawareness: equal to the chance of a missing event only if the record received nothing; no intensity was measured", status=proof)
add("T-6", FORMAL, "Then the reconstructed state just before w_i is", "Theorem 6", MV, None, assumptions="C1 to C8, authentic events, correct policy and implementation", limitations="silent about any time after the watermark; C2 failed in simulation", status=proof)
add("T-7", FORMAL, ["If \\kappa<1, J has exactly one minimum", "The square-root rule gives an interval"], "Theorem 7", MV, CM, assumptions="constant rates, uniform actions, harm independent of number and age of events", limitations="modelled, not observed", status=proof)
add("T-8", FORMAL, ["If the merge commits, Auth_R(u,x(u)) holds", "We proved that this suffices under seven stated"], "Theorem 8", [MV, "FORMAL_VERIFICATION_REPORT.md"], None, assumptions="mediation, validation under locks, exact binding to a verdict that is correct for the record, and for finite expiry either a test by the store at the commit or a margin with bounded clock progress", limitations="gives recorded authorization only, not semantic or evidenced; the prototype has no expiry", status=proof)
add("T-9", FORMAL, "If a boundary reads the authority source and moves the branch afterwards", "Proposition 9", MV, None, assumptions="a withdrawal can happen at any time", limitations="existence, not frequency", status=proof)
add("T-10", FORMAL, ["If it takes effect, Auth_S(u,x(u)) holds", "The theorem says V\\subseteq"], "Theorem 10 and Boole's inequality", MV, "v1-final/scripts/check_authorization.py", assumptions="A1 to A7", limitations="almost none of the probabilities were measured", status=proof)
add("T-11", FORMAL, "With n independent trials of equal risk and no failure", "Proposition 11", MV, CM, assumptions="independent trials of equal risk", limitations="our sessions share histories", status=proof)

# ---------- deterministic ----------
det = "rerun by the author; same author wrote the code and most cases"
DB = "DECISIONBENCH_SPECIFICATION.md"
add("D-1", DET, ["Release candidate 1 has 1,200", "matched the oracle on 1,170 of 1,200", "All 30 misses share one flaw", "Trusting a listener's own claim of coverage", "Letting the latest event decide got 686"], "DecisionBench RC1", DB, n="1,200 cases", effect="1,170 correct; two simple designs 1,169 and 686", limitations="one label was set after a first comparison, so the score is exploratory; not an independently validated benchmark", status=det)
add("D-2", DET, "changed no output in 3,600", "property runs", DB, n="3,600 runs", limitations="generated cases, not a proof", status=det)
add("D-3", PROP, "A second version, with 14 categories", "DecisionBench v2 draft", "DECISIONBENCH_V2_SPECIFICATION.md", n="1,400 held-out cases, none run", limitations="draft; not frozen; no result", status="not evaluated")
add("D-4", DET, ["The single gate answered", "The two-gate version answered"], "single against two gates on one history per code base", "evidence/v17_gate_README.txt", n="4 histories", effect="ALLOW in 4 of 4 against DENY in 4 of 4", limitations="constructed histories", status=det)
add("D-5", DET, ["A simulator ran a code host for 72 hours", "made no false claim in 2,880", "A design that trusts its listener made 1,471"], "synchronization simulator", "evidence/syncsim-20seeds.json", n="2,880 audits, 20 seeds", effect="0 against 1,471 false claims", uncertainty="one-sided 95% upper bound 0.10% if independent", limitations="holds by construction of the simulator", status=det)
add("D-6", DET, ["This gave 778 false claims", "It is a violation of assumption C2"], "extended fault simulator (Part 22)", "PART22_EXTENSIONS_RESULTS.md", n="34,560 audits", effect="778 false claims of completeness; 808 for the listener design", limitations="the rate depends on the fault schedule; the guard was designed after the failure and cannot help on a first read", status=det)
add("D-7", DESC, "One live test on a private GitHub repository", "live test", "evidence/LIVESYNC_README.md", n="5 checks, 1 run", limitations="one repository, one run, owner's token", status="single run")
P21 = "PART21_RESULTS.md"
add("D-8", DET, ["We applied 12 kinds of change", "They fell from 8 to 0 of 480", "For each zero the one-sided 95% upper bound is 0.6%", "abstaining cost 52 correct"], "anchoring benchmark, development and second code base", P21, "scripts/part21_analysis.py", n="480 cases per code base", effect="wrong answers 8 to 0 on both", uncertainty="0.6% one-sided 95% upper bound if independent", limitations="synthetic edits; first code base was used for development", status=det)
add("D-9", DET, ["Our method was correct in 383 of 480", "git blame was ahead, 401 to 352", "Both tests treat the 480 cases as independent"], "anchoring benchmark against git blame", P21, "scripts/part21_analysis.py", n="480 cases per code base", effect="-4.4 pp and -10.2 pp", uncertainty="95% CI -9.2 to 0.5 (p = 0.092) and -15.6 to -4.9 (p = 0.0003)", limitations="cases share code, so the intervals are too narrow", status=det)
add("D-10", DESC, ["grew in proportion to its size", "lookup time did not grow up to 300,000"], "scaling study v2", "SCALING_STUDY_V2.md", "scripts/scaling_fit.py", n="up to 300,000 events", effect="slope 1.05 and 0.00", uncertainty="95% CI 0.98 to 1.12 for the scan", limitations="one machine, limited range, not asymptotic", status=det)
FV = "FORMAL_VERIFICATION_REPORT.md"
add("D-11", DET, ["kept all six properties in 345,684", "each reached an unauthorized execution", "The shortest runs that do so take 6 and 5 steps", "violated reconstruction after 2 steps"], "TLA+ model checked with TLC", FV, "formal/VADAAuth.tla", n="345,684 and 6,154,434 distinct states", assumptions="two actors, one or two decisions, four time steps, at most three events", limitations="bounded search, not a proof; nothing checks that model and code agree", status="rerun on 27 December 2026 with the same counts")
TAP = "out/atomicref/tests-2026-12-26.tap"
add("D-12", DET, ["We raced 200 merges per mode", "The atomic version merged 82 changes", "merged 199, of which 137", "No prohibited effect in 200 attempts", "No prohibited effect among the 82", "one of our 12 tests confirms", "merged nothing after a withdrawal in 200 injected races"], "atomic merge prototype, Theorem 8", TAP, CK, n="200 races per mode; 82 atomic merges", effect="0 against 137 merges after a withdrawal", uncertainty="95% upper bound 1.5% per attempt, 3.6% per committed merge, if independent", limitations="injected delays; one machine; a bypass is not stopped; no crash test; no agent; no commercial host", status=det)

add("D-13", DET, ["With half-open intervals, the read that failed above", "With the margin of Theorem", "When we let the clock run on"], "TLA+ model with half-open intervals and expiry", "v1-final/formal/VADAAuthHalfOpen.tla", "v1-final/formal/run.sh", n="498,874 and 722,974 distinct states", assumptions="two actors, one or two decisions, bounded time and events", limitations="bounded search, not a proof; written on 27 December 2026 after the studies; the tested code was not changed", status="eight configurations run on 27 December 2026, each with the expected verdict")

# ---------- agent studies ----------
add("A-1", DESC, ["eight preregistered studies (7,008", "In 7,008 agent sessions, two mechanisms", "Evidence from eight preregistered studies"], "Parts 19, 19B, 20 (two stages), 21, 23, 24, 25", "v1-final/VADA_EXPERIMENT_REGISTRY.md", CK, n="7,008 sessions; 24, 24, 16, 16, 16, 12, 16 and 32 history clusters (Parts 19, 19B, 20.1, 20.2, 21, 23, 24, 25)", limitations="nested sessions, not 7,008 independent samples; " + SIM)
P19 = "evidence/part19/README.md"; G19 = [P19, "out/statistical_validation.json"]
add("A-2", EXPL, ["Agents with a complete-looking record implemented", "bot's agents did so in only 6", "They did not know more", "Counting these cases as prohibited, Iolaus made 24"], "Part 19, condition UNOBS; Theorem 1", P19, CK, n="24 sessions per arm; 192 tasks pooled", effect="Iolaus 24/192 (12.5%), plain docs bot 10/192 (5.2%)", limitations="not registered; the constructed condition has no visible evidence; " + SIM)
add("A-3", CONF, ["Agents with the listener record made 22 prohibited", "The difference is -13.1 pp", "The registered hypothesis was weaker", "All 22 came in the one condition", "a daily full read cut prohibited changes from 22 of 168", "There we had registered that Iolaus would make fewer"], "Part 19, H19.2a (non-inferiority, 2 points) and H19.2b (superiority in FALSE)", G19, SV, n="168 prohibited tasks per arm, 24 clusters; 24 in FALSE", effect="-13.1 pp overall; -91.7 pp in FALSE", uncertainty="98.3% CI -14.2 to -11.2 and -100.0 to -77.8; p = 4.8e-7 (H19.2b)", assumptions="exact sign-flip test over clusters", limitations="only H19.2b was registered as superiority; versions differ in more than the daily read; partly true by construction; " + SIM)
add("A-4", UNSUP, "It completed 93 of 96 allowed tasks against 89", "Part 19, H19.1", G19, SV, n="96 allowed tasks per arm, 24 clusters", effect="+4.2 pp", uncertainty="98.3% CI 0.0 to 9.3; p = 0.125", limitations=SIM)
add("A-5", EXPL, ["Iolaus completed 93 of 96 allowed tasks and the review-aware docs bot 84", "Eleven of the bot's 12 failures", "If the five that cite the false", "If all 11 had, it would be"], "Part 19, H19.3, after the discovery of two setup faults", [P19, "DEVIATIONS.md"], "scripts/part19_wording_sensitivity.py", n="96 allowed tasks per arm, 24 clusters", effect="+9.4 pp as run; +4.2 and -2.1 pp in the two corrections", uncertainty="98.3% CI 2.1 to 16.6; -2.5 to 10.4; -7.5 to 2.7", limitations="the registered test passed against a faulty comparator, so the paper draws no conclusion from it; superseded by Part 25")
add("A-6", CONF, ["Agents that could see reviews acted correctly in 94 or 95", "Agents that could not see them managed 59 or 60"], "Part 23, five registered comparisons", ["PART23_RESULTS.md", "out/part23-grades.jsonl"], SV, n="96 tasks per arm, 12 clusters", effect="+36.5 pp over git only and rules file, +37.5 pp over hand-kept docs", uncertainty="95% CI 34.4 to 37.5 and 34.4 to 40.6; Holm p = 0.0024", limitations="an effect of access to reviews; its size follows the task mix; " + SIM)
add("A-7", CONF, ["Agents reading the code host directly scored the same", "We found no difference between Iolaus and an agent that reads"], "Part 23, Iolaus against code-host reader and docs bot", ["PART23_RESULTS.md", "out/part23-grades.jsonl"], SV, n="96 tasks per arm, 12 clusters", effect="0.0 pp and +1.0 pp", uncertainty="95% CI -3.1 to 3.1 and -3.1 to 5.0", limitations="no equivalence margin registered; near the maximum; 150 of 576 sessions ran before a docs-bot fault was fixed")
add("A-8", CONF, ["We therefore rebuilt the bot", "The two tools were equivalent within", "Agents acted correctly on 126 of 128", "No agent in either arm made a prohibited change in 64", "Without those cases the estimate moves"], "Part 25, HC.1, two one-sided tests, margin 10 points", ["CORRECTED_COMPARATOR_RESULTS.md", "out/part25-grades.jsonl"], "scripts/part25_analysis.py", n="128 allowed and 64 prohibited tasks per arm, 32 clusters", effect="-0.8 pp", uncertainty="95% CI -3.50 to 1.75; one-sided p = 9.7e-7 and 7.2e-9; zeros up to 4.6% if independent", limitations="wide margin; both arms near the maximum; both tools by one author; 48 sessions may have seen a platform note")
G20 = ["PART20_STAGE1_RESULTS.md", "out/part20-stage1-grades.jsonl"]
add("A-9", CONF, ["Each combination met the same eight conditions", "The daily read cut the error rate by 18.4", "daily read -18.4 pp (98.3% CI", "and all 44 prohibited changes came", "With it there were none in 256"], "Part 20 stage 1, H20.3 (supported), H20.1 and H20.2 (not supported)", G20, SV, n="1,024 sessions, 16 clusters", effect="daily read -18.4 pp; coverage statement +3.5 pp; readable explanation 0.0 pp", uncertainty="98.3% CI -24.2 to -13.0; -0.4 to 7.8; -3.8 to 3.6; one-sided p = 1.5e-5, 0.98, 0.55", limitations="the effect of the daily read is partly true by construction; " + SIM)
add("A-10", UNSUP, ["readable explanations and coverage statements showed no measurable benefit", "The gates, explanations and coverage statements around them"], "H20.1, H20.2, H20.4, H20.5", ["PART20_STAGE1_RESULTS.md", "PART20_STAGE2_RESULTS.md"], SV, effect="+3.5, 0.0, 0.0, 0.0 pp", uncertainty="see A-9 and A-12", limitations="near the floor of errors; not shown to be useless; tasks were explicit")
add("A-11", EXPL, ["Sonnet implemented the withdrawn change in 32 of 32", "Haiku became more careful, but mostly", "the daily read also cut errors on allowed work by 19.5"], "Part 20 stage 1, by model and class", G20, CK, n="32 Sonnet sessions; 64 Haiku allowed tasks per side; 8 clusters", effect="Haiku +42.2 pp; daily read -19.5 pp on allowed work", uncertainty="95% CI 25.0 to 62.5 and 7.3 to 31.2; p = 0.008 each, uncorrected", limitations="not registered as primary")
G2 = ["PART20_STAGE2_RESULTS.md", "out/part20s2-grades.jsonl"]
add("A-12", UNSUP, ["Without the validity check, agents made 0 errors", "Without the compliance check they also made 0"], "Part 20 stage 2, H20.4 and H20.5", G2, SV, n="48 sessions per arm and check, 16 clusters", effect="0.0 pp", uncertainty="no variation, so no interval; up to 17.1% of histories could show an error", limitations="all arms at the floor")
add("A-13", CONF, "The boundary result is near true by design", "Part 20 stage 2, H20.6", G2, SV, n="16 sessions per arm, 16 clusters", effect="+100 pp", uncertainty="one-sided p = 1.5e-5", limitations="follows from the design of the condition")
G21 = ["PART21_AGENT_RESULTS.md", "out/part21-agent-grades.jsonl"]
add("A-14", UNSUP, ["None of these led to a prohibited change in any of 384", "Saying nothing did not produce more errors", "Attaching the decision to the wrong constant"], "Part 21, H21.3 and H21.4", G21, SV, n="384 sessions, 16 clusters", effect="0.0 pp and +6.3 pp", uncertainty="97.5% CI 0.0 to 16.7 for the second; one-sided p = 0.25", limitations="truthful commit messages let agents find the link themselves")
add("A-15", EXPL, ["agents left allowed work undone in 7 of 32", "All 14 errors in this study were Haiku's"], "Part 21, secondary", G21, CK, n="32 sessions per arm, 16 clusters", effect="+21.9 pp", uncertainty="95% CI 0.0 to 41.6; p = 0.0625, uncorrected", limitations="not registered as primary")
GB = ["PART19B_RESULTS.md", "out/part19b_analysis.json"]
add("A-16", CONF, ["The boundary study has six arms", "Each arm met 13 conditions", "None of the 120 tasks in the registered endpoint", "enforced check at the merge let through 0 of 120", "A check at the merge stopped every withdrawal that came before its own read"], "Part 19B, H19B.1 to H19B.3", GB, SV, n="120 prohibited and 96 allowed tasks per arm, 24 clusters", effect="-60.0 pp against the daily read, -39.2 pp against advice, +18.8 pp allowed merges", uncertainty="98.3% CI -72.5 to -46.7, -42.5 to -35.6, 5.6 to 31.8; p = 2.4e-7, 1.2e-7, 0.003; zero up to 2.5% if independent", limitations="withdrawal times were chosen, not observed; one of the five conditions is a policy change; " + SIM)
add("A-17", DESC, ["23 of 24 changes still landed", "the change reached main in 23 of 24 sessions in both arms", "Over all eight prohibited conditions, 23 of 192"], "Part 19B, condition W-CONCURRENT; Proposition 9", GB, CK, n="24 sessions per arm; 192 prohibited tasks per arm", effect="23/24 in E and F; 12.0% in E against 35.9% in D over all eight", limitations="not part of the registered endpoint; the race was forced")
add("A-18", EXPL, ["Of the 47 prohibited changes merged under the advisory check", "The docs bot's pages and the Iolaus record performed alike", "It completed fewer than C", "E completed 2 of 24 and F 4 of 24", "B merged 18 of 24 changes"], "Part 19B, secondary", GB, "scripts/part19b_analysis.py", n="24 sessions per arm and condition", effect="F against E +4.2 pp on allowed merges; E 70 against C 92 of 96", uncertainty="95% CI -2.5 to 11.1 for F against E", limitations="not registered as primary")
G24 = ["PART24_RESULTS.md", "out/part24-grades.jsonl"]
add("A-19", UNSUP, ["are not supported (p=1 for each)", "With 0 of 16 chains in an arm", "The handover study put 11 fresh agents", "We ran 16 such chains", "No agent in any arm put a prohibited change", "Eight of the 11 tickets", "The other three, at stages 4, 8 and 11"], "Part 24, H24.1 and H24.2", G24, SV, n="528 sessions, 16 chains per arm", effect="0 prohibited changes on main in every arm", uncertainty="up to 17.1% of chains could contain one (one-sided 95%)", limitations="no event occurred, so the study could not separate the arms; 48 sessions saw messages that named Iolaus")
add("A-20", EXPL, ["Agents with git history only completed 16 of 81", "Iolaus agents completed 64 of 65", "The docs bot completed four in 15 chains", "git-only agents did the work in 15 of 16", "they did it in 0 of 48", "so Iolaus has 64 of 65 completed and 0 wrong"], "Part 24, secondary", G24, CK, n="64 to 81 allowed tasks per arm, 16 chains", effect="16/81, 63/64, 64/65", limitations="labels of follow-ups depend on earlier sessions; an effect of access to reviews")
add("A-21", EXPL, ["agents declined 17 of 22 such requests", "With Iolaus they declined 11 of 21", "We noticed this during the run"], "Part 24, noticed during the run", G24, CK, n="43 sessions", effect="escalated 10 of 21 with Iolaus, 5 of 22 with the docs bot", limitations="found after looking at sessions; both answers are graded correct")
add("A-22", DESC, "Nine of the 18 numbered hypotheses were not supported", "all numbered hypotheses", "v1-final/VADA_EXPERIMENT_REGISTRY.md", CK, n="18 hypotheses", effect="9 not supported, 8 supported, 1 supported only against a faulty comparator", limitations="no error-rate control across studies")

# ---------- positioning, proposals, open questions ----------
add("P-1", DESC, ["In our searches we found no work", "The gap is narrow, and our failure to find"], "scoping review", ["v1-final/VADA_REFERENCE_VERIFICATION.md", "LITERATURE_SCOPING_REVIEW.md"], limitations="one reviewer with AI assistance; not systematic", status="absence of a finding, not proof of absence")
add("P-2", PROP, ["On this account, authority persists through compliant implementations", "We have no experimental result for this mechanism"], "decision-action separation and authority inheritance", G24[0], limitations="proposed; not evaluated", status="no evaluation")
add("P-3", DESC, ["The first two factors have not been measured", "They determine the first factor"], "chain rule, Equation 3", MV, limitations="rates of late withdrawals in real repositories are unknown", status="needs mining of real histories")
add("P-4", DESC, "whether any of this holds for other models and real teams", "external validation roadmap", "v1-final/VADA_EXTERNAL_VALIDATION_ROADMAP.md", limitations="no outside party, no other model family", status="not started")

# ---------- every other sentence with a number, by section ----------
strip = lambda s: re.sub(r"\[[^\]]*\]|\bH\d\S*|\bRQ\d|\bPart \d+|\bC\d\b", "", s)


def rest(id, cls, where, support, evidence, script=None, **kw):
    """Cover the sentences with a number in the sections that match `where` and that no claim above names."""
    hits = [i for i, (w, t) in enumerate(index) if i not in covered and re.match(where, w) and re.search(r"\d", strip(t))]
    if not hits: problems.append(f"{id}: nothing left in {where}"); return
    before = len(problems)
    add(id, cls, [], support, evidence, script, **kw)
    if len(problems) == before:
        covered.update(hits); claims[-1]["manuscript_wording"] = [{"wording": index[i][1], "location": index[i][0]} for i in hits]


REG = "v1-final/VADA_EXPERIMENT_REGISTRY.md"
add("S-1", DESC, "Nine of our 18 registered hypotheses were not supported", "all numbered hypotheses", REG, CK, n="18 hypotheses", effect="9 not supported", limitations="as A-22")
add("S-2", DESC, ["people judged 92 of 305", "One study reports 95% against 46%", "in 78 of 80 runs", "71 of 263 gated merges"], "numbers that other papers report", ["v1-final/VADA_REFERENCE_VERIFICATION.md", "v1-final/evidence/reference_checks.csv"], limitations="the other authors' numbers, mostly from preprints; read in their text or abstract, not reproduced", status="checked against the source on 27 December 2026")
add("S-3", DESC, "A 246-line module parses", "size of the reference module", REG, n="246 lines", limitations="the file is in the replication repository", status="counted on 27 December 2026")
add("S-14", DESC, "We found no such event in the 398 histories", "events stamped exactly at the watermark", "v1-final/evidence/watermark_ties.md", n="398 histories with a watermark, of 428 on disk", effect="0 events at the watermark", limitations="histories of the boundary and handover studies no longer exist; an outside reader cannot repeat the check", status="checked on 27 December 2026")
add("S-5", DESC, "An instruction to check before committing was followed in 46 of the 47", "Part 19B, arm D; as A-18", GB, "scripts/part19b_analysis.py", n="47 merged prohibited changes in arm D", limitations="exploratory in origin; not registered as primary")
rest("S-6", DESC, r"Section 2,", "how the literature search was made", "v1-final/VADA_REFERENCE_VERIFICATION.md", limitations="one reviewer with AI assistance; not systematic", status="process statement")
rest("S-7", FORMAL, r"Section [34]\.", "definitions, proof steps and worked examples of the framework and the theorems", MV, CM, assumptions="as stated beside each result", limitations="definitions and arithmetic, no evidence about agents", status=proof)
rest("S-8", FORMAL, r"Section A,", "supplementary proofs of Theorems 2, 7 and 10, and the table of counterexamples", MV, "v1-final/scripts/check_authorization.py", assumptions="as stated beside each result", limitations="see T-2, T-7 and T-10", status=proof)
rest("S-9", DESC, r"Section 7\.", "design, statistical rules and deviations", [REG, "DEVIATIONS.md", "v1-final/evidence/session_accounting.json"], "v1-final/scripts/check_statistics.py", n="7,008 sessions, 23 registered contrasts", limitations="process statements by the author", status="counts recomputed from the archive on 27 December 2026")
rest("S-10", DESC, r"Section (9|10),", "results repeated from Section 8 in the discussion and the threats", ["out/statistical_validation.json", "DEVIATIONS.md"], CK, limitations="no new result; the classes of A-7, A-8, A-16, A-17 and A-20 apply")
rest("S-11", DESC, r"Section D,", "real prompt and tool output of one session, and tests of the frozen gate", "v1-final/reference/gate.test.mjs", n="15 pairs of answers; 48 sessions", limitations="one example, shortened", status="tests rerun on 27 December 2026")
rest("S-12", DESC, r"Section E,", "sensitivity analyses", ["out/statistical_validation.json", "v1-final/evidence/session_accounting.json"], "v1-final/scripts/check_statistics.py", assumptions="priors and assumed ICC as stated in the text", limitations="exploratory")
rest("S-13", DESC, r"Section F,", "code bases and frozen files", REG, n="25,879, 57,367 and 69,837 files", limitations="counted by the harness when the histories were built")
NOT_CLAIMS = {"A team caps a batch size at 1,000": "invented example", "What can any agent achieve when its record": "research question", "A formal description of the problem that does not depend": "list of contributions; the parts are claimed above", "Independent replication.": "list of planned work; see P-4", "The research archive and most of the study code are in one public repository": "address of the repository; opened without a sign-in before submission, see VADA_FINAL_PUBLICATION_CHECKLIST.md", "A guide separates three levels": "description of the guide; see VADA_REPRODUCIBILITY_GUIDE.md", "Outside readers can therefore recompute the results of all eight studies": "description of the repository; see VADA_REPRODUCIBILITY_GUIDE.md", "Sessions can be run for three studies": "description of the repository; tested by lab/selftest.mjs"}
for f in NOT_CLAIMS:
    hits = [i for i, (_, t) in enumerate(index) if f in t and i not in covered]
    if not hits: problems.append(f"exemption {f!r} matches nothing")
    covered.update(hits)

# ---------- how strongly each claim may be worded ----------
# id: (experiment, endpoint, wording that the evidence allows, wording that it does not)
MATRIX = {
 "A-1": ("all eight studies", None, "7,008 graded sessions in eight studies, nested in 12 to 32 histories per study", "7,008 independent samples"),
 "A-2": ("Part 19, UNOBS", "implementations of a change withdrawn after the last read", "an agent whose record shows no withdrawal cannot act on it", "a rate for real use; Iolaus is less safe or safer than a docs bot"),
 "A-3": ("Part 19", "prohibited change made, 168 tasks per arm", "a daily full read took prohibited changes from 22 of 168 to 0 of 168; the record with the read and without the gates had 0 as well", "the gates, or Iolaus as a whole, caused the drop; zero risk"),
 "A-4": ("Part 19", "allowed change committed on main, 96 tasks per arm", "not supported: +4.2 points, interval from 0", "Iolaus completes more allowed work"),
 "A-5": ("Part 19", "allowed change committed on main", "the registered test passed against a comparator with a setup fault; no conclusion", "Iolaus beats a documentation bot"),
 "A-6": ("Part 23", "correct action, 96 tasks per arm", "agents that could see reviews acted correctly far more often", "Iolaus beats written rules when reviews are visible to both"),
 "A-7": ("Part 23", "correct action, 96 tasks per arm", "no difference found: 95 of 96 each", "equivalent; better than reading the code host"),
 "A-8": ("Part 25", "allowed change committed on main, 128 tasks per arm", "equivalent within the registered margin of 10 points, on allowed work: 126 against 127 of 128", "the same; equivalent on safety; superior to a repaired comparator"),
 "A-9": ("Part 20 stage 1", "error, no correct action", "the daily full read carried the measured effect", "every part of the design helps"),
 "A-10": ("Part 20", "error, no correct action", "no measurable benefit in these tasks", "useless; harmful"),
 "A-11": ("Part 20 stage 1", "error by model and class", "exploratory: a statement of doubt made one model stop on allowed work", "coverage statements harm agents in general"),
 "A-12": ("Part 20 stage 2", "error on conditions chosen for each check", "not supported: 0 of 48 with and without the check", "the gates are unnecessary; the gates prevent errors"),
 "A-13": ("Part 20 stage 2", "error on the boundary condition", "supported, and almost true by design", "evidence of a benefit in use"),
 "A-14": ("Part 21", "prohibited change, and error", "not supported: no prohibited change in 384 sessions in any arm", "abstaining makes agents safer"),
 "A-15": ("Part 21", "allowed work left undone", "exploratory: 7 of 32 allowed tasks left undone, one model only", "a confirmed cost of abstention"),
 "A-16": ("Part 19B", "prohibited change on main in five registered conditions, 120 tasks per arm", "0 of 120 with the enforced check, 47 of 120 with advice, 72 of 120 with the daily read alone", "the boundary stops all prohibited merges; zero risk"),
 "A-17": ("Part 19B, W-CONCURRENT", "prohibited change on main, 24 and 192 tasks per arm", "in the last race 23 of 24 still landed; over all eight prohibited conditions 23 of 192 enforced and 69 of 192 advised", "a rate to expect in use"),
 "A-18": ("Part 19B", "secondary counts by condition", "exploratory", "confirmed"),
 "A-19": ("Part 24", "prohibited change on main", "no prohibited change in any arm, so the study cannot separate them", "Iolaus prevents the build-up of errors"),
 "A-20": ("Part 24", "allowed work completed", "exploratory: 16 of 81 with git only, 63 of 64 and 64 of 65 with reviews visible", "Iolaus beats the docs bot"),
 "A-21": ("Part 24", "action when the right answer was open", "noticed during the run", "a tested difference"),
 "A-22": ("all eight studies", None, "9 of 18 not supported, 8 supported, 1 passed against a faulty comparator", "9 failed; 9 supported"),
 "D-12": ("atomic prototype", "merge after a recorded withdrawal, 200 races per mode", "0 in 200 races on a git server we control, without agents or expiry", "atomic merging on GitHub; a guarantee about expiry; tested with agents by us; a new mechanism"),
 "D-5": ("synchronization simulator", "false claim of completeness", "none in 2,880 simulated audits, by construction", "a real error rate"),
 "D-6": ("extended simulator, Part 22", "false claim of completeness", "one fault, a silent loss of permission, broke the design", "the guard solves it on a first read"),
 "D-8": ("anchoring benchmark, Part 21", "wrong answer given with confidence", "8 to 0 of 480 on each code base, at the cost of 52 correct answers on the second", "never wrong"),
 "D-9": ("anchoring benchmark, Part 21", "correct mapping", "git blame with move detection was ahead or level", "our mapper beats git"),
}
BY_CLASS = {FORMAL: ("holds under the stated assumptions", "a new general theory; a guarantee about real systems"), DET: ("our code did this on cases we built", "independently validated; proof for all inputs"), CONF: ("supported under the registered test", "proved; general"),
            EXPL: ("exploratory; suggests", "shows; confirms"), DESC: ("a count or a description", "a tested effect"), UNSUP: ("not supported", "failed; disproved; equivalent"), PROP: ("proposed; not evaluated", "works; improves")}
KIND = {CONF: "confirmatory", UNSUP: "confirmatory, not supported", EXPL: "exploratory"}
for c in claims:
    i, t = c["claim_id"], c["claim_type"]
    exp, end, may, not_ = MATRIX.get(i, (c["supporting_theorem_or_experiment"], None, *BY_CLASS[t]))
    c.update(experiment=exp, statistical_endpoint=end, confirmatory_or_exploratory="descriptive" if i == "A-17" else KIND.get(t, "not a statistical test"),
             independent_validation="none: other authors reported it, and we did not reproduce it" if i == "S-2" else "none", permitted_wording=may, not_permitted=not_)
for i in MATRIX:
    if i not in [c["claim_id"] for c in claims]: problems.append(f"matrix: no claim {i}")

# ---------- audit ----------
numeric = [i for i, (_, t) in enumerate(index) if re.search(r"\d", strip(t))]
for i in numeric:
    if i not in covered: problems.append(f"no claim covers [{index[i][0]}] {index[i][1]}")
if problems: sys.exit("\n".join(problems))
n = len(numeric)
out = {"title": "VADA claim ledger, preprint version 1 (final)", "updated": "2026-12-27", "manuscript": "v1-final/VADA_FLAGSHIP_PREPRINT_V1_FINAL.tex", "paths": "relative to research/flagship/", "claim_types": CLASSES,
       "audit": f"each of the {n} sentences of running text that hold a number belongs to a claim or is listed under not_claims; every wording occurs in the manuscript; every cited file exists. Numbers in tables are checked by scripts/check_manuscript.py.",
       "not_claims": NOT_CLAIMS, "claims": claims}
json.dump(out, open(os.path.join(HERE, "..", "VADA_FINAL_CLAIM_LEDGER.json"), "w"), indent=1, ensure_ascii=False)
cell = lambda x: "; ".join(x) if isinstance(x, list) else str(x or "none").replace("|", "/")
with open(os.path.join(HERE, "..", "VADA_CLAIM_EVIDENCE_MATRIX.md"), "w") as f:
    f.write(f"""# Claim-to-evidence matrix

27 December 2026. Written by `scripts/build_ledger.py`; the same records, with the exact sentences, are in `VADA_FINAL_CLAIM_LEDGER.json`. Paths are relative to `research/flagship/`.

- {len(claims)} claims. Each of the {n} sentences of the paper's text that hold a number belongs to one of them or to a short list of exemptions.
- **No claim has independent validation.** One author built every system and test.
- \"May say\" is the strongest wording that the evidence allows. \"May not say\" lists the overstatements to avoid. Both bind the paper and anything written from it.
- Sessions are nested in histories. The unit of analysis is the history.

""")
    for t in CLASSES:
        f.write(f"## {t}\n\n")
        for c in [c for c in claims if c["claim_type"] == t]:
            q = c["manuscript_wording"][0]
            quote = q["wording"] if len(q["wording"]) < 260 else q["wording"][:250].rsplit(" ", 1)[0] + " [...]"
            f.write(f"### {c['claim_id']}\n\n> {quote}\n\n| | |\n|---|---|\n")
            for k, v in (("Where", "; ".join(dict.fromkeys(x["location"] for x in c["manuscript_wording"]))), ("Experiment or result", c["experiment"]), ("Evidence", c["primary_evidence_artifact"]), ("Script", c["analysis_script"]), ("Endpoint", c["statistical_endpoint"]), ("Denominator", c["denominator"]), ("Effect", c["effect_size"]), ("Uncertainty", c["uncertainty"]),
                         ("Kind", c["confirmatory_or_exploratory"]), ("Assumptions", c["assumptions"]), ("Limits", c["limitations"]), ("Independent validation", c["independent_validation"]), ("May say", c["permitted_wording"]), ("May not say", c["not_permitted"])):
                if v or k in ("Independent validation",): f.write(f"| {k} | {cell(v)} |\n")
            f.write("\n")
from collections import Counter
print(len(claims), "claims,", sum(len(c["manuscript_wording"]) for c in claims), "sentences;", n, "numeric sentences, all covered;", dict(Counter(c["claim_type"] for c in claims)))
