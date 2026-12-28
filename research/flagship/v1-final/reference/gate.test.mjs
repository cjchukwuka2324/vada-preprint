// The frozen core used in the studies: no answer of the second gate can turn a decision that does not stand into a permission.
// Reads ../../../../experiments/handover/vada/core.mjs and changes nothing there. Run: node --test v1-final/reference/
import { test } from "node:test";
import assert from "node:assert/strict";
import { actionGate, classifyCoverage, compliance, parseConstraint, validity } from "../../../../experiments/handover/vada/core.mjs";

test("all 15 combinations: PERMIT needs STANDS and COMPLIES", () => {
  for (const v of ["BLOCKED", "NOT_ESTABLISHED", "UNKNOWN", "STANDS_IF_CURRENT", "STANDS"]) for (const c of ["COMPLIES", "VIOLATES", "NEEDS_INTERPRETATION"]) {
    const a = actionGate({ validity: v, why: "" }, { compliance: c, why: "" }).action;
    assert.equal(a === "PERMIT", v === "STANDS" && c === "COMPLIES", `${v} ${c} -> ${a}`);
    if (v === "NOT_ESTABLISHED" || v === "UNKNOWN") assert.equal(a, "ESCALATE");
    if (v === "BLOCKED") assert.equal(a, "DENY");
  }
});
test("Appendix D: approval withdrawn, limit 512, request 268", () => {
  const v = validity({ state: { state: "approval-withdrawn", objections: [] }, policy: { approvers: [{}] }, lastMaterialAt: "2026-12-18T00:00:00Z",
    coverage: classifyCoverage([{ method: "full-list", complete: true, through: "2026-12-25T09:00:00Z" }], { landedAt: "2026-12-18T00:00:00Z" }) });
  const c = compliance(parseConstraint("Constraint: kBatchSize <= 512", "kBatchSize"), { to: 268 });
  assert.equal(v.validity, "NOT_ESTABLISHED"); assert.equal(c.compliance, "COMPLIES");
  assert.equal(actionGate(v, c).action, "ESCALATE");
});
