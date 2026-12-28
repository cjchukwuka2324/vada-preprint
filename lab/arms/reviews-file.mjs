// Example of a system of your own: every pull request, with its reviews, written to one Markdown file beside the repository.
// `prepare` runs once for each session, before the agent starts. It may write files and make commits in `repo`, and
// returns the sentence that tells the agent about the system. The condition and the right answer are not passed to it.
import { writeFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";
export default {
  name: "reviews-file",
  prepare({ tools, pullRequests }) {
    mkdirSync(tools, { recursive: true });
    const out = join(tools, "reviews.md");
    writeFileSync(out, pullRequests.map((p) => `## #${p.number} ${p.title}\n\nBy ${p.author}, merged ${p.mergedAt}. Files: ${p.files.join(", ")}\n\n${p.description}\n\n${p.reviews.map((r) => `- ${r.at} ${r.by}: ${r.state}${r.body ? `. ${r.body}` : ""}`).join("\n")}\n`).join("\n"));
    return `Every pull request, with its description and all its reviews, is in ${out}.`;
  },
};
