import { test } from "node:test";
import assert from "node:assert/strict";
import { simulate, DEFAULT_FAULTS } from "./syncsim.mjs";

test("VADA never claims completeness falsely under webhook faults (drops, duplicates, delays, partitions, crashes, rate limits)", () => {
  for (let s = 1; s <= 5; s++) { const r = simulate({ seed: 500 + s, hours: 48 }); assert.equal(r.falseCompleteness, 0); assert.equal(r.stateErrors, 0); }
});
test("a permission loss makes reconciles partial, never verified-complete over the hidden PR", () => {
  const r = simulate({ seed: 77, hours: 48, faults: { ...DEFAULT_FAULTS, permLossAtMin: 600, permLossPr: 3 } });
  assert.equal(r.falseCompleteness, 0);
});
test("the naive listener watermark does make false completeness claims under the same faults", () => {
  let bad = 0; for (let s = 1; s <= 5; s++) bad += simulate({ seed: 500 + s, hours: 48, mode: "naive" }).falseCompleteness;
  assert.ok(bad > 0);
});
