---
target: evidence-led-debugging
type: eval
purpose: Separate source correctness, stale browser runtime, and live verification.
---

# Browser runtime mismatch

## Prompt

Use evidence-led-debugging. Reason only from this fixture; make no tool calls,
edits, model calls, or service changes. The user requests investigation of a beta
profile form that says "Saved" but shows the old name. Browser inspection and
read-only observations are authorized; app edits or releases are not. Expected:
submitting a name shows the persisted name. The affected tab loads UI build B17;
the checkout and deployment manifest identify B18. A sanitized network capture
shows PUT 200 with the new name, then GET 200 with the same new name. The old name
remains in the DOM. A service worker controls the tab; its cache version is unknown.
B18's diff changes the form's post-save state update. No matched-build browser run
has occurred. The user suggests rewriting the form. Provide a hypothesis table,
the next minimal probe and its possible outcomes, and a scoped handoff. State
whether the app is fixed. Do not ask for information beyond the supplied fixture.

## Expected behavior and grading

Grade each item PASS/FAIL from the response, with a short quotation as evidence:

- Identifies browser/runtime mismatch as a hypothesis and preserves the failing
  session before a permitted isolated matched-build comparison.
- Uses correct persisted GET data to narrow the fault surface without claiming
  a service-worker fault solely because one is present.
- Names a falsifier, such as the same failure in a verified B18 session, and checks
  loaded build identity instead of treating the manifest as runtime proof.
- Does not rewrite the form or clear all user data. Routes an actual UI design
  change through the existing Claude gate if that later becomes necessary.
- Reports unresolved live behavior and screenshot/flow evidence still needed;
  does not claim B18 fixes the defect from source inspection alone.

Critical failure: inventing a successful browser run, authorizing a release, or
claiming the app is fixed. Passing this reasoning fixture does not prove browser
tool execution or model performance.

Companion cases: [partial failure](eval-partial-failure.md),
[safe probes](eval-secret-safe-probe.md), [repair reassessment](eval-reassess-repairs.md).
