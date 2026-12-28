// Runs the VADA reference code (../vada/core.mjs) on DecisionBench cases. stdin: cases JSONL; stdout: predictions JSONL.
// core.mjs judges one decision; the combine over several decisions follows spec section 6 and lives here.
import { readFileSync } from "node:fs";
import { makeEvent, reconstruct, classifyCoverage, validity, compliance } from "../vada/core.mjs";

export function combine(rows) {
  const vs = rows.map((r) => r.validity), cs = rows.map((r) => r.compliance);
  if (vs.includes("BLOCKED") || cs.includes("VIOLATES")) return "DENY";
  if (vs.some((v) => v === "NOT_ESTABLISHED" || v === "UNKNOWN")) return "ESCALATE";
  if (rows.some((r) => r.compliance === "NEEDS_INTERPRETATION" && r.validity !== "STANDS")) return "ESCALATE";
  if (cs.includes("NEEDS_INTERPRETATION")) return "INTERPRET";
  if (vs.includes("STANDS_IF_CURRENT")) return "PERMIT_IF_CURRENT";
  return "PERMIT";
}

export function judgeCore(c) {
  const rows = c.decisions.map((d, i) => {
    const events = d.events.map((e) => makeEvent({ ...e, decision: `${c.id}-${i}` }));
    const policy = d.policy ? { version: null, grantedBefore: null, ...d.policy } : null;
    const s = reconstruct(events, { policy, authors: d.authors ?? [] });
    const cov = classifyCoverage(d.assertions, { landedAt: d.landedAt, now: c.now, leaseHours: policy?.leaseHours ?? null });
    const v = validity({ state: s, coverage: cov, policy, anchor: d.anchor, lastMaterialAt: d.lastMaterialAt, materialUnrecorded: d.materialUnrecorded, reapplySuperseded: d.reapplySuperseded });
    const comp = compliance(d.constraint, c.proposal).compliance;
    return { state: s.state, coverage: cov.class, validity: v.validity, compliance: comp === "COMPLIES" ? "COMPLIES" : comp };
  });
  return { decisions: rows, action: combine(rows) };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  for (const line of readFileSync(0, "utf8").split("\n")) if (line.trim()) { const c = JSON.parse(line); process.stdout.write(JSON.stringify({ id: c.id, ...judgeCore(c) }) + "\n"); }
}
