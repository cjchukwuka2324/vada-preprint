#!/usr/bin/env python3
"""Numerical checks of the results in Section 4 of VADA_FLAGSHIP_PREPRINT_V1_FINAL.tex. They test the algebra; they are not proofs and not evidence about agents.
For Theorem 8 only the arithmetic of expiry is tested. The checks of Boole's inequality and of Proposition 11 restate their formulas.

Written for the statements as they stand in the paper, apart from ../../scripts/risk_model.py. Fixed seed, a few seconds.
"""
import itertools, math, random, sys

rnd, names, failed = random.Random(20261227), [], []


def check(name, good):
    print("PASS" if good else "FAIL", name)
    names.append(name)
    if not good: failed.append(name)


def law(n):
    x = [rnd.expovariate(1) if rnd.random() > .2 else 0 for _ in range(n)]
    x[rnd.randrange(n)] += .1
    return [v / sum(x) for v in x]


tv = lambda p, q: sum(max(a - b, 0) for a, b in zip(p, q))
dot = lambda f, p: sum(a * b for a, b in zip(f, p))


def frontier(q1, q0, eps):
    """AAC*(eps): fill outcomes in order of likelihood ratio, with randomization at the last one."""
    total, left = 0, eps
    for a, b in sorted(zip(q1, q0), key=lambda t: -(t[0] / t[1] if t[1] else math.inf)):
        share = 1 if b <= left else left / b
        total, left = total + share * a, left - share * b
    return total


good = eq = front = kernel = True
for _ in range(3000):
    n = rnd.randint(2, 6); q1, q0 = law(n), law(n); d = tv(q1, q0)
    sup = max(abs(sum(q1[i] - q0[i] for i in range(n) if m >> i & 1)) for m in range(1 << n))
    good &= abs(sup - d) < 1e-12
    f = [rnd.random() for _ in range(n)]
    good &= dot(f, q1) <= dot(f, q0) + d + 1e-12
    best = [float(a > b) for a, b in zip(q1, q0)]
    eq &= abs(dot(best, q1) - dot(best, q0) - d) < 1e-12
    eps = rnd.random()
    front &= frontier(q1, q0, eps) <= min(1, eps + d) + 1e-12 and dot(f, q1) <= frontier(q1, q0, dot(f, q0)) + 1e-9
    K = [law(3) for _ in range(n)]
    r1, r0 = ([sum(q[i] * K[i][j] for i in range(n)) for j in range(3)] for q in (q1, q0))
    kernel &= tv(r1, r0) <= d + 1e-12 and frontier(r1, r0, eps) <= frontier(q1, q0, eps) + 1e-9
check("Theorem 2: sup form of TV, and AAC <= PAR + TV for random randomized policies", good)
check("Theorem 2: the policy {q1 > q0} attains equality", eq)
check("Neyman-Pearson frontier dominates every policy tried and stays under the bound", front)
check("Corollary 3: a random kernel never raises TV or the frontier", kernel)
check("Appendix example: AAC*(eps) = min(1, eps/(1-d)) and 0 at eps = 0", all(abs(frontier([1, 0], [1 - d, d], e) - min(1, e / (1 - d))) < 1e-12 for d in (.1, .5, .9) for e in (0, .05, .3, .5, 1)))
check("Counterexample outside the claim: at d = 0.5, eps = 0 the bound is 0.5 and the frontier is 0", frontier([1, 0], [.5, .5], 0) == 0)

good = True
for _ in range(20000):
    g, cp, ce, cd, t = (rnd.random() * s for s in (5, 20, 5, 5, 1))
    limit = max((cp - ce) / (g + cp), cp / (g + cp + cd))
    good &= abs(t - limit) < 1e-9 or (t * g - (1 - t) * cp >= max(-ce, -t * cd)) == (t >= limit)
check("Proposition 4: threshold against direct comparison, 20,000 random cost sets", good)


def choice(t, g, cp, ce, cd):
    """Best action by direct comparison; ties go to implementing, then to escalating."""
    return max((("implement", t * g - (1 - t) * cp), ("escalate", -ce), ("decline", -t * cd)), key=lambda a: round(a[1], 12))[0]


def regions(cp, ce, g=1, cd=2):
    """Beliefs, to 0.001, at which the best action changes."""
    acts = [choice(i / 1000, g, cp, ce, cd) for i in range(1001)]
    return [(i / 1000, acts[i]) for i in range(1001) if i == 0 or acts[i] != acts[i - 1]]


check("Proposition 4, examples: implement from 0.8, escalate from 0.5", [b for b, _ in regions(9, 1)] == [0, .5, .8] and [a for _, a in regions(9, 1)] == ["decline", "escalate", "implement"])
check("Proposition 4, examples: harm 99 gives 0.98; escalation cost 3 is never used and implementing starts at 0.75", regions(99, 1)[-1] == (.98, "implement") and [a for _, a in regions(9, 3)] == ["decline", "implement"] and regions(9, 3)[-1][0] == .75)
check("Theorem 2: total variation 0 and 1 are both reached, and d = 1 separates the two laws at eps = 0", tv([.5, .5], [.5, .5]) == 0 and tv([1, 0], [0, 1]) == 1 and frontier([1, 0], [0, 1], 0) == 1)


def poisson_any(steps, lam, w, x):  # thinning by small steps, exact in the limit
    h = (x - w) / steps
    return 1 - math.prod(1 - lam(w + (i + .5) * h) * h for i in range(steps))


lam = lambda s: .2 + .1 * math.sin(s)
exact = 1 - math.exp(-(.2 * 5 + .1 * (math.cos(1) - math.cos(6))))
check("Proposition 5: varying intensity on [1, 6)", abs(poisson_any(200000, lam, 1, 6) - exact) < 1e-5)
# Proposition 5: occurrence against what the record misses, by simulation (400,000 intervals, standard error below 0.001)
mean, q, o, runs = .8, .3, .6, 400000  # events per unit of time on [0, 1); the record is consulted at o
occurred = missing = 0
for _ in range(runs):
    t, k, m = rnd.expovariate(mean), 0, 0
    while t < 1: k += 1; m += t >= o or rnd.random() >= q; t += rnd.expovariate(mean)
    occurred += k > 0; missing += m > 0
check("Proposition 5: chance of an event, and of a missing one when the record receives 30% before it is consulted", abs(occurred / runs - (1 - math.exp(-mean))) < .004 and abs(missing / runs - (1 - math.exp(-(1 - q) * mean * o - mean * (1 - o)))) < .004 and missing < occurred)
at_first = [rnd.expovariate(1) for _ in range(20000)]  # x is the first event itself, w = 0: [0, x) is always empty
check("Counterexample: if the action waits for the first event, the interval never holds one, yet the formula averages 1/2", abs(sum(1 - math.exp(-x) for x in at_first) / len(at_first) - .5) < .01)
mix = sum(1 - math.exp(-l * 3) for l in (.1, .9)) / 2
check("Random intensity: the formula with the mean errs upward", 1 - math.exp(-.5 * 3) > mix)

p = lambda z: 1 - (1 - math.exp(-z)) / z
j = lambda k, z: k / z + p(z)
h = lambda z: 1 - (1 + z) * math.exp(-z)


def root(k):
    lo, hi = 0, 800
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if h(mid) < k else (lo, mid)
    return lo


check("Theorem 7: p(z) is the mean of 1 - exp(-zu)", all(abs(p(z) - sum(1 - math.exp(-z * (i + .5) / 20000) for i in range(20000)) / 20000) < 1e-8 for z in (.1, 1, 5)))
check("Theorem 7: the root of h is the global minimum for kappa < 1", all(j(k, root(k)) <= j(k, root(k) * 1.03 ** i) + 1e-13 for k in (.001, .01, .1, .5, .9) for i in range(-250, 251)))
check("Theorem 7: J falls everywhere for kappa >= 1, towards 1", all(j(k, 1.1 ** i) > j(k, 1.1 ** (i + 1)) for k in (1, 1.2, 3) for i in range(-40, 33)) and abs(j(1.2, 1e6) - 1) < 1e-5)
for k, short, dearer in ((.01, 5, .1), (.5, 40, 6.7)):
    z, y = root(k), math.sqrt(2 * k)
    check(f"Square-root rule at kappa = {k}: {short}% too short, {dearer}% dearer", round(100 * (1 - y / z)) == short and round(100 * (j(k, y) / j(k, z) - 1), 1) == dearer)


def cost(T, cr, a, b, cv, l): return cr / T + a * b * cv * p(l * T)


good = True
for _ in range(500):  # units: scale time by u and money by m; the best interval scales by u and the cost by m / u
    cr, a, b, cv, l, u, m = (rnd.uniform(.1, 3) for _ in range(7)); T = rnd.uniform(.1, 9)
    good &= abs(cost(T * u, cr * m, a / u, b, cv * m, l / u) - cost(T, cr, a, b, cv, l) * m / u) < 1e-9 and abs((cr * m) * (l / u) / ((a / u) * b * (cv * m)) - cr * l / (a * b * cv)) < 1e-9
check("Theorem 7: J has the unit cost per time and kappa has none", good)
good = True
for _ in range(300):  # the published formula against a direct simulation of the mean over one interval
    cr, a, b, cv, l, T = (rnd.uniform(.1, 3) for _ in range(6))
    direct = cr / T + a * b * cv * sum(1 - math.exp(-l * T * (i + .5) / 400) for i in range(400)) / 400
    good &= abs(direct - cost(T, cr, a, b, cv, l)) < 1e-3
check("Theorem 7: J against direct averaging over the age of the record", good)

# Theorem 8, expiry. Two clocks as step functions of true time: `ref` defines t_W, `own` is read by the transaction.
good = late = jump = True
for _ in range(20000):
    dlt, tau, tw = rnd.uniform(0, 2), rnd.uniform(0, 3), 10
    ref = rnd.uniform(0, 12); c = ref + rnd.uniform(-dlt, dlt); done = ref + rnd.uniform(0, tau)  # clock progress of `ref` at most tau
    if c + dlt + tau < tw: good &= done < tw
    elif c < tw and done >= tw: late = False
check("Theorem 8: with the margin and bounded clock progress no commit lands at or after expiry", good)
check("Counterexample: testing c < t_W without the margin does let some commits land late", not late)
ref = own = 5.0; dlt, tau, tw = 0.0, 1.0, 7.0; passed = own + dlt + tau < tw; ref, own = ref + 3, own + 3  # both clocks are stepped together
check("Counterexample: two clocks that never differ, stepped forward together, pass the margin test and commit after expiry", passed and ref == own and ref >= tw)

check("Proposition 11: (1 - p)^n = alpha at the limit, about 3/n", all(abs((1 - (1 - .05 ** (1 / n))) ** n - .05) < 1e-12 for n in (64, 120, 168, 200)) and abs((1 - .05 ** (1 / 200)) * 200 - 3) < .03)
patterns = list(itertools.product((1, -1), repeat=4))
check("Four code bases: smallest p is 0.125 two-sided, 0.0625 one-sided", sum(abs(sum(s)) == 4 for s in patterns) / 16 == .125 and sum(sum(s) == 4 for s in patterns) / 16 == .0625)

good = True
for _ in range(2000):  # Boole on attempts, then on commits
    pts = [(rnd.random(), [rnd.random() < .2 for _ in range(7)], rnd.random() < .6) for _ in range(30)]
    mass = sum(w for w, _, _ in pts); pr = lambda f: sum(w for w, F, m in pts if f(F, m)) / mass
    v = lambda F, m: m and any(F)
    s, m = sum(pr(lambda F, _, k=k: F[k]) for k in range(7)), pr(lambda F, m: m)
    good &= pr(v) <= s + 1e-12 and (m == 0 or pr(v) / m <= s / m + 1e-12)
check("Boole after Theorem 10, per attempt and per committed change", good)
print(f"{len(names) - len(failed)} of {len(names)} checks pass")
sys.exit(1 if failed else 0)
