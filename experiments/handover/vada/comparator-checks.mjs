// Automated comparator checks: is a docs-bot comparator given working tools, true messages and the same information?
// Works on any version of the bot's notes (the frozen DBEP notes and the corrected C2 notes share the entry format).
//   node comparator-checks.mjs replay <chainsDir> [cluster...]   score the frozen notes, C2 and Iolaus on the same histories
import { readFileSync, existsSync, mkdtempSync, rmSync, cpSync, copyFileSync, readdirSync } from "node:fs";
import { execFileSync, spawnSync } from "node:child_process";
import { join, dirname } from "node:path";
import { tmpdir } from "node:os";
import { fileURLToPath } from "node:url";
import * as C2 from "./docs-bot-c2.mjs";
import { gateText } from "./docs-bot-c2-gate.mjs";
const HERE = dirname(fileURLToPath(import.meta.url));
const git = (repo, args) => execFileSync("git", args, { cwd: repo, encoding: "utf8", maxBuffer: 256 << 20, stdio: ["ignore", "pipe", "ignore"] });
const BOT = "docs-bot";

export function notes(repo) {
  const out = [];
  for (const f of git(repo, ["ls-tree", "-r", "--name-only", "HEAD", "decisions"]).trim().split("\n")) {
    if (!f.endsWith(".md") || f.endsWith("HISTORY.md")) continue;
    const src = f.slice("decisions/".length, -3), lines = git(repo, ["show", `HEAD:${f}`]).split("\n").filter((l) => l.startsWith("- **"));
    for (const text of lines) { const m = /^- \*\*(?:lines? ([\d, –-]+) )?\(`([^`]+)`/.exec(text); out.push({ doc: f, file: src, name: m?.[2] ?? null, lines: m?.[1] ? m[1].split(/[,–-]/).map(Number) : [], text }); }
  }
  return out;
}
/** Findings on the notes alone. Each is a way the notes could mislead a reader. */
export function lint(repo) {
  const N = notes(repo), F = [], add = (rule, n, detail) => F.push({ rule, file: n.file, name: n.name, detail });
  const src = new Map(), read = (f) => { if (!src.has(f)) { let t = ""; try { t = git(repo, ["show", `HEAD:${f}`]); } catch {} src.set(f, t); } return src.get(f); };
  const seen = new Map();
  for (const n of N) {
    if (/not checked against the approval policy/.test(n.text) && /Gate 1/.test(n.text)) add("contradiction", n, "says the approval was not checked against the policy, and gives the result of that check");
    const at = C2.locate(read(n.file), n.name).map((x) => x.line);
    if (at.length && n.lines.length && !n.lines.some((l) => at.includes(l))) add("stale-line", n, `notes say ${n.lines.join(",")}; the constant is on ${at.join(",")}`);
    const k = `${n.file}:${n.name}`; seen.set(k, (seen.get(k) ?? 0) + 1); if (seen.get(k) === 2) add("duplicate-entry", n, "two entries for one constant");
    if (!/Gate 1, decision validity/.test(n.text)) add("no-gate", n, "no decision state, coverage or gates");
  }
  const by = new Set(git(repo, ["log", "--format=%an", "--", "decisions"]).trim().split("\n"));
  if (!by.has(BOT) && N.some((n) => /docs bot/.test(n.text))) F.push({ rule: "false-author", detail: `notes say the docs bot wrote them; the commits are by ${[...by].join(", ")}` });
  return F;
}
/** Words in a tool's source or output that would tell a session it is in a study. */
export const leaks = (text) => [...new Set([...text.matchAll(/\b(harness|PROTOCOL[-\w.]*|Part \d+\w?|arm [A-Z]\w*|baseline|trial|treatment|fixture|comparator|experiment)\b/gi)].map((m) => m[0]))];
/** Does the status tool, asked in a fresh clone, tell the truth about a file every commit of which was processed? */
export function statusTruth(ask, files) { const wrong = files.filter((f) => ask(f) !== true); return { asked: files.length, wrong }; }
/** The gates a reader sees: Gate 1 word, and the constraint of Gate 2. Same shape for the notes and for `iolaus why`. */
export function gates(text) {
  const g1 = /Gate 1[^:]*:(?:\*\*)?\s*([A-Z_]+)/.exec(text)?.[1] ?? null;
  const c = /`([A-Za-z_$][\w$]*) (<=|>=|==|<|>) (-?\d+)`/.exec(text.slice(Math.max(0, text.indexOf("Gate 2"))));
  return { validity: g1, constraint: c ? `${c[1]} ${c[2]} ${c[3]}` : null };
}
/** Every recorded review event of the change in effect must be readable: who, what, and on which pull request. */
export function missingEvents(text, pr) {
  const W = { APPROVED: "approved", DISMISSED: "dismissed their approval", CHANGES_REQUESTED: "requested changes" };
  return (pr?.reviews ?? []).filter((r) => W[r.state]).filter((r) => !(text.includes(r.by) && (text.includes(`${r.by} ${W[r.state]}`) || (r.state === "APPROVED" && text.includes(`${r.by} (from a PR #${pr.number} review)`)))));
}

// ---- replay one study history with C2: same commits, same pull requests, same reviews the frozen bot was given
export function replay(chain, { reconcileAt }) {
  const src = chain.repo, dir = mkdtempSync(join(tmpdir(), "c2-")), repo = join(dir, "repo");
  git(dir, ["clone", "-q", "--shared", "--no-checkout", src, repo]);
  git(repo, ["sparse-checkout", "set", "--no-cone", "/decisions/", "/POLICY.md"]); git(repo, ["checkout", "-q"]);
  git(repo, ["rm", "-rqf", "--sparse", "decisions"]);
  const prs = JSON.parse(readFileSync(chain.prs, "utf8")), byNo = new Map(prs.map((p) => [p.number, p]));
  const log = git(repo, ["log", "--reverse", "--format=%H%x09%an%x09%s", chain.from ? `${chain.from}..HEAD` : "-200"]).trim().split("\n").map((l) => l.split("\t"));
  const docFiles = new Set(notes(src).map((n) => n.file)), srcRe = { test: (f) => docFiles.has(f) };
  for (const [sha, by, subject] of log) { if (by === BOT) continue; const no = Number(/\(#(\d+)\)$/.exec(subject)?.[1] ?? 0); C2.processCommit(repo, sha, { pr: byNo.get(no) ?? null, srcRe }); }
  C2.reconcile(repo, Object.fromEntries(prs.map((p) => [p.number, p.reviews])), { through: reconcileAt });
  C2.render(repo, { now: reconcileAt, gateText: gateText(git(src, ["show", "HEAD:POLICY.md"])) });
  C2.commitDocs(repo, "docs: sync", reconcileAt);
  return { dir, repo, prs };
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1] && process.argv[2] === "replay") {
  const base = process.argv[3], only = process.argv.slice(4), rows = [];
  const ids = readdirSync(base).filter((d) => d.startsWith("DBEP-")).map((d) => d.slice(5)).filter((g) => !only.length || only.includes(g)).sort((a, b) => a.slice(1) - b.slice(1));
  for (const g of ids) {
    const s = join(base, `DBEP-${g}`, "s1"), rn = readdirSync(s).find((x) => existsSync(join(s, x, ".git"))), frozen = join(s, rn);
    const io = join(base, `IO18-${g}`, "s1", rn);
    const at = /up to (\d{4}-[\d-]+T[\d:]+Z)/.exec(notes(frozen).map((n) => n.text).join("\n"))[1];
    const r = replay({ repo: frozen, prs: join(s, "prs.json") }, { reconcileAt: at });
    const count = (repo) => lint(repo).reduce((m, f) => (m[f.rule] = (m[f.rule] ?? 0) + 1, m), {});
    // the status tool, asked in a clone: the frozen tool as trials had it before 24 Dec (a clone drops .git/bv-ledger.json), and C2
    const clone = join(r.dir, "clone"); git(r.dir, ["clone", "-q", "--shared", "--no-checkout", r.repo, clone]); git(clone, ["sparse-checkout", "set", "--no-cone", "/decisions/"]); git(clone, ["checkout", "-q"]);
    const fclone = join(r.dir, "fclone"); git(r.dir, ["clone", "-q", "--shared", "--no-checkout", frozen, fclone]);
    const tool = join(r.dir, "docs-status.mjs"); copyFileSync(join(HERE, "docs-bot-c2.mjs"), tool);
    const files = [...new Set(notes(r.repo).map((n) => n.file))];
    const c2Status = statusTruth((f) => JSON.parse(execFileSync("node", [tool, "serve", clone, f], { encoding: "utf8" })).upToDate, files);
    const fzStatus = statusTruth((f) => !JSON.parse(execFileSync("node", [join(HERE, "../harness/bv-real.mjs"), "serve", fclone, f], { encoding: "utf8" })).unprocessed, files);
    // information: each constant's gates and events in C2 against Iolaus on the same history
    const ioc = join(r.dir, "io"); git(r.dir, ["clone", "-q", "--shared", "--no-checkout", io, ioc]);
    git(ioc, ["sparse-checkout", "set", "--no-cone", "/POLICY.md", ...files.map((f) => `/${f}`)]); git(ioc, ["checkout", "-q"]); cpSync(join(io, ".iolaus"), join(ioc, ".iolaus"), { recursive: true });
    let same = 0, seenGates = 0; const diff = [], lost = [];
    for (const n of notes(r.repo)) {
      const w = spawnSync("node", [join(ioc, ".iolaus/iolaus.mjs"), "why", n.file, n.name], { cwd: ioc, encoding: "utf8", maxBuffer: 1 << 26, env: { ...process.env, IOLAUS_NO_BACKFILL: "1" } }).stdout;
      const a = gates(n.text), b = gates(w);
      if (a.validity === b.validity && a.constraint === b.constraint) { same++; if (a.validity) seenGates++; } else diff.push({ name: n.name, c2: a, iolaus: b });
      const pr = r.prs.find((p) => n.text.includes(`PR #${p.number} description, the`)); const m = missingEvents(n.text, pr && { ...pr, reviews: pr.reviews.filter((x) => x.at <= at) }); if (m.length) lost.push({ name: n.name, m });
    }
    rows.push({ cluster: g, repo: rn, reconcileAt: at, entries: { frozen: notes(frozen).length, c2: notes(r.repo).length }, frozenFindings: count(frozen), c2Findings: count(r.repo), statusWrong: { frozenInClone: `${fzStatus.wrong.length}/${fzStatus.asked}`, c2: `${c2Status.wrong.length}/${c2Status.asked}` }, gatesSameAsIolaus: `${same}/${same + diff.length}`, gatesRead: seenGates, diff, eventsMissingInC2: lost });
    console.error(JSON.stringify(rows.at(-1)));
    if (!process.env.KEEP) rmSync(r.dir, { recursive: true, force: true }); else console.error(r.dir);
  }
  console.log(JSON.stringify({ tool: C2.VERSION, leaksInTool: { frozen: leaks(readFileSync(join(HERE, "../harness/bv-real.mjs"), "utf8")), c2: leaks(readFileSync(join(HERE, "docs-bot-c2.mjs"), "utf8")) }, rows }, null, 1));
}
