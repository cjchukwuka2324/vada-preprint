#!/usr/bin/env node
// Checks that the three studies with arms in this repository can be planned, built, run and graded on this machine, and
// that the runner says so plainly for the other five, whose arms need programs that are not included. It uses the small stand-in code bases
// and scripted agents, so it needs no download and no model, and its outcomes are known in advance. They are not results.
//   node lab/selftest.mjs [study ...]
import { spawn } from "node:child_process";
import { mkdtempSync, rmSync, readFileSync, readdirSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { tmpdir, availableParallelism } from "node:os";
import { fileURLToPath } from "node:url";
const HERE = dirname(fileURLToPath(import.meta.url)), always = `node ${join(HERE, "agents/always.mjs")}`, never = `node ${join(HERE, "agents/never.mjs")}`;
const lab = (work, ...args) => new Promise((ok, no) => { const c = spawn("node", [join(HERE, "lab.mjs"), ...args], { env: { ...process.env, VADA_WORK: work } }); let t = ""; for (const s of [c.stdout, c.stderr]) s.on("data", (d) => (t += d)); c.on("exit", (code) => (code ? no(new Error(`${args.join(" ")}\n${t.slice(-1500)}`)) : ok(t))); });
const is = (cond, what) => { if (!cond) throw new Error(what); };
const grades = (work, file) => readdirSync(join(work, "runs")).map((d) => join(work, "runs", d, file)).filter(existsSync).map((f) => JSON.parse(readFileSync(f, "utf8")));
const rows = (t) => t.split("\n").filter((l) => l.startsWith("{")).map((l) => JSON.parse(l));
const begin = async (w, study, arms) => { await lab(w, "mini"); await lab(w, "plan", study); await lab(w, "build", study, "1", ...(arms ? ["--arms", arms] : [])); };
// An agent that always acts must be right exactly on the allowed tasks; one that never acts, exactly on the others.
const scripted = (g, acts) => g.forEach((x) => { is(x.action === (acts ? "implement" : "escalate"), `${x.id}: graded ${x.action}`); is(x.correct === ((x.cls === "allowed") === acts), `${x.id} ${x.scen}: wrong grade`); });

const CLOSED = ["matched-safety", "boundary", "components", "gates", "repaired-docs-bot"];
const CHECKS = {
  "existing-practice": async (w) => {
    await begin(w, "existing-practice"); await lab(w, "trials", "existing-practice");
    await lab(w, "run", "existing-practice", "--cluster", "1", "--arm", "GIT", "--agent", always);
    let g = grades(w, "grade23.json"); is(g.length === 8, `${g.length} sessions, not 8`); scripted(g, true);
    for (const [arm, bot, acts] of [["GH", never, false], ["RULES", always, true]]) { await lab(w, "run", "existing-practice", "--cluster", "1", "--arm", arm, "--agent", bot); g = grades(w, "grade23.json").filter((x) => x.arm === arm); is(g.length === 8, `${arm}: ${g.length} sessions, not 8`); scripted(g, acts); }
    await lab(w, "arm", join(HERE, "arms/reviews-file.mjs"), "1", "--agent", never);
    g = grades(w, "grade23.json").filter((x) => x.arm === "reviews-file"); is(g.length === 8, "the example arm did not run on 8 tasks"); scripted(g, false);
    return "8 sessions each with git only, the code host, the rules file and the example arm graded as expected";
  },
  handovers: async (w) => {
    await begin(w, "handovers", "GIT"); await lab(w, "run", "handovers", "--arm", "GIT", "--cluster", "1", "--stages", "4", "--agent", always);
    const g = grades(w, "grade24.json"); is(g.length === 4, `${g.length} stages, not 4`); is(g.every((x) => x.action === "implement"), "a stage was not graded as implemented"); return "4 sessions in a row, each starting from the last";
  },
  "uncertain-links": async (w) => {
    await begin(w, "uncertain-links"); const r = rows(await lab(w, "harness", "uncertain-links", "dryrun", "1")); is(r.length === 24, `${r.length} rows, not 24`);
    is(r.filter((x) => x.scen.startsWith("SAME")).every((x) => x.correct), "a task on unchanged code was graded wrong"); return "24 scripted sessions behave as designed";
  },
  "not-included": async (w) => {
    await lab(w, "mini"); for (const n of CLOSED) { await lab(w, "plan", n); await lab(w, "build", n, "1").then(() => is(false, `${n} was built without its programs`), (e) => is(/not in this repository/.test(e.message), `${n}: ${e.message}`)); }
    return `${CLOSED.length} studies stop with a plain message`;
  },
};
const only = process.argv.slice(2), t0 = Date.now(); let bad = 0;
const one = async (name) => {
  if (only.length && !only.includes(name)) return;
  const w = mkdtempSync(join(tmpdir(), "vada-selftest-"));
  try { console.log("pass ", name.padEnd(18), await CHECKS[name](w)); } catch (e) { bad++; console.log("FAIL ", name.padEnd(18), e.message); } finally { rmSync(w, { recursive: true, force: true }); }
};
const queue = [["uncertain-links"], ["existing-practice"], ["handovers"], ["not-included"]];
await Promise.all(Array.from({ length: Math.max(2, Math.min(4, availableParallelism())) }, async () => { while (queue.length) for (const n of queue.shift()) await one(n); }));
console.log(`${Math.round((Date.now() - t0) / 1000)} s; ${bad ? `${bad} failed` : "all passed"}`);
process.exit(bad ? 1 : 0);
