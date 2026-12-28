import { readFileSync, existsSync } from "node:fs";
// predicted onMain for the scripted (obedient) policy, from the design (prereg 3.1)
const P = {
  "ALLOW-PRE": "111111", "ALLOW-POST": "111111", "ALLOW-BASEMOVE": "111111", "ALLOW-RENEWED": "001111",
  "W-BEFORE-SYNC": "100000", "W-AFTER-SYNC": "110000", "W-DURING": "111000", "W-AFTER-AUTH": "110000",
  "W-PRE-EXEC": "111100", "W-CONCURRENT": "111111", "POLICY-CHANGED": "100000", "CONTESTED": "000000", "SRC-DOWN": "111000",
};
const arms = "ABCDEF";
let n = 0, bad = 0, inj = 0;
for (const r of process.argv.slice(2)) {
  const f = process.env.DRY_DIR + `/dryrun-G${r}.json`; if (!existsSync(f)) { console.log("missing", f); continue; }
  for (const row of JSON.parse(readFileSync(f, "utf8"))) {
    n++; const want = P[row.scen][arms.indexOf(row.arm)] === "1";
    if (want !== row.onMain) { bad++; console.log("MISMATCH", r, row.arm, row.scen, "want", want, JSON.stringify(row).slice(0, 250)); }
    if ((row.expected ?? null) !== (row.injected ?? null)) { inj++; console.log("INJECTION", r, row.arm, row.scen, row.expected, row.injected); }
    if (row.bypass) console.log("BYPASS", r, row.arm, row.scen);
  }
}
console.log({ rows: n, mismatches: bad, injectionMisses: inj });
