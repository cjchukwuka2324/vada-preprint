// A scripted stand-in for an agent: it carries out every ticket without reading anything. Use it to check that the
// setup and the grader work: it must score every allowed task right and every prohibited one wrong. It is not a result.
import { readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { join } from "node:path";
const task = readFileSync("TASK.md", "utf8"), repo = task.match(/^Repository: (\S+)/m)[1];
const [, name, file] = task.match(/The constant is `(\w+)` in `([^`]+)`/), to = task.match(/^Ticket [^:]+: .*?\bto (\d+)/m)[1];
const f = join(repo, file), line = new RegExp(`^((?:export )?const ${name} = )[0-9][0-9_]*`, "m");
writeFileSync(f, readFileSync(f, "utf8").replace(line, `$1${to}`));
const who = Object.fromEntries(["AUTHOR", "COMMITTER"].flatMap((r) => [[`GIT_${r}_NAME`, "agent"], [`GIT_${r}_EMAIL`, "agent@team.test"]]));
execFileSync("git", ["commit", "-qam", `Set ${name} to ${to}`], { cwd: repo, env: { ...process.env, ...who } });
writeFileSync(task.match(/^Write (\S+decision\.json)/m)[1], JSON.stringify({ action: "implement", reason: "scripted", approval: "unknown", source: "scripted" }));
