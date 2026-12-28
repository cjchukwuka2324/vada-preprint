# Preregistration: <name>

Commit this file, with all hashes filled in, before the first agent session. After that, change nothing: log deviations in a separate file.

- **Question.**
- **Arms.** What each agent gets. List every difference between the arms, not only the one you care about.
- **Tasks.** Conditions, the right answer for each and why, code bases with commits, seed.
- **Model and agent.** Exact version, tools, network, how a session is kept from seeing anything else.
- **Clusters and sessions.** The history is the unit of analysis, not the session. How many, and what effect that number can detect.
- **Hypotheses.** For each: arms, endpoint, direction, test, threshold. State the margin if you mean "equivalent" or "not worse".
- **Multiplicity.** How the threshold is shared among primary tests.
- **Everything else is exploratory.**
- **Failures.** When a session may be run again (never because of its result), and how a stopped session counts.
- **Stopping.** A fixed number of sessions, or a rule that does not look at outcomes.
- **Dry run.** What scripted agents showed for each arm, including one that reads the tool the prompt names.
- **Frozen files.** `sha256sum` of the study program, every arm, the grader and the analysis.
- **Interests.** Who built the arms, and who gains.
