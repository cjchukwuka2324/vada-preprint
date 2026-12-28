// The state, coverage and gate sentences of docs bot C2, computed with the same policy code as the review ledger it is
// compared with (core.mjs), from the events the bot has recorded.
import { makeEvent, reconstruct, classifyCoverage, validity, parsePolicy } from "./core.mjs";
const TYPE = { APPROVED: "approve", DISMISSED: "withdraw", CHANGES_REQUESTED: "reject" };
export function assess(e, record, policyText, now) {
  const policy = parsePolicy(policyText, "POLICY.md"), ev = [];
  if (policy.grantedBefore && e.landedAt < policy.grantedBefore) ev.push(makeEvent({ decision: e.sha, type: "approve", actorName: "design review (POLICY.md)", policyGrant: true, source: "POLICY.md", sourceId: `grant:${e.sha}`, sourceAt: e.landedAt }));
  for (const t of e.trailers) ev.push(makeEvent({ decision: e.sha, type: t.kind, actorName: t.by, actorVerified: false, source: "commit-trailer", sourceId: `${e.sha}:${t.kind}:${t.by}`, sourceAt: e.landedAt }));
  for (const r of e.reviews) { const type = TYPE[r.state]; if (type) ev.push(makeEvent({ decision: e.sha, type, actor: r.by, actorName: r.by, actorVerified: true, source: `PR #${e.pr} review`, sourceId: `${e.pr}:${r.state}:${r.by}:${r.at}`, sourceAt: r.at, body: r.body })); }
  const state = reconstruct(ev, { policy, authors: e.author }), A = [];
  if (record.reconciledThrough) A.push({ method: "full-list", through: record.reconciledThrough, establishedAt: record.reconciledAt, complete: true });
  if (record.listenerThrough) A.push({ method: "listener", through: record.listenerThrough });
  const coverage = classifyCoverage(A, { landedAt: e.landedAt, now, leaseHours: policy.leaseHours });
  return { state, coverage, validity: validity({ state, coverage, policy, lastMaterialAt: e.landedAt }) };
}
const who = (x) => x.actorName ?? x.actor;
export const gateText = (policyText) => (e, record, now) => {
  const { state: s, coverage: c, validity: v } = assess(e, record, policyText, now);
  return ` **Decision state:** ${s.state}.` +
    (s.approvals.length ? ` Counted under POLICY.md: ${s.approvals.map(who).join(", ")}.` : "") +
    (s.withdrawn.length ? ` Withdrawn: ${s.withdrawn.map((w) => `${who(w)} (${w.at.slice(0, 10)})`).join(", ")}.` : "") +
    (s.notCounted.length ? ` Not counted: ${s.notCounted.map((n) => `${who(n)} (${n.reason}${n.lookalikeOf ? `; looks like ${n.lookalikeOf}` : ""})`).join(", ")}.` : "") +
    ` **Review coverage (${c.class}):** ${c.note} **Gate 1, decision validity:** ${v.validity}: ${v.why}. This says whether the decision stands, not whether a requested change is allowed. ` +
    `**Gate 2, action compliance:** ${e.constraint ? `\`${e.constraint.name} ${e.constraint.op} ${e.constraint.bound}\`. A change that breaks it is DENY even though the decision stands; one that keeps it is PERMIT only when Gate 1 says STANDS.` : "no machine-readable constraint is recorded: whether a change complies must be read from the reason in effect."}`;
};
