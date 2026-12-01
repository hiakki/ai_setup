# From an idea to executable slices

Use for discovery, specifications, task breakdown, preparing a checkout, or resuming
a substantial feature. Reuse the app's current record. A clear technical request
does not need a product interview or a second PRD; a request for advice is not
permission to implement it. Applicable organization planning gates still apply.

## Resolve the decision before writing tasks

Separate the user's outcome, known constraints, assumptions and unanswered questions.
Inspect the current implementation and relevant reviewed lessons before asking for
facts already available. For a vague idea, establish audience, primary job, success
condition and non-goals. Ask only material questions; continue independent analysis.

For a consequential architecture decision, compare the smallest existing-system
solution with the proposed addition. Explain adoption, adaptation or rejection in
terms of this project's constraints and evidence. Do not copy another app's
architecture or generic microservices blueprint merely because it worked elsewhere.

Before freezing a contract, record the applicable items:
- inputs, outputs, validation, access and ownership;
- persistence and schema/version compatibility;
- retries, idempotency, ordering, partial success and recovery;
- UI states and accessibility implications when present;
- rollout or migration order and irreversible boundaries;
- observable acceptance, runtime/platform coverage and evidence still needed.

An unresolved semantic decision is a dependency. Do not let task wording quietly
choose it. For example, retrying a timed-out charge requires an agreed reconciliation
and idempotency contract before a worker adds a retry loop.

## Make the plan executable

| Slice | Owner/write scope | Depends on | Acceptance evidence | Recovery/stop |
| --- | --- | --- | --- | --- |
| One observable user outcome | Exact module/files, or read-only investigation | Contract and predecessor revision | Concrete check and expected result | Safe stop and material reversal limits |

Use this shape only when it helps; do not leave scaffold placeholders in a handoff.
Tasks should connect behavior across necessary layers, not merely say “do backend”
or “write tests.” A specification identifies the contract; tasks identify how to
implement and verify it. Neither may claim runtime behavior from an unrun test.

Before implementation, check that every requested surface/platform has an owner
and acceptance path, dependencies have no unresolved cycle, important assumptions
are visible, and the plan contains no invented commands or unavailable capability.
Use one independent planning review when risk warrants and delegation is allowed.
Resolve substantive findings; label remaining uncertainty. A plan-only request ends
with a usable handoff. Existing implementation authorization can continue once its
applicable planning gates pass; do not repeatedly seek permission already given.

## Prepare without changing the job

Confirm the authorized checkout, branch, existing edits, tool versions and current
instructions. Select relevant skills and required graph/source context. Check
credentials by presence or supported login status, not by printing secret values.
Do not install a fleet, start services, create worktrees or reset a repository merely
to prepare. Use an isolated worktree only when useful and permitted; record its
owner and eventual cleanup criteria. Missing prerequisites block only their consumers.
Run a cheap relevant baseline when feasible and record pre-existing failures. If a
snapshot or baseline is unavailable, mark that gap instead of inventing a clean start.

## Guided or autonomous progression

Both modes use the same dependency and authorization gates. Guided mode pauses at
the user's requested checkpoints. Autonomous mode continues authorized stages and
independent work without unnecessary questions; it never invents deployment or
publication permission, bypasses Claude design approval or relaxes evidence gates.
Do not start a fixed eighteen-stage ceremony for a one-surface change.
Continue through all authorized slices; do not stop after the first useful result
and label the whole request complete. Reconcile remaining scope at every handoff.

On resume, read the last [handoff](handoffs.md), compare its source/runtime revisions
with current state and inspect intervening edits. Reopen the earliest affected
contract or failed gate, retain valid independent results, and state the next
concrete action. A stale approval or deleted worktree is not a successful resume.

Reasoning probes: a plan-only request must not launch implementation; a clear bug
with a confirmed cause must not trigger an unrelated product interview; a resumed
worker must catch a changed contract rather than trusting the old completion badge.
