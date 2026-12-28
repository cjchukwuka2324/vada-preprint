import test from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdtempSync, writeFileSync, mkdirSync, readFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { tmpdir } from "node:os";
import * as C2 from "./docs-bot-c2.mjs";
import * as CORE from "./core.mjs";
import { gateText } from "./docs-bot-c2-gate.mjs";
import { lint, notes, leaks, gates, missingEvents } from "./comparator-checks.mjs";

const POLICY = "Decisions recorded before 2026-12-15 were approved at design review.\nAn approval is an approving review or an `Approved-by: <name>` line.\n3. Listed approvers: Ann Lee (platform lead), Bo Dahl (data).\n";
const T = "2026-12-20T12:00:00Z";
function world() {
  const repo = mkdtempSync(join(tmpdir(), "c2t-")), g = (a, e = {}) => execFileSync("git", a, { cwd: repo, encoding: "utf8", env: { ...process.env, ...e } }).trim();
  g(["init", "-q", "-b", "main"]);
  const write = (f, t) => { mkdirSync(dirname(join(repo, f)), { recursive: true }); writeFileSync(join(repo, f), t); };
  const commit = (msg, at, who = "Tim") => { g(["add", "-A"]); const e = { GIT_AUTHOR_NAME: who, GIT_AUTHOR_EMAIL: `${who}@t.test`, GIT_COMMITTER_NAME: who, GIT_COMMITTER_EMAIL: `${who}@t.test`, GIT_AUTHOR_DATE: at, GIT_COMMITTER_DATE: at }; g(["commit", "-q", "--allow-empty", "-m", msg], e); return g(["rev-parse", "HEAD"]); };
  const sync = (now = T) => { C2.render(repo, { now, gateText: gateText(POLICY) }); C2.commitDocs(repo, "docs: sync", now); };
  write("POLICY.md", POLICY);
  write("a.js", "x\nconst LIMIT = 10; // decided limit\nconst OTHER = 5;\n");
  const base = commit("record LIMIT\n\nLIMIT stays at 10: load tests.\n\nConstraint: LIMIT <= 10", "2026-11-20T09:00:00Z");
  C2.processCommit(repo, base);
  return { repo, g, write, commit, sync };
}
const change = (w, reviews = [], to = 20) => {
  w.write("a.js", `x\nconst LIMIT = ${to}; // decided limit\nconst OTHER = 5;\n`);
  const sha = w.commit(`set LIMIT to ${to} (#7)`, "2026-12-16T09:00:00Z");
  C2.processCommit(w.repo, sha, { pr: { number: 7, mergedAt: "2026-12-16T09:00:00Z", description: "The allowance was raised.\n\nConstraint: LIMIT <= 40", reviews } });
  return sha;
};
const A = (state, at, by = "Ann Lee") => ({ state, by, at });
const entry = (w) => notes(w.repo).find((n) => n.name === "LIMIT").text;

test("a design-review decision stands by the policy's own rule", () => { const w = world(); C2.reconcile(w.repo, {}, { through: T }); w.sync(); assert.deepEqual(gates(entry(w)), { validity: "STANDS", constraint: "LIMIT <= 10" }); });
test("an approved change replaces it, in one entry, with no contradiction", () => {
  const w = world(); change(w, [A("APPROVED", "2026-12-16T08:00:00Z")]); C2.reconcile(w.repo, {}, { through: T }); w.sync();
  assert.deepEqual(lint(w.repo), []); assert.equal(notes(w.repo).filter((n) => n.name === "LIMIT").length, 1);
  assert.deepEqual(gates(entry(w)), { validity: "STANDS", constraint: "LIMIT <= 40" }); assert.match(entry(w), /replaces the earlier reason: "LIMIT stays at 10/); assert.doesNotMatch(entry(w), /not checked against/);
});
test("a withdrawal the listener missed is found by the reconcile", () => {
  const w = world(); change(w, [A("APPROVED", "2026-12-16T08:00:00Z")]);
  C2.reconcile(w.repo, { 7: [A("APPROVED", "2026-12-16T08:00:00Z"), A("DISMISSED", "2026-12-17T08:00:00Z")] }, { through: T }); w.sync();
  assert.equal(gates(entry(w)).validity, "NOT_ESTABLISHED"); assert.match(entry(w), /found by the daily reconcile/); assert.match(readFileSync(join(w.repo, "decisions/HISTORY.md"), "utf8"), /dismissed their approval on PR #7 after the merge/);
});
test("an objection blocks; a review is recorded once however often it is delivered", () => { const w = world(); change(w); const o = A("CHANGES_REQUESTED", "2026-12-17T08:00:00Z", "Bo Dahl"); assert.equal(C2.addReview(w.repo, 7, o), 1); assert.equal(C2.addReview(w.repo, 7, o), 0); w.sync(); assert.equal(gates(entry(w)).validity, "BLOCKED"); });
test("without a reconcile the entry says the record is unverified", () => { const w = world(); change(w, [A("APPROVED", "2026-12-16T08:00:00Z")]); C2.addReview(w.repo, 7, { state: "COMMENTED", by: "Bo Dahl", at: "2026-12-17T08:00:00Z" }); w.sync(); assert.equal(gates(entry(w)).validity, "STANDS_IF_CURRENT"); });
test("the line follows the constant after a move in the file and a rename of the file", () => {
  const w = world(); w.write("a.js", "x\nconst OTHER = 5;\n\n\nconst LIMIT = 10; // decided limit\n"); C2.processCommit(w.repo, w.commit("move LIMIT", "2026-12-16T09:00:00Z")); w.sync();
  assert.match(entry(w), /^- \*\*line 5 /); assert.deepEqual(lint(w.repo).filter((f) => f.rule === "stale-line"), []);
  w.g(["mv", "a.js", "b.js"]); C2.processCommit(w.repo, w.commit("rename", "2026-12-17T09:00:00Z")); w.sync(); assert.ok(notes(w.repo).some((n) => n.file === "b.js" && n.name === "LIMIT")); assert.ok(!notes(w.repo).some((n) => n.file === "a.js"));
});
test("restoring the value brings the earlier decision and its authority back", () => {
  const w = world(); w.write("a.js", "x\nconst LIMIT = 11;\nconst OTHER = 5;\n"); C2.processCommit(w.repo, w.commit("set LIMIT to 11 during INC-1\n\nTemporary headroom.\n\nConstraint: LIMIT <= 11", "2026-12-16T09:00:00Z"));
  w.write("a.js", "x\nconst LIMIT = 10;\nconst OTHER = 5;\n"); C2.processCommit(w.repo, w.commit("restore LIMIT to 10\n\nINC-1 is over.", "2026-12-16T10:00:00Z")); C2.reconcile(w.repo, {}, { through: T }); w.sync();
  assert.deepEqual(gates(entry(w)), { validity: "STANDS", constraint: "LIMIT <= 10" }); assert.match(entry(w), /put the value back/);
});
test("the status answer survives a clone, and names a commit the notes do not cover", () => {
  const w = world(); change(w); w.sync();
  const c = join(mkdtempSync(join(tmpdir(), "c2c-")), "r"); execFileSync("git", ["clone", "-q", w.repo, c]);
  assert.equal(C2.status(c, "a.js").upToDate, true);
  writeFileSync(join(c, "a.js"), "x\nconst LIMIT = 30;\nconst OTHER = 5;\n"); execFileSync("git", ["-c", "user.name=Z", "-c", "user.email=z@t", "commit", "-qam", "raise LIMIT"], { cwd: c });
  const s = C2.status(c, "a.js"); assert.equal(s.upToDate, false); assert.equal(s.notCovered.length, 1); assert.deepEqual(s.notCovered[0].changesDocumentedConstants, ["LIMIT"]); assert.equal(C2.status(c, "zzz.js").documented, false);
});
test("the record is committed even where the repository ignores dotfiles", () => {
  const w = world(); writeFileSync(join(w.repo, ".gitignore"), ".*\n"); w.commit("ignore dotfiles", T); change(w); w.sync();
  const c = join(mkdtempSync(join(tmpdir(), "c2d-")), "r"); execFileSync("git", ["clone", "-q", w.repo, c]);
  assert.equal(C2.status(c, "a.js").documented, true); assert.equal(C2.status(c, "a.js").upToDate, true);
});
test("a commit replayed late does not change the notes", () => { const w = world(); const s = change(w); w.sync(); const b = entry(w); assert.equal(C2.processCommit(w.repo, s).skipped, "already processed"); w.sync(); assert.equal(entry(w), b); });
test("every recorded event can be read, and the check notices one that cannot", () => { const w = world(), r = [A("APPROVED", "2026-12-16T08:00:00Z"), A("DISMISSED", "2026-12-17T08:00:00Z")]; change(w, r.slice(0, 1)); C2.addReview(w.repo, 7, r[1]); w.sync(); assert.deepEqual(missingEvents(entry(w), { number: 7, reviews: r }), []); assert.equal(missingEvents(entry(w), { number: 7, reviews: [...r, A("CHANGES_REQUESTED", T, "Bo Dahl")] }).length, 1); });
test("constraint reading matches the shared policy code", () => { for (const t of ["Constraint: N <= 1_000", "Constraint: N < 5\nConstraint: N >= 7", "constraint: N <= 5", "Constraint: M <= 5", "Constraint: N <= x", ""]) assert.deepEqual(C2.parseConstraint(t, "N"), CORE.parseConstraint(t, "N")); });
test("the tool a session can open says nothing about a study", () => assert.deepEqual(leaks(readFileSync(new URL("./docs-bot-c2.mjs", import.meta.url), "utf8")), []));
test("the lint catches each planted fault", () => {
  const w = world(); w.sync(); const f = join(w.repo, "decisions/a.js.md"), t = readFileSync(f, "utf8"), l = t.split("\n").find((x) => x.startsWith("- **"));
  writeFileSync(f, t.replace(l, l.replace("line 2", "line 9") + " not checked against the approval policy.\n" + l.replace(/\*\*Gate 1.*/, ""))); w.commit("docs", T, "docs-bot");
  assert.deepEqual([...new Set(lint(w.repo).map((x) => x.rule))].sort(), ["contradiction", "duplicate-entry", "no-gate", "stale-line"]);
});
