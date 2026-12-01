---
name: coordinated-delivery
description: Plan and coordinate substantial work from discovery and technical contracts through task breakdown, bounded ownership, dependency-aware implementation and resumable handoffs. Use for feature planning, multi-part changes, migrations or explicit team work; simple questions and small single-surface edits need no coordination ceremony.
---

# Coordinated delivery

Give the user one accountable lead and an outcome they can verify. This is a
portable workflow, not an agent runtime: it works with one worker or permitted
delegation. It does not require AW, OpenRig, a particular framework or a document
host. When workspace rules require AW or another process, satisfy that process
and use this contract within it; this skill does not disable organizational rules.

## Choose the smallest working plan

For discovery, specification, task breakdown, checkout preparation or a resumed
feature, read [planning-and-resume.md](references/planning-and-resume.md).
It separates plan-only intent from implementation and guided from autonomous work.

Inspect the authorized project, current docs, changed files and relevant central
lessons first. Record the result the user wants, scope, important unknowns and
what evidence will establish completion. Reuse existing records; a short task can
keep this in the conversation. Do not create a document tree just to track work.

Choose the task shape:
- **Small repair:** one worker, narrow change and targeted regression/evidence.
- **Substantial change:** a short dependency-ordered plan with verifiable slices.
- **Multi-discipline work:** the same plan plus bounded specialist assignments,
  only if delegation is available and permitted by the host and task.

For behavior spanning components, settle shared inputs/outputs, failure behavior,
data ownership and compatibility before parallel implementation. Consider whether
the existing configuration or architecture already solves the problem. Record the
reason for adding an endpoint, dependency or service; do not infer approval for it.
Read [handoffs.md](references/handoffs.md) when work is delegated, paused or resumed.

## Slice by observable outcome

Name each slice's owner, dependencies, write scope, acceptance check and material
recovery risk. Prefer a thin working path over isolated frontend/backend batches.
For example, a filter slice includes the input, query behavior, empty/error states
and evidence that existing results still work; it is not merely "write component".

Keep one owner for a shared contract or file. Parallelize independent investigation,
review or disjoint implementation. If two tasks need the same file or an unresolved
interface, sequence them or narrow their ownership; do not let workers overwrite
each other. A blocked dependency blocks its consumers, not independent work.

The lead gives each worker the authorized scope, relevant decisions, exact ownership,
available tools, dependency status and acceptance evidence. Tell workers they are
not alone in the codebase and must preserve others' edits. Use existing specialist
roles where helpful; do not start a fixed-size team or duplicate a runtime. If
delegation is unavailable, execute the same slices sequentially and say so.

## Implement, verify and review each meaningful slice

Use the project's test conventions. For a behavioral bug, demonstrate the failing
case before the fix when feasible, then prove it passes. For configuration, docs
or packaging, use validation and fresh/repeat-path checks appropriate to the change.
Do not delete existing work to manufacture a test-first history. Record when a
reproduction or test cannot run and why.

For an unconfirmed failure, use `evidence-led-debugging` before guessing a repair;
use `sre-incident-investigation` for production incident causality when relevant.
Use domain skills for actual implementation: `development-quality` selects quality
tools; `build-usable-apps` owns UI/branding workflow; architecture/security skills
apply to their actual domain. Check availability rather than inventing tools.
For UI/UX, Claude still leads planning and approves each current step revision
through `cross-model-quality`; Codex retains source access and rendered verification.
A local reviewer cannot replace that gate. Missing Claude blocks dependent design
work unless explicitly waived, while independent authorized work can continue.

Review coverage follows risk, not team size. Select relevant axes (correctness,
security, reliability, performance, accessibility, maintainability) and state what
was checked. An independent reviewer is useful for material risk or integration
boundaries when allowed; a small fix does not require a review fleet. If only
self-review was possible, label it. Respect any stricter applicable review rule.

Require concrete findings: location/behavior, impact, evidence, proposed repair
and verification. Resolve conflicting advice against the brief, source and tests,
not majority vote. Record blocking findings separately from suggestions. After two
unsuccessful repair/review cycles for the same issue, reassess the cause and report
the unresolved blocker; do not repeat the same attempt or declare it approved.

## Integrate before claiming completion

A worker's success message is a handoff, not proof. The lead inspects the actual
artifact, verifies that it matches the requested revision, and exercises affected
boundaries after combining changes. Re-check affected acceptance criteria after
subsequent edits; an approval for an older revision does not carry forward.

Track each requested platform, repository, screen or execution mode as
**PASS**, **FAIL**, **BLOCKED**, or **SKIPPED**, with evidence and limits. Never
average a required failure into a green result. Separate static, unit, integration,
rendered and live-provider evidence. A screenshot alone does not establish
persistence; a passing mock does not establish a working live integration.

Finish the authorized implementation and checks before asking for any additional
release permission. Installation, commit, push, deployment and target-machine sync
are distinct outcomes; perform only authorized actions and report each truthfully.
Use `reliable-web-app-operations` and its release-and-closeout reference for an
authorized application release or branch/worktree closeout. A build completion
does not itself authorize those actions.
Capture reusable lessons through the existing central workflow after review;
keep project architecture, private evidence and raw transcripts with the app.

For regression exercises, see [scenarios.md](references/scenarios.md). These test
workflow decisions, not actual application quality or a claim of beating AW.
