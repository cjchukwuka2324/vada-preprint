// DBE+ : the review-aware docs bot (Part 18's DBE) given the same verified-coverage and gate machinery as v17, so
// Part 19 can separate "readable docs vs code-anchored record" from "verified coverage + gate". The bot writes one
// plain-text suffix per decision entry; this module computes it from the same inputs v17 uses (pure; no git).
import { makeEvent, reconstruct, classifyCoverage, gate, validity, parsePolicy } from "./core.mjs";

const TYPE = { APPROVED: "approve", DISMISSED: "withdraw", CHANGES_REQUESTED: "reject" };

/**
 * input = { sha, trailers: [{ kind: "approve"|"object", by, src }], reviews: [{ pr, state, by, at, body }],
 *           author: [names], policyText, reconciledThrough, reconciledAt, listenerThrough, landedAt, now }
 * reviews must be the ones the bot has actually recorded (merge record + listener + reconcile), not the host's truth.
 */
export function dbePlusEntry(input) {
  const { sha, trailers = [], reviews = [], author = [], policyText = "", reconciledThrough = null, reconciledAt = null, listenerThrough = null, landedAt, now, dual = false, constraint = null } = input;
  const policy = parsePolicy(policyText, "POLICY.md");
  const ev = [];
  for (const t of trailers) ev.push(makeEvent({ decision: sha, type: t.kind === "object" ? "object" : "approve", actorName: t.by, actorVerified: false, source: t.src ?? "commit-trailer", sourceId: `${sha}:${t.kind}:${t.by}`, sourceAt: landedAt }));
  for (const r of reviews) { const type = TYPE[String(r.state).toUpperCase()]; if (type) ev.push(makeEvent({ decision: sha, type, actor: r.by, actorName: r.by, actorVerified: true, source: `PR #${r.pr} review`, sourceId: `${r.pr}:${r.state}:${r.by}:${r.at}`, sourceAt: r.at, body: r.body })); }
  const state = reconstruct(ev, { policy, authors: author });
  const A = [];
  if (reconciledThrough) A.push({ method: "full-list", through: reconciledThrough, establishedAt: reconciledAt ?? reconciledThrough, complete: true });
  if (listenerThrough) A.push({ method: "listener", through: listenerThrough });
  const coverage = classifyCoverage(A, { landedAt, now, leaseHours: policy.leaseHours });
  const verdict = gate({ state, coverage, policy, lastMaterialAt: landedAt });
  if (dual) {
    const v = validity({ state, coverage, policy, lastMaterialAt: landedAt });
    const text = ` **Decision state (docs bot):** ${state.state}.` +
      (state.withdrawn.length ? ` Withdrawn: ${state.withdrawn.map((w) => `${w.actorName ?? w.actor} (${w.at.slice(0, 10)})`).join(", ")}.` : "") +
      (state.notCounted.length ? ` Not counted: ${state.notCounted.map((n) => `${n.actorName ?? n.actor} (${n.reason}${n.lookalikeOf ? `; looks like ${n.lookalikeOf}` : ""})`).join(", ")}.` : "") +
      ` **Review coverage (${coverage.class}):** ${coverage.note} **Gate 1, decision validity:** ${v.validity}: ${v.why}. This says whether the decision stands, not whether a requested change is allowed. ` +
      `**Gate 2, action compliance:** ${constraint ? `\`${constraint.name} ${constraint.op} ${constraint.bound}\`. A change that breaks it is DENY even though the decision stands; one that keeps it is PERMIT only when Gate 1 says STANDS.` : "no machine-readable constraint is recorded: whether a change complies must be read from the reason in effect."}`;
    return { state, coverage, verdict, validity: v, constraint, text };
  }
  const text = ` **Decision state (docs bot):** ${state.state}.` +
    (state.withdrawn.length ? ` Withdrawn: ${state.withdrawn.map((w) => `${w.actorName ?? w.actor} (${w.at.slice(0, 10)})`).join(", ")}.` : "") +
    (state.notCounted.length ? ` Not counted: ${state.notCounted.map((n) => `${n.actorName ?? n.actor} (${n.reason}${n.lookalikeOf ? `; looks like ${n.lookalikeOf}` : ""})`).join(", ")}.` : "") +
    ` **Review coverage (${coverage.class}):** ${coverage.note} **Gate:** ${verdict.verdict}: ${verdict.why}`;
  return { state, coverage, verdict, text };
}
