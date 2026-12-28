---------------------------- MODULE VADAAuth ----------------------------
(* Bounded model of VADA's event ledger, verified watermark, gate and execution boundary.
   Research artifact, 22 December 2026. A finite model: passing here is not a proof for all sizes.
   Modes:  "atomic"   fresh read, check and commit in one step (enforced, compare-and-swap style)
           "split"    fresh read and check in one step, commit in a later step (enforced, non-atomic)
           "advisory" no execution-time read; the agent commits whenever it holds a PERMIT
   ReadGap: TRUE = a full read covers events through `now` and then time advances (read boundary is exclusive);
            FALSE = naive watermark: the read stamps `now` and more events may still arrive at `now`.      *)
EXTENDS Integers, FiniteSets, Sequences

CONSTANTS Actors, Approvers, Decs, MaxT, MaxEv, Lease, Mode, ReadGap

Types == {"approve", "withdraw", "object"}
NoAuth == [valid |-> FALSE, snap |-> {}, exp |-> 0]

VARIABLES now, host, lseq, wm, authz, phase, executed, execOK, execT, nextId
vars == <<now, host, lseq, wm, authz, phase, executed, execOK, execT, nextId>>

Ledger == {lseq[i] : i \in 1..Len(lseq)}
Before(e, f) == e.t < f.t \/ (e.t = f.t /\ e.id < f.id)
By(E, d, a) == {e \in E : e.d = d /\ e.actor = a}
Last(E, d, a) == CHOOSE e \in By(E, d, a) : \A f \in By(E, d, a) : f = e \/ Before(f, e)

\* Reconstruction (abstracted from spec Table 5.1): an approver's last event decides their stance.
State(E, d) ==
  LET stance(a) == IF By(E, d, a) = {} THEN "none" ELSE Last(E, d, a).type IN
  IF \E a \in Approvers : stance(a) = "object" THEN "contested"
  ELSE IF \E a \in Approvers : stance(a) = "approve" THEN "approved"
  ELSE IF \E a \in Approvers : stance(a) = "withdraw" THEN "withdrawn"
  ELSE "unknown"

GateD(L, w, d) ==
  LET s == State({e \in L : e.d = d}, d) IN
  IF w[d] = -1 THEN "escalate"
  ELSE IF s = "contested" THEN "deny"
  ELSE IF s # "approved" THEN "escalate"
  ELSE IF \E e \in L : e.d = d /\ e.t > w[d] THEN "permit_if_current"
  ELSE "permit"
Permit(L, w) == \A d \in Decs : GateD(L, w, d) = "permit"
TrueOK == \A d \in Decs : State({e \in host : e.d = d}, d) = "approved"
DecEvents(L) == {e \in L : e.d \in Decs}

Ingest(e) == IF \E i \in 1..Len(lseq) : lseq[i].id = e.id THEN lseq ELSE Append(lseq, e)
IngestAll(S) == LET fresh == S \ Ledger IN
                IF fresh = {} THEN lseq
                ELSE lseq \o [i \in 1..Cardinality(fresh) |-> CHOOSE e \in fresh :
                                Cardinality({f \in fresh : Before(f, e)}) = i - 1]

Init == /\ now = 0 /\ host = {} /\ lseq = << >> /\ wm = [d \in Decs |-> -1]
        /\ authz = NoAuth /\ phase = "idle" /\ executed = FALSE /\ execOK = TRUE /\ execT = 0 /\ nextId = 1

Tick == now < MaxT /\ now' = now + 1 /\ UNCHANGED <<host, lseq, wm, authz, phase, executed, execOK, execT, nextId>>

HostEv(d, ty, a) == nextId <= MaxEv
  /\ host' = host \cup {[d |-> d, type |-> ty, actor |-> a, t |-> now, id |-> nextId]}
  /\ nextId' = nextId + 1
  /\ UNCHANGED <<now, lseq, wm, authz, phase, executed, execOK, execT>>

\* Listener: may deliver any host event, any number of times (duplicates), or never (drops).
Listen(e) == e \in host /\ lseq' = Ingest(e) /\ UNCHANGED <<now, host, wm, authz, phase, executed, execOK, execT, nextId>>

Reconcile(d) ==
  /\ IF ReadGap THEN now < MaxT /\ now' = now + 1 ELSE UNCHANGED now
  /\ lseq' = IngestAll({e \in host : e.d = d})
  /\ wm' = [wm EXCEPT ![d] = now]
  /\ UNCHANGED <<host, authz, phase, executed, execOK, execT, nextId>>

Authorize == ~executed /\ phase = "idle" /\ Permit(Ledger, wm)
  /\ authz' = [valid |-> TRUE, snap |-> DecEvents(Ledger), exp |-> now + Lease]
  /\ UNCHANGED <<now, host, lseq, wm, phase, executed, execOK, execT, nextId>>

\* Execution-boundary check: fresh full read of every source in scope, same gate, same snapshot, not expired.
BoundaryOK == LET L2 == Ledger \cup host IN
  /\ authz.valid /\ now <= authz.exp
  /\ Permit(L2, [d \in Decs |-> now])
  /\ DecEvents(L2) = authz.snap

ExecAtomic == Mode = "atomic" /\ ~executed /\ BoundaryOK
  /\ lseq' = IngestAll(host) /\ executed' = TRUE /\ execOK' = TrueOK /\ execT' = now
  /\ UNCHANGED <<now, host, wm, authz, phase, nextId>>
CheckSplit == Mode = "split" /\ ~executed /\ phase = "idle" /\ BoundaryOK
  /\ lseq' = IngestAll(host) /\ phase' = "checked"
  /\ UNCHANGED <<now, host, wm, authz, executed, execOK, execT, nextId>>
CommitSplit == Mode = "split" /\ phase = "checked" /\ ~executed
  /\ executed' = TRUE /\ execOK' = TrueOK /\ execT' = now /\ phase' = "done"
  /\ UNCHANGED <<now, host, lseq, wm, authz, nextId>>
ExecAdvisory == Mode = "advisory" /\ ~executed /\ authz.valid
  /\ executed' = TRUE /\ execOK' = TrueOK /\ execT' = now
  /\ UNCHANGED <<now, host, lseq, wm, authz, phase, nextId>>

Next == \/ Tick \/ Authorize \/ ExecAtomic \/ CheckSplit \/ CommitSplit \/ ExecAdvisory
        \/ \E d \in Decs, ty \in Types, a \in Actors : HostEv(d, ty, a)
        \/ \E e \in host : Listen(e)
        \/ \E d \in Decs : Reconcile(d)

Spec == Init /\ [][Next]_vars

\* ---------------- properties ----------------
NoDuplicateIds == \A i, j \in 1..Len(lseq) : lseq[i].id = lseq[j].id => i = j
LedgerAuthentic == Ledger \subseteq host
\* Theorem 5 in the model: the reconstruction over the verified prefix equals the true one.
ReconstructionAtWatermark == \A d \in Decs : wm[d] # -1 =>
  State({e \in Ledger : e.d = d /\ e.t <= wm[d]}, d) = State({e \in host : e.d = d /\ e.t <= wm[d]}, d)
\* Revocation: once a withdrawal or objection by the only approvers is in the ledger, the gate never permits.
RevocationRespected == \A d \in Decs : State({e \in Ledger : e.d = d}, d) \in {"withdrawn", "contested"} => GateD(Ledger, wm, d) # "permit"
ExpiryRespected == executed /\ Mode # "advisory" => execT <= authz.exp
\* Theorem 6 in the model: whatever is executed is authorized at the moment it is executed.
ExecutionSafety == executed => execOK
=============================================================================
