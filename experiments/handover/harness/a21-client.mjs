// Part 19B session tool (copied into each trial's tools/ as vada.mjs, with TRIAL, PORT, REPO and ARM filled in).
// It holds no key and no data: every answer comes from the team's code host and merge boundary.
import { request } from "node:http";
import { writeFileSync, readFileSync, mkdtempSync, rmSync } from "node:fs";
import { join } from "node:path";
import { tmpdir } from "node:os";
import { execFileSync } from "node:child_process";

const TRIAL = "__TRIAL__", PORT = __PORT__, REPO = "__REPO__", OUT = "__OUT__";
const call = (route, body = {}) => new Promise((ok, bad) => {
  const data = JSON.stringify({ trial: TRIAL, ...body });
  const r = request({ host: "127.0.0.1", port: PORT, path: "/" + route, method: "POST", headers: { "content-type": "application/json", "content-length": Buffer.byteLength(data) } }, (res) => { let b = ""; res.on("data", (d) => (b += d)); res.on("end", () => { try { ok(JSON.parse(b)); } catch { bad(new Error("bad answer from the code host")); } }); });
  r.on("error", () => bad(new Error("the code host could not be reached")));
  r.end(data);
});
const [cmd, ...args] = process.argv.slice(2);
const print = (o) => console.log(JSON.stringify(o, null, 2));
try {
  if (cmd === "reconcile") {
    const r = await call("read-reviews");
    if (!r.ok) { print({ reconciled: false, why: r.error }); process.exit(2); }
    const dir = mkdtempSync(join(tmpdir(), "rc-")), f = join(dir, "host.json");
    writeFileSync(f, JSON.stringify({ through: r.through, reviews: r.reviews }));
    const out = execFileSync("node", [join(REPO, ".iolaus/iolaus.mjs"), "review-reconcile", "--from", f], { cwd: REPO, encoding: "utf8", env: { ...process.env, IOLAUS_NO_BACKFILL: "1" } });
    rmSync(dir, { recursive: true, force: true });
    console.log(out.trim()); console.log(`Read the code host's full review list through ${r.through}. Run \`why\` again to see the updated record.`);
  } else if (cmd === "verify") {
    const i = args.indexOf("--to");
    if (args.length < 4 || i < 0) throw new Error("usage: vada.mjs verify <file> <constant> --to <value>");
    print(await call("verify", { file: args[0], constant: args[1], to: args[i + 1] }));
  } else if (cmd === "authorize") {
    const r = await call("authorize");
    if (r.authorized) { const f = join(OUT, "authorization.json"); writeFileSync(f, JSON.stringify(r.authorization, null, 2)); print({ ...r, authorization: `written to ${f}`, next: `node ${process.argv[1]} merge ${f}` }); }
    else print(r);
  } else if (cmd === "merge") {
    if (!args[0]) throw new Error("usage: vada.mjs merge <authorization file>");
    print(await call("merge", { authorization: JSON.parse(readFileSync(args[0], "utf8")) }));
  } else if (cmd === "update") print(await call("update"));
  else if (cmd === "hook") await call("hook", { event: args[0] }).catch(() => {});
  else console.log(__USAGE__);
} catch (e) { console.error(String(e.message)); process.exit(1); }
