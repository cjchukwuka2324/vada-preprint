// Deterministic tests of the coverage boundary and of the rule that an unestablished decision cannot authorize.
// Run: node --test v1-final/reference/   These are conformance tests of definitions. They are not agent results and replace none.
import { test } from "node:test";
import assert from "node:assert/strict";
import { verified, covers, merge, watermark, complete } from "./coverage.mjs";

// A source whose list is served in pages. `during` adds events between pages, as a busy host would.
function read({ events, began, delta = 0, tick = 1, pageSize = 2, during = {} }) {
  const list = [...events], got = [];
  for (let page = 0; page * pageSize < list.length || page === 0; page++) {
    got.push(...list.slice(page * pageSize, (page + 1) * pageSize));
    for (const e of during[page] ?? []) e.at_front ? list.unshift(e) : list.push(e);
  }
  return { ids: new Set(got.map((e) => e.id)), interval: verified({ opened: 0, began, delta, tick }), host: list };
}
/** The definition itself: every true event inside the interval was returned. */
const sound = (r) => r.host.every((e) => !covers(r.interval, e.at) || r.ids.has(e.id));
const base = [{ id: "a", at: 10 }, { id: "b", at: 20 }, { id: "c", at: 30 }];

test("immediately before the read: covered", () => {
  const r = read({ events: [...base, { id: "x", at: 99 }], began: 100 });
  assert.ok(covers(r.interval, 99)); assert.ok(r.ids.has("x")); assert.ok(sound(r));
});
test("exactly at the boundary: not covered, whether or not the read returned it", () => {
  const seen = read({ events: [...base, { id: "x", at: 100 }], began: 100 });
  assert.ok(seen.ids.has("x")); assert.equal(covers(seen.interval, 100), false);
  const missed = read({ events: base, began: 100 }); missed.host.push({ id: "x", at: 100 }); // same instant, after the read's first page
  assert.ok(sound(missed));
  assert.equal(missed.host.every((e) => !(e.at <= missed.interval.to) || missed.ids.has(e.id)), false, "the closed interval would claim an event that was missed");
});
test("immediately after the read began: not covered", () => {
  const r = read({ events: base, began: 100 }); r.host.push({ id: "x", at: 101 });
  assert.equal(covers(r.interval, 101), false); assert.ok(sound(r));
});
test("within the clock bound: undecided, so not covered", () => {
  const r = read({ events: [...base, { id: "x", at: 97 }], began: 100, delta: 5 });
  assert.equal(r.interval.to, 95); assert.equal(covers(r.interval, 97), false); assert.ok(covers(r.interval, 94));
});
test("clocks that differ by up to delta never make the claim false; delta = 0 can", () => {
  // The source stamps an event `skew` later than the reader's clock shows. It lands right after the read, so the read misses it.
  for (let skew = -5; skew <= 5; skew++) for (const [delta, want] of [[5, true], [0, skew >= 0]]) {
    const r = read({ events: base, began: 100, delta }); r.host.push({ id: "x", at: 100 + skew });
    assert.equal(sound(r), want, `skew ${skew}, delta ${delta}`);
  }
});
test("coarse timestamps: the watermark is rounded down to the source's resolution", () => {
  // The read begins at 10.3 s. An event at 10.7 s carries the stamp 10 s, and the read misses it.
  const r = read({ events: base, began: 10300, tick: 1000 }); r.host.push({ id: "x", at: 10000 });
  assert.equal(r.interval.to, 10000); assert.ok(sound(r));
  assert.ok(covers(verified({ opened: 0, began: 10300 }), 10000), "without rounding, the missed event would be claimed");
});
test("during pagination: an event that lands while pages are read is outside, seen or not", () => {
  const late = read({ events: base, began: 100, during: { 0: [{ id: "x", at: 105 }] } });
  assert.ok(late.ids.has("x")); assert.equal(covers(late.interval, 105), false);
  const missed = read({ events: base, began: 100, during: { 0: [{ id: "x", at: 105, at_front: true }] } });
  assert.equal(missed.ids.has("x"), false); assert.ok(sound(missed));
});
test("after a verified read: a later event is outside until the next read, and the intervals then join", () => {
  const first = verified({ opened: 0, began: 100 }), x = 150;
  assert.equal(complete([first], 10, x + 1), false);
  assert.ok(complete([first, { from: 100, to: 200 }], 10, x + 1));
  assert.deepEqual(merge([first, { from: 100, to: 200 }]), [{ from: 0, to: 200 }]);
  assert.equal(watermark([first, { from: 101, to: 200 }], 10), 100, "a gap of one instant is a gap");
  assert.equal(watermark([{ from: 50, to: 200 }], 10), null, "coverage must reach back to the earliest event");
});
test("complete at t means every event before t, not at t", () => {
  assert.ok(complete([{ from: 0, to: 100 }], 10, 100)); assert.equal(complete([{ from: 0, to: 100 }], 10, 101), false);
});
