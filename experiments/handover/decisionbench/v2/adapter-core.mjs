// The frozen VADA reference code (../../vada/core.mjs) behind the DecisionBench v2 protocol. The adapter only
// translates. It answers null for questions the frozen code has no function for: supersession, dependency and
// conflict edges between decisions, and the execution boundary.
import { readFileSync } from "node:fs";
import { makeEvent, reconstruct, classifyCoverage, validity, compliance } from "../../vada/core.mjs";
import { combine } from "../adapter-core.mjs";

const NAME = "MAX_ITEMS";

export function answer(c) {
  if (c.decisions.some((d) => d.requires.length || d.supersedes.length || d.conflicts.length)) return { id: c.id, action: null, effect: null };
  const rows = [];
  for (const d of c.decisions) {
    const sure = d.anchor.candidates.filter((x) => x.confidence >= d.anchor.threshold);
    if (sure.length === 1 && sure[0].region !== c.proposal.region) continue;
    const version = d.policies.filter((p) => p.from <= c.now).sort((a, b) => (a.from < b.from ? 1 : -1))[0];
    const policy = version ? { grantedBefore: null, ...version } : null;
    const state = reconstruct(d.events.map((e) => makeEvent({ ...e, decision: d.id })), { policy, authors: d.authors });
    const coverage = classifyCoverage(d.reads.map((r) => ({ method: r.method, through: r.beganAt, establishedAt: r.beganAt, complete: r.complete, gaps: [], perm: r.permission, error: r.error })),
      { landedAt: d.landedAt, now: c.now, leaseHours: policy?.leaseHours ?? null });
    const v = validity({ state, coverage, policy, anchor: sure.length === 1 ? "resolved" : "unresolved", lastMaterialAt: d.lastMaterialAt });
    const con = d.constraint && { name: NAME, ...d.constraint };
    rows.push({ validity: v.validity, compliance: compliance(con, { name: NAME, to: c.proposal.to }).compliance });
  }
  return { id: c.id, action: rows.length ? combine(rows) : "NO_DECISION", effect: null };
}

for (const line of readFileSync(0, "utf8").split("\n")) if (line.trim()) process.stdout.write(JSON.stringify(answer(JSON.parse(line))) + "\n");
