"""Numerical checks for VADA_MATHEMATICAL_PROOFS.md (not evidence about agents). Run: python3 risk_model.py
Every identity or bound in the proofs that has numbers is checked on a grid or by simulation with a fixed seed."""
import itertools, math, random

rnd = random.Random(20261226)
ok = lambda name, cond: print(("PASS " if cond else "FAIL ") + name) or cond
res = []

# Theorem 2: AAC - PAR <= TV; best accuracy at prior q is 1/2 + 1/2 sum|q P1 - (1-q) P0|; at q = 1/2 it is (1 + TV)/2.
def dist(n): x = [rnd.expovariate(1) for _ in range(n)]; s = sum(x); return [v / s for v in x]
good = True
for _ in range(300):
    n = rnd.randint(2, 5); P1, P0 = dist(n), dist(n); q = rnd.random()
    tv = sum(abs(a - b) for a, b in zip(P1, P0)) / 2
    acc = [q * sum(a for a, z in zip(P1, pol) if z) + (1 - q) * sum(b for b, z in zip(P0, pol) if not z) for pol in itertools.product((0, 1), repeat=n)]
    gap = max(sum((a - b) for a, b, z in zip(P1, P0, pol) if z) for pol in itertools.product((0, 1), repeat=n))
    good &= abs(max(acc) - (.5 + .5 * sum(abs(q * a - (1 - q) * b) for a, b in zip(P1, P0)))) < 1e-12 and abs(gap - tv) < 1e-12
    half = max(.5 * sum(a for a, z in zip(P1, pol) if z) + .5 * sum(b for b, z in zip(P0, pol) if not z) for pol in itertools.product((0, 1), repeat=n))
    good &= abs(half - (1 + tv) / 2) < 1e-12
res.append(ok("Theorem 2: brute force over all policies, 300 random pairs", good))

p = lambda x: 1 - (1 - math.exp(-x)) / x if x > 1e-6 else x / 2 - x * x / 6
def integral(f, a, b, n=2000): h = (b - a) / n; return h / 3 * (f(a) + f(b) + 4 * sum(f(a + (2 * i - 1) * h) for i in range(1, n // 2 + 1)) + 2 * sum(f(a + 2 * i * h) for i in range(1, n // 2)))
res.append(ok("p(T) closed form equals the integral", all(abs(p(x) - integral(lambda u: 1 - math.exp(-x * u), 0, 1)) < 1e-9 for x in (.01, .1, 1, 5, 20))))
res.append(ok("x/2 - x^2/6 <= p <= x/2", all(x / 2 - x * x / 6 - 1e-15 <= p(x) <= x / 2 for x in [i / 100 for i in range(1, 1000)])))

def root(k):  # (1 + x) e^-x = 1 - k
    lo, hi = 0., 800.
    for _ in range(200):
        m = (lo + hi) / 2; lo, hi = (m, hi) if (1 + m) * math.exp(-m) > 1 - k else (lo, m)
    return (lo + hi) / 2
j = lambda k, x: k / x + p(x)
good = True
for k in (.0001, .001, .01, .1, .3, .6, .9, .99):
    x = root(k); grid = [x * 1.02 ** i for i in range(-400, 400)]
    good &= all(j(k, x) <= j(k, g) + 1e-12 for g in grid)
res.append(ok("0 < kappa < 1: the root is the global minimum", good))
res.append(ok("kappa >= 1: j decreases everywhere", all(j(k, a) > j(k, b) for k in (1, 1.5, 4) for a, b in zip([.01 * 1.1 ** i for i in range(80)], [.01 * 1.1 ** i for i in range(1, 81)]))))
print("  kappa, exact x*, sqrt(2 kappa), relative error, extra cost of using the approximation")
for k in (.0001, .001, .01, .1, .5): x, y = root(k), math.sqrt(2 * k); print(f"  {k:<7} {x:.4f} {y:.4f} {(y / x - 1) * 100:6.1f}% {(j(k, y) / j(k, x) - 1) * 100:6.3f}%")

# Read latency l: age in [l, T + l]
res.append(ok("latency form", all(abs((1 - math.exp(-l) * (1 - math.exp(-x)) / x) - integral(lambda u: 1 - math.exp(-(l + x * u)), 0, 1)) < 1e-9 for x in (.1, 1, 4) for l in (0, .05, 1))))

# Time-varying intensity: thinning simulation against 1 - exp(-integral), and the bounds
lam = lambda s: .3 + .25 * math.sin(s); U = 3.; hit = 0; N = 200000
for _ in range(N):
    t = 0
    while True:
        t += rnd.expovariate(.55)
        if t > U: break
        if rnd.random() < lam(t) / .55: hit += 1; break
exact = 1 - math.exp(-integral(lam, 0, U)); se = math.sqrt(exact * (1 - exact) / N)
res.append(ok(f"time-varying intensity: simulated {hit / N:.4f}, exact {exact:.4f}", abs(hit / N - exact) < 4 * se and 1 - math.exp(-.05 * U) <= exact <= 1 - math.exp(-.55 * U)))

# Uncertain rate (gamma mixture): 1 - E[e^-L] <= 1 - e^-E[L]
res.append(ok("random intensity: Jensen bound", all(1 - (1 + u / 2) ** -1 <= 1 - math.exp(-u / 2) for u in (.1, 1, 5))))

# Periodic read against a read at every decision (both exact)
good = True
for a, c, L in itertools.product((.1, 1, 10, 100), (.001, .01), (1e-4, 1e-3)):   # per hour, $ per read, beta*C_v*lambda in $ per hour per decision rate
    lamb, bC = .001, L / .001; k = c * lamb / (a * bC)
    if k < .01: x = root(k); per = a * bC * j(k, x); good &= (a * c < per) == (a * c < 2 * L * (1 - 0)) or abs(a * c / (2 * L) - 1) < .15
res.append(ok("read at every decision beats periodic reads when a c_r < 2 beta C_v lambda (small kappa)", good))
raise SystemExit(0 if all(res) else 1)
