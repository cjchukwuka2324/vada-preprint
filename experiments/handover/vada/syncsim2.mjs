// Part 22 extensions (24 Dec 2026): failure modes the first simulator (syncsim.mjs, unchanged) did not model.
// Deterministic, no network, no model calls. For each scenario, several reconcile designs read the same simulated code
// host; at each audit we ask whether the coverage claim is true (no authority event inside the claimed span is missing).
//   perm-explicit   the token loses access to some PRs and the host says so (403): the reader knows.
//   perm-silent     the token loses access to a repository and the host returns an empty list with 200 OK.
//   pagination      offset pagination, newest first; comments are deleted while the read is under way, so items shift
//                   between pages and some are never seen, although every page "succeeds".
//   multi-repo      several repositories, each with its own reconcile; some reconciles fail.
//   crash           the reconciler crashes part-way through a read and restarts later.
// Designs: "vada" is the design as built (a complete full-list read, stamped with the time the read started, is the only
// source of a completeness claim, scoped to its repository). "naive" reports the listener's mark as complete. The
// "+guard" variants add one cheap check each: a list that returns fewer authority events for a PR than the ledger already
// holds is treated as incomplete (perm-silent); cursor pagination by ascending id (pagination).
// Usage: node syncsim2.mjs [seeds=20] [hours=72]
import { Ledger, makeEvent, reconstruct, classifyCoverage, parsePolicy } from "./core.mjs";
import { rng } from "./syncsim.mjs";

const POLICY = parsePolicy("Listed approvers: Amara Nwosu (@amara), Henrik Dahl (@hdahl), Sofia Marques (@sofiam).", "p1");
const ACTORS = ["amara", "hdahl", "sofiam"], AUTH = ["approve", "approve", "approve", "withdraw", "reject"];
const T0 = Date.parse("2026-11-01T00:00:00Z"), iso = (m) => new Date(T0 + m * 60000).toISOString();

export function run({ scenario, design, seed = 1, hours = 72, repos = 1, prs = 12, reconcileEveryMin = 240, auditEveryMin = 30, pageSize = 5, pageMin = 2 }) {
  const R = rng(seed * 7919 + scenario.length);
  const nRepo = scenario === "multi-repo" ? 3 : repos;
  // ---- host: authority events and comments, per repo; comments may be deleted later ----
  const host = []; let id = 0;
  for (let m = 0; m < hours * 60; m++) for (let r = 0; r < nRepo; r++) {
    if (R() < prs * 3 / (hours * 60)) host.push({ id: ++id, repo: r, pr: 1 + Math.floor(R() * prs), actor: ACTORS[Math.floor(R() * 3)], type: AUTH[Math.floor(R() * AUTH.length)], at: m, deletedAt: null });
    if (R() < prs * 4 / (hours * 60)) host.push({ id: ++id, repo: r, pr: 1 + Math.floor(R() * prs), actor: ACTORS[Math.floor(R() * 3)], type: "comment", at: m, deletedAt: R() < 0.5 ? m + Math.floor(R() * 600) : null });
  }
  const alive = (h, m) => h.at <= m && (h.deletedAt == null || h.deletedAt > m);
  const evOf = (h) => makeEvent({ decision: `r${h.repo}pr${h.pr}`, type: h.type === "comment" ? "comment" : h.type, actor: h.actor, actorVerified: true, source: "host-review", sourceId: `h${h.id}`, sourceAt: iso(h.at), pr: h.pr });
  // ---- faults ----
  const permLost = { repo: 0, from: Math.floor(hours * 60 * (0.3 + 0.4 * R())) }; // perm-silent / perm-explicit
  const lostPrs = new Set([1 + Math.floor(R() * prs), 1 + Math.floor(R() * prs)]);
  const failRepo = (m, r) => scenario === "multi-repo" && r === 2 && R() < 0.5; // repo 2's reconcile fails half the time
  const crashAt = new Set(); if (scenario === "crash") for (let m = 0; m < hours * 60; m += reconcileEveryMin) if (R() < 0.4) crashAt.add(m);
  const guard = design.endsWith("+guard");
  // ---- system state ----
  const L = new Ledger(); const cov = Array.from({ length: nRepo }, () => []); let listenerMark = null;
  const stats = { audits: 0, claims: 0, falseCompleteness: 0, stateErrors: 0, reads: 0, readsComplete: 0, skippedAuth: 0 };
  const authCount = (repo, pr, list) => list.filter((e) => e.decision === `r${repo}pr${pr}` && e.type !== "comment").length;
  let reading = null; // a read in progress: { repo, start, page, seen:Set, complete, perm, crashed }
  const listFor = (r, m) => { // what the host returns now for repo r's full list
    let L2 = host.filter((h) => h.repo === r && alive(h, m));
    if ((scenario === "perm-silent") && r === permLost.repo && m >= permLost.from) return { items: [], status: 200 };
    if (scenario === "perm-explicit" && r === permLost.repo && m >= permLost.from) return { items: L2.filter((h) => !lostPrs.has(h.pr)), status: 200, partial: true };
    return { items: L2, status: 200 };
  };
  for (let m = 0; m <= hours * 60; m++) {
    // listener: 5% of authority events are missed; no outages here (syncsim.mjs covers those)
    for (const h of host) if (h.at === m && h.type !== "comment" && R() > 0.05) { L.ingest(evOf(h), iso(m)); listenerMark = iso(m); }
    // start a read per repo on schedule (one read at a time, repos in turn)
    if (m > 0 && m % reconcileEveryMin === 0 && !reading) reading = { repo: 0, start: m, page: 0, seen: new Set(), complete: true, perm: "full", queue: [...Array(nRepo).keys()] };
    if (reading && (m - reading.start) % pageMin === 0) {
      const r = reading.queue[0];
      if (failRepo(m, r) && reading.page === 0) { reading.complete = false; reading.page = Infinity; }
      if (scenario === "crash" && crashAt.has(reading.start) && reading.page === 2) { // the process dies here; restart reads from scratch next time
        if (design === "naive-progressive") cov[r].push({ method: "full-list", through: iso(reading.start), establishedAt: iso(m), complete: true, perm: "full" });
        reading = null; continue;
      }
      const lst = listFor(r, m); if (lst.partial) reading.perm = "partial";
      let items;
      if (scenario === "pagination" && !guard) { const desc = lst.items.slice().sort((a, b) => b.id - a.id); items = desc.slice(reading.page * pageSize, (reading.page + 1) * pageSize); } // offset page of a list that changes between pages
      else { const asc = lst.items.slice().sort((a, b) => a.id - b.id).filter((h) => h.id > (reading.cursor ?? 0)); items = asc.slice(0, pageSize); if (items.length) reading.cursor = items[items.length - 1].id; } // cursor by id
      for (const h of items) { reading.seen.add(h.id); if (h.at <= reading.start && h.type !== "comment") L.ingest(evOf(h), iso(m)); }
      const done = scenario === "pagination" && !guard ? (reading.page + 1) * pageSize >= lst.items.length : items.length < pageSize;
      reading.page++;
      if (done || reading.page === Infinity) {
        stats.reads++;
        stats.skippedAuth += host.filter((h) => h.repo === r && h.type !== "comment" && alive(h, reading.start) && !reading.seen.has(h.id) && !(scenario === "perm-silent" || scenario === "perm-explicit")).length;
        if (guard && scenario === "perm-silent") { // the list must not hold fewer authority events for a PR than the ledger already does
          const got = lst.items.filter((h) => h.type !== "comment" && h.at <= reading.start).map(evOf);
          for (let pr = 1; pr <= prs; pr++) if (authCount(r, pr, got) < authCount(r, pr, L.events.filter((e) => Date.parse(e.sourceAt) <= T0 + reading.start * 60000))) { reading.complete = false; break; }
        }
        if (reading.complete) stats.readsComplete++;
        cov[r].push({ method: "full-list", through: iso(reading.start), establishedAt: iso(m), complete: reading.complete, perm: reading.perm });
        reading.queue.shift(); reading.seen = new Set(); reading.cursor = 0; reading.page = 0; reading.complete = true; reading.perm = "full";
        if (!reading.queue.length) reading = null;
      }
    }
    // audit every decision (repo, pr): is a completeness claim true?
    if (m > 0 && m % auditEveryMin === 0) for (let r = 0; r < nRepo; r++) for (let pr = 1; pr <= prs; pr++) {
      stats.audits++;
      let A;
      if (design === "naive") A = listenerMark ? [{ method: "full-list", through: listenerMark, establishedAt: listenerMark, complete: true }] : [];
      else if (design === "global-mark") A = cov.flat(); // multi-repo: any repository's read taken as covering every repository
      else A = cov[r].concat(listenerMark ? [{ method: "listener", through: listenerMark }] : []);
      const c = classifyCoverage(A, { landedAt: iso(0), now: iso(m) });
      if (c.class !== "verified-complete") continue;
      stats.claims++;
      const through = Date.parse(c.verifiedThrough);
      const truth = host.filter((h) => h.repo === r && h.pr === pr && h.type !== "comment" && T0 + h.at * 60000 <= through);
      if (truth.some((h) => !L.byEid.has(evOf(h).eid))) stats.falseCompleteness++;
      const want = reconstruct(truth.map(evOf), { policy: POLICY }).state, got = reconstruct(L.events.filter((e) => e.decision === `r${r}pr${pr}` && e.type !== "comment" && Date.parse(e.sourceAt) <= through), { policy: POLICY }).state;
      if (want !== got) stats.stateErrors++;
    }
  }
  return stats;
}

const SCEN = { "perm-explicit": ["vada", "naive"], "perm-silent": ["vada", "vada+guard", "naive"], pagination: ["vada", "vada+guard", "naive"], "multi-repo": ["vada", "global-mark"], crash: ["vada", "naive-progressive"] };
if (import.meta.url === `file://${process.argv[1]}`) {
  const seeds = Number(process.argv[2] ?? 20), hours = Number(process.argv[3] ?? 72), out = {};
  for (const [s, designs] of Object.entries(SCEN)) for (const d of designs) {
    const tot = { audits: 0, claims: 0, falseCompleteness: 0, stateErrors: 0, reads: 0, readsComplete: 0, skippedAuth: 0 };
    for (let k = 1; k <= seeds; k++) { const r = run({ scenario: s, design: d, seed: 2000 + k, hours }); for (const x in tot) tot[x] += r[x]; }
    out[`${s} | ${d}`] = { ...tot, availability: +(tot.claims / tot.audits).toFixed(3) };
  }
  console.log(JSON.stringify(out, null, 1));
}
