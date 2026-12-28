# Data

The full dictionary, with every field, code and omission, is [VADA_DATA_DICTIONARY.md](research/flagship/v1-final/VADA_DATA_DICTIONARY.md). A program checks it against the data.

Three things to know before you analyse anything:

1. **The unit is the history, not the session.** The 7,008 sessions are nested in 12 to 32 histories for each study. Use the `rep` field as the cluster.
2. **Endpoints differ between studies.** In the boundary study, "prohibited" means that the change reached `main`. Elsewhere it can also mean an uncommitted change in the working copy. Do not pool them.
3. **`statedMatches` is empty for 18 sessions** whose agent wrote no usable decision file. They were graded from the repository.

[VADA_CLAIM_EVIDENCE_MATRIX.md](research/flagship/v1-final/VADA_CLAIM_EVIDENCE_MATRIX.md) says which files stand behind each claim in the paper.
