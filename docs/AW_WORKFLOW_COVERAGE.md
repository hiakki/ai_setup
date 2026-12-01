# What our skills learned from AW

The first improvement covered coordination and design handoffs but missed much of
the lifecycle. On 30 November 2026 we audited all **26 installed AW-related
entrypoints** and expanded our own original workflows. This is a coverage inventory,
not a claim of AW runtime parity, measured quality gains or exhaustive inspection
of every upstream supporting reference. Installed AW remains separate and applicable
organizational routing/rules remain authoritative in their scope.

## Complete entrypoint map

Every row identifies the adopted decision or the deliberate adaptation. Aliases and
overlapping provider skills do not justify duplicate original skills.

| Installed AW entrypoint | Capability learned | Our canonical implementation and adaptation |
| --- | --- | --- |
| `using-aw-skills` | Select the relevant stage before acting | [Global routing](../config/COORDINATED_DELIVERY.md) and [planning/resume](../custom/skills/coordinated-delivery/references/planning-and-resume.md); first unmet prerequisite, no second mandatory router |
| `aw-brainstorm` | Discover outcomes, constraints and alternatives | [Planning/resume](../custom/skills/coordinated-delivery/references/planning-and-resume.md); reuse known facts, ask only material questions |
| `aw-plan` | Connect requirements, contracts, tasks and proof | [Planning/resume](../custom/skills/coordinated-delivery/references/planning-and-resume.md); proportionate depth and explicit plan-only scope |
| `aw-spec` | Set interfaces, invariants and failure behavior | [Planning/resume](../custom/skills/coordinated-delivery/references/planning-and-resume.md); resolve semantic decisions before consumers implement them |
| `aw-tasks` | Produce executable owned slices | [Planning/resume](../custom/skills/coordinated-delivery/references/planning-and-resume.md); concrete scope, dependencies, checks and recovery, no arbitrary task-duration quota |
| `aw-prepare` | Verify checkout/readiness before mutation | [Planning/resume](../custom/skills/coordinated-delivery/references/planning-and-resume.md); dirty-state inventory and baseline, no forced worktrees or resets |
| `aw-build` | Implement, review and integrate approved slices | [Coordinated delivery](../custom/skills/coordinated-delivery/SKILL.md); continue through authorized scope with evidence |
| `aw-execute` | Compatibility alias for build | Same coordinated-delivery workflow; no duplicate skill |
| `aw-debug` | Reproduce and test causal hypotheses | [Evidence-led debugging](../custom/skills/evidence-led-debugging/SKILL.md); discriminating probes before a bounded repair |
| `aw-investigate` | Establish cause, impact and next action | [Evidence-led debugging](../custom/skills/evidence-led-debugging/SKILL.md); production incidents retain [SRE investigation](../custom/skills/sre-incident-investigation/SKILL.md) |
| `aw-test` | Fresh scoped QA evidence | [Evidence and review](../custom/skills/development-quality/references/evidence-and-review.md); relevant layers, real revision/environment and honest missing checks |
| `aw-verify` | Dispatch to testing/review as needed | Same evidence-and-review contract; no second overloaded verification skill |
| `aw-review` | Evidence-backed findings and readiness | [Evidence and review](../custom/skills/development-quality/references/evidence-and-review.md); risk-based permitted review, no fictional fixed reviewer fleet |
| `aw-design` | Generate navigable designs and inspect them | [Prototype/visual review](../custom/skills/build-usable-apps/references/prototype-and-visual-review.md) and [design handoffs](../custom/skills/build-usable-apps/references/design-delivery.md); Claude leads, preserve each brand and actual tool capability |
| `aw-deploy` | Execute a selected release action | [Release/closeout](../custom/skills/reliable-web-app-operations/references/release-and-closeout.md); exact candidate, destination and existing authorization |
| `aw-ship` | Decide rollout acceptance and operational handoff | [Release/closeout](../custom/skills/reliable-web-app-operations/references/release-and-closeout.md); canary, observation, abort/recovery and residual work |
| `aw-finish` | Finish a branch and clean up safely | [Release/closeout](../custom/skills/reliable-web-app-operations/references/release-and-closeout.md); keep/PR/merge/discard are distinct actions, preserve active/dirty worktrees |
| `aw-feature` | Guided lifecycle and resumption | [Planning/resume](../custom/skills/coordinated-delivery/references/planning-and-resume.md); user-requested checkpoints, validate existing evidence |
| `aw-yolo` | Autonomous progression through valid gates | [Planning/resume](../custom/skills/coordinated-delivery/references/planning-and-resume.md); autonomy never expands permissions or waives failures |
| `aw-rules` | Author grounded, scoped rules | [Reusable artifacts](../custom/skills/development-quality/references/reusable-artifacts.md); applicability, severity, exceptions, verified examples and discovery |
| `platform-core-aw-rules` | Overlapping organizational rule-authoring route | Same reusable-artifacts contract; avoid duplicate rules and copying provider-specific paths |
| `aw-rules-review` | Evaluate applicable rules per changed file | [Evidence and review](../custom/skills/development-quality/references/evidence-and-review.md); actual rule evidence, mandatory findings survive consolidation |
| `aw-adk` | Author and evaluate reusable capabilities | [Reusable artifacts](../custom/skills/development-quality/references/reusable-artifacts.md); type/trigger/dependencies, independent behavior cases and honest limits |
| `aw-publish` | Controlled registry publication | [Reusable artifacts](../custom/skills/development-quality/references/reusable-artifacts.md); preview authorized scope, verify remote result, separate local install from publication |
| `platform-core:aw-vulqan-pr-closer` | Reconcile review feedback, CI and repairs | [Release/closeout](../custom/skills/reliable-web-app-operations/references/release-and-closeout.md); current head, issue and inline comments, unresolved threads and checks |
| `platform-shared:aw-manager` | Find, install, sync and administer artifacts | [Reusable artifacts](../custom/skills/development-quality/references/reusable-artifacts.md); use existing central search/installer, preserve conflicts, no copied internal registry runtime |

## What changed in our setup

One new skill, `evidence-led-debugging`, handles ordinary development bugs without
requiring a production incident. Existing skills gain planning/resumption,
test/rule review, authoring/publication, release/cleanup and navigable design
references. Entry descriptions and the managed Codex/Claude routing block select
those capabilities. No project-level skill copies or additional service is needed.

Design guidance includes representative journeys, linked states, honest asynchronous
generation recovery, static versus rendered checks, accessibility criteria and
revision-specific Claude review. These are workflow improvements, not newly installed
generation engines. Figma and existing design tools remain separate dependencies.
No mandatory GHL palette, Stitch-only route, dark mode, fixed screen count, blanket
environment dump, automatic commit or publishing side effect was adopted.

Third-party content continues to come from its original pinned provider; the text
here is original portable guidance. The installed AW snapshot was inspected locally;
its private full paths and content hashes stay in ignored audit records. Some legacy
AW administration instructions disagree on registry paths; we did not turn those
conflicts into executable setup commands.

## Installation and evidence boundaries

See [installation and synchronization](COORDINATED_DELIVERY.md#installation-and-synchronization).
Both entrypoints invoke the same `custom` installer, which discovers entire skill
folders, including references and evaluation fixtures. No extra manifest entry is
needed for these first-party skills. Global discovery requires clients to load the
updated instruction block; other machines require a published revision and sync.

Coverage is assessed from instructions and independent scenario reasoning. Real
application performance, quality improvement and parity with AW need matched
before/after tasks through the existing evaluation workflow. Do not infer those
outcomes from this inventory or from successful file installation.

### Verification — 30 November 2026

- All 26 row names match the installed entrypoint audit snapshot, with no duplicate
  rows. Five skill metadata validators passed; 86 relative links across 41 Markdown
  files resolved. Independent review confirmed the map and scope.
- Shared installer suite: 17 tests, 16 passed and one Windows-only skip. Fresh
  installation copies every file from all five workflow skill folders to shared
  and Claude discovery paths; repeat, central-update and edited-block preservation
  checks passed. POSIX entrypoint syntax and Git whitespace checks passed.
- macOS global installation and repeat/readback passed for all five skill families
  and both client routing blocks. Unrelated client instructions were unchanged.
  No broad overwrite of the previously drifted aggregate reference bundle occurred.
- Six synthetic reasoning cases covered unknown generation, plan-only scope and
  missing Windows coverage, stale PR checks, failed canary/dirty worktree, failed
  publication/conflicts and unknown mutation outcomes. Cases 1–5 had a non-author
  evaluator; debugging also received a separate non-author review. These are
  reasoning exercises, not executed product tests or a comparative benchmark.
- Independent source review caught missing current PR approvals and loss of
  per-file rule occurrences during deduplication. Both were repaired and rechecked.
- Claude's design review first requested corrections, then blocked because a
  follow-up omitted its full baseline. Dependent installation stayed blocked.
  A complete clarified brief resumed that step; explicit contrast/non-colour checks
  and pre-generation scoring criteria were added. The final revised prose received
  explicit APPROVED. No source, visuals or app test results were sent to Claude.
- Native Windows/Linux execution and PowerShell parsing were not performed on this
  Mac. Both entrypoints use the shared installer; that does not prove native runs.
  Git publication, other-machine sync and real application improvement remain
  unverified. No app code, service or running agent team was changed.

Source: `hiakki/ai_setup`, base `0214e6760c62a916bde5c9e9b67d13b663d3f7e0`
plus the uncommitted workflow changes. Private consultations and local source
identities remain outside Git. See the existing [workflow guide](COORDINATED_DELIVERY.md)
for explicit installation commands and client refresh requirements.
