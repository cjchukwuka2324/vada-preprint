// Part 22 live synchronization test against real GitHub (needs a repository this session may write to).
// It checks what the simulator only assumes (A1): that a complete paginated read of a pull request's reviews contains
// every review submitted before the read began, even when reviews are added or edited while it pages; that an
// interrupted read is never classified as verified; and that an edited review is detected as a conflict, not silently
// overwritten. One account cannot approve or dismiss its own pull request, so only COMMENT reviews are used: approval
// semantics stay covered by the deterministic tests. Usage:
//   node vada/livesync.mjs <owner/repo> <base-branch> [reviews=35] [pageSize=10]
// Writes research/flagship/evidence/livesync-<timestamp>.json. Cleans up: closes the PR and deletes the branch.
import { execFileSync } from "node:child_process";
import { writeFileSync, mkdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { Ledger, makeEvent, classifyCoverage } from "./core.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const [full, base, nArg, psArg] = process.argv.slice(2);
if (!full || !base) { console.error("usage: node livesync.mjs <owner/repo> <base-branch> [reviews] [pageSize]"); process.exit(2); }
const N = Number(nArg ?? 35), PS = Number(psArg ?? 10), stamp = new Date().toISOString().replace(/[:.]/g, "-");
const api = (path, args = []) => JSON.parse(execFileSync("gh", ["api", path, ...args], { encoding: "utf8", maxBuffer: 1 << 26 }) || "null");
const apiHead = (path) => execFileSync("gh", ["api", "-i", path], { encoding: "utf8", maxBuffer: 1 << 26 });
const serverNow = () => { const h = apiHead(`repos/${full}`); return new Date(h.match(/^date:\s*(.+)$/im)[1].trim()).toISOString(); };
const log = { repo: full, startedAt: new Date().toISOString(), reviewsPlanned: N, pageSize: PS, tests: {} };
const branch = process.env.LIVESYNC_BRANCH || `vada-sync-test-${stamp}`;
let pr = null;

function readAll({ stopAfterPages = Infinity, between = null } = {}) {
  const start = serverNow(); const got = []; let page = 1, pages = 0, complete = false, error = null;
  try {
    for (;;) {
      if (pages >= stopAfterPages) { error = "interrupted"; break; }
      const rows = api(`repos/${full}/pulls/${pr}/reviews?per_page=${PS}&page=${page}`); pages++;
      got.push(...rows);
      if (between && pages === 1) between();
      if (rows.length < PS) { complete = true; break; }
      page++;
    }
  } catch (e) { error = String(e).slice(0, 200); }
  return { start, got, pages, complete, error };
}
const toEvents = (rows) => rows.map((r) => makeEvent({ decision: `pr-${pr}`, type: "object", actor: r.user?.login, actorVerified: true, source: "github", sourceId: String(r.id), sourceAt: r.submitted_at, body: r.body }));
const assertion = (rd) => ({ method: "full-list", through: rd.start, establishedAt: rd.start, complete: rd.complete && !rd.error, gaps: rd.error ? [rd.error] : [], perm: "full", error: rd.complete ? null : rd.error });

try {
  // The code-host proxy used in this study refuses ref and contents writes through the API, so when
  // LIVESYNC_BRANCH is set the branch and fixture file were pushed with git beforehand (setup only).
  if (!process.env.LIVESYNC_BRANCH) {
    const head = api(`repos/${full}/git/ref/heads/${base}`).object.sha;
    api(`repos/${full}/git/refs`, ["-f", `ref=refs/heads/${branch}`, "-f", `sha=${head}`]);
    api(`repos/${full}/contents/vada-sync-test/${stamp}.md`, ["-X", "PUT", "-f", "message=VADA live sync test fixture", "-f", `content=${Buffer.from("test fixture\n").toString("base64")}`, "-f", `branch=${branch}`]);
  }
  log.setup = process.env.LIVESYNC_BRANCH ? "branch pushed with git before the run" : "branch created through the API";
  pr = api(`repos/${full}/pulls`, ["-f", `title=VADA live sync test ${stamp} (will be closed)`, "-f", `head=${branch}`, "-f", `base=${base}`, "-F", "draft=true", "-f", "body=Automated test of review synchronization. Closed and deleted when the test ends."]).number;
  log.pr = pr;
  const posted = [];
  for (let i = 0; i < N; i++) { const r = api(`repos/${full}/pulls/${pr}/reviews`, ["-f", `body=vada-sync review ${i}`, "-f", "event=COMMENT"]); posted.push({ id: r.id, at: r.submitted_at }); }
  log.clockSkewSec = (Date.parse(serverNow()) - Date.parse(posted.at(-1).at)) / 1000;

  // T1: complete read; every review submitted before the read began must be present
  const r1 = readAll(), ids1 = new Set(r1.got.map((r) => r.id));
  const missing1 = posted.filter((p) => p.at <= r1.start && !ids1.has(p.id));
  const cov1 = classifyCoverage([assertion(r1)], { landedAt: posted[0].at });
  log.tests.T1_complete_read = { pages: r1.pages, read: r1.got.length, posted: posted.length, missingBeforeStart: missing1.length, coverage: cov1.class, pass: missing1.length === 0 && cov1.class === "verified-complete" };

  // T2: interrupted read must not be classified verified
  const r2 = readAll({ stopAfterPages: 2 });
  const cov2 = classifyCoverage([assertion(r2)], { landedAt: posted[0].at });
  log.tests.T2_interrupted_read = { pages: r2.pages, read: r2.got.length, coverage: cov2.class, pass: cov2.class !== "verified-complete" };

  // T3: reviews added while paging; the claim covers only reviews submitted before the read began
  const added = [];
  const r3 = readAll({ between: () => { for (let i = 0; i < 5; i++) { const r = api(`repos/${full}/pulls/${pr}/reviews`, ["-f", `body=vada-sync concurrent ${i}`, "-f", "event=COMMENT"]); added.push({ id: r.id, at: r.submitted_at }); } } });
  const ids3 = new Set(r3.got.map((r) => r.id)), all3 = [...posted, ...added];
  const missing3 = all3.filter((p) => p.at <= r3.start && !ids3.has(p.id));
  log.tests.T3_concurrent_writes = { addedDuringRead: added.length, addedSeen: added.filter((a) => ids3.has(a.id)).length, missingBeforeStart: missing3.length, addedBeforeStartStamp: added.filter((a) => a.at <= r3.start).length, pass: missing3.length === 0 };

  // T4: an edited review is a conflict in the ledger, not a silent overwrite
  const L = new Ledger(); for (const e of toEvents(r3.got)) L.ingest(e);
  api(`repos/${full}/pulls/${pr}/reviews/${posted[0].id}`, ["-X", "PUT", "-f", "body=vada-sync review 0 (edited)"]);
  const r4 = readAll(); const res = toEvents(r4.got).map((e) => L.ingest(e));
  log.tests.T4_edit_detected = { conflicts: res.filter((x) => x === "conflict" || x?.status === "conflict").length, duplicates: res.filter((x) => x === "duplicate" || x?.status === "duplicate").length, pass: res.some((x) => x === "conflict" || x?.status === "conflict") };

  // T5: a page past the end is empty (the stop rule)
  const past = api(`repos/${full}/pulls/${pr}/reviews?per_page=${PS}&page=${Math.ceil(r4.got.length / PS) + 2}`);
  log.tests.T5_past_end_empty = { rows: past.length, pass: past.length === 0 };
} catch (e) { log.error = String(e).slice(0, 400); }
finally {
  try { if (pr) api(`repos/${full}/pulls/${pr}`, ["-X", "PATCH", "-f", "state=closed"]); log.prClosed = Boolean(pr); } catch (e) { log.cleanupError = String(e).slice(0, 200); }
  if (process.env.LIVESYNC_BRANCH) log.branchDeleted = "left for git push --delete after the run";
  else { try { api(`repos/${full}/git/refs/heads/${branch}`, ["-X", "DELETE"]); log.branchDeleted = true; } catch (e) { log.branchDeleted = false; } }
  log.finishedAt = new Date().toISOString();
  const out = join(HERE, "..", "..", "..", "research", "flagship", "evidence", `livesync-${stamp}.json`);
  mkdirSync(dirname(out), { recursive: true }); writeFileSync(out, JSON.stringify(log, null, 1));
  console.log(JSON.stringify(log, null, 1));
}
