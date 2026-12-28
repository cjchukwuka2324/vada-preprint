// Part 15b: bv.mjs pointed at docbot-real.mjs, source regex from DOCBOT_SRC.
// Part 14 (PROTOCOL-AMENDMENT-14.md): arm BV, a versioned provenance docs bot. It runs the unchanged docs bot
// (harness/docbot.mjs, prov style) on main, as BM does, and adds what review 3 asked a fair docs baseline to have:
//   - idempotence: a commit already processed is not processed again (ledger in .git/bv-ledger.json);
//   - version awareness: a commit is skipped when, for every package source file it touches, a newer commit (one that
//     has it as an ancestor) has already been recorded, so a late or replayed event cannot overwrite a newer reason;
//   - a freshness watermark: serve flags a source file whose last commit the bot has not processed.
//   node bv.mjs process <repo> <sha> <prFile|/dev/null>
//   node bv.mjs serve <repo> <srcPath>     -> {path, lastCommit, unprocessed}
import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { execFileSync, spawnSync } from "node:child_process";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
const HERE = dirname(fileURLToPath(import.meta.url));
const [cmd, repo, arg2, prFile] = process.argv.slice(2);
const git = (args) => execFileSync("git", args, { cwd: repo, encoding: "utf8", maxBuffer: 64 << 20 });
const ledgerPath = join(repo, ".git", "bv-ledger.json");
const load = () => existsSync(ledgerPath) ? JSON.parse(readFileSync(ledgerPath, "utf8")) : { processed: [], recorded: {} };
const isAncestor = (a, b) => spawnSync("git", ["merge-base", "--is-ancestor", a, b], { cwd: repo }).status === 0;
const SRC = new RegExp(process.env.DOCBOT_SRC ?? "^packages/[^/]+/src/.+\\.js$");
if (cmd === "process") {
  const L = load(), sha = git(["rev-parse", arg2]).trim();
  if (L.processed.includes(sha)) { console.log(JSON.stringify({ sha: sha.slice(0, 7), skipped: "already processed" })); process.exit(0); }
  const files = git(["show", "--format=", "--name-only", "-M", sha]).trim().split("\n").filter((f) => SRC.test(f));
  const newer = files.filter((f) => L.recorded[f] && L.recorded[f] !== sha && isAncestor(sha, L.recorded[f]));
  let ran = false;
  if (!files.length || newer.length < files.length) {
    execFileSync("node", [join(HERE, "docbot-real.mjs"), repo, sha, prFile ?? "/dev/null", "prov"], { encoding: "utf8", maxBuffer: 64 << 20 });
    ran = true;
    for (const f of files) if (!newer.includes(f)) L.recorded[f] = sha;
  }
  L.processed.push(sha);
  writeFileSync(ledgerPath, JSON.stringify(L));
  console.log(JSON.stringify({ sha: sha.slice(0, 7), ran, skippedAsOlder: newer }));
} else if (cmd === "serve") {
  const L = load();
  let last = null;
  try { last = git(["log", "-1", "--format=%H", "--", arg2]).trim() || null; } catch {}
  console.log(JSON.stringify({ path: arg2, lastCommit: last, unprocessed: Boolean(last && !L.processed.includes(last)) }));
} else console.error("usage: bv.mjs process <repo> <sha> <prFile> | serve <repo> <srcPath>");
