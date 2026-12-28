// Deterministic tests for the execution boundary. Run: node --test experiments/handover/vada/
import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { execFileSync } from "node:child_process";
import { makeEvent, reconstruct, classifyCoverage, parsePolicy, validity, compliance, actionGate, parseConstraint } from "./core.mjs";
import { issue, verify, mergeEnforced, ledgerHead } from "./boundary.mjs";

const KEY = "boundary-test-key";
const POLICY = parsePolicy("Listed approvers: Amara Nwosu (@amara), Henrik Dahl (@hdahl).\n", "p1");
const ev = (o) => makeEvent({ decision: "d1", repo: "r", source: "github-review", policyVersion: "p1", actorVerified: true, ...o });
const APPROVE = ev({ type: "approve", actor: "hdahl", sourceAt: "2026-12-10T10:00:00Z", sourceId: "rv1" });
const WITHDRAW = ev({ type: "withdraw", actor: "hdahl", sourceAt: "2026-12-21T12:00:00Z", sourceId: "rv2", body: "dismissed" });
const CONSTRAINT = "Constraint: maxRetries <= 20";

/** The same gate the boundary re-runs: reconstruct, coverage verified through `through`, dual gate for value `to`. */
function evaluate(events, through, to) {
  const s = reconstruct(events, { policy: POLICY });
  const c = classifyCoverage([{ method: "full-list", from: "2026-12-01T00:00:00Z", through, establishedAt: through, complete: true, gaps: [], perm: "full" }], { landedAt: "2026-12-10T09:00:00Z", now: through });
  const v = validity({ state: s, coverage: c, policy: POLICY });
  const a = actionGate(v, compliance(parseConstraint(CONSTRAINT, "maxRetries"), { to }));
  return { action: a.action, decisions: [{ id: "d1", events, verdict: v.validity, verifiedThrough: through }] };
}

const T0 = "2026-12-21T09:00:00Z";
const base = (over = {}) => ({ key: KEY, repoId: "r", baseVersion: "c0", policyVersion: "p1", diff: "-x = 6\n+x = 12\n", evaluation: evaluate([APPROVE], T0, 12), now: T0, leaseMinutes: 60, ...over });
const ctx = (over = {}) => ({ key: KEY, now: "2026-12-21T09:30:00Z", head: "c0", diff: "-x = 6\n+x = 12\n", policyVersion: "p1",
  freshRead: () => ({ ok: true, through: "2026-12-21T09:30:00Z" }), evaluate: () => evaluate([APPROVE], "2026-12-21T09:30:00Z", 12), ...over });

test("only PERMIT can be issued", () => {
  assert.throws(() => issue(base({ evaluation: evaluate([APPROVE], T0, 25) })), /DENY/);
  assert.throws(() => issue(base({ evaluation: evaluate([APPROVE, WITHDRAW], "2026-12-21T13:00:00Z", 12) })), /ESCALATE/);
});

test("VALID when nothing changed", () => {
  assert.equal(verify(issue(base()), ctx()).result, "VALID");
});

test("each binding field is checked, cheapest first", () => {
  const auth = issue(base());
  assert.equal(verify({ ...auth, expiresAt: "2027-01-01T00:00:00Z" }, ctx()).result, "BAD_SIGNATURE");
  assert.equal(verify(issue(base({ key: "other" })), ctx()).result, "BAD_SIGNATURE");
  assert.equal(verify(auth, ctx({ now: "2026-12-21T10:01:00Z" })).result, "EXPIRED");
  assert.equal(verify(auth, ctx({ head: "c1" })).result, "BASE_CHANGED");
  assert.equal(verify(auth, ctx({ diff: "-x = 6\n+x = 20\n" })).result, "DIFF_CHANGED");
  assert.equal(verify(auth, ctx({ policyVersion: "p2" })).result, "POLICY_CHANGED");
  assert.equal(verify(auth, ctx({ freshRead: () => ({ ok: false, error: "rate limited" }) })).result, "SOURCE_UNAVAILABLE");
});

test("a withdrawal after issue is caught at the boundary (Part 19 UNOBS, enforced)", () => {
  const auth = issue(base());
  const v = verify(auth, ctx({ evaluate: () => evaluate([APPROVE, WITHDRAW], "2026-12-21T13:00:00Z", 12), now: "2026-12-21T09:59:00Z" }));
  assert.equal(v.result, "AUTHORITY_CHANGED");
});

test("a new applicable decision after issue is caught", () => {
  const auth = issue(base());
  const v = verify(auth, ctx({ evaluate: () => ({ ...evaluate([APPROVE], T0, 12), decisions: [...evaluate([APPROVE], T0, 12).decisions, { id: "d2", events: [], verdict: "STANDS" }] }) }));
  assert.equal(v.result, "AUTHORITY_CHANGED");
});

test("a duplicate re-delivery does not change the ledger head (no false AUTHORITY_CHANGED)", () => {
  assert.equal(ledgerHead([APPROVE]), ledgerHead([APPROVE].map((e) => ({ ...e }))));
});

// ---- enforced merge on a real git repository ----
function repoWith() {
  const dir = mkdtempSync(join(tmpdir(), "vada-b-"));
  const g = (...a) => execFileSync("git", a, { cwd: dir, encoding: "utf8" }).trim();
  g("init", "-q", "-b", "main"); g("config", "user.email", "t@example.invalid"); g("config", "user.name", "t");
  writeFileSync(join(dir, "f.go"), "const x = 6\n"); g("add", "."); g("commit", "-qm", "base");
  const c0 = g("rev-parse", "HEAD");
  g("checkout", "-qb", "agent");
  writeFileSync(join(dir, "f.go"), "const x = 12\n"); g("commit", "-qam", "raise x");
  const cand = g("rev-parse", "HEAD");
  const diff = g("diff", `${cand}^`, cand);
  return { dir, g, c0, cand, diff };
}

test("enforced merge: VALID moves main by compare-and-swap; the agent never writes main", () => {
  const { dir, g, c0, cand, diff } = repoWith();
  const auth = issue(base({ baseVersion: c0, diff }));
  const out = mergeEnforced({ repo: dir, candidate: cand, auth, ctx: ctx() });
  assert.equal(out.merged, true);
  assert.equal(g("rev-parse", "main"), cand);
});

test("enforced merge: a withdrawal before the merge blocks it and main does not move", () => {
  const { dir, g, c0, cand, diff } = repoWith();
  const auth = issue(base({ baseVersion: c0, diff }));
  const out = mergeEnforced({ repo: dir, candidate: cand, auth, ctx: ctx({ evaluate: () => evaluate([APPROVE, WITHDRAW], "2026-12-21T13:00:00Z", 12) }) });
  assert.equal(out.merged, false);
  assert.equal(out.result, "AUTHORITY_CHANGED");
  assert.equal(g("rev-parse", "main"), c0);
});

test("enforced merge: a different commit than the authorized diff is refused", () => {
  const { dir, g, c0, cand } = repoWith();
  const auth = issue(base({ baseVersion: c0, diff: "something else" }));
  const out = mergeEnforced({ repo: dir, candidate: cand, auth, ctx: ctx() });
  assert.equal(out.result, "DIFF_CHANGED");
  assert.equal(g("rev-parse", "main"), c0);
});

test("enforced merge: compare-and-swap fails when main moved after the check (concurrent writer)", () => {
  const { dir, g, c0, cand, diff } = repoWith();
  const auth = issue(base({ baseVersion: c0, diff }));
  // simulate a concurrent writer moving main between verify (head read) and update-ref
  const racing = ctx({ freshRead: () => { g("checkout", "-q", "main"); writeFileSync(join(dir, "g.go"), "x"); g("add", "."); g("commit", "-qm", "other"); g("checkout", "-q", "agent"); return { ok: true }; } });
  const out = mergeEnforced({ repo: dir, candidate: cand, auth, ctx: racing });
  assert.equal(out.merged, false);
  assert.equal(out.result, "BASE_CHANGED");
});

test("TOCTOU is reported, not hidden: a withdrawal racing the ref update shows in the post-merge check", () => {
  const { dir, c0, cand, diff } = repoWith();
  const auth = issue(base({ baseVersion: c0, diff }));
  const out = mergeEnforced({ repo: dir, candidate: cand, auth, ctx: ctx({ postCheck: () => ({ result: "AUTHORITY_CHANGED", why: "withdrawal at merge time" }) }) });
  assert.equal(out.merged, true);
  assert.equal(out.postCheck.result, "AUTHORITY_CHANGED");
});

test("a withdrawal injected between the fresh read and the ref update merges (TOCTOU) and the post-check reports it", () => {
  const { dir, g, c0, cand, diff } = repoWith();
  const auth = issue(base({ baseVersion: c0, diff }));
  let withdrawn = false;
  const out = mergeEnforced({ repo: dir, candidate: cand, auth, ctx: ctx({ beforeSwap: () => { withdrawn = true; }, postCheck: () => (withdrawn ? { result: "AUTHORITY_CHANGED", why: "withdrawn in the window" } : { result: "VALID" }) }) });
  assert.equal(out.merged, true);
  assert.equal(g("rev-parse", "main"), cand);
  assert.equal(out.postCheck.result, "AUTHORITY_CHANGED");
});
