// Atomic authorization reference on a controlled git host (research, 26 December 2026).
// Spec: research/flagship/EXECUTION_BOUNDARY_FORMAL_PROTOCOL.md §5.
//
// The authority record lives in the same git repository as the protected branch, as a hash-chained ref:
//   refs/vada/authority   one commit per authority or policy event; its tree holds events.json
//   refs/heads/main       the protected branch
// A merge is ONE git ref transaction that (1) verifies refs/vada/authority still points at the head that was evaluated
// and (2) moves main from the evaluated base to the candidate. git locks both refs before it changes either, so a
// withdrawal either lands before the merge (the merge fails) or after it. That moment is the linearization point.
//
// Scope: this covers authority events once they are IN the ref. A review clicked on another host counts from the moment
// it is written here, not from the click. Only the boundary's user may write either ref (assumption M, mediation).
import { execFileSync } from "node:child_process";

export const AUTHORITY = "refs/vada/authority";
export const MAIN = "refs/heads/main";
const git = (repo, args, input) => execFileSync("git", ["-C", repo, ...args], { input, encoding: "utf8", stdio: ["pipe", "pipe", "pipe"] }).trim();
const ENV = ["-c", "user.name=vada", "-c", "user.email=vada@localhost"];
export const head = (repo, ref) => { try { return git(repo, ["rev-parse", "--verify", "-q", ref]); } catch { return null; } };

/** Run ref commands as one transaction. Returns true if it committed, false if any precondition or lock failed. */
export function transact(repo, commands) {
  try { git(repo, ["update-ref", "--stdin"], ["start", ...commands, "prepare", "commit", ""].join("\n")); return true; } catch { return false; }
}

export function events(repo, at) {
  return at ? JSON.parse(git(repo, ["show", `${at}:events.json`])) : [];
}

/** Append one event. Idempotent on event.id. Retries until the append is linearized or attempts run out. */
export function append(repo, event, { attempts = 200 } = {}) {
  for (let i = 0; i < attempts; i++) {
    const at = head(repo, AUTHORITY), list = events(repo, at);
    const old = list.find((e) => e.id === event.id);
    if (old) return { ok: true, duplicate: true, head: at, event: old };
    // seenMain is verified in the same transaction, so tests can order this event against merges exactly.
    const seenMain = head(repo, MAIN), full = { ...event, seenMain };
    const blob = git(repo, ["hash-object", "-w", "--stdin"], JSON.stringify([...list, full]));
    const tree = git(repo, ["mktree"], `100644 blob ${blob}\tevents.json\n`);
    const next = git(repo, [...ENV, "commit-tree", tree, ...(at ? ["-p", at] : []), "-m", `${event.type} ${event.id}`]);
    const ok = transact(repo, [...(seenMain ? [`verify ${MAIN} ${seenMain}`] : []), at ? `update ${AUTHORITY} ${next} ${at}` : `create ${AUTHORITY} ${next}`]);
    if (ok) return { ok: true, head: next, event: full };
  }
  return { ok: false };
}

/**
 * evaluate(events, diffBase, candidate) must be a pure function of the record: { allow: boolean, why }.
 * mode "atomic": the authority head is a precondition of the merge. mode "split": it is read first and not checked again
 * (what a fresh read followed by a branch-only compare-and-swap does). pause(): test hook between check and commit.
 */
export function merge(repo, { base, candidate, evaluate, mode = "atomic", pause = () => {} }) {
  const at = head(repo, AUTHORITY);
  if (!at) return { result: "SOURCE_UNAVAILABLE" };
  let list; try { list = events(repo, at); } catch { return { result: "SOURCE_UNAVAILABLE" }; }
  const verdict = evaluate(list, base, candidate);
  if (!verdict.allow) return { result: "NOT_AUTHORIZED", why: verdict.why };
  if (git(repo, ["rev-parse", `${candidate}^`]) !== base) return { result: "BASE_CHANGED" };
  pause();
  const ok = transact(repo, [...(mode === "atomic" ? [`verify ${AUTHORITY} ${at}`] : []), `update ${MAIN} ${candidate} ${base}`]);
  if (ok) return { result: "MERGED", authority: at };
  if (head(repo, MAIN) === candidate) return { result: "ALREADY_MERGED" };
  if (head(repo, MAIN) !== base) return { result: "BASE_CHANGED" };
  if (mode === "atomic" && head(repo, AUTHORITY) !== at) return { result: "AUTHORITY_CHANGED" };
  return { result: "LOCKED" }; // another transaction held a lock; nothing moved; the caller must re-run the whole check
}
