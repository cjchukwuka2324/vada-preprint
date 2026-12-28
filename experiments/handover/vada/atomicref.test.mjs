// node --test atomicref.test.mjs    Races: RACES=60 (default) per mode.
import test from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, rmSync, writeFileSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { execFileSync, spawn } from "node:child_process";
import { append, merge, head, events, transact, MAIN, AUTHORITY } from "./atomicref.mjs";

const here = new URL("./atomicref.mjs", import.meta.url).href;
const evaluate = (list) => {
  let ok = false, policy = "p1";
  for (const e of list) { if (e.type === "approve") ok = true; if (e.type === "withdraw") ok = false; if (e.type === "policy") { policy = e.to; ok = false; } }
  return { allow: ok, why: ok ? "approved" : `no standing approval under ${policy}` };
};
function repo() {
  const d = mkdtempSync(join(tmpdir(), "atomicref-"));
  const g = (...a) => execFileSync("git", ["-C", d, "-c", "user.name=t", "-c", "user.email=t@localhost", ...a], { encoding: "utf8" }).trim();
  execFileSync("git", ["init", "-q", "--bare", "-b", "main", d]);
  const tree = (s) => { const b = execFileSync("git", ["-C", d, "hash-object", "-w", "--stdin"], { input: s, encoding: "utf8" }).trim(); return execFileSync("git", ["-C", d, "mktree"], { input: `100644 blob ${b}\tf\n`, encoding: "utf8" }).trim(); };
  const base = g("commit-tree", tree("1"), "-m", "base");
  g("update-ref", MAIN, base);
  const candidate = g("commit-tree", tree("2"), "-p", base, "-m", "change");
  append(d, { id: "a1", type: "approve" });
  return { d, base, candidate, done: () => rmSync(d, { recursive: true, force: true }), g, tree };
}
const with_ = (f) => { const r = repo(); try { return f(r); } finally { r.done(); } };

test("an approved change merges, and a replay changes nothing", () => with_((r) => {
  assert.equal(merge(r.d, { ...r, evaluate }).result, "MERGED");
  assert.equal(head(r.d, MAIN), r.candidate);
  assert.equal(merge(r.d, { ...r, evaluate }).result, "ALREADY_MERGED");
}));
test("a withdrawal before the check blocks", () => with_((r) => {
  append(r.d, { id: "w1", type: "withdraw" });
  assert.equal(merge(r.d, { ...r, evaluate }).result, "NOT_AUTHORIZED"); assert.equal(head(r.d, MAIN), r.base);
}));
for (const [name, ev] of [["withdrawal", { id: "w1", type: "withdraw" }], ["policy change", { id: "p1", type: "policy", to: "p2" }], ["second approval (conservative)", { id: "a2", type: "approve" }]])
  test(`a ${name} between check and commit: atomic refuses`, () => with_((r) => {
    assert.equal(merge(r.d, { ...r, evaluate, pause: () => append(r.d, ev) }).result, "AUTHORITY_CHANGED"); assert.equal(head(r.d, MAIN), r.base);
  }));
test("the split mode merges through the same withdrawal (negative control)", () => with_((r) => {
  assert.equal(merge(r.d, { ...r, evaluate, mode: "split", pause: () => append(r.d, { id: "w1", type: "withdraw" }) }).result, "MERGED");
}));
test("a concurrent push to main is refused", () => with_((r) => {
  const other = r.g("commit-tree", r.tree("3"), "-p", r.base, "-m", "other");
  assert.equal(merge(r.d, { ...r, evaluate, pause: () => transact(r.d, [`update ${MAIN} ${other} ${r.base}`]) }).result, "BASE_CHANGED"); assert.equal(head(r.d, MAIN), other);
}));
test("a missing authority record fails closed", () => with_((r) => {
  r.g("update-ref", "-d", AUTHORITY); assert.equal(merge(r.d, { ...r, evaluate }).result, "SOURCE_UNAVAILABLE"); assert.equal(head(r.d, MAIN), r.base);
}));
test("a held lock fails closed and moves nothing", () => with_((r) => {
  writeFileSync(join(r.d, `${AUTHORITY}.lock`), ""); assert.equal(merge(r.d, { ...r, evaluate }).result, "LOCKED"); assert.equal(head(r.d, MAIN), r.base);
}));
test("appending the same event twice is a no-op", () => with_((r) => {
  append(r.d, { id: "w1", type: "withdraw" }); const h = head(r.d, AUTHORITY);
  assert.equal(append(r.d, { id: "w1", type: "withdraw" }).duplicate, true); assert.equal(head(r.d, AUTHORITY), h);
}));
test("bypass: a direct push that ignores the boundary is NOT stopped (assumption M is needed)", () => with_((r) => {
  append(r.d, { id: "w1", type: "withdraw" });
  assert.equal(transact(r.d, [`update ${MAIN} ${r.candidate} ${r.base}`]), true);
}));

// Real races: two processes start together; the merge waits a random 1 to 40 ms so that the steps overlap differently. A violation is a merge that lands although a withdrawal was linearized before it.
async function race(mode) {
  const r = repo(), go = join(r.d, "go");
  const run = (body, delay) => new Promise((res) => {
    const p = spawn(process.execPath, ["--input-type=module", "-e", `import {append,merge} from ${JSON.stringify(here)};import {existsSync} from "node:fs";console.log("ready");while(!existsSync(${JSON.stringify(go)}));Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,${delay});${body}`]);
    let out = ""; const ready = new Promise((ok) => p.stdout.on("data", (b) => { out += b; if (out.includes("ready")) ok(); }));
    res({ ready, done: new Promise((ok) => p.on("close", () => ok(out.replace("ready", "").trim()))) });
  });
  const a = await run(`const evaluate=${evaluate.toString()};console.log(merge(${JSON.stringify(r.d)},{base:"${r.base}",candidate:"${r.candidate}",evaluate,mode:"${mode}"}).result)`, 1 + Math.floor(Math.random() * 40));
  const b = await run(`console.log(append(${JSON.stringify(r.d)},{id:"w1",type:"withdraw"}).ok)`, 1);
  await Promise.all([a.ready, b.ready]); writeFileSync(go, "");
  const [m, w] = await Promise.all([a.done, b.done]);
  const ev = events(r.d, head(r.d, AUTHORITY)).find((e) => e.id === "w1");
  const merged = head(r.d, MAIN) === r.candidate;
  const violation = merged && ev?.seenMain === r.base;
  r.done(); return { m, w, merged, violation };
}
test("races between processes", async () => {
  const N = Number(process.env.RACES || 60), out = {};
  for (const mode of ["atomic", "split"]) {
    const rs = []; for (let i = 0; i < N; i += 2) rs.push(...await Promise.all([race(mode), race(mode)]));
    out[mode] = { races: rs.length, merged: rs.filter((x) => x.merged).length, violations: rs.filter((x) => x.violation).length, withdrawalsWritten: rs.filter((x) => x.w === "true").length, results: rs.reduce((c, x) => ({ ...c, [x.m]: (c[x.m] || 0) + 1 }), {}) };
  }
  console.log("RACES " + JSON.stringify(out));
  assert.equal(out.atomic.violations, 0);
  assert.equal(out.atomic.withdrawalsWritten, out.atomic.races);
});
