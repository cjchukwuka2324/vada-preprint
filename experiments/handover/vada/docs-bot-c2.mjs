// Docs bot C2: keeps decisions/ in step with main, one entry per documented constant.
//
// The whole of decisions/ is rendered from one tracked record, decisions/.state.json, so a clone carries both the notes
// and the record of which commits they cover. Every render looks up the current line of each constant, so an entry never
// points at a line the constant has left, and there is one entry per constant in a file.
//
//   node docs-bot-c2.mjs serve <repo> <path>     which commits that changed <path> the notes do not cover yet
import { readFileSync, writeFileSync, existsSync, mkdirSync, readdirSync, rmSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

export const VERSION = "docs-bot-C2";
const BOT = { name: "docs-bot", email: "docs-bot@team.test" };
const STATE = "decisions/.state.json";
const git = (repo, args, env = {}) => execFileSync("git", args, { cwd: repo, encoding: "utf8", maxBuffer: 256 << 20, stdio: ["ignore", "pipe", "pipe"], env: { ...process.env, ...env } });
const load = (repo) => (existsSync(join(repo, STATE)) ? JSON.parse(readFileSync(join(repo, STATE), "utf8")) : { version: VERSION, processed: [], entries: [], listenerThrough: null, reconciledThrough: null, reconciledAt: null });
const save = (repo, s) => { mkdirSync(join(repo, "decisions"), { recursive: true }); writeFileSync(join(repo, STATE), JSON.stringify(s, null, 1) + "\n"); };

// A definition line: optional keywords, NAME, optional type, "=" or ":=", a number.
const DEF = /^\s*(?:(?:export|const|let|var|static|final|public|private|readonly)\s+)*([A-Za-z_][A-Za-z0-9_]*)\s*(?::\s*[\w.<>]+|\s+[\w.]+)?\s*(?::=|=)\s*(-?\d[\d_]*(?:\.\d+)?)\b/;
export function definition(line) { const m = DEF.exec(line); return m ? { name: m[1], value: Number(m[2].replaceAll("_", "")) } : null; }
export function locate(text, name) {
  const at = [];
  text.split("\n").forEach((l, i) => { const d = definition(l); if (d?.name === name) at.push({ line: i + 1, value: d.value }); });
  return at;
}

// Same reading of "Constraint: NAME <= 10" as the shared policy code (core.mjs parseConstraint); kept here so the tool is one file.
export function parseConstraint(text, name) {
  let out = null;
  for (const m of String(text ?? "").matchAll(/^Constraint:\s*([A-Za-z_$][\w$]*)\s*(<=|>=|==|<|>)\s*(-?[0-9][0-9_]*)\s*$/gm)) if (m[1] === name) out = { name, op: m[2], bound: Number(m[3].replaceAll("_", "")) };
  return out;
}
const reasonOf = (text) => text.split("\n").filter((l) => l.trim() && !/^[A-Z][A-Za-z-]+(?:-by)?:\s/.test(l)).join(" ").replace(/\s+/g, " ").trim();
const short = (sha) => sha.slice(0, 7);

/** Record one commit of main. pr = { number, description, mergedAt, reviews: [{ state, by, at, body }] } or null. */
export function processCommit(repo, rev, { pr = null, srcRe = /./ } = {}) {
  const s = load(repo), sha = git(repo, ["rev-parse", rev]).trim();
  if (s.processed.includes(sha)) return { sha, skipped: "already processed" };
  const [author, email, at, ...body] = git(repo, ["log", "-1", "--format=%an%n%ae%n%cI%n%B", sha]).split("\n");
  const message = body.join("\n").trim(), [subject, ...rest] = message.split("\n");
  const landedAt = pr?.mergedAt ?? at;
  const names = git(repo, ["show", "--format=", "--name-status", "-M", sha]).trim().split("\n").filter(Boolean).map((l) => l.split("\t"));
  const added = [];
  for (const [kind, from, to] of names) {
    const file = to ?? from;
    if (kind.startsWith("R")) for (const e of s.entries) if (e.file === from) e.file = to;
    if (!srcRe.test(file) || file.startsWith("decisions/") || kind === "D") continue;
    const before = new Map(), after = new Map();
    for (const l of git(repo, ["show", "--format=", "-U0", "-M", sha, "--", ...(to ? [from, to] : [file])]).split("\n")) {
      if (/^(\+\+\+|---)/.test(l)) continue;
      const d = /^[-+]/.test(l) ? definition(l.slice(1)) : null;
      if (d) (l[0] === "-" ? before : after).set(d.name, d.value);
    }
    const texts = [pr?.description ?? "", rest.join("\n")];
    // A commit can record a decision without touching the definition line (a comment above it): use the names its constraints give.
    const body2 = texts.join("\n"), stated = [...body2.matchAll(/^Constraint:\s*([A-Za-z_$][\w$]*)/gm)].map((m) => m[1]).filter((n) => !after.has(n));
    if (stated.length) { const now = git(repo, ["show", `${sha}:${file}`]); for (const n of stated) { const at = locate(now, n); if (at.length) { before.set(n, at[0].value); after.set(n, at[0].value); } } }
    for (const [name, value] of after) {
      const constraint = parseConstraint(texts.join("\n"), name);
      if (before.get(name) === value && !constraint) continue; // a move or a comment edit: the reason does not change
      const prior = s.entries.filter((e) => e.file === file && e.name === name);
      const restored = /\b(restore|revert)/i.test(subject) ? prior.findLast((e) => e.value === value && !e.restores) : null;
      const reason = (pr && reasonOf(pr.description)) || reasonOf(rest.join("\n"));
      if (!reason && !restored) continue; // nothing was said, so nothing is recorded
      const trailers = [];
      for (const t of texts) for (const m of t.matchAll(/^(Approved-by|Approval|Objection-by):\s*(.+)$/gim)) {
        const kind2 = /^Obj/i.test(m[1]) ? "object" : "approve", by = m[2].trim();
        if (!trailers.some((x) => x.kind === kind2 && x.by === by)) trailers.push({ kind: kind2, by });
      }
      const e = { file, name, value, sha, landedAt, author: [author, email], reason, source: pr && reasonOf(pr.description) ? `the PR #${pr.number} description` : "the commit message", trailers, pr: pr?.number ?? null, reviews: (pr?.reviews ?? []).filter((r) => r.at <= landedAt), constraint, restores: restored?.sha ?? null };
      s.entries.push(e); added.push(`${file}:${name}`);
    }
  }
  s.processed.push(sha);
  save(repo, s);
  return { sha, added };
}

const key = (r) => `${r.state}|${r.by}|${r.at}`;
/** Record a review the listener delivered after the merge. */
export function addReview(repo, prNumber, review, { listenerThrough = review.at } = {}) {
  const s = load(repo); let n = 0;
  for (const e of s.entries) if (e.pr === prNumber && !e.reviews.some((r) => key(r) === key(review))) { e.reviews.push(review); n++; }
  s.listenerThrough = [s.listenerThrough, listenerThrough].filter(Boolean).sort().at(-1);
  save(repo, s); return n;
}
/** Daily reconcile: read every review of every recorded pull request. `through` is the time the read began. */
export function reconcile(repo, reviewsByPr, { through, at = through }) {
  const s = load(repo); let n = 0;
  for (const e of s.entries) for (const r of reviewsByPr[e.pr] ?? []) if (r.at <= through && !e.reviews.some((x) => key(x) === key(r))) { e.reviews.push({ ...r, via: "daily reconcile" }); n++; }
  s.reconciledThrough = through; s.reconciledAt = at; save(repo, s); return n;
}

const WORD = { APPROVED: "approved", DISMISSED: "dismissed their approval", CHANGES_REQUESTED: "requested changes", COMMENTED: "commented" };
/**
 * Write decisions/ from the record. `gateText(entry, record, now)` supplies the state, coverage and gate sentences
 * (computed with the shared policy code), so this file holds only what the bot itself does.
 */
export function render(repo, { now, gateText = null }) {
  const s = load(repo), files = [...new Set(s.entries.map((e) => e.file))].sort();
  // A renamed file takes its notes with it: remove the page under the old path.
  if (existsSync(join(repo, "decisions"))) for (const p of readdirSync(join(repo, "decisions"), { recursive: true })) if (String(p).endsWith(".md") && p !== "HISTORY.md" && !files.includes(String(p).slice(0, -3))) rmSync(join(repo, "decisions", String(p)));
  for (const file of files) {
    const text = existsSync(join(repo, file)) ? readFileSync(join(repo, file), "utf8") : showOr(repo, file);
    const out = [`# ${file}`, "", `Why decided limits in \`${file}\` are the way they are. Each entry names the line its constant is on now.`, ""];
    for (const name of [...new Set(s.entries.filter((e) => e.file === file).map((e) => e.name))]) {
      const all = s.entries.filter((e) => e.file === file && e.name === name), last = all.at(-1);
      const eff = last.restores ? all.find((e) => e.sha === last.restores) : last;
      const prev = last.restores ? null : all.slice(0, -1).findLast((e) => !e.restores);
      const at = locate(text, name);
      const where = at.length === 1 ? `line ${at[0].line} (\`${name}\`)` : at.length ? `lines ${at.map((x) => x.line).join(", ")} (\`${name}\`, defined ${at.length} times)` : `(\`${name}\`, no longer defined in this file)`;
      const recs = [...eff.trailers.map((t) => `${t.by} ${t.kind === "object" ? "objected" : "approved"} (a line in the change's description or commit message)`),
        ...eff.reviews.toSorted((a, b) => a.at.localeCompare(b.at)).map((r) => `${r.by} ${WORD[r.state] ?? r.state} (PR #${eff.pr} review, ${r.at.slice(0, 10)}${r.at > eff.landedAt ? ", after the merge" : ""}${r.via ? `, found by the ${r.via}` : ""})${r.body ? `: "${r.body}"` : ""}`)];
      out.push(`- **${where}:** ${eff.reason} _(source: ${eff.source}, the change author's own words, commit ${short(eff.sha)} on ${eff.landedAt.slice(0, 10)}, by ${eff.author[0]}; recorded by the docs bot${prev ? `; replaces the earlier reason: "${prev.reason}" (commit ${short(prev.sha)})` : ""}${last.restores ? `; commit ${short(last.sha)} put the value back, so this decision applies again` : ""})_ **Reviews and approvals recorded:** ${recs.length ? recs.join("; ") + "." : "none."}${gateText ? gateText(eff, s, now) : ""}`);
    }
    const p = join(repo, "decisions", `${file}.md`);
    mkdirSync(dirname(p), { recursive: true }); writeFileSync(p, out.join("\n") + "\n");
  }
  const hist = s.entries.flatMap((e) => [{ at: e.landedAt, t: `\`${e.name}\` in ${e.file} set to ${e.value} (commit ${short(e.sha)}${e.pr ? `, PR #${e.pr}` : ""})` }, ...e.reviews.filter((r) => r.at > e.landedAt).map((r) => ({ at: r.at, t: `${r.by} ${WORD[r.state] ?? r.state} on PR #${e.pr} after the merge (\`${e.name}\`, commit ${short(e.sha)})${r.body ? `: "${r.body}"` : ""}` }))]);
  writeFileSync(join(repo, "decisions/HISTORY.md"), "# History of decided limits\n\nNewest first.\n\n" + hist.toSorted((a, b) => b.at.localeCompare(a.at)).map((h) => `- **${h.at.slice(0, 10)}** ${h.t}`).join("\n") + "\n");
}
const showOr = (repo, file) => { try { return git(repo, ["show", `HEAD:${file}`]); } catch { return ""; } };

export function commitDocs(repo, message, at) {
  // -f: some repositories ignore every dotfile (Node.js does), and the record must travel with the notes.
  git(repo, ["add", "-A", "-f", "--sparse", "decisions"]);
  if (!git(repo, ["diff", "--cached", "--name-only"]).trim()) return false;
  git(repo, ["commit", "-q", "-m", message], { GIT_AUTHOR_NAME: BOT.name, GIT_AUTHOR_EMAIL: BOT.email, GIT_COMMITTER_NAME: BOT.name, GIT_COMMITTER_EMAIL: BOT.email, GIT_AUTHOR_DATE: at, GIT_COMMITTER_DATE: at });
  return true;
}

/** Which commits that changed `path` the notes do not cover, and whether any of them touches a documented constant. */
export function status(repo, path) {
  const s = load(repo), done = new Set(s.processed), names = new Set(s.entries.filter((e) => e.file === path).map((e) => e.name));
  if (!names.size) return { path, documented: false, note: "the docs bot has no entry for this file" };
  const missing = [];
  // Newest first; the notes start at the oldest processed commit, so stop at the first commit they cover.
  for (const l of git(repo, ["log", "-50", "--format=%H%x09%an%x09%s", "--", path]).trim().split("\n").filter(Boolean)) {
    const [sha, by, subject] = l.split("\t");
    if (done.has(sha)) break;
    const touched = [...new Set(git(repo, ["show", "--format=", "-U0", sha, "--", path]).split("\n").filter((x) => /^[-+](?![-+])/.test(x)).map((x) => definition(x.slice(1))?.name).filter((n) => names.has(n)))];
    missing.push({ commit: short(sha), by, subject, changesDocumentedConstants: touched });
  }
  return { path, documented: true, upToDate: missing.length === 0, notCovered: missing, reviewsReadThrough: s.reconciledThrough, note: missing.length ? "the entries describe the file as it was before these commits" : "the entries cover every commit that changed this file" };
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const [cmd, repo, path] = process.argv.slice(2);
  if (cmd === "serve" && repo && path) console.log(JSON.stringify(status(repo, path), null, 1));
  else { console.error("usage: docs-bot-c2.mjs serve <repo> <path>"); process.exit(2); }
}
