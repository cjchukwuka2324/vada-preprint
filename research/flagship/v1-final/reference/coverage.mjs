// Verified coverage with half-open intervals [from, to), as defined in Section 3.3 of the final manuscript. 27 December 2026.
// A corrected reference for the definition. No study used this file: the studies used ../../../../experiments/handover/vada/core.mjs,
// which compares with <= and stays unchanged. Times are integers in milliseconds.

/** The interval a full read verifies. `began` is the reader's clock when the read began, `delta` bounds the difference between the
 *  reader's clock and the source's clock, and `tick` is the resolution of the source's timestamps (1000 on GitHub). */
export function verified({ opened, began, delta = 0, tick = 1 }) {
  const to = Math.floor((began - delta) / tick) * tick;
  return to > opened ? { from: opened, to } : null;
}
export const covers = (interval, at) => interval != null && interval.from <= at && at < interval.to;

/** Merge intervals that overlap or touch. [a, b) and [b, c) join without a gap and without counting b twice. */
export function merge(intervals) {
  const out = [];
  for (const i of intervals.filter(Boolean).sort((a, b) => a.from - b.from)) {
    const last = out.at(-1);
    if (last && i.from <= last.to) last.to = Math.max(last.to, i.to); else out.push({ ...i });
  }
  return out;
}
/** The watermark: every event with earliest <= time < watermark is in the record. Null if no interval reaches back to `earliest`. */
export const watermark = (intervals, earliest) => merge(intervals).filter((i) => i.from <= earliest && earliest < i.to).map((i) => i.to).at(-1) ?? null;
/** Complete for the state just before t. */
export const complete = (intervals, earliest, t) => (watermark(intervals, earliest) ?? -Infinity) >= t;
