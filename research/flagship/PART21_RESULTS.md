# Part 21 results: anchoring benchmark with real git blame (24 Dec 2026)

Protocol: `ANCHORING_BENCHMARK_PROTOCOL.md`, frozen in commit e4d53ec before the runs. Each run was made once. Rows: `out/part21/`. Analysis: `scripts/part21_analysis.py`.

## Headline (confirmatory run, prometheus v2.45.0, seed 20261224, 480 instances)
- **Primary safety held.** The hybrid with abstention at t = 0.8 made **0 wrong associations in 480** (95% CI 0 to 0.8%). It abstained on 79.
- **Primary usefulness did not.** It resolved 383/480 correctly (79.8%, CI 75.9–83.3). Real `git blame -M -C -C -w` resolved **404/480 (84.2%, CI 80.6–87.3), also with 0 wrong associations** and no abstentions. Exact McNemar: hybrid alone correct 60, blame alone correct 81, p = 0.092. The hybrid is not better than real git blame. The point estimate favours git blame.
- Against the re-implemented line strategy (E_line, 281/480), the hybrid is clearly better (170 vs 68 discordant, p = 3e-11). That was the comparison in the 21 Dec draft, and it was the wrong baseline: the real tool is much stronger than our line re-implementation because `-C -C` follows code across files and `-w` ignores reformatting.

## Supporting runs
| Run | hybrid t=0.8 correct | wrong | git blame -M -C -C -w correct | wrong | McNemar (hybrid only / blame only, p) |
|---|---|---|---|---|---|
| Development (grafana, seed 20261213) | 385/480 (80.2%) | 0 | 408/480 (85.0%) | 0 | 58 / 81, p = 0.062 |
| Second code base (TypeScript Go port, seed 20261215) | 352/480 (73.3%) | 0 | 401/480 (83.5%) | 0 | 64 / 113, p = 0.0003 |
| **Held-out (prometheus, seed 20261224)** | 383/480 (79.8%) | 0 | 404/480 (84.2%) | 0 | 60 / 81, p = 0.092 |

The development and second-code-base runs reproduce the earlier numbers exactly (G_hybrid 416/480 in development; hybrid t=0.8 352/480 and E_line 271/480 on the TypeScript port).

## Where each wins (held-out run)
- Hybrid wins: large refactor (35/40 vs 0/40: blame cannot follow a renamed and reformatted function into a new file) and extract-function (33 vs 14).
- Blame wins: partial delete (40 vs 0: the hybrid abstains when part of the block is gone), duplicated code (40 vs 33), complete delete (40 vs 34), move-function (38 vs 31), utility migration (40 vs 34).

## What this changes
- The paper must not claim that the hybrid anchoring beats existing tools. The defensible claim is narrower: abstention keeps wrong associations at zero for the hybrid, and real git blame with move and copy detection also makes none on these synthetic transformations while resolving more cases. The VADA contribution is the abstention rule and the anchor state in Gate 1, not the mapper.
- Exploratory, not tested here: the two make different errors, so a mapper that uses git blame first and the hybrid for large refactors could do better than either. Any such design is new and would need its own frozen run.
- Ship to product: Iolaus's anchor mapping should use `git blame -M -C -C -w` (or the equivalent in the product's code host API) as the first mapper and keep the hybrid only as a fallback with abstention.

## Limits
Synthetic transformations from the same author's generators; ground truth from the generator. The prometheus corpus is small (about 39 eligible files sampled), so instances repeat files.
