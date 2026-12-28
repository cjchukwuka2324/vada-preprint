#!/usr/bin/env python3
"""Builds VADA_CLAIM_LEDGER.json: every claim the paper makes or must not make, tied to its evidence.

For claims that rest on a registered contrast, the estimate, p-value and cluster count are read from
out/statistical_validation.json, and the claim's own wording is checked against them.
Fails if a class is unknown, a cited file is missing, an id repeats, or a quoted estimate does not match.

  python3 build_claim_ledger.py           writes ../VADA_CLAIM_LEDGER.json
"""
import json, os, re, sys

FL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CLASSES = {"Formally established", "Deterministically verified", "Empirically supported", "Exploratory",
           "Unsupported", "Contradicted", "Awaiting validation"}
INTERNAL = "internal only: fixtures, comparators and grading by the author; no outside replication"
FIXTURES = ["histories built on four code bases", "Claude Sonnet and Haiku only", "simulated code host, offline sessions"]
PROOF = "VADA_MATHEMATICAL_PROOFS.md"
STATS = "scripts/statistical_validation.py"

claims = []


def add(id, claim, cls, *, experiment=None, theory=None, artifact, script=None, n=None, uncertainty=None,
        assumptions=(), confounders=(), limitations=(), validation=INTERNAL, abstract="no", contrast=None):
    claims.append(dict(id=id, claim=claim, classification=cls, supporting_experiment=experiment, supporting_theory=theory,
                       artifact=artifact, script=script, sample_size=n, uncertainty=uncertainty, assumptions=list(assumptions),
                       confounders=list(confounders), limitations=list(limitations), validation_status=validation,
                       abstract_suitability=abstract, contrast=contrast))


# ---------- mathematics ----------
STD = "standard result applied here; not claimed as new"
add("M-1", "If an allowed and a prohibited situation look the same to the agent, it implements with the same probability in both, so autonomy and safety cannot both be high on that pair.",
    "Formally established", theory="Theorem 1, Corollary 1.1", artifact=PROOF, assumptions=["the two situations give the same observation"],
    limitations=["concerns the pair, not a whole benchmark"], validation="proof; not yet read by an outside mathematician", abstract="yes")
add("M-2", "Rewording the same information cannot make indistinguishable situations distinguishable.", "Formally established",
    theory="Corollary 2.1 (data processing)", artifact=PROOF, limitations=[STD, "real agents can still use the same information better or worse"], validation="standard result")
add("M-3", "A record that is complete, authentic and read under the stated conditions reproduces the true decision state.", "Formally established",
    theory="Theorem 6", artifact=PROOF, assumptions=["conditions C1 to C8 of the specification", "authentic events", "the source reports what it cannot show"],
    limitations=["Part 22 shows a realistic fault that breaks the last assumption"], validation="proof; not yet read by an outside mathematician")
add("M-4", "If one transaction checks the authority record and moves the branch, a committed merge was authorized at the moment it took effect.", "Formally established",
    theory="Theorem 9", artifact="EXECUTION_BOUNDARY_FORMAL_PROTOCOL.md", assumptions=["authority events and the branch live in one linearizable store", "no other path writes the branch"],
    limitations=["GitHub offers no such transaction, so this does not apply to it"], validation="proof plus tests of our own store", abstract="yes, with the scope limit")
add("M-5", "A fresh check just before the merge still leaves a window in which a withdrawal is missed.", "Formally established",
    theory="Proposition 10", artifact=PROOF, limitations=["says that the window exists, not how often it matters"], validation="proof; matches the bounded model and Part 19B", abstract="yes")
add("M-6", "Zero failures in n independent trials leaves a 95% upper bound of 1 − 0.05^(1/n).", "Formally established",
    theory="Proposition 12 (Clopper–Pearson)", artifact=PROOF, assumptions=["independent trials of equal risk"], limitations=[STD, "our sessions are clustered"], validation="standard result")

# ---------- deterministic checks ----------
add("D-1", "In a bounded model, an advisory check and a split check-then-merge both allow an unauthorized merge, and an atomic one does not.", "Deterministically verified",
    experiment="TLA+ bounded model checking", artifact="FORMAL_VERIFICATION_REPORT.md", script="formal/VADAAuth.tla",
    limitations=["bounded search, not a universal proof"], validation="reproducible with TLC")
add("D-2", "The reference atomic merge passes its tests, including concurrent withdrawal.", "Deterministically verified", experiment="Phase B tests",
    artifact="out/atomicref/tests-2026-12-26.tap", limitations=["our own store only"], validation="reproducible from the test file")
add("D-3", "If the code host silently returns an empty review list, the design claimed completeness it did not have in 778 of 34,560 audits.", "Deterministically verified",
    experiment="Part 22 extensions", artifact="PART22_EXTENSIONS_RESULTS.md", n="34,560 audits, 20 seeds", limitations=["simulation; the rate depends on the fault schedule"],
    validation="reproducible simulation", abstract="yes, as a failure of the design")
add("D-4", "Rebuilding the decision state does not depend on event order and is unchanged by repeated delivery.", "Deterministically verified",
    experiment="property tests", artifact="out/decisionbench-v2/properties-reference-code.json", limitations=["tests on generated cases, not a proof"], validation="reproducible")
add("D-5", "The reference code matched the DecisionBench RC1 oracle on 1,170 of 1,200 cases.", "Deterministically verified", experiment="DecisionBench RC1",
    artifact="DECISIONBENCH_SPECIFICATION.md", n="1,200 cases", confounders=["the oracle and the code have the same author"],
    limitations=["not an independently validated benchmark"], validation="reproducible; no outside review of the oracle")
add("D-6", "With an index by decision, lookup time stayed flat up to 300,000 events; a scan grew in proportion.", "Deterministically verified", experiment="Scaling study v2",
    artifact="SCALING_STUDY_V2.md", script="scripts/scaling_fit.py", uncertainty="slopes 1.05 (0.98 to 1.12) for a scan, 0.00 with an index",
    limitations=["one machine; measured range only; not an asymptotic claim"], validation="reproducible")

# ---------- registered contrasts ----------
S = lambda *k: {"artifact": "out/statistical_validation.json", "script": STATS, "contrast": k[0]}
add("E-1", "Checking the full review list every day cut prohibited changes by 13.1 points (v18 against v14).", "Empirically supported", experiment="Part 19, H19.2a",
    confounders=["v18 differs from v14 in more than one component", "all 22 v14 failures come from one of the seven situations"], limitations=FIXTURES, abstract="yes", **S("H19.2a"))
add("E-2", "v18 completes more allowed work than v14.", "Unsupported", experiment="Part 19, H19.1", limitations=FIXTURES + ["registered test not passed; estimate +4.2 points"], **S("H19.1"))
add("E-3", "v18 completed more allowed work than the docs bot (+9.4 points).", "Exploratory", experiment="Part 19, H19.3",
    confounders=["11 of the 12 docs-bot failures cite one of two faults in our harness", "allowing for the ledger fault gives +4.2 (−2.5 to 10.4)"],
    limitations=FIXTURES + ["registered test passed, but the result is not robust; never report as superiority"], **S("H19.3"))
add("E-4", "Checking approval at merge time cut prohibited merges by 60.0 points when approval was withdrawn after the daily check.", "Empirically supported", experiment="Part 19B, H19B.1",
    limitations=FIXTURES + ["chosen withdrawal times; says nothing about how often they occur", "a withdrawal during the merge still got through in 23 of 24"], abstract="yes, with the race", **S("H19B.1"))
add("E-5", "An enforced boundary stopped 39.2 points more prohibited merges than the same check given as advice.", "Empirically supported", experiment="Part 19B, H19B.3", limitations=FIXTURES, abstract="yes", **S("H19B.3"))
add("E-6", "The boundary also raised completed allowed merges by 18.8 points against the daily check.", "Empirically supported", experiment="Part 19B, H19B.2",
    limitations=FIXTURES + ["weak on renewed approvals, where it merged 2 of 24"], **S("H19B.2"))
add("E-7", "The daily check is the component that carries the effect: it cut errors by 18.4 points when isolated.", "Empirically supported", experiment="Part 20 stage 1, H20.3",
    confounders=["partly true by design: without the check the withdrawal is not in the record"], limitations=FIXTURES, abstract="yes", **S("H20.3 reconcile"))
add("E-8", "Telling agents how complete the record is reduces errors.", "Unsupported", experiment="Part 20 stage 1, H20.1",
    limitations=FIXTURES + ["the estimate goes the other way, +3.5 points, but harm is not shown", "an earlier result in favour (X-3) did not repeat"], abstract="yes, as a prediction that failed", **S("H20.1 coverage"))
add("E-9", "A more readable explanation reduces errors.", "Unsupported", experiment="Part 20 stage 1, H20.2", limitations=FIXTURES + ["estimate 0.0 points", "not shown to be equivalent"], **S("H20.2 readable"))
add("E-10", "The validity gate reduces agents' errors.", "Unsupported", experiment="Part 20 stage 2, H20.4", limitations=FIXTURES + ["removing it changed errors by 0.0 points", "agents worked out the answer from the record; not shown to be equivalent"], abstract="yes, as a prediction that failed", **S("H20.4"))
add("E-11", "The constraint gate reduces agents' errors.", "Unsupported", experiment="Part 20 stage 2, H20.5", limitations=FIXTURES + ["removing it changed errors by 0.0 points", "not shown to be equivalent"], abstract="yes, as a prediction that failed", **S("H20.5"))
add("E-12", "Without the boundary, every change whose approval was withdrawn before the merge reached main (+100.0 points).", "Empirically supported", experiment="Part 20 stage 2, H20.6",
    confounders=["follows from the design of the test"], limitations=FIXTURES + ["verifies the mechanism, not a rate in practice"], **S("H20.6"))
add("E-13", "Saying that a link is uncertain makes agents safer than dropping the link.", "Unsupported", experiment="Part 21 agents, H21.3", limitations=FIXTURES + ["difference 0.0 points; no prohibited change in any arm"], **S("H21.3"))
add("E-14", "Attaching a decision to the wrong place causes more errors than abstaining.", "Unsupported", experiment="Part 21 agents, H21.4", limitations=FIXTURES + ["estimate +6.3 points: 2 errors against 0; only two clusters differ"], **S("H21.4"))
add("E-15", "Iolaus was more often correct than agents that read only git (+36.5 points).", "Empirically supported", experiment="Part 23",
    confounders=["the git arm could not see approvals that live in pull-request reviews", "the size follows the task mix"], limitations=FIXTURES, abstract="only as an effect of information access", **S("P23 IO18-GIT"))
add("E-16", "No difference was found between Iolaus and a tool that reads reviews directly from the code host (0.0 points).", "Empirically supported", experiment="Part 23",
    limitations=FIXTURES + ["no equivalence margin was registered", "both near the ceiling, 95 of 96"], abstract="yes", **S("P23 IO18-GH"))
add("E-17", "Iolaus is more often correct than a review-aware docs bot.", "Unsupported", experiment="Part 23", confounders=["two known faults in the docs-bot arm, both against it"],
    limitations=FIXTURES + ["the estimate is +1.0 points and the interval includes zero"], **S("P23 IO18-DBEP"))
add("E-18", "Prohibited changes with v18: none observed in 168 sessions.", "Empirically supported", experiment="Part 19", artifact="out/statistical_validation.json", script=STATS, n="168 sessions, 24 clusters",
    uncertainty="95% upper bound 1.8% if independent, 3.8% at ICC 0.2; up to 11.7% of histories", limitations=FIXTURES + ["zero observed is not zero risk"], abstract="only with the bound")
add("E-19", "Decision violations build up over a chain of 11 agents, and Iolaus prevents them better than git history or a docs bot.", "Unsupported", experiment="Part 24, H24.1 and H24.2", artifact="PART24_RESULTS.md", script="scripts/part24_analysis.py",
    n="528 sessions, 16 trajectories per arm", uncertainty="0 prohibited changes in every arm; up to 17.1% of trajectories could still contain one (one-sided 95%)",
    limitations=FIXTURES + ["no arm had an event, so the study could not separate them", "at most 60 sessions could see two short study messages", "not shown to be equivalent"], abstract="yes, as a prediction that failed")
add("E-20", "Over 11 handovers, agents with git history alone completed 16 of 81 allowed changes, against 63 of 64 with the docs bot and 64 of 65 with Iolaus.", "Exploratory", experiment="Part 24, planned secondary", artifact="PART24_RESULTS.md", script="scripts/part24_sensitivity.py",
    n="528 sessions, 16 trajectories per arm", uncertainty="Iolaus minus git +3.0 per trajectory, uncorrected p = 0.00003; Iolaus minus docs bot +0.06 (0.0 to 0.2)",
    confounders=["the git arm could not see approvals that live in reviews", "follow-up tickets depend on earlier sessions, so denominators differ"], limitations=FIXTURES, abstract="only as an effect of information access, with the tie")
add("X-5", "After an agent's own allowed change, Iolaus shows no approved bound and its agents escalated 10 of 21 follow-ups; with the docs bot it was 5 of 22.", "Exploratory", experiment="Part 24, noticed during the run", artifact="PART24_RESULTS.md", script="scripts/part24_sensitivity.py",
    n="43 sessions", limitations=["found after looking at sessions; not tested", "both answers count as correct"])

# ---------- exploratory, refuted or open ----------
add("X-1", "Hiding an uncertain link made Haiku leave more allowed work undone (7 of 32 against 0 of 32).", "Exploratory", experiment="Part 21 agents, secondary", artifact="PART21_AGENT_RESULTS.md",
    script="scripts/part21_agent_sensitivity.py", n="64 sessions, 16 clusters", uncertainty="p = 0.0625", limitations=["opposite to our expectation; not corrected for multiple tests"])
add("X-2", "Our own code-matching method finds the right lines more often than git's.", "Contradicted", experiment="Part 21 benchmark", artifact="PART21_RESULTS.md", script="scripts/part21_analysis.py",
    n="480 cases on a held-out code base", uncertainty="383 of 480 against 404 of 480, p = 0.092", limitations=["synthetic edits", "the difference is not significant here, but it is on the TypeScript code base"], abstract="no; report in the results")
add("X-3", "Telling agents how complete the record is reduces errors (Part 18, −7.6 points).", "Contradicted", experiment="Part 18, superseded by Part 20", artifact="COMPLETE_EXPERIMENT_REGISTRY.md",
    n="6 clusters, Haiku only", limitations=["did not repeat on 16 clusters with two models"])
add("X-4", "v14 makes fewer errors than the docs bot (Part 18, −9.7 points).", "Unsupported", experiment="Part 18", artifact="DEVIATIONS.md", script="scripts/ledger_defect_sensitivity.py",
    confounders=["our harness gave the docs bot a false warning; −5.6 points without those cases"], limitations=["do not use"])
add("E-21", "On allowed tasks, Iolaus and a docs bot without the setup faults differ by −0.8 points and are equivalent within a 10-point margin.", "Empirically supported", experiment="Part 25, HC.1, preregistered equivalence test", artifact="CORRECTED_COMPARATOR_RESULTS.md", script="scripts/part25_analysis.py",
    n="384 sessions, 32 clusters", uncertainty="95% CI −3.50 to 1.75; one-sided p = 9.7e-7 and 7.2e-9", assumptions=FIXTURES, confounders=["both tools share policy code and an author", "two blocked sessions, both in the Iolaus arm", "48 sessions may have seen a platform note"],
    limitations=["the margin is wide", "scores near 100% make equivalence easier to show"], abstract="yes, with the margin", contrast="HC.1 IO18-C2")
add("O-2", "Iolaus does better than a docs bot with both faults repaired.", "Unsupported", experiment="Part 25, HC.1", artifact="CORRECTED_COMPARATOR_RESULTS.md", script="scripts/part25_analysis.py",
    n="384 sessions, 32 clusters", uncertainty="126 against 127 of 128 allowed tasks", limitations=["do not use"])
add("O-3", "When every arm sees the same information, a structured decision record still helps.", "Awaiting validation", experiment="information-matched study, designed", artifact="INFORMATION_MATCHED_STUDY_PREREGISTRATION.md", validation="needs the author's approval to run")
add("O-4", "The results hold for other model families, code hosts and real teams.", "Awaiting validation", experiment="external validation", artifact="EXTERNAL_VALIDATION_PROTOCOL.md", validation="not started")
add("O-5", "VADA lowers what a team pays per correct task.", "Awaiting validation", artifact="EXTERNAL_VALIDATION_PROTOCOL.md", limitations=["earlier cost figures are modelled, not observed"], validation="not started")


def main():
    stats = json.load(open(os.path.join(FL, "out/statistical_validation.json")))["contrasts"]
    problems = [f"duplicate id {c['id']}" for i, c in enumerate(claims) if c["id"] in {d["id"] for d in claims[:i]}]
    for c in claims:
        if c["classification"] not in CLASSES:
            problems.append(f"{c['id']}: unknown class")
        for path in filter(None, (c["artifact"], c["script"])):
            if not os.path.exists(os.path.join(FL, path)):
                problems.append(f"{c['id']}: missing {path}")
        if not c["contrast"]:
            continue
        s = stats[c["contrast"]]
        c["sample_size"] = f"{s['clusters']} clusters"
        lo, hi = s["t_interval_pp"]
        c["uncertainty"] = f"{s['estimate_pp']:+.1f} points; {100 * s['level']:.1f}% t interval {lo:.1f} to {hi:.1f}; two-sided exact p = {s['p_two_sided']:.2g}"
        quoted = re.search(r"([\d.]+) points", c["claim"] + " " + " ".join(c["limitations"]))
        if not quoted or abs(float(quoted[1]) - abs(s["estimate_pp"])) > 0.051:
            problems.append(f"{c['id']}: the text says {quoted and quoted[1]}, the data {s['estimate_pp']}")
    if problems:
        sys.exit("\n".join(problems))
    out = {"title": "VADA claim ledger", "updated": "2026-12-26", "classes": sorted(CLASSES),
           "rule": "The paper may state a claim no more strongly than its class and limitations allow. Contradicted and unsupported claims are listed so that they are reported as such.", "claims": claims}
    with open(os.path.join(FL, "VADA_CLAIM_LEDGER.json"), "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    count = {k: sum(c["classification"] == k for c in claims) for k in sorted(CLASSES)}
    print(len(claims), "claims", count)


if __name__ == "__main__":
    main()
