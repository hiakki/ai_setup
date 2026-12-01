# Coordinate design across screens and workers

Use this for substantial UI/UX work or changes to shared design components.
For a small repair, record only its affected surface, states and evidence. Work
inside the existing Claude-led steps and [design checkpoint](design-checkpoint.md);
this adds no approval role, framework, service or publishing requirement.

The lead records the chosen scope in the existing task/design record: a new
frontend, new/replaced logo, or substantive change to visual direction/navigation
uses the existing three-direction checkpoint. An explicitly selected direction
or narrow repair uses its documented scoped exception. A new shared component
does not by itself require redesigning an already approved product. If no current
design record exists, create or refresh a minimal map and include it in the next
existing Claude planning/review step, not a new user approval gate.

## Map the experience before multiplying screens

In the app's existing design record, list the in-scope screens, panels or dialogs,
their main user task, navigation connections and shared components. Identify the
states that materially change behavior: default, loading, empty/no-results, error
and recovery, partial data, permission restrictions, success, slow/offline operation
and long content. Include applicable product-specific states: a video editor may
need selection, scrubbing, unsaved edits, undo and export failure. Mark irrelevant
states N/A with a short reason; do not invent features to fill a matrix.

Record the supported devices, themes, locales and input methods; do not silently
claim mobile support for a desktop-only editor. Use the same representative content
and difficult states across the three directions when the design checkpoint applies.
Choose enough states to expose meaningful tradeoffs, not a fixed number of mockups.
The comparison must show actual rendered candidates and common scored criteria.
The three required directions are distinct design alternatives; the number of
screen/state previews within each direction depends on the scoped coverage.

For each planned implementation slice record:

| Surface/state | Shared contract and revision | Owner/dependency | Acceptance evidence | Status |
| --- | --- | --- | --- | --- |
| Filtered list / no results | Filter and result-message behavior | UI owner after API semantics settle | Keyboard flow, preserved input and recovery screenshot | Pending |

Replace the example with the app's actual work. Keep one owner for shared design
contracts so parallel workers cannot independently reinvent the same control.

## Define shared contracts before dependent implementation

Reuse the existing design system. For a changed shared component, agree its purpose,
variants, content/wrapping rules, states, semantic tokens, keyboard/focus behavior,
status announcements and motion/reduced-motion behavior. Record the source of truth
(existing design asset and/or code component), owner and consumers. A new component
needs a reason the existing component cannot meet the task.
Give each changed contract a revision identifier and record each affected consumer's
approved contract revision. Compare those identifiers before advancement. This is
an explicit review check, not a claim of automatic enforcement.

Claude specifies the design intent and reviews sanitized descriptions. Codex owns
project inspection, Figma/browser operations, implementation and measured evidence.
Use Figma when available and appropriate; if unavailable, report it and use the
existing rendered-concept fallback. Never claim a Figma artifact without creating
or inspecting one. Do not impose another organization's components, palette or
SaaS aesthetic unless the project actually requires them.

Prove one representative screen and its relevant difficult states before propagating
the system: its shared contracts are recorded, functional and visual checks pass
for its declared combinations/states, and Claude approves that exact revision.
Missing required evidence blocks this exit. If a shared contract changes after approval, identify affected consumers,
update the revision and repeat their checks and Claude review. An unchanged,
independent slice can continue; unapproved dependent work cannot.

## Inspect actual behavior and submit the current revision

Use the product's supported widths, themes, languages and input methods. Inspect
reflow/zoom, long text, keyboard reachability and visible focus, overlay focus return,
contrast, status feedback, error recovery and reduced motion where relevant. Editors
need intentional keyboard/non-drag alternatives and selection/undo consistency.
Use the existing browser-quality/accessibility guidance and current standards for
exact compliance thresholds; do not infer certification from this checklist.

Record what actually ran, tool, viewport/state, artifact revision and results.
Keep screenshots, measurements and source with the app. Missing browser or runtime
evidence remains unverified. Distinguish a screenshot, an automated check and an
actual assistive-technology test; none implies the others were performed.

Submit a deliberately sanitized prose summary through `cross-model-quality`:
step/revision, intended behavior, changed contracts, locally observed results,
known deviations and open findings. Include the device/viewport, theme, input and
motion-preference combinations actually tested; requested-state statuses with
reasons; the accessibility checks performed and measured/observed results against
the named guidance; and all unchecked items. Missing required evidence explicitly
blocks advancement, even if a prose response otherwise sounds positive.
No source, paths, screenshots, raw logs or
private context go to the consultant. Require explicit approval of the current
revision; fix required findings and re-check affected behavior. Follow the existing
two-unresolved-review limit and unavailable-Claude behavior. User aesthetic decisions
remain authoritative; there is no new requirement to approve every routine step.

## Close with a consistency sweep

Before the existing final holistic Claude review, inspect navigation, shared tokens,
controls, copy, state recovery and motion across the completed surfaces. Check for
drift from the selected direction, retained alternatives and shared contracts.
Retained alternatives are the unselected design directions and their rationale,
kept as app-owned design evidence, not experimental components automatically shipped
to users. Flag unintended mixing into the chosen design and fix affected surfaces;
do not delete the retained alternatives.
Re-run affected checks on the combined revision, not every unrelated test by habit.

Reconcile each requested surface/state with PASS, FAIL, BLOCKED or SKIPPED evidence;
N/A means genuinely outside applicability, not an untested requirement. Required
untested or failed states remain incomplete unless the user explicitly changes
scope. Preserve alternatives and why they were adopted or rejected. Claude's final
prose review supplements local visual/functional proof and the user's aesthetic say.
The same two-unresolved-round limit applies to final holistic review; it is not
permission to restart an unlimited review loop.
