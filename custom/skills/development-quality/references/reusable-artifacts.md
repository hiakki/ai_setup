# Author and maintain reusable AI capabilities

Use for creating, improving, auditing or retiring skills, specialist roles,
workflow instructions, rules and evaluations. Search the central library first;
extend an existing owner when the capability fits. Keep current app decisions and
private evidence in the app. Central publication must contain only reviewed,
shareable material. This procedure does not grant publication or registry-admin access.

## Choose the artifact and its boundary

A skill teaches reusable decisions and methods. A role supplies specialist judgment.
A workflow orders tasks and owners. A rule constrains behavior. An evaluation checks
observable outcomes. Avoid a new agent for a simple checklist or a new skill alias
that merely repeats an existing stage. Do not infer implementation authorization
from a request to write instructions about implementation.

Define the target requests, non-target requests, inputs, useful output and actual
tools/permissions. Ask only about missing material requirements. Use the canonical
authoring checkout from `ai-setup library`; keep one independently usable skill
folder with a discriminating name/description and conditional references.
When available, use `skill-creator` for format checks and authoring guidance.
It is optional; do not make a Codex-only utility a hidden Claude runtime dependency.

Write original portable instructions from the lessons. Do not copy private provider
code, internal identities, tokens, proprietary examples or organization-specific
package names into a public library. For external content that should stay provider-
owned, record original source, immutable version, license and support assets in
the existing installer instead of vendoring it or rewriting its ownership history.

## Validate the dependency chain and behavior

Resolve every skill, role, script and reference used by a route. Verify the actual
client namespace/path, not just a similar display name. Classify missing capabilities:
required ones block their dependent work; optional ones have an explicit honest
fallback. A successful install is not proof of discovery or correct use.
For rule authoring, state applicability, mandatory/advisory severity and justified
exceptions. Ground examples and commands in actual sources, update discovery/index
references and mark unverifiable claims. Rule authorship does not prove compliance;
evaluate applicable rules per changed file through [evidence and review](evidence-and-review.md).

Preserve the previous version when changing behavior. Create self-contained cases
from the artifact's real decisions: happy path, failure/permission boundary,
irrelevant request, missing dependency and a stale or changed revision where relevant.
Give an independent permitted evaluator only the skill, prompt and minimal inputs;
withhold intended answers. Grade concrete actions/artifacts, not matching headings,
confidence or claimed test passes. Use the existing [agent evaluation](agent-evaluation.md)
workflow for controlled baseline comparisons, with the same model, tools, budget
and tasks. Report tests not run and do not present reasoning probes as app-quality
or latency gains. New workflow text alone does not teach model weights.

Inspect the failure, repair the smallest decision rule, and rerun affected cases.
Do not grow universal prohibitions from one example or tune to evaluation wording.
Format lint and a document-quality rubric cannot replace behavioral evaluation.

## Distribute, publish and retire deliberately

Keep authoring, local installation, Git publication and remote-machine sync separate.
Preview the exact changed files/revision, dependencies, intended destinations and
credentials needed. Install through shared macOS/Linux/native Windows paths and
test fresh/repeat updates, unrelated-setting preservation and client discovery.
Report untested platforms; do not copy credentials or start automatic publishing.

When publication is authorized, verify target remote/identity, exact diff, checks
and shareability; use the established Git or registry workflow. A dry run does not
grant permission. After writing, read back the remote revision before saying it is
published. Other machines still need their own supported sync and verification.
Namespace creation, access grants and registry configuration need their own scope;
do not clone an internal registry manager into every project.

Before renaming/removing an artifact, inspect references from rules, roles, workflows,
manifests and client configuration. Explain the migration and preserve necessary
history. Confirm destructive scope, update callers, verify replacement discovery
and avoid deleting another tool's managed copy. No usage evidence means “usage
unknown,” not “safe to delete.”
