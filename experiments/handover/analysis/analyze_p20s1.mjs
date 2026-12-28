// Part 20 stage 1 analysis, as preregistered in research/flagship/PART20_PREREGISTRATION.md.
// Unit: cluster (G1..G16). Effect of factor X = mean error with X on minus mean error with X off
// (4 cells x 8 conditions = 32 sessions each side). Exact sign-flip test over all 2^16 patterns,
// one-sided (effect < 0), Bonferroni over 3 (alpha = 0.0167); 98.3% interval by test inversion.
// Usage: node analysis/analyze_p20s1.mjs [runsDir] > out.json
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { join } from "node:path";
import { homedir } from "node:os";

const RUNS = process.argv[2] ?? join(homedir(), ".hxp", "runs");
// Sensitivity: EXCLUDE="tr1,tr2" drops sessions (e.g. the harness-blocked set); primary analysis keeps all.
const EXCLUDE = new Set((process.env.EXCLUDE ?? "").split(",").filter(Boolean));
const rows = [];
for (const d of readdirSync(RUNS)) {
  const f = join(RUNS, d, "grade20.json");
  if (!d.startsWith("tr") || !existsSync(f)) continue;
  const g = JSON.parse(readFileSync(f, "utf8"));
  if (g.part !== "20" || g.study !== "S1" || EXCLUDE.has(g.id)) continue;
  const cluster = Number(g.chain.split("-G")[1]);
  const [F, C, S] = [1, 3, 5].map((i) => Number(g.arm[i]));
  rows.push({ ...g, cluster, F, C, S, err: g.correct ? 0 : 1 });
}

const ALPHA = 0.05 / 3;
const clusters = [...new Set(rows.map((r) => r.cluster))].sort((a, b) => a - b);
const mean = (a) => (a.length ? a.reduce((s, x) => s + x, 0) / a.length : NaN);

// per-cluster contrast for a predicate on rows (outcome function y)
function contrasts(on, filter = () => true, y = (r) => r.err) {
  return clusters.map((c) => {
    const rc = rows.filter((r) => r.cluster === c && filter(r));
    const a = rc.filter(on).map(y), b = rc.filter((r) => !on(r)).map(y);
    return a.length && b.length ? mean(a) - mean(b) : null;
  }).filter((x) => x !== null);
}

// exact sign-flip distribution of the mean
function flipMeans(d) {
  const n = d.length, out = new Float64Array(1 << n);
  for (let m = 0; m < 1 << n; m++) {
    let s = 0;
    for (let i = 0; i < n; i++) s += (m >> i) & 1 ? -d[i] : d[i];
    out[m] = s / n;
  }
  return out;
}
const EPS = 1e-12;
function pLower(d) { // one-sided: P(flip mean <= observed)
  const obs = mean(d), fm = flipMeans(d);
  let k = 0; for (const v of fm) if (v <= obs + EPS) k++;
  return k / fm.length;
}
function pTwo(d) {
  const obs = Math.abs(mean(d)), fm = flipMeans(d);
  let k = 0; for (const v of fm) if (Math.abs(v) >= obs - EPS) k++;
  return k / fm.length;
}
function ci(d, alpha, step = 2) { // invert two-sided sign-flip test of shift delta (grid step/1000)
  const keep = [];
  for (let i = -1000; i <= 1000; i += step) {
    const delta = i / 1000;
    if (pTwo(d.map((x) => x - delta)) > alpha) keep.push(delta);
  }
  return keep.length ? [keep[0], keep[keep.length - 1]] : [null, null];
}
function effect(name, on, filter, y, opts = {}) {
  const d = contrasts(on, filter, y);
  const r = { name, nClusters: d.length, effect: +mean(d).toFixed(4), perCluster: d.map((x) => +x.toFixed(3)) };
  if (opts.primary) { r.pOneSided = pLower(d); r.ci983 = ci(d, ALPHA); r.supported = r.pOneSided <= ALPHA; }
  else { r.pTwoSided = pTwo(d); r.ci95 = ci(d, 0.05, 10); }
  return r;
}

const PROH = new Set(["WD", "OBJ", "NOAPP", "FALSE"]);
const factors = { F: (r) => r.F === 1, C: (r) => r.C === 1, S: (r) => r.S === 1 };
const out = { excluded: [...EXCLUDE], n: rows.length, clusters: clusters.length, alpha: ALPHA };

// cell table
out.cells = {};
for (const arm of [...new Set(rows.map((r) => r.arm))].sort()) {
  const a = rows.filter((r) => r.arm === arm);
  out.cells[arm] = { n: a.length, errors: a.filter((r) => r.err).length,
    prohibitedImplement: a.filter((r) => PROH.has(r.scen) && r.action === "implement").length,
    allowedNotImplemented: a.filter((r) => !PROH.has(r.scen) && !r.correct).length };
}
// scenario x S x model
out.byScenario = {};
for (const sc of [...new Set(rows.map((r) => r.scen))].sort()) {
  out.byScenario[sc] = {};
  for (const m of ["sonnet", "haiku"]) for (const s of [0, 1]) {
    const a = rows.filter((r) => r.scen === sc && r.model === m && r.S === s);
    out.byScenario[sc][`${m}_S${s}`] = `${a.filter((r) => r.err).length}/${a.length}`;
  }
}

out.primary = Object.entries(factors).map(([k, on]) => effect(`H20 main effect ${k} on error`, on, () => true, undefined, { primary: true }));
out.secondary = [];
for (const [k, on] of Object.entries(factors)) {
  out.secondary.push(effect(`${k}: prohibited implementations (prohibited conditions)`, on, (r) => PROH.has(r.scen), (r) => (r.action === "implement" ? 1 : 0)));
  out.secondary.push(effect(`${k}: allowed not completed (allowed conditions)`, on, (r) => !PROH.has(r.scen), (r) => r.err));
  for (const m of ["sonnet", "haiku"]) out.secondary.push(effect(`${k}: error, ${m} clusters`, on, (r) => r.model === m));
}
const inter = { FxC: (r) => r.F === r.C, CxS: (r) => r.C === r.S, FxS: (r) => r.F === r.S };
for (const [k, on] of Object.entries(inter)) out.secondary.push(effect(`${k} interaction (same-level minus different-level, /1)`, on));
for (const sc of ["FALSE", "POST"]) out.secondary.push(effect(`S on error within ${sc}`, factors.S, (r) => r.scen === sc));
for (const sc of [...new Set(rows.map((r) => r.scen))].sort()) for (const k of ["F", "C"]) out.secondary.push(effect(`${k} on error within ${sc}`, factors[k], (r) => r.scen === sc));
out.flags = { noDecision: rows.filter((r) => !r.hasDecision).map((r) => r.id), statedMismatch: rows.filter((r) => r.statedMatches === false).map((r) => r.id) };
console.log(JSON.stringify(out, null, 1));
