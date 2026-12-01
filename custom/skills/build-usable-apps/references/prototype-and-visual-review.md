# Generate a prototype that can actually be reviewed

Use for design exploration, linked prototypes or substantive visual implementation.
This complements [design delivery](design-delivery.md) and the existing Claude-led
checkpoint; it does not add a new approval process. A small repair uses its affected
surface only. Prototype success is not production readiness or persistence proof.

## Brief and journey, then generation

Give Claude a sanitized account of the product's users, task, context, observable
success, brand and existing components, supported devices/input/themes, content
extremes, non-goals, risks and available authorized tools. Label assumptions. Reuse
known decisions; a missing material requirement needs resolution, not an invented
answer. Irrelevant fields are optional. Never send source, private paths, raw logs,
screenshots or transcripts to the consultant.

Select the journeys needed to evaluate the scoped design, including relevant failure
and recovery branches. Connect them to the existing screen/state inventory. Explain
how important design choices serve those journeys and the selected brand. Do not
impose one dashboard aesthetic, dark mode, breakpoints or animation count on every
product. Monitoring time-series graphs still need visible Min, Max and Last values
per series under the user's dashboard rule.

Use the same representative journeys/content for the required three rendered
directions or the existing justified scoped exception. Compare with the existing
common scoring rubric. Full linked interaction work belongs to the selected
direction; do not build three whole applications merely to compare styles.
Record criteria and weights against the job, constraints and content extremes before
rendering directions. A material rubric change reopens the affected comparison and
selection rather than retroactively favoring an output.
Claude recommends the direction against the job, constraints and content extremes;
the user selects or explicitly delegates selection. Record the rationale and preserve
the user's final aesthetic say. Reuse an existing selection rather than asking again.
Reassess selection when the brief, constraints, content extremes or conformance
target materially changes. Without a selection or delegated authority, dependent
work waits; silence is not consent to a default.

Inspect available Figma capabilities and the project's existing design assets before
choosing the supported generation/editing route. Use relevant globally installed
design/logo/motion skills selectively. Figma and other rendering operations remain
with Codex; Claude provides the design plan and prose review. If a tool is unavailable,
use an already authorized rendered prototype path and disclose the fallback. Do not
silently switch paid providers, credentials or models; availability is not permission.
Record capability/asset findings and the tooling choice in the existing design record.
Record applicable generated-asset terms/license before using those assets in a release.

## Make the chosen prototype navigable

Provide one viewable entry point through the existing design tool, app preview or
project-owned index. It should link scoped journeys and their states, identify the
revision and expose known omissions. Use real product navigation for the actual
journey. Any preview-only state chooser/reset controls must be clearly separated
and excluded from shipped UI; do not add a production feature just to aid review.
State whether the scoped prototype is complete or list its unfinished required paths.

Use realistic synthetic data with long/short labels, relevant empty/partial/error
conditions and useful edge values. No private customer data or fabricated commercial
claims. Every in-scope link must reach its intended state; genuinely out-of-scope
targets are visibly labelled stubs. A stub in a required journey is unfinished work.
Inspect generated dependencies/assets for suitability, origin and license before use.

## Handle asynchronous generation honestly

Record the tool, allowed provider/model, brief and step revision, submit time and
returned request/job identifier. A local correlation label is not provider-enforced
idempotency. Use an idempotency key only when the actual tool supports it.
If no identifier arrives, record “none returned” or “unknown”; never invent one.
Record an input fingerprint for revision matching. Provider payloads contain only
authorized sanitized/synthetic content, with no secrets or customer data.
Compute that fingerprint from sanitized brief/step revision, provider/model,
generation parameters and input-asset hashes; exclude secrets and private inputs.

After a timeout, treat the outcome as unknown. Query the tool's supported job/result
status with bounded waiting rather than immediately submitting again. Set a reasonable
deadline from the task and documented tool behavior; report progress during waits.
The lead records the duration/attempt bound before lookup and checks whether lookup
itself has cost or side effects; those still require existing authorization.
If completion is found, verify it matches the requested revision. Retry a confirmed
failure only under existing authorization and the provider's documented semantics.
When outcome remains unknown or there is no lookup capability, record the blocker
and avoid potentially duplicate generation/billing. Continue independent work.
At the deadline, report the unknown outcome and next supported recovery option to
the user; do not automatically resubmit billable or side-effecting requests.

Keep late results identifiable by revision; do not silently mix them with a newer
approved direction or delete retained alternatives. Small visual fixes generally
use local edits when appropriate, not wholesale paid regeneration by habit.

## Run two distinct checks

**Static/structural:** inspect intended component/token reuse, asset paths, link
targets, accessible-name structure, syntax and obvious placeholder/privacy issues.
Use the app's validators and relevant tools; regex/token scans are screening, not
proof of semantic accessibility or visual fidelity. Do not treat absence of animation
as a defect or forbid legitimate product colors through a generic allowlist.

**Rendered/interactive:** open the actual artifact, traverse scoped journeys and
failure recovery with relevant keyboard/pointer inputs, inspect supported viewport
sizes, content extremes, zoom, focus, contrast, reduced motion and supported themes.
Derive environments and widths from the recorded inventory. Use the project's
accessibility conformance target, or explicitly label WCAG 2.2 AA as the default
assumption. Check text resizing/reflow, accessible names/roles/states (including
preview controls), and touch/pointer operation where supported. A spot check is
not a complete conformance audit; state the tested scope.
Exercise all scoped functions by keyboard, logical/visible/unobscured focus and
absence of keyboard traps, including preview controls. Derive precise threshold
checks and applicable exceptions from the current authoritative standard for the
recorded conformance target; do not invent thresholds from memory.
Explicitly check text/non-text contrast across supported themes and scoped states,
including focus, icons, errors and monitoring labels/series. Apply actual criterion
exceptions. Use non-colour cues for graph series, errors and selections; monitoring
Min/Max/Last values must also be accessible as text, not only painted in a canvas.
Check browser/runtime errors and how shared components behave across screens.
No browser or inaccessible preview means rendered verification is missing, even
when all static checks pass. Do not silently start/restart a service or expose a
preview publicly to work around a tool restriction.

Record each check's source/build revision, environment, state, viewport/input, actual
command/tool and evidence location with PASS, FAIL, BLOCKED or SKIPPED. Preserve
original failures. For changes to a live user-visible app, complete the required
live flow/screenshots before claiming those pointers done. Prototype screenshots
must be labelled as prototype evidence and cannot establish a deployed result.

Repair concrete findings, rerun affected checks and submit a sanitized evidence
summary for Claude's current-revision verdict under `cross-model-quality`. Keep
source review, rendered checks and Claude's prose approval distinct. Follow the
existing two-unresolved-review limit; a fixed number of attempts never converts
remaining failures into approval. Finish with a link to the actual reviewable
artifact, remaining limits, and the app-owned design record. Retain alternatives.
After two unresolved rounds, stop dependent design work and report open findings
to the user. Do not ship, silently waive approval or continue an unbounded loop.
