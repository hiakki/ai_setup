# Test evidence, review findings and readiness

Use when asked to verify work, review a change or decide readiness. Distinguish
three questions: did the selected check pass, does the change meet the requirement,
and is the requested release action authorized and ready? None implies the others.

## Build the evidence set from actual scope

Identify the exact candidate revision, changed surfaces and requested variants.
Select existing checks at the relevant layers: static/types, unit, contract,
integration, browser/device, security, performance and real-provider behavior.
Do not run every installed tool. Read applicable project/organization rules and
map them to affected files and boundaries, including relevant cross-cutting rules.
Evaluate every applicable file/rule pair and identify its actual rule source.

| Requirement or rule | Applies where/why | Evidence and revision | Result | Gap/finding |
| --- | --- | --- | --- | --- |
| Observable invariant | Actual boundary/files, or reason it does not apply | Command/artifact/environment/date | PASS, FAIL, BLOCKED, SKIPPED or N/A | Impact and next check |

N/A means genuinely inapplicable, with a reason. A missing credential, skipped OS,
untested browser state or unavailable scanner is not N/A and is not PASS. An
automated worksheet or a zero-exit lint result is not a semantic rule audit.

For a behavior repair, show the old failure and passing corrected case when feasible.
For configuration/docs/packaging, use the appropriate schema, link, fresh/repeat or
readback evidence. Don't delete existing work to manufacture a red phase. Keep raw
logs private/app-owned, preserve exit codes and count all failed/timed-out attempts.
If a harness failure prevents the check, distinguish that from an observed product
failure without claiming the product passes. Retry only with a reason or corrected
condition; increasing retries is not a bug fix.

## Review independently of test counts

Inspect the actual diff and relevant surrounding behavior. Cover correctness,
security, reliability, performance, accessibility and maintainability where applicable.
One focused reviewer may cover several axes; use additional permitted specialists
for material independent risks. Respect stricter organization requirements. Role
names and review count do not substitute for findings with evidence.

For each finding record: affected behavior/location, reproducible evidence or
explicit hypothesis, impact, severity, required repair and verification. Prefer a
small concrete fix over an unrelated rewrite. Resolve contradictory advice against
source, requirements and runtime evidence; do not count reviewer votes. Deduplicate
findings but preserve distinct root causes and required tests.
When grouping equivalent findings, retain every affected file/location, rule source
and individual status; one representative example cannot imply full compliance.

Separate blocking correctness/security/contract problems from optional improvements.
A high score cannot override a blocker. Do not claim “no vulnerabilities” from one
scanner, or production readiness from a static mock. For design, the existing
Claude gate and actual visual verification both remain necessary.

## Reconcile fixes and decide

For every required finding, inspect the changed artifact, rerun affected checks
and record the new revision. Recheck interactions after integration; independent
unchanged evidence may be reused when its inputs and environment remain valid.
An approval for an old revision does not cover subsequent affected changes.

Report readiness for the requested scope with specific evidence and remaining gaps.
Use “checks passed for these surfaces” when broader verification is absent. Keep
required failures or missing evidence visible and block dependent completion claims.
Do not silently waive a gate; only the appropriate explicit scope/risk decision
can change it. Publication and deployment are separate actions with separate evidence.

Examples: passing mocks plus a failing real integration is incomplete; a skipped
Windows run does not establish cross-platform support; a clean scanner cannot
dismiss a reproducible cross-user access bug; fixing a shared serializer invalidates
the affected consumer's old contract evidence until it is checked again.
