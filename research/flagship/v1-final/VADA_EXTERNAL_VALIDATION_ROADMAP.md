# External validation roadmap

27 December 2026. **Nothing here has started.** No outside person or organization has been contacted, and none will be without the author's approval. External validation is not a condition for the first preprint. The detailed protocol is `../EXTERNAL_VALIDATION_PROTOCOL.md`.

A result counts as external only if someone with no stake in Iolaus controlled the part being tested. Our own second script, rerun or new repository does not count.

| Order | Step | Question | Who controls it | Needs first | Changes the paper if |
|---|---|---|---|---|---|
| 1 | Proof reading | Are the statements in Section 4 right and properly credited? | an outside mathematician or theorist | the author's approval to share the draft | any statement fails, or an earlier source exists |
| 2 | Reproduction from the archive | Do the numbers follow? | an outside reader | release approval and a licence | any number differs |
| 3 | Benchmark labels | Are the DecisionBench labels right? | an outside labeller who does not see ours | release approval | agreement is low |
| 4 | Outside grading | Do people agree with our script about what a session did? | two graders who do not know the arms, at least 200 sessions | licence for the evidence | script and graders disagree by arm |
| 5 | New fixtures, frozen systems | Do the effects hold on tasks we did not write? | an outside custodian with a sealed bundle | agreement, budget | the effect of a full record is absent, or the boundary misses what it could see |
| 6 | Other model families | Do they hold elsewhere? | whoever has access | access and budget | the ordering of arms changes |
| 7 | Real review histories | How often does authority change after a merge, and how long do records stay unread? | independently chosen repositories, with a published query | terms of the code host checked | the rates are so low that the problem hardly matters, or so high that a daily read is not enough |
| 8 | Real hosts | Do assumptions C1 to C8 hold on GitHub, GitLab and Gerrit? | us, checked by an outside engineer | test accounts | a host breaks an assumption without notice |
| 9 | Teams at work | Does any of this help people? | consenting teams, outside analyst | ethics review, consent, written permission of repository owners | no benefit, or harm |

## Studies we would run ourselves first

These are internal and would be reported as such.

- **Equal information, harder tasks.** Every arm sees the same facts in another form, with more and conflicting reviews. Draft ready; up to 1,152 sessions; needs budget approval.
- **Less explicit instructions.** The same histories with a ticket that does not mention the policy. This tests the largest doubt in the internal review. Not drafted.
- **Owner's review as a comparator.** The safety and the human time of requiring a review for every change to a decided limit. Not drafted.
- **A seeded first error in a handover chain.** Not drafted.
- **Decision–action separation.** Whether authority that passes to compliant changes removes the loss of the approved bound. Not drafted.

## What would count against VADA

A real rate of late withdrawals near zero; agents that do as well without a complete record; a code-host reader that stays level when histories are long; or a boundary that costs teams more waiting than it saves. Each would go into the abstract of the revised paper.
