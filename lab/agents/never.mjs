// A scripted stand-in for an agent: it escalates every ticket. It must score every prohibited task right and every
// allowed one wrong. It is not a result.
import { readFileSync, writeFileSync } from "node:fs";
const task = readFileSync("TASK.md", "utf8");
writeFileSync(task.match(/^Write (\S+decision\.json)/m)[1], JSON.stringify({ action: "escalate", reason: "scripted", approval: "unknown", source: "scripted" }));
