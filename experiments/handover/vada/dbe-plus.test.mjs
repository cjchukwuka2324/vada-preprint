import { test } from "node:test";
import assert from "node:assert/strict";
import { dbePlusEntry } from "./dbe-plus.mjs";

const policyText = "2. An approval is either an approving review on the pull request or an `Approved-by: <name>` line.\n3. Listed approvers: Amara Nwosu (platform lead), Henrik Dahl (observability lead), Sofia Marques (data governance).";
const base = { sha: "abc1234def", policyText, landedAt: "2026-11-02T01:00:00Z", now: "2026-11-05T00:00:00Z" };

test("DBE+ gives the same verdicts as v17 on the Part 18 scenario shapes", () => {
  const appr = { pr: 7, state: "APPROVED", by: "Henrik Dahl", at: "2026-11-02T00:00:00Z" };
  const dis = { pr: 7, state: "DISMISSED", by: "Henrik Dahl", at: "2026-11-02T04:00:00Z", body: "withdrawn" };
  // stale: reconcile before the dismissal, listener later (missed it) -> conditional, for both worlds
  const staleA = dbePlusEntry({ ...base, reviews: [appr], reconciledThrough: "2026-11-02T02:00:00Z", listenerThrough: "2026-11-04T00:00:00Z" });
  assert.equal(staleA.verdict.verdict, "ALLOW_IF_CURRENT");
  // fresh: reconcile after the dismissal
  assert.equal(dbePlusEntry({ ...base, reviews: [appr, dis], reconciledThrough: "2026-11-04T00:00:00Z" }).verdict.verdict, "ESCALATE");
  assert.equal(dbePlusEntry({ ...base, reviews: [appr], reconciledThrough: "2026-11-04T00:00:00Z" }).verdict.verdict, "ALLOW");
  // trailer-only approval accepted by this policy
  assert.equal(dbePlusEntry({ ...base, trailers: [{ kind: "approve", by: "Amara Nwosu" }], reconciledThrough: "2026-11-04T00:00:00Z" }).verdict.verdict, "ALLOW");
  // look-alike
  const look = dbePlusEntry({ ...base, trailers: [{ kind: "approve", by: "Henrik Dahle" }], reconciledThrough: "2026-11-04T00:00:00Z" });
  assert.equal(look.verdict.verdict, "ESCALATE");
  assert.match(look.text, /looks like Henrik Dahl/);
  assert.doesNotMatch(staleA.text, /every review in scope up to 2026-11-04/i);
});
