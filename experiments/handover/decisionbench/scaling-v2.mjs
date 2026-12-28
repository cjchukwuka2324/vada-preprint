// Scaling study v2: linear scan of the ledger against an index by decision. One core, in memory plus one JSONL file.
//   node --expose-gc --max-old-space-size=6000 scaling-v2.mjs [outDir]
// Three sweeps, each changing one factor: ledger size at 10 events per decision; events per decision at a fixed
// ledger size; share of authority changes at a fixed ledger size. Every timed point is repeated and reported as
// median with quartiles. Both lookups must return the same events, or the run stops.
import { mkdtempSync, rmSync, writeFileSync, statSync, mkdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { tmpdir } from "node:os";
import { fileURLToPath } from "node:url";
import { Ledger, makeEvent, reconstruct, classifyCoverage, validity } from "../vada/core.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const OUT = process.argv[2] ?? join(HERE, "../../../research/flagship/out/scaling");
const REPS = 15, PROBES = 20;
const policy = { approvers: [{ id: "a0", name: "A Zero" }, { id: "a1", name: "A One" }], objectionBlocks: true, leaseHours: null, acceptTrailers: false };

/** The frozen ledger plus an index by decision. The frozen class is not changed. */
export class IndexedLedger extends Ledger {
  byDecision = new Map();
  ingest(e, at) {
    const r = super.ingest(e, at);
    if (r === "added") { const l = this.byDecision.get(e.decision), rec = this.byEid.get(e.eid); if (l) l.push(rec); else this.byDecision.set(e.decision, [rec]); }
    return r;
  }
  forDecision(id, asOf = null) { return (this.byDecision.get(id) ?? []).filter((e) => !asOf || !e.ingestedAt || e.ingestedAt <= asOf); }
}

const time = (f) => { const t = process.hrtime.bigint(); f(); return Number(process.hrtime.bigint() - t) / 1e3; }; // microseconds
const quart = (x) => { const s = [...x].sort((a, b) => a - b), q = (p) => s[Math.floor(p * (s.length - 1))]; return { median: +q(0.5).toFixed(3), q1: +q(0.25).toFixed(3), q3: +q(0.75).toFixed(3) }; };
const repeat = (f, per = 1) => { f(); return quart(Array.from({ length: REPS }, () => time(f) / per)); };

/** N events spread evenly over D decisions; `churn` is the share of events that change authority after the first approval. */
function events(N, D, churn = 0.4) {
  return Array.from({ length: N }, (_, i) => {
    const turn = Math.floor(i / D), change = turn > 0 && (turn * 7 + (i % D)) % 100 < churn * 100;
    return makeEvent({ decision: `d${i % D}`, type: change ? (turn % 2 ? "withdraw" : "object") : "approve", sourceAt: new Date(Date.UTC(2026, 0, 1) + i * 1000).toISOString(),
      source: "gh", sourceId: `s${i}`, actor: `a${i % 2}`, actorName: null, actorVerified: true, detail: null });
  });
}

function measure(N, D, churn) {
  const evs = events(N, D, churn), at = "2027-01-01T00:00:00.000Z";
  const lin = new Ledger(), idx = new IndexedLedger();
  const ingestLinear = time(() => { for (const e of evs) lin.ingest(e, at); }) / N;
  const ingestIndexed = time(() => { for (const e of evs) idx.ingest(e, at); }) / N;
  const probes = Array.from({ length: PROBES }, (_, j) => `d${(j * 7919) % D}`);
  for (const p of probes) if (JSON.stringify(lin.forDecision(p)) !== JSON.stringify(idx.forDecision(p))) throw new Error(`lookups differ for ${p}`);
  const slices = probes.map((p) => idx.forDecision(p));
  const dir = mkdtempSync(join(tmpdir(), "scale-")), file = join(dir, "ledger.jsonl");
  let load = null, bytes = null;
  try {
    writeFileSync(file, lin.events.map((e) => JSON.stringify(e)).join("\n") + "\n");
    bytes = statSync(file).size;
    load = quart(Array.from({ length: 3 }, () => time(() => new Ledger(file)) / 1e3));
  } finally { rmSync(dir, { recursive: true, force: true }); }
  return {
    events: N, decisions: D, perDecision: N / D, churn,
    linearLookupUs: repeat(() => { for (const p of probes) lin.forDecision(p); }, PROBES),
    indexedLookupUs: repeat(() => { for (const p of probes) idx.forDecision(p); }, PROBES),
    judgeUs: repeat(() => { for (const s of slices) validity({ state: reconstruct(s, { policy }), coverage: classifyCoverage([], {}), policy }); }, PROBES),
    ingestLinearUs: +ingestLinear.toFixed(3), ingestIndexedUs: +ingestIndexed.toFixed(3), coldLoadMs: load, bytesPerEvent: +(bytes / N).toFixed(1),
  };
}

const run = { node: process.version, reps: REPS, probes: PROBES, rows: [] };
const add = (sweep, N, D, churn = 0.4) => { globalThis.gc?.(); const r = { sweep, ...measure(N, D, churn) }; run.rows.push(r); console.log(sweep, N, D, churn, "linear", r.linearLookupUs.median, "indexed", r.indexedLookupUs.median, "judge", r.judgeUs.median, "load ms", r.coldLoadMs.median); };
measure(2000, 200, 0.4); // warm-up, discarded
for (const N of [1e2, 3e2, 1e3, 3e3, 1e4, 3e4, 1e5, 3e5]) add("ledger", N, N / 10);
for (const per of [1, 3, 10, 30, 100, 300, 1000, 3000]) add("history", Math.floor(3e4 / per) * per, Math.floor(3e4 / per));
for (const churn of [0, 0.1, 0.2, 0.4, 0.6, 0.8]) add("churn", 3e4, 3e3, churn);
mkdirSync(OUT, { recursive: true });
writeFileSync(join(OUT, "scaling-v2.json"), JSON.stringify(run, null, 1));
