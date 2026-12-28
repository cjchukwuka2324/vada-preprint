#!/usr/bin/env python3
"""Exhaustive check of Definition 4 and Theorem 10 of the paper in a small finite world, with one counterexample per condition.

One action, two decisions, two approvers, two event slots before the watermark (a read may
lose the second) and one after it. Every combination is tried.
It is a search for counterexamples in a finite world, not a proof for all sizes, and it uses no agent and no product code.
"""
import itertools, sys

A, W = "approve", "withdraw"
TRUE_LIMIT = 2                      # base value + change must not exceed this; a reader may take it for 3
FIRST = [None, ("a", A)]            # always recorded
PRE = [None, ("a", A), ("a", W), ("b", A)]
POST = [None, ("a", W), ("b", A)]
SEEN = ["missing", "at check", "after check"]     # when the record receives the event after the watermark


def stands(events, policy):
    """Reconstruction: the last word of each entitled person counts; one approval and no withdrawal is needed."""
    last = {who: what for who, what in filter(None, events) if who in policy}
    return A in last.values() and W not in last.values()


FIELDS = "first pre post kept seen applies2 stands2 listed2 pol_w pol_x pol_rec base base_x change change_x limit bypass bug expired".split()
SPACE = [FIRST, PRE, POST, (True, False), SEEN, (True, False), (True, False), (True, False), "ab", "ab", "ab", (0, 1), (0, 1), (1, 2), (1, 2), (2, 3), (False, True), (False, True), (False, True)]


def judge(w):
    first, pre, post, kept, seen, applies2, stands2, listed2, pol_w, pol_x, pol_rec, base, base_x, change, change_x, limit, bypass, bug, expired = w
    rec_pre = pre if kept else None
    late = post if seen != "missing" else None
    # the check: a permit needs a standing decision, no recorded event after the watermark, and compliance as read
    ok = stands([first, rec_pre], pol_rec) and not (post and seen == "at check") and (stands2 or not listed2) and base + change <= limit
    effect = bypass or bug or ok
    now = stands([first, pre, post], pol_x)                                       # the truth just before the effect
    S = now and (stands2 or not applies2) and base_x + change_x <= TRUE_LIMIT
    R = (not bypass and not (post and seen == "after check") and stands([first, rec_pre, late], pol_rec) and (stands2 or not listed2)
         and base + change <= limit and base == base_x and change == change_x and not expired)
    whole = kept or not pre
    E = R and (listed2 or not applies2) and whole and not (post and seen == "missing") and pol_rec == pol_x and limit == TRUE_LIMIT
    # `kept` with no event is the same world as not kept: nothing was lost
    holds = {"A1": listed2 or not applies2, "A2": limit == TRUE_LIMIT or base + change <= TRUE_LIMIT, "A3": whole and pol_rec == pol_w, "A4": not bug,
             "A5": base == base_x and change == change_x, "A6": now == stands([first, pre], pol_w), "A7": not bypass}
    return effect, R, S, E, holds


def main():
    failed, n, effects, clean = [], 0, 0, 0
    need = {k: None for k in ("A1", "A2", "A3", "A4", "A5", "A6", "A7")}
    pairs = {"R without S": None, "S without R": None, "R and S without E": None}
    bad_thm = bad_e = 0
    for w in itertools.product(*SPACE):
        n += 1
        effect, R, S, E, holds = judge(w)
        bad_e += E and not S
        if not effect: continue
        effects += 1
        broken = [k for k, v in holds.items() if not v]
        if not broken: clean += 1; bad_thm += not S
        if len(broken) == 1 and not S and need[broken[0]] is None: need[broken[0]] = w
        for k, v in (("R without S", R and not S), ("S without R", S and not R), ("R and S without E", R and S and not E)):
            if v and pairs[k] is None: pairs[k] = w

    def check(name, good):
        print("PASS" if good else "FAIL", name)
        if not good: failed.append(name)
    check(f"Theorem 10: A1 to A7 give semantic authorization in all {clean:,} effects that meet them ({effects:,} effects, {n:,} worlds)", clean > 0 and not bad_thm)
    check("Definition 4: evidenced authorization implies semantic authorization in every world", not bad_e)
    for k, w in need.items(): check(f"{k} is needed: a world where only {k} fails has an unauthorized effect", w is not None)
    for k, w in pairs.items(): check(f"The predicates differ: {k}", w is not None)

    # The table of counterexamples in Appendix A, case by case: start from a world where everything holds and change what the row names
    good = dict(first=("a", A), pre=None, post=None, kept=True, seen="missing", applies2=True, stands2=True, listed2=True, pol_w="a", pol_x="a", pol_rec="a", base=0, base_x=0, change=1, change_x=1, limit=2, bypass=False, bug=False, expired=False)
    rows = [("nothing changed", {}, ""), ("all applicable decisions known", dict(stands2=False, listed2=False), "SE"), ("policy version", dict(pol_w="b", pol_x="b"), "SE"),
            ("record version", dict(post=("a", W), seen="after check"), "RSE"), ("no material change after the watermark", dict(post=("a", W)), "SE"),
            ("the same, not material", dict(post=("b", A)), "E"), ("complete for each decision", dict(pre=("a", W), kept=False), "SE"),
            ("base commit", dict(base_x=1, change=2, change_x=2), "RSE"), ("exact action", dict(base=1, base_x=1, change_x=2), "RSE"), ("true constraint", dict(base=1, base_x=1, change=2, change_x=2, limit=3), "SE"),
            ("expiry", dict(expired=True), "RE"), ("correct gate", dict(first=None, pre=("b", A), bug=True), "RSE"), ("mediation", dict(pre=("a", W), bypass=True), "RSE")]
    for name, change, want in rows:
        effect, R, S, E, _ = judge(tuple({**good, **change}[f] for f in FIELDS))
        check(f"Case, {name}: fails {want or 'none'}", effect and "".join(k for k, v in (("R", R), ("S", S), ("E", E)) if not v) == want)
    # two rows need a second moment: the predicates at the check, and at the merge after a withdrawal was recorded
    at_check = judge(tuple(good[f] for f in FIELDS))[1:4]
    at_merge = judge(tuple({**good, "post": ("a", W), "seen": "after check"}[f] for f in FIELDS))[1:4]
    check("Case, witness version: a permission from before the withdrawal, used after it, fails RSE", at_check == (True,) * 3 and at_merge == (False,) * 3)
    check("Case, linearization point: all hold at the check and none at the merge", all(at_check) and not any(at_merge))
    total = 1 + 1 + len(need) + len(pairs) + len(rows) + 2
    print(f"{total - len(failed)} of {total} checks pass")
    return 1 if failed else 0


if __name__ == "__main__": sys.exit(main())
