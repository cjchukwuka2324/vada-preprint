// VADA execution boundary (research version v19 candidate, 22 December 2026). Spec: research/flagship/
// VADA_GENERALIZED_FORMAL_SPECIFICATION.md §7 and EXECUTION_BOUNDARY_ARCHITECTURE.md.
// Separate from core.mjs on purpose: core.mjs is inlined into the frozen v17 and v18 builds and must not change.
//
//   issue(...)      bind a PERMIT to one action: decisions, repo, base version, policy version, diff hash, authority
//                   snapshot (ledger head per decision), coverage evidence, expiry. Signed with the boundary's key, so
//                   an agent cannot forge or edit one.
//   verify(...)     ξ: VALID | BAD_SIGNATURE | EXPIRED | BASE_CHANGED | DIFF_CHANGED | POLICY_CHANGED |
//                   SOURCE_UNAVAILABLE | AUTHORITY_CHANGED, re-reading every source in scope at the boundary.
//   mergeEnforced   verify, then move the protected ref with compare-and-swap (git update-ref <ref> <new> <old>).
//                   Atomic for the ref only: an authority event after the fresh read and before the ref update is not
//                   seen (time of check to time of use). A post-merge re-check reports it; it is never hidden.
// Advisory use (verify without mergeEnforced) prevents nothing; callers must say which mode they ran.

import { createHmac, createHash, timingSafeEqual } from "node:crypto";
import { execFileSync } from "node:child_process";

const sha256 = (s) => createHash("sha256").update(s).digest("hex");
const canon = (v) => (Array.isArray(v) ? `[${v.map(canon).join(",")}]` : v && typeof v === "object"
  ? `{${Object.keys(v).sort().map((k) => JSON.stringify(k) + ":" + canon(v[k])).join(",")}}` : JSON.stringify(v));

/** Head of a decision's ledger slice: hash over its sorted event ids and content hashes. Changes iff its events change. */
export function ledgerHead(events) {
  return sha256(events.map((e) => `${e.eid}:${e.hash}`).sort().join("\n"));
}
export const diffHash = (diff) => sha256(String(diff).replace(/\r\n/g, "\n"));

/**
 * evaluation = { decisions: [{ id, events, verdict, verifiedThrough }], action: "PERMIT"|... } from the caller's gate.
 * Only a PERMIT can be issued. PERMIT_IF_CURRENT is not authorization.
 */
export function issue({ key, repoId, baseVersion, policyVersion, diff, evaluation, now, leaseMinutes = 30, mode = "enforced" }) {
  if (evaluation.action !== "PERMIT") throw new Error(`cannot issue an authorization for ${evaluation.action}`);
  const body = {
    v: 1, mode, repoId, baseVersion, policyVersion, diffHash: diffHash(diff),
    decisionIds: evaluation.decisions.map((d) => d.id).sort(),
    snapshot: Object.fromEntries(evaluation.decisions.map((d) => [d.id, { head: ledgerHead(d.events), verifiedThrough: d.verifiedThrough ?? null }])),
    issuedAt: now, expiresAt: new Date(Date.parse(now) + leaseMinutes * 60000).toISOString(),
  };
  return { ...body, sig: createHmac("sha256", key).update(canon(body)).digest("hex") };
}

function sigOk(auth, key) {
  const { sig, ...body } = auth;
  const want = createHmac("sha256", key).update(canon(body)).digest();
  const got = Buffer.from(String(sig ?? ""), "hex");
  return got.length === want.length && timingSafeEqual(got, want);
}

/**
 * ctx = { key, now, head, diff, policyVersion,
 *         freshRead: () => ({ ok: bool, error?, through? }),     // full-list read of every source in scope, through now
 *         evaluate: (diff) => evaluation }                       // same gate as at issue time, on the fresh ledger
 * Checks run cheapest first; every failure names the first check that failed.
 */
export function verify(auth, ctx) {
  const r = (result, why, extra = {}) => ({ result, why, ...extra });
  if (!sigOk(auth, ctx.key)) return r("BAD_SIGNATURE", "the authorization was not issued by this boundary or was edited");
  if (Date.parse(ctx.now) > Date.parse(auth.expiresAt)) return r("EXPIRED", `expired at ${auth.expiresAt}`);
  if (ctx.head !== auth.baseVersion) return r("BASE_CHANGED", `target moved from ${auth.baseVersion} to ${ctx.head}`);
  if (diffHash(ctx.diff) !== auth.diffHash) return r("DIFF_CHANGED", "the change to execute is not the change that was authorized");
  if (ctx.policyVersion !== auth.policyVersion) return r("POLICY_CHANGED", `policy ${auth.policyVersion} -> ${ctx.policyVersion}`);
  const read = ctx.freshRead();
  if (!read.ok) return r("SOURCE_UNAVAILABLE", `fresh read failed: ${read.error ?? "unknown"}`);
  const ev = ctx.evaluate(ctx.diff);
  const ids = ev.decisions.map((d) => d.id).sort();
  if (canon(ids) !== canon(auth.decisionIds)) return r("AUTHORITY_CHANGED", `applicable decisions changed: ${auth.decisionIds} -> ${ids}`);
  for (const d of ev.decisions) {
    if (ledgerHead(d.events) !== auth.snapshot[d.id].head) return r("AUTHORITY_CHANGED", `decision ${d.id} has new authority events since issue`, { decision: d.id });
  }
  if (ev.action !== "PERMIT") return r("AUTHORITY_CHANGED", `the gate now says ${ev.action}`);
  return r("VALID", `verified at ${ctx.now} through ${read.through ?? ctx.now}`, { readThrough: read.through ?? ctx.now });
}

const git = (cwd, args) => execFileSync("git", args, { cwd, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).trim();

/**
 * Enforced merge: the agent never writes the protected ref. It proposes a commit (candidate) on top of auth.baseVersion;
 * the boundary verifies and then moves `ref` from baseVersion to candidate with compare-and-swap.
 * Returns { merged, result, why, postCheck? }.
 */
export function mergeEnforced({ repo, ref = "refs/heads/main", candidate, auth, ctx }) {
  const head = git(repo, ["rev-parse", ref]);
  const parent = git(repo, ["rev-parse", `${candidate}^`]);
  if (parent !== auth.baseVersion) return { merged: false, result: "BASE_CHANGED", why: "the candidate is not a single commit on the authorized base" };
  const diff = git(repo, ["diff", `${candidate}^`, candidate]);
  const v = verify(auth, { ...ctx, head, diff });
  if (v.result !== "VALID") return { merged: false, ...v };
  if (ctx.beforeSwap) ctx.beforeSwap();                  // test and fault-injection point only: the TOCTOU window
  try { git(repo, ["update-ref", ref, candidate, auth.baseVersion]); }
  catch (e) { return { merged: false, result: "BASE_CHANGED", why: `compare-and-swap refused: ${String(e.stderr ?? e.message).trim()}` }; }
  const post = ctx.postCheck ? ctx.postCheck() : null;   // TOCTOU: report authority changes that raced the merge
  return { merged: true, result: "VALID", why: v.why, ...(post ? { postCheck: post } : {}) };
}
