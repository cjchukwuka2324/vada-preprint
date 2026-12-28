// R1 (order independence) and R2 (duplicate insensitivity) on the reference code: every case is re-run with its
// events shuffled and with re-delivered copies; any change in output is a failure. stdin: cases JSONL.
import { readFileSync } from "node:fs";
import { judgeCore } from "./adapter-core.mjs";
let seed = 20261224; const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);
const shuffle = (a) => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
let n = 0, fail = [];
for (const line of readFileSync(0, "utf8").split("\n")) {
  if (!line.trim()) continue; const c = JSON.parse(line); const base = JSON.stringify(judgeCore(c));
  for (const mode of ["shuffle", "duplicate", "both"]) {
    const v = { ...c, decisions: c.decisions.map((d) => {
      let ev = d.events;
      if (mode !== "shuffle") ev = [...ev, ...ev.filter(() => rnd() < 0.5)];
      if (mode !== "duplicate") ev = shuffle(ev);
      return { ...d, events: ev }; }) };
    n++; if (JSON.stringify(judgeCore(v)) !== base) fail.push(`${c.id} ${mode}`);
  }
}
console.log(JSON.stringify({ variants: n, failures: fail.length, first: fail.slice(0, 5) }));
