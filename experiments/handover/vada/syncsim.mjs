// Part 22 deterministic synchronization simulator (no network, no model calls).
// A simulated code host emits review events on PRs. Iolaus receives them through a faulty webhook listener and a
// periodic paginated full-list reconcile (both into the VADA ledger). At each audit tick we compare what the coverage
// statement claims with the host's ground truth.
//   VADA design: completeness is claimed only from a reconcile that read every page with full permission.
//   Naive design (v14-style): the listener's high-water mark is reported as "every review up to then is listed".
// Usage: node syncsim.mjs [seed] [hours]
import { Ledger, makeEvent, reconstruct, classifyCoverage, parsePolicy } from "./core.mjs";

export function rng(seed) { let s = seed >>> 0; return () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

export const DEFAULT_FAULTS = { drop: 0.05, duplicate: 0.05, delayMaxMin: 180, reorder: true, partitionEvery: 24 * 60, partitionMin: 90, crashEvery: 36 * 60, rateLimitPage: 0.08, pageSize: 3, permLossAtMin: null, permLossPr: null };
const POLICY = parsePolicy("Listed approvers: Amara Nwosu (@amara), Henrik Dahl (@hdahl), Sofia Marques (@sofiam).", "p1");
const ACTORS = ["amara", "hdahl", "sofiam"];
const STATES = ["approve", "approve", "approve", "withdraw", "reject"];

export function simulate({ seed = 1, hours = 72, prs = 20, reconcileEveryMin = 240, auditEveryMin = 30, faults = DEFAULT_FAULTS, mode = "vada" } = {}) {
  const R = rng(seed), T0 = Date.parse("2026-11-01T00:00:00Z"), iso = (m) => new Date(T0 + m * 60000).toISOString();
  // ---- ground truth on the host ----
  const host = []; let id = 0;
  for (let m = 0; m < hours * 60; m += 1) if (R() < prs * 3 / (hours * 60)) {
    const pr = 1 + Math.floor(R() * prs), actor = ACTORS[Math.floor(R() * 3)], type = STATES[Math.floor(R() * STATES.length)];
    host.push({ pr, actor, type, at: m, hostId: `h${++id}` });
  }
  const evOf = (h) => makeEvent({ decision: `pr${h.pr}`, type: h.type, actor: h.actor, actorVerified: true, source: "host-review", sourceId: h.hostId, sourceAt: iso(h.at), pr: h.pr });
  // ---- webhook deliveries with faults ----
  const deliveries = [];
  for (const h of host) {
    if (R() < faults.drop) continue;
    const delay = Math.floor(R() * (faults.reorder ? faults.delayMaxMin : 1));
    deliveries.push({ h, at: h.at + delay });
    if (R() < faults.duplicate) deliveries.push({ h, at: h.at + delay + 1 + Math.floor(R() * 30) });
  }
  deliveries.sort((a, b) => a.at - b.at);
  const down = (m) => (faults.partitionEvery && m % faults.partitionEvery < faults.partitionMin) || (faults.crashEvery && m % faults.crashEvery < 20);
  const permOk = (h, m) => !(faults.permLossAtMin != null && m >= faults.permLossAtMin && h.pr === faults.permLossPr);

  const L = new Ledger(); const coverage = []; let listenerMark = null; const stats = { added: 0, duplicate: 0, lost: 0, reconciles: 0, reconcileFailures: 0, falseCompleteness: 0, audits: 0, lagMin: [], stateErrors: 0, falseFreshness: 0 };
  let di = 0; const pending = [];
  for (let m = 0; m <= hours * 60; m++) {
    // listener: delivered webhooks arrive unless the service is down (then they are lost unless retried; GitHub retries are not modelled: lost)
    while (di < deliveries.length && deliveries[di].at <= m) {
      const d = deliveries[di++];
      if (down(m)) { stats.lost++; continue; }
      const r = L.ingest(evOf(d.h), iso(m)); r === "added" ? (stats.added++, stats.lagMin.push(m - d.h.at)) : stats.duplicate++;
      listenerMark = listenerMark && listenerMark > iso(m) ? listenerMark : iso(m); // naive: "read up to now"
    }
    // reconcile: paginated full list as of now; any failed page or permission gap -> not complete
    if (m > 0 && m % reconcileEveryMin === 0 && !down(m)) {
      stats.reconciles++;
      const visible = host.filter((h) => h.at <= m);
      let complete = true, perm = "full";
      for (let p = 0; p * faults.pageSize < visible.length; p++) {
        if (R() < faults.rateLimitPage) { complete = false; break; }
        for (const h of visible.slice(p * faults.pageSize, (p + 1) * faults.pageSize)) { if (!permOk(h, m)) { perm = "partial"; continue; } const r = L.ingest(evOf(h), iso(m)); if (r === "added") { stats.added++; stats.lagMin.push(m - h.at); } }
      }
      if (!complete) stats.reconcileFailures++;
      coverage.push({ method: "full-list", through: iso(m), establishedAt: iso(m), complete, gaps: [], perm });
    }
    // audit: what does the coverage statement claim, and is it true?
    if (m > 0 && m % auditEveryMin === 0) {
      stats.audits++;
      const A = mode === "vada" ? [...coverage, ...(listenerMark ? [{ method: "listener", through: listenerMark }] : [])] : (listenerMark ? [{ method: "full-list", through: listenerMark, establishedAt: listenerMark, complete: true }] : []); // naive treats the listener mark as complete
      const c = classifyCoverage(A, { landedAt: iso(0), now: iso(m) });
      if (c.class === "verified-complete") {
        const through = Date.parse(c.verifiedThrough);
        const missing = host.filter((h) => T0 + h.at * 60000 <= through && !L.byEid.has(evOf(h).eid));
        if (missing.length) stats.falseCompleteness++;
        // reconstruction accuracy within the verified span, per PR
        for (let pr = 1; pr <= prs; pr++) {
          const truth = reconstruct(host.filter((h) => h.pr === pr && T0 + h.at * 60000 <= through).map(evOf), { policy: POLICY }).state;
          const got = reconstruct(L.events.filter((e) => e.decision === `pr${pr}` && Date.parse(e.sourceAt) <= through), { policy: POLICY }).state;
          if (truth !== got) stats.stateErrors++;
        }
      }
    }
  }
  const lag = stats.lagMin.sort((a, b) => a - b), q = (p) => (lag.length ? lag[Math.min(lag.length - 1, Math.floor(p * lag.length))] : null);
  return { mode, seed, hostEvents: host.length, ledgerEvents: L.events.length, captured: L.events.length / host.length, ...stats, lagMin: undefined, lagP50: q(0.5), lagP95: q(0.95), lagMax: lag[lag.length - 1] ?? null };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const seeds = Number(process.argv[2] ?? 20), hours = Number(process.argv[3] ?? 72);
  const agg = {};
  for (const mode of ["vada", "naive"]) {
    const runs = []; for (let s = 1; s <= seeds; s++) runs.push(simulate({ seed: 1000 + s, hours, mode }));
    const sum = (k) => runs.reduce((a, r) => a + (r[k] ?? 0), 0);
    agg[mode] = { seeds, audits: sum("audits"), falseCompletenessAudits: sum("falseCompleteness"), stateErrorsInVerifiedSpan: sum("stateErrors"), hostEvents: sum("hostEvents"), ledgerEvents: sum("ledgerEvents"), duplicatesRejected: sum("duplicate"), webhookLost: sum("lost"), reconciles: sum("reconciles"), reconcileFailures: sum("reconcileFailures"), lagP50: runs.map((r) => r.lagP50), lagP95: runs.map((r) => r.lagP95) };
  }
  console.log(JSON.stringify(agg, null, 1));
}
