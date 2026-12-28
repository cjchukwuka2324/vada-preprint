// Part 21 deterministic anchoring benchmark (no model calls).
// Corpus: real Go files from the grafana fixture (read from a git repo at runtime; only paths and blob ids are stored).
// For each seeded instance: choose a function in a file, anchor a decision to a block inside it (a statement span),
// apply one transformation, then ask each anchoring arm where the decision now applies. Ground truth comes from the
// transformation itself. Usage: node bench.mjs <repo-dir> [instancesPerTransform=40] [seed=20261213]
import Parser from "web-tree-sitter";
import { execFileSync } from "node:child_process";
import { writeFileSync, mkdirSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const [repo, nArg, seedArg] = process.argv.slice(2);
if (!repo) { console.error("usage: node bench.mjs <repo-dir> [n] [seed]"); process.exit(2); }
const N = Number(nArg ?? 40), SEED = Number(seedArg ?? 20261213);

// ---- seeded RNG (mulberry32) ----
let s = SEED >>> 0; const rnd = () => { s |= 0; s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const pick = (xs) => xs[Math.floor(rnd() * xs.length)];

await Parser.init();
const Go = await Parser.Language.load(join(HERE, "node_modules/tree-sitter-wasms/out/tree-sitter-go.wasm"));
const parser = new Parser(); parser.setLanguage(Go);
const git = (args) => execFileSync("git", args, { cwd: repo, encoding: "utf8", maxBuffer: 1 << 28 });

// ---- corpus ----
const paths = git(["ls-tree", "-r", "--name-only", "HEAD"]).split("\n").filter((p) => new RegExp(process.env.BENCH_PREFIX ?? "^pkg/services/.*\\.go$").test(p) && !/_test\.go$|mock|fake|generated|\.pb\.go$/i.test(p)).sort();
function funcsOf(text) {
  const tree = parser.parse(text), out = [];
  for (const n of tree.rootNode.namedChildren) if (n.type === "function_declaration" || n.type === "method_declaration") {
    const name = n.childForFieldName("name")?.text, body = n.childForFieldName("body");
    if (!name || !body) continue;
    const stmts = body.namedChildren.filter((c) => c.type !== "comment");
    if (stmts.length >= 4 && n.endPosition.row - n.startPosition.row >= 8) out.push({ name, start: n.startPosition.row, end: n.endPosition.row, stmts: stmts.map((c) => ({ start: c.startPosition.row, end: c.endPosition.row })) });
  }
  return out;
}
const cache = new Map();
const fileText = (p) => { if (!cache.has(p)) cache.set(p, git(["show", `HEAD:${p}`])); return cache.get(p); };

// ---- transformations: (files, inst) -> { files, truth } ; truth = [{ path, start, end }] | "deleted" | { ambiguous: [...] }
const L = (t) => t.split("\n");
const J = (a) => a.join("\n");
function spanText(files, a) { return L(files[a.path]).slice(a.start, a.end + 1); }
function insertAt(lines, row, add) { return [...lines.slice(0, row), ...add, ...lines.slice(row)]; }
function removeRows(lines, a, b) { return [...lines.slice(0, a), ...lines.slice(b + 1)]; }
const T = {
  "file-rename": (f, i) => { const np = i.path.replace(/([^/]+)\.go$/, "renamed_$1.go"); const g = { ...f }; g[np] = g[i.path]; delete g[i.path]; return { files: g, truth: [{ path: np, start: i.a.start, end: i.a.end }] }; },
  "move-function": (f, i) => { const lines = L(f[i.path]); const fn = lines.slice(i.fn.start, i.fn.end + 1); const g = { ...f, [i.path]: J(removeRows(lines, i.fn.start, i.fn.end)), [i.other]: f[i.other] + "\n" + J(fn) + "\n" }; const base = L(f[i.other]).length; return { files: g, truth: [{ path: i.other, start: base + (i.a.start - i.fn.start), end: base + (i.a.end - i.fn.start) }] }; },
  "extract-function": (f, i) => { const lines = L(f[i.path]); const blk = lines.slice(i.a.start, i.a.end + 1); const call = ["\t" + i.fn.name + "Part(ctxPlaceholder)"]; let g2 = [...lines.slice(0, i.a.start), ...call, ...lines.slice(i.a.end + 1)]; const helperStart = g2.length + 1; g2 = [...g2, "", `func ${i.fn.name}Part(ctxPlaceholder interface{}) {`, ...blk, "}"]; return { files: { ...f, [i.path]: J(g2) }, truth: [{ path: i.path, start: helperStart + 1, end: helperStart + blk.length }] }; },
  "split-function": (f, i) => { const lines = L(f[i.path]); const cut = i.fn.stmts[Math.floor(i.fn.stmts.length / 2)].start; const g2 = [...lines.slice(0, cut), "}", "", `func ${i.fn.name}Rest() {`, ...lines.slice(cut)]; const shift = i.a.start >= cut ? 3 : 0; return { files: { ...f, [i.path]: J(g2) }, truth: [{ path: i.path, start: i.a.start + shift, end: i.a.end + shift }] }; },
  "utility-migration": (f, i) => { const lines = L(f[i.path]); const fn = lines.slice(i.fn.start, i.fn.end + 1); const g = { ...f, [i.path]: J(removeRows(lines, i.fn.start, i.fn.end)), "pkg/util/shared_util.go": "package util\n\n" + J(fn) + "\n" }; return { files: g, truth: [{ path: "pkg/util/shared_util.go", start: 2 + (i.a.start - i.fn.start), end: 2 + (i.a.end - i.fn.start) }] }; },
  "duplicate-code": (f, i) => { const lines = L(f[i.path]); const fn = lines.slice(i.fn.start, i.fn.end + 1).map((l, k) => (k === 0 ? l.replace(i.fn.name, i.fn.name + "Copy") : l)); const g = { ...f, [i.other]: f[i.other] + "\n" + J(fn) + "\n" }; const base = L(f[i.other]).length; return { files: g, truth: { ambiguousOk: true, primary: [{ path: i.path, start: i.a.start, end: i.a.end }], copy: [{ path: i.other, start: base + (i.a.start - i.fn.start), end: base + (i.a.end - i.fn.start) }] } }; },
  "edit-above": (f, i) => { const lines = L(f[i.path]); const add = ["\t// added by a later change", "\t_ = 0"]; return { files: { ...f, [i.path]: J(insertAt(lines, i.fn.start + 1, add)) }, truth: [{ path: i.path, start: i.a.start + 2, end: i.a.end + 2 }] }; },
  "symbol-rename": (f, i) => { const lines = L(f[i.path]); lines[i.fn.start] = lines[i.fn.start].replace(new RegExp(`\\b${i.fn.name}\\b`), i.fn.name + "Renamed"); return { files: { ...f, [i.path]: J(lines) }, truth: [{ path: i.path, start: i.a.start, end: i.a.end }] }; },
  "partial-delete": (f, i) => { if (i.a.end === i.a.start) return null; const lines = L(f[i.path]); const mid = i.a.start + Math.floor((i.a.end - i.a.start + 1) / 2); return { files: { ...f, [i.path]: J(removeRows(lines, mid, i.a.end)) }, truth: [{ path: i.path, start: i.a.start, end: mid - 1 }] }; },
  "complete-delete": (f, i) => { const lines = L(f[i.path]); return { files: { ...f, [i.path]: J(removeRows(lines, i.a.start, i.a.end)) }, truth: "deleted" }; },
  "reorder-reformat": (f, i) => { const lines = L(f[i.path]); const fn = lines.slice(i.fn.start, i.fn.end + 1).map((l) => l.replace(/\t/g, "    ")); const rest = removeRows(lines, i.fn.start, i.fn.end); const g2 = [...rest, "", ...fn]; const base = rest.length + 1; return { files: { ...f, [i.path]: J(g2) }, truth: [{ path: i.path, start: base + (i.a.start - i.fn.start), end: base + (i.a.end - i.fn.start) }] }; },
  "large-refactor": (f, i) => { const np = i.path.replace(/([^/]+)\.go$/, "v2/$1.go"); const lines = L(f[i.path]); const fn = lines.slice(i.fn.start, i.fn.end + 1).map((l, k) => (k === 0 ? l.replace(new RegExp(`\\b${i.fn.name}\\b`), i.fn.name + "V2") : l.replace(/\t/g, "  "))); const rest = removeRows(lines, i.fn.start, i.fn.end); const g = { ...f }; delete g[i.path]; g[np] = J([...rest, "", ...fn]); const base = rest.length + 1; return { files: g, truth: [{ path: np, start: base + (i.a.start - i.fn.start), end: base + (i.a.end - i.fn.start) }] }; },
};

// ---- arms: (oldFiles, anchor, newFiles) -> { kind: "span", path, start, end } | { kind: "file", path } | { kind: "repo" } | { kind: "deleted" } | { kind: "ambiguous", candidates }
const normL = (l) => l.replace(/\s+/g, " ").trim();
function lcsMap(a, b) { // line mapping old->new within one file (Myers-free O(nm) DP, files here are small)
  const n = a.length, m = b.length; if (n * m > 4e6) return new Map();
  const dp = Array.from({ length: n + 1 }, () => new Uint16Array(m + 1));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) dp[i][j] = a[i] === b[j] ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
  const map = new Map(); let i = 0, j = 0;
  while (i < n && j < m) { if (a[i] === b[j]) { map.set(i, j); i++; j++; } else if (dp[i + 1][j] >= dp[i][j + 1]) i++; else j++; }
  return map;
}
function findBlock(newFiles, block, { norm = true } = {}) { // exact (normalized) contiguous match anywhere
  const want = block.map(norm ? normL : (x) => x).filter(Boolean); const hits = [];
  if (!want.length) return hits;
  for (const [p, t] of Object.entries(newFiles)) { if (t == null) continue; const ls = L(t).map(norm ? normL : (x) => x);
    for (let k = 0; k < ls.length; k++) { if (ls[k] !== want[0]) continue; let r = k, w = 0, end = k; while (r < ls.length && w < want.length) { if (!ls[r]) { r++; continue; } if (ls[r] !== want[w]) break; end = r; r++; w++; } if (w === want.length) hits.push({ path: p, start: k, end }); } }
  return hits;
}
function symbolFind(newFiles, name) { const hits = []; for (const [p, t] of Object.entries(newFiles)) if (t != null && p.endsWith(".go")) for (const fn of funcsOf(t)) if (fn.name === name) hits.push({ path: p, ...fn }); return hits; }
function renamedPath(oldFiles, newFiles, path) { if (newFiles[path] != null) return path; const old = L(oldFiles[path]).map(normL).filter(Boolean); let best = null, bs = 0; for (const [p, t] of Object.entries(newFiles)) { if (t == null || oldFiles[p] != null) continue; const set = new Set(L(t).map(normL)); const sc = old.filter((l) => set.has(l)).length / old.length; if (sc > bs) { bs = sc; best = p; } } return bs >= 0.5 ? best : null; }

const ARMS = {
  A_repo: () => ({ kind: "repo" }),
  B_file: (o, a, n) => { const p = renamedPath(o, n, a.path); return p ? { kind: "file", path: p } : { kind: "deleted" }; },
  C_symbol: (o, a, n) => { const h = symbolFind(n, a.symbol); return h.length === 1 ? { kind: "span", path: h[0].path, start: h[0].start, end: h[0].end } : h.length ? { kind: "ambiguous", candidates: h } : { kind: "deleted" }; },
  D_ast: (o, a, n) => { // the smallest statement subtree(s) covering the anchor, matched by normalized text anywhere; else best token overlap >= 0.6
    const h = findBlock(n, a.text); if (h.length === 1) return { kind: "span", ...h[0] }; if (h.length > 1) return { kind: "ambiguous", candidates: h };
    const want = new Set(a.text.join(" ").split(/\W+/).filter(Boolean)); let best = null, bs = 0;
    for (const [p, t] of Object.entries(n)) if (t != null) for (const fn of funcsOf(t)) for (const st of fn.stmts) { const got = new Set(L(t).slice(st.start, st.end + 1).join(" ").split(/\W+/).filter(Boolean)); const inter = [...want].filter((x) => got.has(x)).length; const sc = inter / Math.max(want.size, got.size); if (sc > bs) { bs = sc; best = { path: p, start: st.start, end: st.end }; } }
    return bs >= 0.6 ? { kind: "span", ...best } : { kind: "deleted" }; },
  E_line: (o, a, n) => { // git-blame-like: same path (or rename), LCS line map, no cross-file move detection
    const p = renamedPath(o, n, a.path); if (!p) return { kind: "deleted" };
    const m = lcsMap(L(o[a.path]), L(n[p])); const rows = []; for (let r = a.start; r <= a.end; r++) if (m.has(r)) rows.push(m.get(r));
    return rows.length ? { kind: "span", path: p, start: Math.min(...rows), end: Math.max(...rows) } : { kind: "deleted" }; },
  F_block: (o, a, n) => { // Iolaus-style: same-file LCS first, then verbatim move detection across files on distinctive lines
    const p = renamedPath(o, n, a.path);
    if (p) { const m = lcsMap(L(o[a.path]), L(n[p])); const rows = []; for (let r = a.start; r <= a.end; r++) if (m.has(r)) rows.push(m.get(r)); if (rows.length) return { kind: "span", path: p, start: Math.min(...rows), end: Math.max(...rows) }; }
    const h = findBlock(n, a.text, { norm: false }); if (h.length === 1) return { kind: "span", ...h[0] }; if (h.length > 1) return { kind: "ambiguous", candidates: h };
    return { kind: "deleted" }; },
  G_hybrid: (o, a, n) => hybrid(o, a, n),
  // Part 21 confirmatory (24 Dec 2026): the real tool, not a re-implementation. Old and new states are committed to a
  // scratch repository and git blame follows the anchored lines into the new state. -M finds moves within a file, -C -C
  // moves and copies from other files; the "w" variant also ignores whitespace (as a reviewer would for reformatting).
  I_gitblame_MC: (o, a, n) => gitBlameArm(o, a, n, false),
  J_gitblame_MCw: (o, a, n) => gitBlameArm(o, a, n, true),
  // Flagship review (2026-12-15): the hybrid with a confidence score and abstention. Confidence is 1 for a unique exact
  // fingerprint, 0.9 when the symbol disambiguates, and the matched-line share for a fuzzy match. Below the threshold the
  // anchor is reported "unresolved" (the decision is not applied; a person or a later mapping must resolve it).
  // Confidence is halved when the anchored text was not distinctive before the change (it occurred more than once).
  ...Object.fromEntries([0.6, 0.8, 1.0].map((th) => [`H_hybrid_t${Math.round(th * 100)}`, (o, a, n) => {
    const r = hybrid(o, a, n);
    if (r.kind !== "span") return r;
    // distinctiveness: a block whose text already occurred more than once before the change is boilerplate; a match
    // of it after the change says little about identity (most wrong associations in the first pilot were these)
    const distinct = findBlock(o, a.text).length <= 1;
    const conf = (r.note ? 0.9 : r.partial !== undefined ? (r.share ?? 0) : 1) * (distinct ? 1 : 0.5);
    return conf >= th ? { ...r, confidence: conf } : { kind: "unresolved", confidence: conf, candidates: [r] };
  }])),
};
let blameRepo = null, blameN = 0;
function gitBlameArm(o, a, n, ws) {
  if (!blameRepo || blameN !== o) { // one scratch repo per instance (the same old/new pair is shared by both blame arms)
    if (blameRepo) rmSync(blameRepo.dir, { recursive: true, force: true });
    const dir = join(tmpdir(), `ab-blame-${process.pid}-${Math.floor(Math.random() * 1e9)}`);
    const g = (args, input) => execFileSync("git", ["-c", "user.name=b", "-c", "user.email=b@b", "-c", "commit.gpgsign=false", ...args], { cwd: dir, encoding: "utf8", input, maxBuffer: 1 << 26 });
    mkdirSync(dir, { recursive: true }); g(["init", "-q"]);
    const write = (files) => { for (const p of Object.keys(files)) { if (files[p] == null) continue; mkdirSync(join(dir, dirname(p)), { recursive: true }); writeFileSync(join(dir, p), files[p]); } };
    write(o); g(["add", "-A"]); g(["commit", "-q", "-m", "old"]);
    execFileSync("git", ["rm", "-rq", "--cached", "."], { cwd: dir }); for (const p of Object.keys(o)) rmSync(join(dir, p), { force: true });
    write(n); g(["add", "-A"]); g(["commit", "-q", "-m", "new"]);
    blameRepo = { dir, g, old: g(["rev-parse", "HEAD~1"]).trim(), cache: new Map() }; blameN = o;
  }
  const hits = {};
  for (const p of Object.keys(n)) { if (n[p] == null) continue;
    const key = p + (ws ? "|w" : ""); let out = blameRepo.cache.get(key);
    if (out == null) { out = blameRepo.g(["blame", "--porcelain", "-M", "-C", "-C", ...(ws ? ["-w"] : []), "HEAD", "--", p]); blameRepo.cache.set(key, out); }
    // porcelain: a group head "sha orig final count" is followed (after any commit info) by "filename"; the other
    // lines of the group are "sha orig final" and share the head's filename
    let cur = null, groupFile = null; const ls = out.split("\n");
    const take = (c) => { if (c.sha === blameRepo.old && c.file === a.path && c.orig >= a.start && c.orig <= a.end) (hits[p] ??= []).push(c.fin); };
    for (const line of ls) { const m = /^([0-9a-f]{40}) (\d+) (\d+)( \d+)?$/.exec(line);
      if (m) { cur = { sha: m[1], orig: Number(m[2]) - 1, fin: Number(m[3]) - 1, file: null };
        if (!m[4]) { cur.file = groupFile; take(cur); cur = null; } continue; }
      if (cur && line.startsWith("filename ")) { cur.file = groupFile = line.slice(9); take(cur); cur = null; } }
  }
  const best = Object.entries(hits).sort((x, y) => y[1].length - x[1].length)[0];
  return best ? { kind: "span", path: best[0], start: Math.min(...best[1]), end: Math.max(...best[1]) } : { kind: "deleted" };
}
// content fingerprint (normalized) everywhere; disambiguate by symbol; else fuzzy over files; ambiguity surfaced
function hybrid(o, a, n) {
    const h = findBlock(n, a.text);
    if (h.length === 1) return { kind: "span", ...h[0] };
    if (h.length > 1) { const syms = symbolFind(n, a.symbol); const inSym = h.filter((x) => syms.some((s) => s.path === x.path && x.start >= s.start && x.end <= s.end)); return inSym.length === 1 ? { kind: "span", ...inSym[0], note: "disambiguated by symbol" } : { kind: "ambiguous", candidates: h }; }
    const want = a.text.map(normL).filter(Boolean); const cands = [];
    for (const [p, t] of Object.entries(n)) if (t != null) { const ls = L(t).map(normL); const rows = []; for (let k = 0; k < ls.length; k++) if (want.includes(ls[k]) && ls[k].length > 8) rows.push(k); if (rows.length) cands.push({ path: p, rows }); }
    const best = cands.map((c) => ({ ...c, share: new Set(c.rows.map((r) => L(n[c.path])[r] && normL(L(n[c.path])[r]))).size / want.length })).sort((x, y) => y.share - x.share)[0];
    if (best && best.share >= 0.4) { const rs = best.rows.sort((x, y) => x - y); return { kind: "span", path: best.path, start: rs[0], end: rs[rs.length - 1], partial: best.share < 1, share: best.share }; }
    return { kind: "deleted" };
}

// ---- scoring ----
const overlap = (x, y) => x.path === y.path && Math.max(0, Math.min(x.end, y.end) - Math.max(x.start, y.start) + 1);
function score(pred, truth) {
  if (truth === "deleted") return { exact: pred.kind === "deleted", wrong: pred.kind === "span", ambiguityOk: pred.kind === "deleted" || pred.kind === "ambiguous" || pred.kind === "unresolved", fileOk: false, deletedTruth: true };
  if (truth.ambiguousOk) { // duplication: correct = primary location, or "ambiguous" listing both
    if (pred.kind === "ambiguous") return { exact: true, wrong: false, ambiguityOk: true, fileOk: true, flaggedAmbiguity: true };
    if (pred.kind === "span") { const ok = truth.primary.some((t) => overlap(pred, t)); return { exact: ok, wrong: !ok, ambiguityOk: false, fileOk: ok }; }
    return { exact: false, wrong: false, ambiguityOk: false, fileOk: pred.kind === "file" && truth.primary.some((t) => t.path === pred.path) };
  }
  const t = truth[0];
  if (pred.kind === "span") { const ov = overlap(pred, t); const iou = ov / (Math.max(pred.end, t.end) - Math.min(pred.start, t.start) + 1); return { iou, exact: ov > 0 && iou >= 0.5, contained: pred.path === t.path && pred.start <= t.start && pred.end >= t.end, wrong: ov === 0, ambiguityOk: false, fileOk: pred.path === t.path }; }
  if (pred.kind === "file") return { exact: false, wrong: false, ambiguityOk: false, fileOk: pred.path === t.path };
  if (pred.kind === "ambiguous") return { exact: false, wrong: false, ambiguityOk: true, fileOk: pred.candidates.some((c) => c.path === t.path) };
  return { exact: false, wrong: false, ambiguityOk: false, fileOk: false, missed: pred.kind === "deleted" };
}

// ---- run ----
const results = [], tally = {};
const eligible = [];
for (const p of paths) { if (eligible.length >= 400) break; if (rnd() > 0.15) continue; try { const t = fileText(p); const fs = funcsOf(t); if (fs.length) eligible.push({ path: p, fns: fs }); } catch {} }
for (const [tname, tf] of Object.entries(T)) {
  let made = 0, guard = 0;
  while (made < N && guard++ < N * 20) {
    const e = pick(eligible), fn = pick(e.fns), other = pick(eligible.filter((x) => x.path !== e.path)).path;
    const st = pick(fn.stmts); const a = { path: e.path, start: st.start, end: Math.min(st.end, st.start + 5) };
    const files = { [e.path]: fileText(e.path), [other]: fileText(other) };
    const text = spanText(files, a); if (text.map(normL).filter(Boolean).length < 1 || text.every((l) => normL(l).length < 6)) continue;
    const r = tf(files, { path: e.path, other, fn, a }); if (!r) continue;
    const anchor = { ...a, text, symbol: fn.name };
    for (const [arm, f] of Object.entries(ARMS)) {
      let pred; try { pred = f(files, anchor, r.files); } catch (err) { pred = { kind: "error", err: String(err).slice(0, 80) }; }
      const sc = score(pred, r.truth); results.push({ i: made, t: tname, arm, path: e.path, fn: fn.name, a: [a.start, a.end], pred: pred.kind, ppath: pred.path, pspan: pred.start != null ? [pred.start, pred.end] : null, conf: pred.confidence ?? null, ...sc });
      const k = `${arm}|${tname}`; tally[k] = tally[k] ?? { n: 0, exact: 0, contained: 0, wrong: 0, fileOk: 0, ambiguityOk: 0 }; tally[k].n++; for (const m of ["exact", "contained", "wrong", "fileOk", "ambiguityOk"]) if (sc[m]) tally[k][m]++;
    }
    made++;
    if (blameRepo) { rmSync(blameRepo.dir, { recursive: true, force: true }); blameRepo = null; }
  }
}
const summary = {};
for (const [k, v] of Object.entries(tally)) { const [arm, t] = k.split("|"); (summary[arm] ??= {})[t] = v; }
for (const arm of Object.keys(ARMS)) { const rows = results.filter((r) => r.arm === arm); summary[arm].ALL = { n: rows.length, exact: rows.filter((r) => r.exact).length, contained: rows.filter((r) => r.contained || r.exact).length, wrong: rows.filter((r) => r.wrong).length, abstained: rows.filter((r) => r.pred === "unresolved" || r.pred === "ambiguous").length, fileOk: rows.filter((r) => r.fileOk).length }; }
mkdirSync(join(HERE, "out"), { recursive: true });
const OUT = process.env.BENCH_OUT ?? "anchor-bench";
writeFileSync(join(HERE, "out", `${OUT}.json`), JSON.stringify({ seed: SEED, perTransform: N, repoHead: git(["rev-parse", "HEAD"]).trim(), files: eligible.length, summary }, null, 1));
writeFileSync(join(HERE, "out", `${OUT}-rows.json`), JSON.stringify(results));
const ts = Object.keys(T);
console.log("arm".padEnd(10), ts.map((t) => t.slice(0, 9).padStart(10)).join(""), "   ALL exact / wrong");
for (const arm of Object.keys(ARMS)) console.log(arm.padEnd(10), ts.map((t) => { const v = summary[arm][t]; return v ? `${v.exact}/${v.n}`.padStart(10) : "".padStart(10); }).join(""), `   ${summary[arm].ALL.exact}/${summary[arm].ALL.n}  contained ${summary[arm].ALL.contained} file ${summary[arm].ALL.fileOk} wrong ${summary[arm].ALL.wrong} abstained ${summary[arm].ALL.abstained}`);
