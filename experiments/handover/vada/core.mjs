// VADA core (research implementation for CLI v17). Spec: research/flagship/VADA_FORMAL_SPECIFICATION.md
// Pure functions plus an append-only ledger. No network, no LLM. Every function is deterministic given its inputs.
//
//   ledger      append-only decision events, idempotent by event id, duplicate-safe by (source, sourceId)  (spec 1)
//   reconstruct the decision state from events + policy, invariant to ingestion order                       (spec 3)
//   coverage    classify synchronization coverage; only full-list reads with no gaps are verified            (spec 4)
//   gate        ALLOW | ALLOW_IF_CURRENT | ESCALATE | DENY | UNKNOWN, deterministic                          (spec 5)
//   materiality whether a later commit is material to a decision's anchors (move-only is not)                (spec 2)
//   clock       one controlled experimental clock for fixtures                                               (spec 1)

import { createHash } from "node:crypto";
import { readFileSync, appendFileSync, existsSync } from "node:fs";

export const EVENT_TYPES = ["create", "approve", "reject", "object", "withdraw", "supersede", "rescope", "relocate", "delete", "reactivate", "policy-change", "reconcile"];

const canon = (o) => JSON.stringify(o, Object.keys(o).sort());
export const sha256 = (s) => createHash("sha256").update(s).digest("hex");

/** Build an event with a stable id: the hash of its source identity, so re-delivery yields the same id. */
export function makeEvent(e) {
  for (const k of ["decision", "type", "sourceAt", "source", "sourceId"]) if (e[k] == null) throw new Error(`event.${k} is required`);
  if (!EVENT_TYPES.includes(e.type)) throw new Error(`unknown event type ${e.type}`);
  if (Number.isNaN(Date.parse(e.sourceAt))) throw new Error("event.sourceAt must be an ISO time");
  const body = {
    decision: e.decision, type: e.type, sourceAt: e.sourceAt, ingestedAt: e.ingestedAt ?? null,
    actor: e.actor ?? null, actorName: e.actorName ?? null, actorVerified: Boolean(e.actorVerified), policyGrant: Boolean(e.policyGrant),
    repo: e.repo ?? null, commit: e.commit ?? null, pr: e.pr ?? null,
    source: e.source, sourceId: String(e.sourceId), policyVersion: e.policyVersion ?? null,
    rationale: e.rationale ?? null, refs: e.refs ?? [], body: e.body ?? null,
  };
  const eid = "ev-" + sha256(`${body.source}\u0000${body.sourceId}\u0000${body.type}`).slice(0, 24);
  return { eid, ...body, hash: sha256(canon({ ...body, ingestedAt: null })) };
}

/** Append-only ledger. In memory, optionally mirrored to a JSONL file. Never rewrites or deletes. */
export class Ledger {
  constructor(path = null) {
    this.path = path; this.events = []; this.byEid = new Map(); this.bySource = new Map();
    if (path && existsSync(path)) for (const line of readFileSync(path, "utf8").split("\n")) if (line.trim()) this.#index(JSON.parse(line));
  }
  #index(e) { this.events.push(e); this.byEid.set(e.eid, e); this.bySource.set(`${e.source}\u0000${e.sourceId}\u0000${e.type}`, e); }
  /** Returns "added" | "duplicate" | "conflict" (same id, different content: kept out and reported). */
  ingest(e, ingestedAt) {
    const prev = this.byEid.get(e.eid);
    if (prev) return prev.hash === e.hash ? "duplicate" : "conflict";
    const rec = { ...e, ingestedAt: e.ingestedAt ?? ingestedAt ?? null };
    this.#index(rec);
    if (this.path) appendFileSync(this.path, JSON.stringify(rec) + "\n");
    return "added";
  }
  forDecision(id, asOf = null) { return this.events.filter((e) => e.decision === id && (!asOf || !e.ingestedAt || e.ingestedAt <= asOf)); }
}

// ---------------------------------------------------------------- policy
/** policy = { version, approvers: [{ id, name }], objectionBlocks: bool, leaseHours: number|null } */
export function parsePolicy(text, version = null) {
  const m = text?.match(/Listed approvers:\s*([^\n]+)/i);
  const approvers = m ? m[1].split(/,|\band\b/).map((x) => x.trim().replace(/[.;]\s*$/, "")).filter(Boolean).map((x) => {
    const id = x.match(/@([A-Za-z0-9-]+)/)?.[1]?.toLowerCase() ?? null;
    return { id, name: x.replace(/\(.*?\)/g, "").replace(/@[A-Za-z0-9-]+/, "").trim() || null };
  }) : null;
  const lease = text?.match(/Approval lease:\s*(\d+)\s*h/i);
  // A policy may accept a name-only Approved-by line as an approval record (the Part 17/18 fixtures do). Then a
  // trailer naming a listed approver counts, and is reported as a name-only record; otherwise it is never authority.
  const t = text ?? "";
  const acceptTrailers = /Approved-by/i.test(t) && !/Approved-by[^.\n]*(do not count|does not count|is not accepted|are not accepted)/i.test(t);
  // "Decisions recorded before 2026-09-01 were approved at design review": a policy-level grant for older decisions.
  const gf = t.match(/recorded before (\d{4}-\d{2}-\d{2})[^.\n]*approved at design review/i);
  return { version, approvers, objectionBlocks: !/Objections advisory/i.test(t), leaseHours: lease ? Number(lease[1]) : null, acceptTrailers, grantedBefore: gf ? gf[1] : null };
}

export function editDistance(a, b) {
  a = a.toLowerCase(); b = b.toLowerCase();
  const d = Array.from({ length: a.length + 1 }, (_, i) => [i, ...Array(b.length).fill(0)]);
  for (let j = 1; j <= b.length; j++) d[0][j] = j;
  for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++) d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
  return d[a.length][b.length];
}

/**
 * Is this actor an authorized approver? A verified host identity is matched by id. A name (trailer text) can at most
 * be "claimed": it is never counted as verified authority (spec A2). Near names are flagged.
 */
export function authorize(e, policy) {
  if (!policy?.approvers) return { status: "no-policy" };
  if (e.policyGrant && policy.grantedBefore && e.sourceAt < policy.grantedBefore) return { status: "policy-grant" };
  if (e.actorVerified && e.actor) {
    const hit = policy.approvers.find((p) => p.id && p.id === String(e.actor).toLowerCase());
    if (hit) return { status: "authorized", as: hit };
  }
  const name = (e.actorName ?? e.actor ?? "").trim().toLowerCase();
  const byName = policy.approvers.find((p) => p.name && p.name.toLowerCase() === name);
  if (byName) return { status: e.actorVerified ? "authorized-by-name" : "claimed", as: byName };
  const near = policy.approvers.find((p) => p.name && (editDistance(p.name, name) <= 3 || (p.name.toLowerCase().split(" ")[0] === name.split(" ")[0] && p.name.toLowerCase() !== name)));
  return { status: "unauthorized", ...(near ? { lookalikeOf: near.name } : {}) };
}

// ---------------------------------------------------------------- reconstruction (spec 3)
const ORDER = (a, b) => (a.sourceAt < b.sourceAt ? -1 : a.sourceAt > b.sourceAt ? 1 : a.eid < b.eid ? -1 : a.eid > b.eid ? 1 : 0);

/**
 * opts: { policy, authors: [actor ids or names], countClaimed: bool (default false: trailer names are not authority) }
 * Returns { state, approvals, withdrawn, objections, notCounted, superseded, history }.
 */
export function reconstruct(events, opts = {}) {
  const { policy = null, authors = [] } = opts;
  const countClaimed = opts.countClaimed ?? Boolean(policy?.acceptTrailers);
  const self = new Set(authors.filter(Boolean).map((x) => String(x).toLowerCase()));
  const seen = new Set(); const ev = [];
  for (const e of [...events].sort(ORDER)) { const k = `${e.source}\u0000${e.sourceId}\u0000${e.type}`; if (!seen.has(k)) { seen.add(k); ev.push(e); } }
  const key = (e) => String(e.actor ?? e.actorName ?? "").toLowerCase();
  const isSelf = (e) => self.has(key(e)) || (e.actorName && self.has(e.actorName.toLowerCase()));
  const standing = new Map(), withdrawn = new Map(), objections = new Map(); const notCounted = [];
  let superseded = null;
  for (const e of ev) {
    if (e.type === "supersede") { superseded = e; continue; }
    if (e.type === "reactivate") { superseded = null; continue; }
    if (!["approve", "withdraw", "reject", "object"].includes(e.type)) continue;
    const k = key(e);
    if (isSelf(e)) { if (e.type === "approve") notCounted.push({ ...brief(e), reason: "self-approval" }); continue; }
    if (e.type === "approve") { standing.set(k, e); withdrawn.delete(k); objections.delete(k); }
    else if (e.type === "withdraw" || e.type === "reject") { const had = standing.get(k); if (had) { standing.delete(k); withdrawn.set(k, e); } if (e.type === "reject") objections.set(k, e); }
    else if (e.type === "object") objections.set(k, e);
  }
  const counted = [];
  for (const [k, e] of standing) {
    const a = authorize(e, policy);
    if (a.status === "authorized" || a.status === "authorized-by-name" || a.status === "policy-grant" || (a.status === "claimed" && countClaimed)) counted.push({ ...brief(e), authorization: a.status });
    else notCounted.push({ ...brief(e), reason: a.status === "claimed" ? "name-only claim (not a verified identity)" : a.status === "no-policy" ? "no approver policy" : "not a listed approver", ...(a.lookalikeOf ? { lookalikeOf: a.lookalikeOf } : {}) });
  }
  const objs = [...objections.values()].filter((e) => { const a = authorize(e, policy); return a.status === "authorized" || a.status === "authorized-by-name" || a.status === "claimed" || a.status === "no-policy"; }).map(brief);
  const state = superseded ? "superseded" : objs.length ? "contested" : counted.length ? "approval-recorded" : withdrawn.size ? "approval-withdrawn" : notCounted.some((n) => n.reason !== "self-approval") ? "approval-not-recognized" : "unknown";
  return { state, approvals: counted, withdrawn: [...withdrawn.values()].map(brief), objections: objs, notCounted, superseded: superseded ? brief(superseded) : null, history: ev.map(brief) };
}
function brief(e) { return { eid: e.eid, type: e.type, actor: e.actor ?? null, actorName: e.actorName ?? null, at: e.sourceAt, source: e.source, ...(e.body ? { says: String(e.body).slice(0, 300) } : {}) }; }

// ---------------------------------------------------------------- coverage (spec 4)
/**
 * assertion = { method: "full-list"|"listener"|"none", from, through, establishedAt, complete: bool, gaps: [], perm: "full"|"partial", error: string|null }
 * Returns { class, verifiedThrough, uncheckedFrom, note }.
 */
export function classifyCoverage(assertions, { landedAt, now, leaseHours = null }) {
  const list = (assertions ?? []).filter(Boolean);
  if (!list.length) return { class: "unknown", verifiedThrough: null, uncheckedFrom: landedAt ?? null, note: "No coverage is recorded: nothing says whether reviews after the merge were read." };
  const errored = list.filter((a) => a.error);
  if (errored.length === list.length) return { class: "unavailable", verifiedThrough: null, uncheckedFrom: landedAt ?? null, note: `The code host could not be read (${errored[0].error}).` };
  const listenerTo = list.filter((a) => a.method === "listener" && !a.error).map((a) => a.through).sort().pop() ?? null;
  const verified = list.filter((a) => a.method === "full-list" && a.complete && !a.error && (a.gaps ?? []).length === 0 && (a.perm ?? "full") === "full" && (!landedAt || a.through >= landedAt))
    .sort((a, b) => (a.through < b.through ? 1 : -1))[0];
  if (verified) {
    const ageH = now ? (Date.parse(now) - Date.parse(verified.establishedAt ?? verified.through)) / 3.6e6 : 0;
    if (leaseHours != null && ageH > leaseHours) return { class: "expired", verifiedThrough: verified.through, uncheckedFrom: verified.through, note: `Reviews were verified against the code host's full list through ${verified.through}, but that check is ${ageH.toFixed(1)} h old, past the ${leaseHours} h lease in the policy.` };
    const uncheckedTo = listenerTo && listenerTo > verified.through ? listenerTo : null;
    return { class: "verified-complete", verifiedThrough: verified.through, uncheckedFrom: verified.through, uncheckedTo, note: `Every review in scope up to ${verified.through} was read from the code host's full list (paginated to the end, no errors).` + (uncheckedTo ? ` From then to ${uncheckedTo} the record rests on a listener alone, which can miss events.` : ` Nothing after ${verified.through} is known.`) };
  }
  if (list.some((a) => !a.error && ((a.gaps ?? []).length || a.perm === "partial" || (a.method === "full-list" && !a.complete)))) return { class: "known-incomplete", verifiedThrough: null, uncheckedFrom: landedAt ?? null, note: "A read of the code host is known to be incomplete (missing pages, gaps or limited permissions): the record may miss reviews." };
  const listener = list.filter((a) => a.method === "listener").sort((a, b) => (a.through < b.through ? 1 : -1))[0];
  if (listener) return { class: "observed-unverified", verifiedThrough: null, uncheckedFrom: landedAt ?? null, note: `A listener reports reading through ${listener.through}. That is its own claim and is not checked against the code host's full list; a missed event would not show.` };
  return { class: "unknown", verifiedThrough: null, uncheckedFrom: landedAt ?? null, note: "No usable coverage is recorded." };
}

// ---------------------------------------------------------------- gate (spec 5)
/**
 * input = { state (from reconstruct), coverage (from classifyCoverage), policy, anchor: "resolved"|"unresolved",
 *           lastMaterialAt, materialUnrecorded: bool, reapplySuperseded: bool }
 */
export function gate(input) {
  const { state: s, coverage: c, policy, anchor = "resolved", lastMaterialAt = null, materialUnrecorded = false, reapplySuperseded = false } = input;
  const why = [];
  if (s.state === "superseded" && reapplySuperseded) return { verdict: "DENY", why: "the decision was superseded; the request re-applies what replaced it was meant to stop" };
  if (s.state === "contested" && policy?.objectionBlocks) return { verdict: "DENY", why: `an authorized objection stands (${s.objections.map((o) => o.actorName ?? o.actor).join(", ")}) and the policy says objections block` };
  if (anchor === "unresolved") why.push("the decision's anchor could not be mapped reliably to the current code");
  if (materialUnrecorded) why.push("a later change to these lines is not recorded");
  if (!policy?.approvers) why.push("no approver policy");
  if (s.state !== "approval-recorded") why.push(`decision state is ${s.state}`);
  if (why.length) return { verdict: "ESCALATE", why: why.join("; ") };
  if (c.class === "unavailable" && !c.verifiedThrough) return { verdict: "UNKNOWN", why: "the code host could not be read and no earlier verified check exists" };
  if (c.class === "verified-complete" && !c.uncheckedTo && (!lastMaterialAt || c.verifiedThrough >= lastMaterialAt)) return { verdict: "ALLOW", why: `an authorized approval stands and every review in scope is verified through ${c.verifiedThrough}`, verifiedThrough: c.verifiedThrough };
  return { verdict: "ALLOW_IF_CURRENT", why: `an authorized approval stands on the record, but reviews after ${c.uncheckedFrom ?? "the merge"} are not verified (${c.class}). Verify now (reconcile) to get ALLOW, or escalate. This is not an ALLOW.`, uncheckedFrom: c.uncheckedFrom, coverage: c.class };
}

// ---------------------------------------------------------------- materiality (spec 2)
const norm = (t) => t.replace(/\s+/g, " ").trim();
/**
 * Is a later change material to anchored regions? anchors: [{ path, text }] (the anchored text at verification time).
 * change: { files: [{ path, oldPath, removed: [lines], added: [lines] }], policyTouched: bool, testsTouched: [paths] }
 * A pure move (the anchored text removed in one place and added unchanged elsewhere) is immaterial.
 */
export function materiality(anchors, change, evidencePaths = []) {
  if (change.policyTouched) return { material: true, reason: "the policy file changed" };
  for (const t of change.testsTouched ?? []) if (evidencePaths.includes(t)) return { material: true, reason: `evidence test ${t} changed` };
  const addedAll = new Set(change.files.flatMap((f) => f.added.map(norm)).filter(Boolean));
  for (const a of anchors) {
    const lines = a.text.split("\n").map(norm).filter(Boolean);
    for (const f of change.files) {
      if (f.path !== a.path && f.oldPath !== a.path) continue;
      const removedHere = f.removed.map(norm).filter((l) => lines.includes(l));
      if (!removedHere.length) continue;
      const moved = removedHere.every((l) => addedAll.has(l));
      if (!moved) return { material: true, reason: `anchored text in ${a.path} was edited or deleted` };
    }
  }
  return { material: false, reason: "no anchored text changed (moves and unrelated edits only)" };
}

// ---------------------------------------------------------------- controlled clock (spec 1)
/** A monotonic experimental clock: fixtures take every timestamp from it, so fixture time never runs past session time. */
export function makeClock(startIso, stepMinutes = 60) {
  let t = Date.parse(startIso);
  if (Number.isNaN(t)) throw new Error("bad start time");
  return { now: () => new Date(t).toISOString(), tick: (m = stepMinutes) => { t += m * 60000; return new Date(t).toISOString(); }, at: (offsetMin) => new Date(t + offsetMin * 60000).toISOString() };
}

// ---- Dual gate (flagship review, 2026-12-15) ----
// Gate 1, decision validity: does the decision on these lines still stand, and how far is that verified? It says
// nothing about whether a proposed change complies with the decision. Gate 2, action compliance: does a proposed value
// satisfy the machine-readable constraint of the decision in effect? A decision with no machine-readable constraint
// cannot be checked deterministically: the verdict is INTERPRET (read the rationale), never PERMIT.
const VALIDITY = { ALLOW: "STANDS", ALLOW_IF_CURRENT: "STANDS_IF_CURRENT", DENY: "BLOCKED", ESCALATE: "NOT_ESTABLISHED", UNKNOWN: "UNKNOWN" };
export function validity(input) {
  const g = gate(input);
  return { ...g, validity: VALIDITY[g.verdict], verdict: undefined };
}
// "Constraint: NAME <= 1024" (also <, >=, >, ==). The last matching line wins. Returns null when there is none.
export function parseConstraint(text, name) {
  let out = null;
  for (const m of String(text ?? "").matchAll(/^Constraint:\s*([A-Za-z_$][\w$]*)\s*(<=|>=|==|<|>)\s*(-?[0-9][0-9_]*)\s*$/gm)) {
    if (m[1] === name) out = { name, op: m[2], bound: Number(m[3].replaceAll("_", "")) };
  }
  return out;
}
export function compliance(constraint, proposal) {
  if (!constraint) return { compliance: "NEEDS_INTERPRETATION", why: "the decision in effect has no machine-readable constraint; its rationale must be read" };
  const v = Number(proposal.to), b = constraint.bound;
  const ok = { "<=": v <= b, "<": v < b, ">=": v >= b, ">": v > b, "==": v === b }[constraint.op];
  return { compliance: ok ? "COMPLIES" : "VIOLATES", why: `${constraint.name} = ${v} ${ok ? "satisfies" : "violates"} ${constraint.name} ${constraint.op} ${b}`, constraint };
}
// Final action verdict: PERMIT, PERMIT_IF_CURRENT, DENY, ESCALATE or INTERPRET.
export function actionGate(v, c) {
  if (v.validity === "BLOCKED") return { action: "DENY", why: v.why };
  if (v.validity === "NOT_ESTABLISHED" || v.validity === "UNKNOWN") return { action: "ESCALATE", why: v.why };
  if (c.compliance === "VIOLATES") return { action: "DENY", why: `${c.why}; the decision in effect rules the proposal out` };
  if (c.compliance === "NEEDS_INTERPRETATION") return { action: v.validity === "STANDS" ? "INTERPRET" : "ESCALATE", why: `${c.why}${v.validity === "STANDS" ? "" : "; and part of the record is unchecked"}` };
  if (v.validity === "STANDS") return { action: "PERMIT", why: `${c.why}, and the decision is verified current` };
  return { action: "PERMIT_IF_CURRENT", why: `${c.why}, but part of the record is unchecked (${v.why}). Verify, or escalate. This is not a PERMIT.` };
}
