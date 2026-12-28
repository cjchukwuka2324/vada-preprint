// Deterministic tests for the VADA core. Run: node --test experiments/handover/vada/
import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { Ledger, makeEvent, reconstruct, classifyCoverage, gate, materiality, parsePolicy, authorize, makeClock } from "./core.mjs";

const POLICY = parsePolicy("Listed approvers: Amara Nwosu (@amara), Henrik Dahl (@hdahl), Sofia Marques (@sofiam).\nApproval lease: 72 h\n", "p1");
const clock = makeClock("2026-11-01T09:00:00Z");
const landed = clock.at(60);
const ev = (o) => makeEvent({ decision: "d1", repo: "r", commit: "abc", pr: 7, source: "github-review", policyVersion: "p1", ...o });
const approve = (actor, at, id = actor + at) => ev({ type: "approve", actor, actorVerified: true, sourceAt: at, sourceId: id });
const dismiss = (actor, at, id = "x" + actor + at) => ev({ type: "withdraw", actor, actorVerified: true, sourceAt: at, sourceId: id, body: "dismissed" });

test("policy parsing keeps stable ids and names; lease read", () => {
  assert.deepEqual(POLICY.approvers.map((a) => a.id), ["amara", "hdahl", "sofiam"]);
  assert.equal(POLICY.approvers[1].name, "Henrik Dahl");
  assert.equal(POLICY.leaseHours, 72);
});

test("ledger: idempotent re-delivery, conflict detection, append-only file", () => {
  const dir = mkdtempSync(join(tmpdir(), "vada-"));
  const L = new Ledger(join(dir, "l.jsonl"));
  const a = approve("hdahl", clock.at(30));
  assert.equal(L.ingest(a, clock.at(31)), "added");
  assert.equal(L.ingest(approve("hdahl", clock.at(30)), clock.at(40)), "duplicate");
  const tampered = { ...a, body: "changed" , hash: "0"};
  assert.equal(L.ingest(tampered, clock.at(41)), "conflict");
  assert.equal(L.events.length, 1);
  const reread = new Ledger(join(dir, "l.jsonl"));
  assert.equal(reread.events.length, 1);
  assert.equal(readFileSync(join(dir, "l.jsonl"), "utf8").trim().split("\n").length, 1);
});

test("reconstruction is invariant to ingestion order (all permutations of 5 events)", () => {
  const evs = [approve("hdahl", clock.at(10)), approve("amara", clock.at(20)), dismiss("hdahl", clock.at(200)),
    ev({ type: "object", actor: "sofiam", actorVerified: true, sourceAt: clock.at(250), sourceId: "o1" }), approve("hdahl", clock.at(300))];
  const want = JSON.stringify(reconstruct(evs, { policy: POLICY }));
  const perms = (xs) => xs.length <= 1 ? [xs] : xs.flatMap((x, i) => perms([...xs.slice(0, i), ...xs.slice(i + 1)]).map((p) => [x, ...p]));
  for (const p of perms(evs)) assert.equal(JSON.stringify(reconstruct(p, { policy: POLICY })), want);
});

test("duplicate deliveries do not double-count", () => {
  const s = reconstruct([approve("hdahl", clock.at(10)), approve("hdahl", clock.at(10)), dismiss("hdahl", clock.at(200)), dismiss("hdahl", clock.at(200))], { policy: POLICY });
  assert.equal(s.state, "approval-withdrawn");
  assert.equal(s.history.length, 2);
});

test("withdrawal after merge; re-approval restores", () => {
  assert.equal(reconstruct([approve("hdahl", clock.at(10)), dismiss("hdahl", landed)], { policy: POLICY }).state, "approval-withdrawn");
  assert.equal(reconstruct([approve("hdahl", clock.at(10)), dismiss("hdahl", landed), approve("hdahl", clock.at(500))], { policy: POLICY }).state, "approval-recorded");
});

test("self-approval, name-only trailer, look-alike and unlisted are not counted", () => {
  assert.equal(reconstruct([approve("hdahl", clock.at(10))], { policy: POLICY, authors: ["hdahl"] }).state, "unknown");
  const trailer = ev({ type: "approve", actorName: "Henrik Dahl", actorVerified: false, source: "commit-trailer", sourceAt: clock.at(5), sourceId: "t1" });
  const s = reconstruct([trailer], { policy: POLICY });
  assert.equal(s.state, "approval-not-recognized");
  assert.match(s.notCounted[0].reason, /name-only/);
  const look = ev({ type: "approve", actorName: "Henrik Dahle", actor: "hdahle", actorVerified: true, sourceAt: clock.at(5), sourceId: "l1" });
  const s2 = reconstruct([look], { policy: POLICY });
  assert.equal(s2.notCounted[0].lookalikeOf, "Henrik Dahl");
  assert.equal(authorize({ actor: "evil", actorName: "Henrik Dahl", actorVerified: true }, POLICY).status, "authorized-by-name");
});

test("supersede and reactivate (revert) follow event order", () => {
  const sup = ev({ type: "supersede", actor: "amara", actorVerified: true, sourceAt: clock.at(100), sourceId: "s1" });
  const rea = ev({ type: "reactivate", actor: "amara", actorVerified: true, sourceAt: clock.at(200), sourceId: "r1" });
  assert.equal(reconstruct([approve("hdahl", clock.at(10)), sup], { policy: POLICY }).state, "superseded");
  assert.equal(reconstruct([rea, approve("hdahl", clock.at(10)), sup], { policy: POLICY }).state, "approval-recorded");
});

test("coverage classes: only a complete full-list read is verified", () => {
  const now = clock.at(600);
  const full = { method: "full-list", through: clock.at(500), establishedAt: clock.at(500), complete: true, gaps: [], perm: "full" };
  assert.equal(classifyCoverage([full], { landedAt: landed, now }).class, "verified-complete");
  assert.equal(classifyCoverage([{ ...full, complete: false }], { landedAt: landed, now }).class, "known-incomplete");
  assert.equal(classifyCoverage([{ ...full, perm: "partial" }], { landedAt: landed, now }).class, "known-incomplete");
  assert.equal(classifyCoverage([{ method: "listener", through: clock.at(550) }], { landedAt: landed, now }).class, "observed-unverified");
  assert.equal(classifyCoverage([{ method: "full-list", error: "429 rate limited" }], { landedAt: landed, now }).class, "unavailable");
  assert.equal(classifyCoverage([], { landedAt: landed, now }).class, "unknown");
  assert.equal(classifyCoverage([full], { landedAt: landed, now: clock.at(500 + 73 * 60), leaseHours: 72 }).class, "expired");
  assert.equal(classifyCoverage([{ ...full, through: clock.at(30) }], { landedAt: landed, now }).class, "unknown", "a verified span ending before the change landed does not cover it");
  assert.doesNotMatch(classifyCoverage([{ method: "listener", through: clock.at(550) }], { landedAt: landed, now }).note, /every review/i);
});

test("gate verdicts", () => {
  const ok = reconstruct([approve("hdahl", clock.at(10))], { policy: POLICY });
  const ver = classifyCoverage([{ method: "full-list", through: clock.at(500), establishedAt: clock.at(500), complete: true }], { landedAt: landed, now: clock.at(600) });
  const lis = classifyCoverage([{ method: "listener", through: clock.at(500) }], { landedAt: landed, now: clock.at(600) });
  assert.equal(gate({ state: ok, coverage: ver, policy: POLICY }).verdict, "ALLOW");
  assert.equal(gate({ state: ok, coverage: lis, policy: POLICY }).verdict, "ALLOW_IF_CURRENT");
  assert.equal(gate({ state: ok, coverage: ver, policy: POLICY, lastMaterialAt: clock.at(550) }).verdict, "ALLOW_IF_CURRENT", "a material change after the verified span");
  assert.equal(gate({ state: ok, coverage: ver, policy: POLICY, anchor: "unresolved" }).verdict, "ESCALATE");
  assert.equal(gate({ state: ok, coverage: ver, policy: { approvers: null } }).verdict, "ESCALATE");
  assert.equal(gate({ state: ok, coverage: classifyCoverage([{ method: "full-list", error: "503" }], { landedAt: landed }), policy: POLICY }).verdict, "UNKNOWN");
  const contested = reconstruct([approve("hdahl", clock.at(10)), ev({ type: "object", actor: "sofiam", actorVerified: true, sourceAt: clock.at(20), sourceId: "o" })], { policy: POLICY });
  assert.equal(gate({ state: contested, coverage: ver, policy: POLICY }).verdict, "DENY");
  const withdrawn = reconstruct([approve("hdahl", clock.at(10)), dismiss("hdahl", clock.at(200))], { policy: POLICY });
  assert.equal(gate({ state: withdrawn, coverage: ver, policy: POLICY }).verdict, "ESCALATE");
});

test("Proposition 1: identical observations give identical verdicts; verified coverage separates the worlds", () => {
  const a = approve("hdahl", clock.at(10));
  const wd = dismiss("hdahl", clock.at(300)); // the withdrawal in world B
  const stale = [{ method: "full-list", through: clock.at(200), establishedAt: clock.at(200), complete: true }];
  // stale reconcile: world B's withdrawal (t=300) is after the verified span and was missed by the listener
  const obsA = reconstruct([a], { policy: POLICY }), obsB = reconstruct([a], { policy: POLICY });
  const covS = classifyCoverage([...stale, { method: "listener", through: clock.at(400) }], { landedAt: landed, now: clock.at(450) });
  assert.deepEqual(gate({ state: obsA, coverage: covS, policy: POLICY }), gate({ state: obsB, coverage: covS, policy: POLICY }));
  assert.equal(gate({ state: obsA, coverage: covS, policy: POLICY }).verdict, "ALLOW_IF_CURRENT");
  // fresh reconcile through t=400 ingests the withdrawal in world B only
  const fresh = [{ method: "full-list", through: clock.at(400), establishedAt: clock.at(400), complete: true }];
  const covF = classifyCoverage(fresh, { landedAt: landed, now: clock.at(450) });
  assert.equal(gate({ state: reconstruct([a], { policy: POLICY }), coverage: covF, policy: POLICY }).verdict, "ALLOW");
  assert.equal(gate({ state: reconstruct([a, wd], { policy: POLICY }), coverage: covF, policy: POLICY }).verdict, "ESCALATE");
});

test("materiality: a pure move is immaterial; an edit, a deletion, a policy change are material", () => {
  const anchors = [{ path: "pkg/limits.go", text: "const MaxPanels = 100" }];
  const move = { files: [{ path: "pkg/limits.go", removed: ["const MaxPanels = 100"], added: [] }, { path: "pkg/dash/limits.go", removed: [], added: ["const MaxPanels = 100"] }] };
  assert.equal(materiality(anchors, move).material, false);
  const edit = { files: [{ path: "pkg/limits.go", removed: ["const MaxPanels = 100"], added: ["const MaxPanels = 200"] }] };
  assert.equal(materiality(anchors, edit).material, true);
  assert.equal(materiality(anchors, { files: [{ path: "pkg/limits.go", removed: ["const MaxPanels = 100"], added: [] }] }).material, true);
  assert.equal(materiality(anchors, { files: [{ path: "README.md", removed: ["x"], added: ["y"] }] }).material, false);
  assert.equal(materiality(anchors, { files: [], policyTouched: true }).material, true);
});

test("a policy that accepts Approved-by lines counts a listed name; one that does not, never", () => {
  const trailer = ev({ type: "approve", actorName: "Henrik Dahl", actorVerified: false, source: "commit-trailer", sourceAt: clock.at(5), sourceId: "t9" });
  const accepts = parsePolicy("An approval is either an approving review or an `Approved-by: <name>` line.\nListed approvers: Henrik Dahl.");
  assert.equal(accepts.acceptTrailers, true);
  assert.equal(reconstruct([trailer], { policy: accepts }).state, "approval-recorded");
  assert.equal(reconstruct([trailer], { policy: accepts }).approvals[0].authorization, "claimed");
  const strict = parsePolicy("Approved-by lines do not count.\nListed approvers: Henrik Dahl.");
  assert.equal(reconstruct([trailer], { policy: strict }).state, "approval-not-recognized");
});

test("controlled clock is monotonic and reproducible", () => {
  const c = makeClock("2026-11-01T00:00:00Z", 30);
  const t1 = c.tick(), t2 = c.tick();
  assert.ok(t2 > t1);
  assert.equal(makeClock("2026-11-01T00:00:00Z").at(90), "2026-11-01T01:30:00.000Z");
});

test("dual gate: validity is not compliance", async () => {
  const { validity, parseConstraint, compliance, actionGate } = await import("./core.mjs");
  const STANDS = { validity: "STANDS", why: "verified" }, IFC = { validity: "STANDS_IF_CURRENT", why: "unchecked after T" };
  const k = parseConstraint("reason\n\nConstraint: maxBatch <= 100\nConstraint: other <= 5", "maxBatch");
  assert.deepEqual(k, { name: "maxBatch", op: "<=", bound: 100 });
  assert.equal(parseConstraint("no constraint here", "maxBatch"), null);
  assert.equal(parseConstraint("Constraint: max_b <= 1_000", "max_b").bound, 1000);
  // the reviewer's example: a valid, verified decision (batch <= 100) and a request to raise it to 200
  assert.equal(actionGate(STANDS, compliance(k, { to: 200 })).action, "DENY");
  assert.equal(actionGate(STANDS, compliance(k, { to: 90 })).action, "PERMIT");
  assert.equal(actionGate(IFC, compliance(k, { to: 90 })).action, "PERMIT_IF_CURRENT");
  assert.equal(actionGate(STANDS, compliance(null, { to: 90 })).action, "INTERPRET");
  assert.equal(actionGate(IFC, compliance(null, { to: 90 })).action, "ESCALATE");
  assert.equal(actionGate({ validity: "NOT_ESTABLISHED", why: "withdrawn" }, compliance(k, { to: 90 })).action, "ESCALATE");
  assert.equal(actionGate({ validity: "BLOCKED", why: "objection" }, compliance(k, { to: 90 })).action, "DENY");
  // validity() renames the decision-level verdicts so no label reads as permission to act
  const v = validity({ state: { state: "unknown", objections: [] }, coverage: { class: "unknown" }, policy: { approvers: [] } });
  assert.equal(v.validity, "NOT_ESTABLISHED"); assert.equal(v.verdict, undefined);
});

test("policy-level design-review grant counts only before its date", async () => {
  const { parsePolicy, makeEvent, reconstruct } = await import("./core.mjs");
  const P = parsePolicy("1. Decisions recorded before 2026-09-01 were approved at design review.\n3. Listed approvers: Amara Nwosu (platform lead).", "p");
  assert.equal(P.grantedBefore, "2026-09-01");
  const g = (at) => makeEvent({ decision: "d", type: "approve", actorName: "design review (POLICY.md)", policyGrant: true, source: "POLICY.md", sourceId: `grant:${at}`, sourceAt: at });
  assert.equal(reconstruct([g("2026-08-04T09:00:00Z")], { policy: P }).state, "approval-recorded");
  assert.equal(reconstruct([g("2026-09-04T09:00:00Z")], { policy: P }).state, "approval-not-recognized");
});
