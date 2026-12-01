---
name: evidence-led-debugging
description: Diagnose application bugs, flaky tests, failed builds, and integration regressions through reproducible evidence, falsifiable hypotheses, and minimal confirming probes before repair. Use when the cause is uncertain or previous patches failed; route active production incidents to the existing SRE incident workflow.
---

# Evidence-led debugging

Turn a symptom into a supported explanation and a small verifiable repair, or an
explicit next probe another person can run. Use the project's existing tools and
records; this skill does not require a framework, cloud, language, or test runner.

## Establish the failure

- Confirm the authorized project, environment, affected variants, expected result,
  observed result, and impact. Preserve unrelated work. Investigation permission
  does not authorize edits, production retries, deployments, restarts, or messages.
- Capture the smallest reproduction: fixture or input shape, actor permissions,
  sequence, timing, command or browser actions, and observable failure. For an
  intermittent failure, record observed failures/attempts and conditions; a passing
  rerun alone does not disprove it. If reproduction is unsafe or unavailable, use
  retained evidence and label what cannot be reproduced.
- Inspect the relevant error and nearby source, working analogues, recent diffs,
  dependency/configuration changes, and last known working revision. Correlation
  with a recent change is a lead, not proof. Keep old and new evidence distinct.
- Identify the actual running revision/build and effective configuration source.
  A changed checkout does not mean the browser, worker, container, or deployed
  process loaded it. Check build identity and cache/service-worker state before
  blaming source. Use only an authorized reload/restart; otherwise record the gap.

## Locate and test the mechanism

Trace the failing value or state backward to the first broken contract. Compare
one failing operation with a comparable working operation across relevant
boundaries. Correlate with sanitized request/trace/job identifiers and timestamps;
missing spans or logs are unknown, not evidence that an operation never happened.

Maintain a short hypothesis table, in the existing investigation record when one
exists. A single strong hypothesis is sufficient; do not invent alternatives.

| Hypothesis and mechanism | Supporting / conflicting evidence | Falsifier | Smallest probe | Result / status |
|---|---|---|---|---|
| Worker uses an older schema after API rollout | New producer fails; old producer succeeds | Same failure with matched runtime versions | Read worker build identity and compare a synthetic job under matched versions | Untested |

- State the observation that would reject the hypothesis **before** the probe.
  Prefer a read-only observation or isolated synthetic fixture, change one
  meaningful variable, and specify expected outcomes, time/query bounds, and
  cleanup. Do not broaden production traffic or enable unrestricted debug output.
- Read [boundary probes](references/boundary-probes.md) for browser failures,
  asynchronous/partial failure, sensitive configuration, and timing problems.
- Record the actual result, including failed queries and coverage limits. A probe
  must connect the proposed mechanism to the observed failure before implementing
  a root-cause fix. Plausibility alone stays a hypothesis. An urgent mitigation may
  proceed under the incident workflow's authority without claiming a proven cause.
- When evidence contradicts a theory, revise it instead of stacking patches. After
  two failed repairs, reassess before a third speculative patch. If three repairs
  already failed, stop further patching and review the reproduction, runtime,
  assumptions, state ownership, and component boundaries. This is a signal to
  reassess, not proof that architecture is wrong. Resume repair only with new
  discriminating evidence and within the approved scope.

## Repair and prove within authorized scope

1. Preserve a regression check that fails for the observed defect before repair;
   use an isolated experiment or manual reproduction when automation is infeasible,
   explaining its limits. Do not weaken the assertion to make the check pass.
2. Make the smallest repair that addresses the demonstrated mechanism. Separate
   unrelated cleanup. Remove temporary instrumentation safely, preserving useful
   project-approved observability without retaining sensitive payloads.
3. Re-run the original reproduction on the changed code and the relevant boundary,
   failure, and regression checks. Choose checks from risk and affected behavior,
   not a universal count. Verify the correct runtime loaded the change, then
   exercise the affected flow. For intermittent behavior, report conditions and
   attempts rather than claiming one success proves the race is gone.
4. For user-visible completion claims, exercise the live affected flow and attach
   current screenshots with environment/state when required by the user's rules.
   Local tests do not prove live delivery. Mark inaccessible variants unverified.

## Routing and handoff

- Active production outage/degradation: use installed `sre-incident-investigation`
  for impact, incident-time evidence, mitigation, and operational coordination.
  If unavailable, disclose it and preserve bounded evidence; do not invent access.
- A browser defect still needs browser reproduction. Any UI/UX or visual design
  change also follows installed `cross-model-quality`'s
  `references/claude-led-design.md`; missing approval blocks dependent design work.
  Backend-only diagnosis does not become a design consultation.
- Keep app evidence in the app's existing issue/report/test records, with safe
  excerpts and retrieval metadata. Keep private scratch probes ignored locally.
  Do not copy private app context into this global skill or publish automatically.
- Handoff: **reproduced behavior; runtime/revision; supported mechanism and limits;
  rejected hypotheses; probes/results; repair if any; verification PASS/FAIL/SKIPPED;
  unresolved variants; exact next probe or action, prerequisites and owner**.
  Distinguish investigation complete, fix verified locally, and verified live.

For reasoning-only skill evaluations, use the colocated [evals](evals/eval-browser-runtime.md)
and its linked companion scenarios. These are fixtures, not evidence of model quality.
