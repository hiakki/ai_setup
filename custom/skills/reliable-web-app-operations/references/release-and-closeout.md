# Release execution, rollout closure and branch cleanup

Use after implementation has evidence, or when explicitly reviewing launch readiness.
Read the existing release/versioning and deployment references for the app's actual
pipeline. A request to prepare a release does not authorize deploy, merge or push.
Previously granted permission for the same action remains valid; do not ask again.

## Freeze a reviewable candidate

Identify the source revision, immutable build/image, release/version metadata,
environment, affected services and compatibility/migration order. Verify required
checks against that candidate, not an earlier artifact. Name the owner and exact
condition for go/no-go, observation window, canary, recovery and user communication.
Finish independent preparation before requesting any additional release permission.

For application releases, use the owner's required production-equivalent local
rehearsal and release evidence. Keep its tests, screenshots, measured timings and
limitations with the app. Release notes describe actual behavior, operator actions,
breaking changes and known gaps; do not label a proposal as deployed.

## Execute only the authorized release step

Use the project's existing CI/CD and authentication path. Reconcile current remote
state before resubmitting a timed-out push, PR, deployment or registry operation;
timeout does not prove rejection. Do not silently select another account or force-
push shared history. Record the actual outcome and resulting artifact/revision.

If CI fails, investigate its evidence, repair within scope, run relevant local checks
and repeat the affected gate. Never bypass a failing required check just to merge.
Review automation comments as input: confirm each concrete finding, repair real
issues and record justified non-applicability. Do not auto-resolve every comment or
pretend unavailable review passed. Follow the user's explicit comment/notification
permissions before posting to external conversations.
For PR closeout, inspect the current head revision, required checks, ordinary and
inline review comments, unresolved threads and merge status separately. A bot's
summary or issue-comment list alone is not full review coverage. A new push makes
affected old findings/checks stale; reconcile them before claiming closure.
Check required reviewer approvals and requested-changes decisions for the current
candidate. Mergeability, resolved threads and green CI do not establish approval;
apply the repository's actual stale-approval and protected-branch policy.

Deployment acceptance requires observed runtime identity, readiness and the requested
critical journey through the actual route and persistence/provider boundaries.
Distinguish start request, rollout healthy, canary pass and full launch acceptance.
A green control-plane status does not prove a user workflow. Apply the existing
screenshot requirement to user-visible claims; missing live access stays unverified.

## Observe and recover

Record error/latency/business-signal checks over the intended observation window,
not an invented “stable” claim from one request. Confirm ownership for queued jobs,
scheduled work and external callbacks after a transition where relevant. In partial
rollout, identify which cohort/version is active and what remains staged.

If a stop condition occurs, use the authorized recovery path and verify it. Code
rollback does not reverse new data; a database restore is a separate decision with
loss-window, writer coordination and explicit authorization. Preserve user data and
the evidence of failure. Report the actual recovered state, not merely the rollback
command's exit code.

## Close the work without erasing evidence

Reconcile requested scope, review findings, runtime evidence, release notes and
remaining follow-up owners. Update current app docs and publish only reviewed
generic lessons through the existing central process. Keep implementation, merge,
push, deployment, canary and observation status distinct.

Before deleting a branch or worktree, verify its identity/owner, uncommitted and
untracked files, unmerged commits, other workers and remote publication. Offer or
perform cleanup only within explicit authorization; preserve active or uncertain
work and never use destructive resets as housekeeping. A merge result alone does
not authorize removing scratch evidence or closing a user's unrelated worktree.

Reasoning probes: a passed build cannot close a failed live canary; a timed-out
deployment needs state inspection before retry; a merged branch with an uncommitted
worktree is not disposable; rolling back code does not authorize restoring yesterday's
database after new customer records were created.
