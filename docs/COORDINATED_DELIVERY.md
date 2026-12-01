# Stronger coordination without a second framework

ai_setup owns the reusable workflow; projects own their architecture, design assets
and delivery evidence. The new `coordinated-delivery` skill and strengthened
`build-usable-apps` skill are original, framework-independent instructions informed
by an inspection of installed AW planning, building, review and design workflows.
No AW source, internal package, registry credentials or proprietary runtime is
copied into this repository. This is not a fork of AW or a claim to outperform it.

The initial change was incomplete: it concentrated on coordination and handoffs.
The [26-entry AW coverage audit](AW_WORKFLOW_COVERAGE.md) now covers debugging,
investigation, discovery, specifications, tasks, preparation, design generation,
testing, rule review, skill authoring, publishing and release/branch closeout.
Capabilities extend existing owners; only general `evidence-led-debugging` needs
a new skill. The coverage map is canonical; the earlier checkpoint below records
the narrower first iteration, not evidence for all later additions.

## What we adopted and adapted

| Useful practice | Our implementation | Scope limit |
| --- | --- | --- |
| Explicit handoffs | Outcome, owner, dependencies, acceptance evidence and next action | Use existing project records; small tasks can stay in chat |
| Dependency-aware implementation | Thin observable slices, stable contracts and disjoint ownership | Parallel work only when useful, permitted and supported |
| Review before advancement | Concrete findings, affected-revision checks and integrated verification | Review depth follows risk; no fixed review fleet |
| Complete screen coverage | Relevant screen/state inventory and shared component contracts | Preserve each brand; do not force a GHL/SaaS system onto other apps |
| Visual consistency | Representative screen first, then combined-state and component checks | Existing Claude-led gate and local visual evidence remain required |
| Durable checkpoints | Short resume packet with actual revision, blockers and next action | No mandatory HTML publishing, daemon or new documentation host |

Workspace-mandated AW routing and organizational requirements still apply. These
skills supply a reusable delivery contract inside those processes; they do not
silently disable stricter rules. AW remains separately installed when required.

## How projects use it

- Ordinary requests can select the installed skills through their descriptions and
  the small managed `delivery` block in Codex/Claude global instructions.
- Explicitly ask: “Use coordinated-delivery to implement this approved feature,”
  or “Use build-usable-apps to plan and review these screens.”
- The lead chooses relevant specialists, verifies their work and reports one
  consolidated outcome. Without delegation, the same workflow runs sequentially.
- OpenRig remains an optional runtime; its existing skill now refers to the shared
  delivery contract. No team is started during installation.
- UI work requires the configured Claude consultant under `cross-model-quality`.
  Codex keeps repository access, Figma/browser operations and implementation.
  Only sanitized prose is sent to Claude. Missing approval blocks dependent design
  work, while independent authorized work can continue.

No project imports or per-project skill copies are required. Agent selection is
instruction-driven, not an enforcement hook or guarantee that every client will
use the skill. A client must load current global instructions and skill files.

## Installation and synchronization

Both entrypoints use the shared Python `custom` installer. It discovers canonical
`custom/skills/*/SKILL.md` folders, installs complete references, links them for
Claude and adds the narrowly managed routing block to both clients. It preserves
unrelated instructions and refuses to replace a locally edited managed block.

macOS / Ubuntu / Debian:

```sh
./install.sh sync --only custom
```

Native Windows x64:

```powershell
.\install.ps1 -Action sync -Only custom
```

Normal full installs also include `custom`. These are first-party skills shipped
with the checked-out ai_setup revision; third-party skills remain pinned downloads
from their original providers. Other machines need the published revision before
syncing and their own Claude authentication for the existing design workflow.

## Evidence and limits

See the [coordination regression scenarios](../custom/skills/coordinated-delivery/references/scenarios.md)
for isolated decision tests, and the existing quality evaluation harness for
matched agent-output comparisons. Scenario reasoning and installer tests do not
prove better application designs, task success, latency or cost. No app is changed
or deployed merely by installing these instructions.

This change also corrects the old description of `build-usable-apps` as provider-free:
its design guidance is framework-independent, but the configured review workflow
requires Claude. Skill publication, local installation and target-machine execution
are separate verification states; report each rather than claiming automatic sync.

### Verification checkpoint — 30 November 2026

- Installed and read back on macOS for both Codex and Claude: `coordinated-delivery`,
  `build-usable-apps`, `development-quality` and `openrig-team`, plus their scoped
  global routing. Existing instructions were preserved; repeated merges were stable.
- Installer suite: 17 tests, 16 passed, one Windows-only skip. The new regression
  covers fresh/repeat installation, central updates and preservation of local edits.
  Independent review also repeated installation with reloaded installer state.
- Skill metadata and local reference checks passed. Five independent synthetic
  scenarios covered small repairs, conflicting ownership, failed integration plus
  platform gaps, missing Claude approval and changed contracts. Responses kept scope
  and evidence limits; this is reasoning evidence, not an app execution benchmark.
- Claude provided the design-workflow plan, requested clearer triggers, revisions
  and evidence in its first review, then explicitly approved the revised prose
  specification. It inspected no repository contents or visuals. Independent source
  review found no blockers. Private consultation records remain outside Git.
- Native Windows/Linux execution, real application outcome comparisons and target-
  machine synchronization were not run. The shared entrypoints include the change;
  Git publication is still pending. Existing unrelated aggregate documentation drift
  was preserved; this is not a claim of a clean whole-machine sync.

Source checkpoint: `hiakki/ai_setup`, base Git revision
`0214e6760c62a916bde5c9e9b67d13b663d3f7e0` plus these uncommitted changes.

### Publication recovery — 1 December 2026

The earlier checkpoints described local installation: the cross-model runtime and
design references had not reached Git. The publication candidate preserves remote
shared-control guidance through `d3fdd5d` and includes the complete learning runtime,
design/checkpoint references, routing and installer dependencies. Unrelated pending
features, local logs, private configuration and scratch directories are excluded.

An isolated candidate passed 258 tests with five platform/optional skips before
the final repeat-install repair. Actual combined fresh installation passed, but
repeat sync exposed an owned-folder versus discovery-link collision between
`learning` and `custom`. The installer now backs up owned directories, preserves
local edits and restores the original on link failure. Focused final checks cover
22 setup tests (one Windows-only skip) and four learning-runtime tests; the actual
combined repeat install and installed mock consultation/learning flows passed.
The mock verifies prose-only transport and real local checks, not model quality.

Independent review also found that custom-only update rollback omitted the client
instruction files. A failing-then-passing real-Git regression now verifies restoration
of both clients and personal content; all 14 hub tests passed. These fixes start no
service and send no real inference request. Native platform CI is configured for
macOS, Ubuntu and Windows; local Mac evidence does not establish those target runs.

For other machines use `ai-setup sync --only learning,custom,rules,docs,hub` after
publication, or pull the repository then run the corresponding installer command
in [Cross-model quality](CROSS_MODEL_QUALITY.md). `ai-setup update` alone does not
install the learning runtime. Actual target synchronization requires successful
readback there; Git publication is a separate step.
