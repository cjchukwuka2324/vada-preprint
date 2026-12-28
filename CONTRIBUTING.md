# Contributing

**A replication that fails is as welcome as one that succeeds.** Open an issue with the study, clusters, model version, agent command, your `export` file, and anything that went wrong.

- Put new arms in `lab/arms/`, new studies in a copy of a study program, and new results in `replications/<your-name>-<date>/` with the grades, the preregistration and a list of deviations.
- Do not edit frozen files: `experiments/handover/harness` and `vada`, the preregistrations, and anything under `out/` or `evidence/`. If you find an error in one, open an issue. The error is recorded, and the file stays as it ran.
- `./check.sh` and `node lab/selftest.mjs` must pass.
- Say who paid and who built what.
- Never commit credentials, private code or transcripts of private work. The files your agent writes may quote its environment, so look before you commit.
