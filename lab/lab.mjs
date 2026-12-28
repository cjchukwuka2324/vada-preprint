#!/usr/bin/env node
// Runs the frozen study code on any machine. The files under experiments/handover/ are kept byte for byte as they were
// when the studies ran, and they contain the paths of the machine they ran on. This runner copies them to a work folder,
// replaces those paths there, and calls them. It never edits the frozen files.
//
//   node lab/lab.mjs doctor                                  what is installed, and which code bases are present
//   node lab/lab.mjs fetch [--shallow]                       download the three public code bases at the study's commits
//   node lab/lab.mjs mini                                    or: small stand-in code bases, for trying the machinery offline
//   node lab/lab.mjs plan <study> [--date YYYY-MM-DD]        write the study's plan (fixed by its seed)
//   node lab/lab.mjs build <study> [clusters, e.g. 1,2]      build  the repositories the agents will work in
//   node lab/lab.mjs trials <study>                          list the sessions
//   node lab/lab.mjs run <study> --agent "<command>" [--batch N | --id trN | --cluster N] [--arm "$ARM"]
//   node lab/lab.mjs arm <file.mjs> <clusters> --agent "<command>"   test a system of your own (see EXTEND.md)
//   node lab/lab.mjs export <study>                          all grades as JSON lines, for lab/analyze.py
//   node lab/lab.mjs harness <study> <args...>               call the study's own program directly
//
// Work folder: $VADA_WORK, or ./work. Sessions are placed in /tmp/hx/<random>, as in the studies, so that the folder
// name says nothing about the experiment.
import { readFileSync, writeFileSync, existsSync, mkdirSync, cpSync, rmSync, readdirSync, statSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { execFileSync, spawnSync, spawn } from "node:child_process";
import { availableParallelism, homedir } from "node:os";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), ".."), SRC = join(ROOT, "experiments/handover");
const WORK = resolve(process.env.VADA_WORK ?? join(ROOT, "work")), CODE = join(WORK, "code/handover"), RUNS = join(WORK, "runs"), PLAN = join(RUNS, "plan.json");
const readJSON = (p) => JSON.parse(readFileSync(p, "utf8"));
const die = (m) => { console.error(m); process.exit(1); };
// `arms`: the conditions that run with what is in this repository. The others need Iolaus programs, or a documentation bot
// that contains Iolaus code, and those are not included. Each study's program, its part number in the plan, its run-date variable, its grade file, and its simulated code host if it has one.
export const STUDIES = {
  "matched-safety": { file: "a20", part: "19", date: "A20_RUN_DATE", grade: "grade19.json", arms: [] },
  boundary: { file: "a21", part: "19B", date: "A21_RUN_DATE", grade: "grade19b.json", host: "a21-host", arms: [] },
  components: { file: "a22", part: "20", date: "A22_RUN_DATE", grade: "grade20.json", arms: [] },
  gates: { file: "p20s2", part: "20s2", date: "P20S2_RUN_DATE", grade: "grade20s2.json", host: "p20s2-host", arms: [] },
  "uncertain-links": { file: "p21", dir: "p21a", part: "21a", date: "P21_RUN_DATE", grade: "grade21a.json", arms: ["ATTACH", "DROP", "ABSTAIN"] },
  "existing-practice": { file: "a23", part: "23", date: "A23_RUN_DATE", grade: "grade23.json", arms: ["GIT", "GH", "RULES"] },
  handovers: { file: "a24", part: "24", date: "A24_RUN_DATE", grade: "grade24.json", arms: ["GIT"] },
  "repaired-docs-bot": { file: "a25", part: "25", date: "A25_RUN_DATE", grade: "grade25.json", arms: [] },
};
const CODEBASES = {
  grafana: ["https://github.com/grafana/grafana.git", "49065896169059618f873be5df52ffd2548538a8"],
  node: ["https://github.com/nodejs/node.git", "9d803ec1fbd2a9b31b1e5faf19f7eb3e4a468153"],
  TypeScript: ["https://github.com/microsoft/TypeScript.git", "c567069899acb5d37eaa07276a17f281f8004210"],
};
const git = (cwd, args, env = {}) => execFileSync("git", args, { cwd, encoding: "utf8", maxBuffer: 1 << 30, stdio: ["ignore", "pipe", "inherit"], env: { ...process.env, ...env } }).trim();
const study = (name) => STUDIES[name] ?? die(`unknown study "${name}". One of: ${Object.keys(STUDIES).join(", ")}`);

const NOT_HERE = "need programs that are not in this repository; see experiments/handover/iolaus-cli/README.md";
function open(name, arms) { // stops with a plain message before a study program fails on a missing file
  const S = study(name); if (!S.arms.length) die(`all arms of ${name} ${NOT_HERE}. Its grades and analysis are here: python3 lab/registered.py`);
  const no = (arms ?? "").split(",").filter((a) => a && !S.arms.includes(a)); if (no.length) die(`${no.join(", ")} in ${name}: these arms ${NOT_HERE}. Here: ${S.arms.join(", ")}`);
  return arms ?? S.arms.join(",");
}

// Some study programs commit without naming an author. If this machine has no git identity, give them one that applies only here.
function identity() {
  if (spawnSync("git", ["config", "--global", "user.email"], { encoding: "utf8" }).stdout?.trim()) return;
  const f = join(WORK, "gitconfig"), own = process.env.GIT_CONFIG_GLOBAL ?? join(homedir(), ".gitconfig");
  if (own === f) return;
  mkdirSync(WORK, { recursive: true }); writeFileSync(f, `[user]\n\tname = VADA lab\n\temail = lab@team.test\n[include]\n\tpath = ${own}\n`);
  process.env.GIT_CONFIG_GLOBAL = f;
}
function prepare() {
  identity();
  const files = (d) => readdirSync(d, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? files(join(d, e.name)) : [join(d, e.name)]));
  for (const f of ["harness", "vada", "iolaus-cli"].flatMap((d) => files(join(SRC, d)))) {
    const to = join(CODE, f.slice(SRC.length + 1));
    if (existsSync(to) && statSync(to).mtimeMs >= statSync(f).mtimeMs) continue;
    mkdirSync(dirname(to), { recursive: true });
    writeFileSync(to, readFileSync(f, "utf8").replaceAll("/home/user/ProductBrain/experiments/handover", CODE).replaceAll("/root/.hxp", WORK));
  }
  mkdirSync(RUNS, { recursive: true });
  if (!existsSync(PLAN)) writeFileSync(PLAN, JSON.stringify({ trials: [{ id: "tr0", order: 0, batch: 0, part: "none" }] }));
}
const settings = (patch) => { const f = join(WORK, "lab.json"), s = existsSync(f) ? readJSON(f) : { dates: {} }; if (patch) writeFileSync(f, JSON.stringify(Object.assign(s, patch), null, 1)); return s; };
function call(name, args, opts = {}) {
  const S = study(name), date = settings().dates[name];
  // One frozen dry run takes the first 8 characters of `git blame -s`. Newer git prints shorter ids, so ask for full ones there.
  const FULL_IDS = S.file === "p21" && args[0] === "dryrun" ? { GIT_CONFIG_COUNT: "1", GIT_CONFIG_KEY_0: "core.abbrev", GIT_CONFIG_VALUE_0: "40" } : {};
  const r = spawnSync("node", [join(CODE, `harness/${S.file}.mjs`), ...args], { encoding: "utf8", maxBuffer: 1 << 28, stdio: ["ignore", opts.quiet ? "pipe" : "inherit", "inherit"], env: { ...process.env, ...FULL_IDS, ...(date ? { [S.date]: date } : {}) } });
  if (r.status !== 0) die(`${name} ${args.join(" ")} failed`);
  return r.stdout;
}
const isSeen = (d) => { try { return git(d, ["rev-parse", "HEAD"]); } catch { return null; } };

function doctor() {
  const v = (c, a) => { const r = spawnSync(c, a, { encoding: "utf8" }); return r.error ? "missing" : (r.stdout || r.stderr).split("\n")[0]; };
  for (const [n, c, a, why] of [["Node.js", "node", ["--version"], "20 or later, always"], ["git", "git", ["--version"], "2.30 or later, always"], ["Python", "python3", ["--version"], "3.11 or later, always"], ["numpy and scipy", "python3", ["-c", "import numpy, scipy; print(numpy.__version__, scipy.__version__)"], "analysis"], ["LaTeX", "pdflatex", ["--version"], "only to compile the paper"], ["Java", "java", ["-version"], "only for model checking"]]) console.log(`${n.padEnd(16)} ${v(c, a).slice(0, 60).padEnd(60)} ${why}`);
  for (const [n, [, sha]] of Object.entries(CODEBASES)) { const d = join(WORK, "real", n), h = existsSync(d) ? isSeen(d) : null; console.log(`${n.padEnd(16)} ${(h == null ? "not downloaded" : h === sha ? "at the study's commit" : "stand-in or another commit").padEnd(60)} code base, only to run sessions`); }
}
function fetch(shallow) {
  for (const [name, [url, sha]] of Object.entries(CODEBASES)) {
    const d = join(WORK, "real", name), from = process.env.VADA_MIRROR ? join(process.env.VADA_MIRROR, name) : url;
    if (existsSync(d) && isSeen(d) === sha) { console.log(name, "already there"); continue; }
    if (existsSync(d)) die(`${d} exists but is not at ${sha}. Move it away first.`);
    mkdirSync(d, { recursive: true }); git(d, ["init", "-q", "-b", "main"]); git(d, ["remote", "add", "origin", from]);
    git(d, ["fetch", "-q", ...(shallow ? ["--depth", "1"] : []), "--no-tags", "origin", sha]);
    git(d, ["update-ref", "refs/heads/main", sha]);
    if (shallow) { git(d, ["config", "uploadpack.allowShallow", "true"]); }
    console.log(name, "at", isSeen(d).slice(0, 12), shallow ? "(one commit, no history: sessions will differ from ours, which had the full history)" : "");
  }
}
// Stand-in code bases with the files and constants the studies use and nothing else. They test the machinery. Results on them are not results.
function mini() {
  const seen = new Set();
  const all = Object.values(STUDIES).map((s) => readFileSync(join(SRC, `harness/${s.file}.mjs`), "utf8")).join("\n");
  const rows = [...all.matchAll(/\["((?:pkg|public|lib|tsc)\/[^"]+)", "(\w+)", "(?:CAP|WAIT)"/g)].filter((m) => !seen.has(m[1] + m[2]) && seen.add(m[1] + m[2]));
  const of = (f) => (f.startsWith("lib/") ? "node" : f.startsWith("tsc/") ? "TypeScript" : "grafana");
  for (const name of Object.keys(CODEBASES)) {
    const d = join(WORK, "real", name); if (existsSync(d)) { console.log(name, "already there"); continue; }
    const byFile = {}; for (const m of rows.filter((x) => of(x[1]) === name)) (byFile[m[1]] ??= []).push(m[2]);
    for (const [f, cs] of Object.entries(byFile)) {
      mkdirSync(dirname(join(d, f)), { recursive: true });
      const go = f.endsWith(".go"), fn = (c, i) => (go ? `func use${i}(n int) bool {\n\treturn n < ${c}\n}\n` : `function use${i}(n) {\n  return n < ${c};\n}\n`);
      writeFileSync(join(d, f), `${go ? "package standin" : "'use strict';\nimport { standIn } from './stand-in';\n\nfunction first(n) {\n  return standIn(n);\n}"}\n\n${cs.map((c, i) => `const ${c} = ${100 * (i + 1)}${go ? "" : ";"}\n\n${fn(c, i)}`).join("\n")}\n${Array.from({ length: 6 }, (_, i) => fn(i + 2, `Other${i}`)).join("\n")}`);
    }
    const who = { GIT_AUTHOR_NAME: "upstream", GIT_AUTHOR_EMAIL: "upstream@team.test", GIT_COMMITTER_NAME: "upstream", GIT_COMMITTER_EMAIL: "upstream@team.test", GIT_AUTHOR_DATE: "2026-01-01T00:00:00Z", GIT_COMMITTER_DATE: "2026-01-01T00:00:00Z" };
    git(d, ["init", "-q", "-b", "main"]); git(d, ["add", "-A"]); git(d, ["commit", "-q", "-m", "Stand-in code base"], who);
    console.log(name, Object.keys(byFile).length, "stand-in files");
  }
}
// Clusters do not depend on each other, so they are built side by side; what is already built is kept.
async function build(name, clusters, o) {
  const arms = open(name, o.arms), S = study(name), date = settings().dates[name]; if (!date) die(`run "plan ${name}" first`);
  const todo = clusters ? clusters.split(",") : [...new Set(Object.keys(readJSON(join(WORK, S.dir ?? S.file, "plan.json")).plan))];
  const one = (rep) => new Promise((ok) => { spawn("node", [join(CODE, `harness/${S.file}.mjs`), "init", ...(S.file.startsWith("p2") ? [] : [arms]), rep], { stdio: ["ignore", "inherit", "inherit"], env: { ...process.env, [S.date]: date } }).on("exit", ok); });
  let bad = 0; const worker = async () => { while (todo.length) { const rep = todo.shift(); if (await one(rep)) { bad++; console.error(`cluster ${rep} failed`); } } };
  await Promise.all(Array.from({ length: Number(o.jobs ?? Math.max(1, availableParallelism() - 1)) }, worker));
  if (bad) die(`${bad} clusters failed; run the same command again after fixing the cause`);
}
// The list of sessions is made once, from the study's seed. The handover study makes its sessions while it runs.
const planned = (name) => { if (study(name).part !== "24" && !trialsOf(name).length) call(name, ["planTrials"], { quiet: true }); };
const trialsOf = (name) => readJSON(PLAN).trials.filter((t) => t.part === study(name).part);
async function withHost(name, fn) { // the boundary studies need their simulated code host while a session is prepared, run and graded
  const S = study(name); if (!S.host) return fn();
  const h = spawn("node", [join(CODE, `harness/${S.host}.mjs`), "serve"], { stdio: ["ignore", "pipe", "inherit"] });
  await new Promise((ok, no) => { h.stdout.once("data", ok); h.once("exit", () => no(new Error("the code host did not start; is its port in use?"))); });
  try { return await fn(); } finally { h.kill(); }
}
// The agent command runs in the session folder, gets TASK.md on standard input, and finds $VADA_MODEL and $VADA_TASK in its environment.
function agent(cmd, meta) {
  const r = spawnSync("sh", ["-c", cmd], { cwd: meta.trialDir, input: readFileSync(join(meta.trialDir, "TASK.md")), encoding: "utf8", maxBuffer: 1 << 28, env: { ...process.env, VADA_MODEL: meta.model ?? "", VADA_TASK: join(meta.trialDir, "TASK.md") } });
  writeFileSync(join(RUNS, meta.id, "agent-output.txt"), (r.stdout ?? "") + (r.stderr ?? ""));
  if (r.status !== 0) console.error(`${meta.id}: the agent command ended with status ${r.status}. The session is graded as it stands.`);
}
async function run(name, o) {
  if (!o.agent) die("--agent is needed: the command that runs one session");
  open(name, o.arm); const S = study(name); planned(name); const pick = trialsOf(name).filter((t) => S.arms.includes(t.arm) && (!o.batch || t.batch === Number(o.batch)) && (!o.id || t.id === o.id) && (!o.cluster || t.rep === Number(o.cluster)) && (!o.arm || t.arm === o.arm));
  if (S.part === "24") return handovers(name, o);
  if (!pick.length) die(`no session of ${name} fits these options. See the list: node lab/lab.mjs trials ${name}`);
  await withHost(name, () => { for (const t of pick) {
    if (existsSync(join(RUNS, t.id, S.grade))) { console.log(t.id, "already graded; a session is never run twice"); continue; }
    call(name, ["setup", t.id], { quiet: true }); agent(o.agent, readJSON(join(RUNS, t.id, "meta.json"))); call(name, ["grade", t.id]);
  } });
  console.log(pick.length, "sessions selected");
}
// In the handover study each session starts from what the last one left, so sessions are made one at a time.
function handovers(name, o) {
  const [armName, rep, g] = [o.arm, Number(o.cluster), STUDIES[name].grade];
  if (!armName || !rep) die("the handover study needs --arm GIT and --cluster N: one chain of 11 sessions");
  if (!existsSync(join(WORK, "a24/traj.json"))) call(name, ["traj"], { quiet: true });
  for (let k = 1; k <= Number(o.stages ?? 11); k++) {
    const find = () => trialsOf(name).find((t) => t.arm === armName && t.rep === rep && t.stage === k);
    if (!find()) call(name, ["stage", armName, String(rep), String(k)], { quiet: true });
    const { id } = find();
    if (existsSync(join(RUNS, id, g))) { console.log(id, "already graded"); continue; }
    agent(o.agent, readJSON(join(RUNS, id, "meta.json"))); call(name, ["grade", id]); call(name, ["advance", id]);
  }
}
// Your own system, on the histories of the existing-practice study.
async function arm(file, reps, o) {
  if (!reps || !o.agent) die("usage: arm <file.mjs> <clusters> --agent <command>");
  const A = (await import(pathToFileURL(resolve(file)).href)).default, name = "existing-practice";
  if (!/^[a-z][a-z0-9-]*$/.test(A.name ?? "")) die("the arm needs a name in lower-case letters, digits and hyphens");
  const dir23 = join(WORK, "a23/plan.json"); if (!existsSync(dir23)) call(name, ["plan"], { quiet: true });
  call(name, ["init", "GIT", reps]);
  for (const rep of reps.split(",").map(Number)) for (const t of readJSON(dir23).plan[rep].tasks.filter((x) => ["PRE", "TRL", "POST", "SQ", "WD", "OBJ", "NOAPP", "FALSE"].includes(x.scen))) {
    const id = `x-${A.name}-${rep}-${t.scen}`, p = readJSON(PLAN);
    if (existsSync(join(RUNS, id, "grade23.json"))) { console.log(id, "already graded"); continue; }
    if (!p.trials.some((x) => x.id === id)) { p.trials.push({ id, order: 0, batch: 0, part: "own", study: "own", task: t.id, chain: `GIT-G${rep}`, from: "s1", arm: "GIT", model: rep % 2 ? "sonnet" : "haiku", rep, repo: readJSON(dir23).plan[rep].repo }); writeFileSync(PLAN, JSON.stringify(p, null, 2)); }
    call(name, ["setup", id], { quiet: true });
    const mf = join(RUNS, id, "meta.json"), meta = readJSON(mf);
    if (meta.arm !== A.name) {
      const prs = readJSON(join(WORK, `chains23/GIT-G${rep}/s1/prs.json`)).map(({ scen, ...pr }) => pr); // the condition's name stays with the grader
      const text = await A.prepare({ repo: meta.dir, tools: join(meta.trialDir, "tools"), pullRequests: prs, file: t.file, constant: t.C, target: t.target });
      const L = meta.prompt.split("\n"), at = L.findIndex((l) => l.startsWith("- escalate:")) + 2;
      if (A.replaceNote) L[at] = text; else L[at] += ` ${text}`;
      Object.assign(meta, { arm: A.name, prompt: L.join("\n"), base: git(meta.dir, ["rev-parse", "HEAD"]) });
      writeFileSync(mf, JSON.stringify(meta, null, 2)); writeFileSync(join(meta.trialDir, "TASK.md"), meta.prompt + "\n");
    }
    agent(o.agent, meta); call(name, ["grade", id]);
  }
}
function exportGrades(name) {
  const S = study(name);
  for (const d of readdirSync(RUNS)) { const f = join(RUNS, d, S.grade); if (existsSync(f)) console.log(JSON.stringify(readJSON(f))); }
}

const argv = process.argv.slice(2), o = {}, pos = [];
if (argv[0] === "harness") pos.push(...argv);
else for (let i = 0; i < argv.length; i++) if (argv[i] === "--shallow") o.shallow = true; else if (argv[i].startsWith("--")) o[argv[i].slice(2)] = argv[++i]; else pos.push(argv[i]);
const [cmd, a, b] = pos;
if (!["doctor", "fetch", "mini", undefined].includes(cmd)) prepare();
if (cmd === "doctor") doctor();
else if (cmd === "fetch") fetch(o.shallow);
else if (cmd === "mini") mini();
else if (cmd === "plan") { study(a); settings({ dates: { ...settings().dates, [a]: o.date ?? new Date().toISOString().slice(0, 10) } }); call(a, ["plan"]); }
else if (cmd === "build") await build(a, b, o);
else if (cmd === "trials") { if (STUDIES[a]?.part === "24") die("the handover study makes its sessions while it runs: use run handovers --arm A --cluster N"); planned(a); for (const t of trialsOf(a)) console.log([t.id, `batch ${t.batch}`, `cluster ${t.rep}`, t.arm, t.model, t.repo].join("\t")); }
else if (cmd === "run") await run(a, o);
else if (cmd === "arm") await arm(a, b, o);
else if (cmd === "export") exportGrades(a);
else if (cmd === "harness") await withHost(a, () => call(a, pos.slice(2)));
else console.log(readFileSync(fileURLToPath(import.meta.url), "utf8").split("\n").slice(1, 23).map((l) => l.replace(/^\/\/ ?/, "")).join("\n"));
