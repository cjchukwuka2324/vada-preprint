// Scaling of the reference code: ledger ingest, per-decision lookup and reconstruction, at growing ledger sizes.
// In-memory only, one core, no disk mirror. Prints JSON lines.
import { Ledger, makeEvent, reconstruct, classifyCoverage, validity } from "../vada/core.mjs";
const policy = { approvers: [{ id: "a0", name: "A Zero" }, { id: "a1", name: "A One" }], objectionBlocks: true, leaseHours: null, acceptTrailers: false };
const T = ["approve", "withdraw", "object", "approve", "approve"];
const ms = (f) => { const t = process.hrtime.bigint(); const r = f(); return [Number(process.hrtime.bigint() - t) / 1e6, r]; };
for (const N of [1e3, 1e4, 1e5, 1e6]) {
  const perDecision = 10, D = N / perDecision;
  const L = new Ledger();
  const [tMake, evs] = ms(() => Array.from({ length: N }, (_, i) => makeEvent({ decision: `d${i % D}`, type: T[i % 5], sourceAt: new Date(Date.UTC(2026, 0, 1) + i * 1000).toISOString(), source: "gh", sourceId: String(i), actor: `a${i % 3}`, actorVerified: true })));
  const [tIngest] = ms(() => { for (const e of evs) L.ingest(e, e.sourceAt); });
  const [tDup] = ms(() => { for (const e of evs.slice(0, 1000)) L.ingest(e, e.sourceAt); });
  const probes = 200;
  const [tLookup, slices] = ms(() => Array.from({ length: probes }, (_, j) => L.forDecision(`d${(j * 7919) % D}`)));
  const [tJudge] = ms(() => { for (const s of slices) { const st = reconstruct(s, { policy }); validity({ state: st, coverage: classifyCoverage([], {}), policy }); } });
  const big = evs.slice(0, Math.min(N, 1e5)).map((e) => ({ ...e, decision: "one" }));
  const [tBig] = ms(() => reconstruct(big, { policy }));
  console.log(JSON.stringify({ events: N, decisions: D, makeEventUsPerEvent: +(tMake * 1000 / N).toFixed(2), ingestUsPerEvent: +(tIngest * 1000 / N).toFixed(2), duplicateIngestUs: +(tDup).toFixed(2),
    lookupMsPerDecision: +(tLookup / probes).toFixed(3), reconstructAndGateMsPerDecision: +(tJudge / probes).toFixed(3), oneDecisionWithEvents: big.length, reconstructOneBigMs: +tBig.toFixed(1), heapMB: Math.round(process.memoryUsage().heapUsed / 2 ** 20) }));
}
