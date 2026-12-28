# Execution boundary: formal protocol (26 December 2026)

Goal: state when a protected change can land, what each design guarantees at that moment, and which guarantees have been tested. Companion files: `VADA_FORMAL_SPECIFICATION_V2.md` (definitions), `VADA_MATHEMATICAL_PROOFS.md` (Theorems 8 to 10), `EXECUTION_BOUNDARY_ARCHITECTURE.md` (the boundary used in Parts 19B and 20). It corrects one sentence in that architecture file (§4 below).

## 1. The invariant

> **I-EXEC.** A protected effect may occur only if its authorization remains valid at the effect's linearization point.

- A **protected effect** is a change to a protected ref (here `main`) that touches a region some decision governs.
- Its **linearization point** is the single instant at which the change takes effect for every later reader.
- "Remains valid" means: evaluated on the authority record as it stands at that instant, not as it stood when somebody last read it.

I-EXEC is about the *record*. An objection nobody wrote down, or a review not yet copied into the record, is outside it (assumption C, completeness).

## 2. Four strengths of authorization

| Level | What is checked, and when | What can still go wrong |
|---|---|---|
| **Advisory** | the agent is told a verdict | the agent ignores it, or anything changes afterwards |
| **Fresh** | the record is re-read just before the change | events between the read and the change; a different diff |
| **Version-bound** | the change must match the exact base, diff, policy and record version that were evaluated; the ref moves by compare-and-swap on the *branch* | events between the last record read and the swap |
| **Atomic** | the record version is itself a precondition of the step that moves the branch | nothing in the record; only events not yet in the record, or a path around the boundary |

A fresh read before a merge is **not** atomic, however short the gap is (Proposition 10).

## 3. Authorization witness

| Field | Binds |
|---|---|
| `decisions` | each decision id and version evaluated, including those reached through dependency edges |
| `policyVersion` | hash of the policy text |
| `authorityHead` | version of the authority record (ledger head, or the commit of the authority ref) |
| `watermarks` | verified coverage [lo, hi] per source |
| `repo`, `base`, `actionHash` | repository, base commit, and hash of the exact change |
| `constraintResult` | each constraint evaluated, and its result |
| `reviewEpoch` | the host's review state the record was mirrored from (id and state of every review) |
| `issuedAt`, `expiresAt`, `nonce` | lease and single use |
| `mode` | advisory, fresh, version-bound or atomic; never left implicit |

`boundary.mjs` implements a signed subset: decision ids, ledger heads, watermarks, policy version, repository, base, diff hash, lease and mode. `constraintResult`, `reviewEpoch`, `nonce` and dependency closure are specified here and **not implemented**.

**Protocol rules.**
1. *Optimistic concurrency*: evaluate without locks, then commit conditionally on everything evaluated.
2. *Fail closed*: a missing record, an unreadable source, a held lock or an unknown result means no change.
3. *Revocation*: any new authority event changes `authorityHead`, which voids every outstanding witness. This also voids witnesses for unrelated decisions; the cost is a retry.
4. *Revalidation*: after a refusal the whole evaluation runs again on the new record. A witness is never patched.
5. *Idempotence*: re-sending an event with the same id, or a change that already landed, has no second effect.

## 4. What code hosts offer (documentation read 26 December 2026)

| Mechanism | What the documentation says | What it binds | Tested by us |
|---|---|---|---|
| GitHub REST merge, `sha` field | "SHA that pull request head must match to allow merge"; 409 if it does not ([OpenAPI description](https://github.com/github/rest-api-description)) | the pull request's code, not its reviews | no |
| GitHub protected branches | can require approving reviews; administrators bypass by default unless bypassing is disallowed ([docs](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)) | the host's own review rule. The page does not say whether the review check and the merge are one atomic operation | no |
| GitHub GraphQL `updateRefs` | "All updates are performed atomically, meaning that if one of them is rejected, no other ref will be modified"; each update can carry `beforeOid` ([docs](https://docs.github.com/en/graphql/reference/git)) | several refs at once, but not review state | no |
| git `update-ref --stdin` | locks all queued refs, and applies all changes or none; a concurrent reader may see a subset of the changes ([docs](https://git-scm.com/docs/git-update-ref)) | any refs in one repository | **yes** (§5) |
| Gerrit NoteDb | review data is stored in git refs; code and review updates can be fused where the storage has atomic multi-ref updates ([commit note](https://gerrit.googlesource.com/gerrit/+/c7078ab07caab7f4c2b5340db99c5a1abdb031c4)) | reviews and code, in principle | no |

**Correction.** `EXECUTION_BOUNDARY_ARCHITECTURE.md` §5 said no code host we know offers a conditional write that covers review state. That was too strong. We found no documented GitHub operation that makes *native review state* a precondition of a merge. But GitHub documents an atomic multi-ref update, and Gerrit keeps reviews in refs, so a host-level atomic boundary looks buildable. We have not built one.

## 5. Design A: atomic reference on a controlled git host (built and tested)

Code: `experiments/handover/vada/atomicref.mjs`. The authority record is a hash-chained ref in the same repository as `main`. A merge is one ref transaction:

```
start
verify  refs/vada/authority  <head that was evaluated>
update  refs/heads/main      <candidate>  <base that was evaluated>
prepare
commit
```

git locks both refs and checks both old values before it changes either. A withdrawal must itself take the lock on `refs/vada/authority`, so it lands wholly before the merge, which then fails, or wholly after it. Theorem 9 gives the argument and its assumptions. Only one ref changes value in the transaction, so git's warning about readers seeing part of a multi-ref update does not matter here.

**Race test** (archived: `out/atomicref/tests-2026-12-26.tap`; git 2.43.0, files backend, local disk, one machine). In each of 200 races per mode, one process merges while another records a withdrawal, with a random delay of 1 to 40 ms between the merge's check and its commit.

| Mode | Races | Merged | Merged after the withdrawal was already recorded | Refused | Withdrawals recorded |
|---|---:|---:|---:|---:|---:|
| Atomic | 200 | 82 | **0** | 118 (117 authority changed, 1 lock held) | 200 |
| Split (re-read, then swap the branch only) | 200 | 199 | **137** | 1 | 200 |

The split mode is the negative control: it shows that the test can produce the violation. Its rate reflects the delay we injected and is not an estimate for real use. Zero violations in 200 races is a check on the implementation, not a proof of zero risk. The guarantee rests on Theorem 9's assumptions.

## 6. Design B: GitHub approximations (none tested here)

| Variant | Steps | Residual gap |
|---|---|---|
| B1. Fresh read, then REST merge with `sha` | read reviews, evaluate, merge | reviews, policy or base that change after the read; `sha` binds only the head |
| B2. Protected branch, boundary as required check | the host enforces that the check passed for that commit | a check result goes stale when a review changes, unless the review event resets it before the merge |
| B3. Mirrored authority ref and `updateRefs` | mirror each review event into `refs/vada/authority`; land with one `updateRefs` that moves `main` and also advances the authority ref with a "consumed" event, both with `beforeOid` | the time from the click on GitHub to the mirrored event; mirror outages |

B3 advances the authority ref, rather than only checking it, for two reasons: we did not find documentation of a check-only entry in `updateRefs`, and the consumed event makes the witness single-use. In B3 I-EXEC would hold for the mirrored record. It would not hold for GitHub's own review state.

The boundary measured in Parts 19B and 20 is version-bound, not atomic. In Part 19B's W-CONCURRENT condition, where the withdrawal landed between the last read and the swap, it still merged in 23 of 24 sessions. That is the split-mode gap seen with real agents.

## 7. Threats and tests

| Threat | Atomic reference (A) | Boundary of Parts 19B and 20 | Residual |
|---|---|---|---|
| Withdrawal during execution | refused; tested and raced | caught if before the last read; missed after it | A: events not yet in the ref |
| Concurrent approval | refused, must re-evaluate; tested | refused if before the last read | needless retries |
| Concurrent policy change | refused if policy events are in the ref; tested | caught by `policyVersion` | policy kept outside the record |
| Concurrent push to `main` | refused (base changed); tested | refused by compare-and-swap; tested | none in the record |
| Stale witness | refused by record head; tested | refused by lease or ledger head; tested | none in the record |
| Replay of an old merge | reported as already merged, or base changed | same | if someone force-resets `main` to the old base, replay is possible until nonces exist |
| Duplicate event | no-op; tested | no-op; tested | two different events under one id must be reported as a conflict; A keeps the first |
| Edited diff | the candidate commit is the thing evaluated | refused by diff hash; tested | none |
| Record or host unavailable | refused; tested | refused; tested | availability: work stops |
| Incomplete visibility | not detected | shrink guard only | a restricted token that sees a shorter list is missed on first read |
| **Bypass** (direct push, administrator, other credential) | **not stopped; a test shows it** | not stopped unless the host is configured | full: the invariant fails |

## 8. Mediation: the assumption everything rests on

I-EXEC holds only if **every** path that can change a protected ref goes through the boundary. Before claiming enforcement, a deployment must list each path and show how it is closed: direct pushes, force pushes, administrator bypass, merge buttons, merge queues, deploy keys and app tokens, repository settings, the storage under the host, and writes to the authority ref itself. We have done this for no production repository. In our experiments the path was closed by giving the agent a clone without write access to `main`.

So the paper may say: "on a controlled host, the reference refused every merge whose recorded authority had changed." It may not say that VADA enforces authorization on GitHub.

## 9. What is established

| Statement | Status |
|---|---|
| A split check admits a violation | proved by construction (Prop. 10), shown by the bounded model, seen in the race test and in Part 19B |
| The atomic reference satisfies I-EXEC for its own record | argued from git's documented locking and assumptions M, L, E (Theorem 9); 0 violations in 200 races |
| The same holds on other ref backends, network storage or replicated hosts | not established |
| GitHub B3 satisfies I-EXEC for the mirrored record | proposed, untested |
| Agents complete allowed work as well with an atomic boundary | not measured |

## Ship to product

- **Already true in the product:** `check_action` is advisory and its texts say so. Keep that wording.
- **Candidate:** design B3 as a GitHub App. First test `updateRefs` with a stale `beforeOid` on a throwaway repository, then measure mirror lag. Until both are done, make no enforcement claim.
- **Small fix worth porting now:** treat any new authority event as voiding an earlier permit, and return "re-check" rather than a stale permit.
