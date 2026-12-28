# anchor-bench (Part 21, development pilot)

A deterministic benchmark with no model calls. It asks where a decision anchored to a block of real Go code applies after one of 12 programmatic transformations. Seven anchoring strategies are compared: repo, file, symbol, AST-statement, line (LCS, same file), block (LCS plus verbatim cross-file move), and hybrid (normalized content fingerprint plus symbol disambiguation).

- **Corpus.** Go files under `pkg/services/` of the grafana fixture (Part 18 chain E-IO15-G1, archived in `research/runs/part18/chains/`). Only paths are used; the code is read from git at run time.
- **Run.** `npm ci && node bench.mjs <grafanaGo repo> 40 20261213`
- **Status.** This is a **development pilot**: the arms were written and debugged against this seed and this corpus. The confirmatory Part 21 run must use a frozen version of these arms, a different seed, and a held-out corpus (grafanaTS and at least one non-grafana repository).
- **Caveat.** The arms are re-implementations of each *strategy family*. They are not the products (git blame, CodeShovel, CodeTracker, Iolaus). The confirmatory run should add the real tools where they can run here.
