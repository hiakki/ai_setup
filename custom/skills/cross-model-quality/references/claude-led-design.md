# Claude-led design, one reviewed step at a time

User preference, 26 November 2026. Applies to UI/UX, visual design, branding,
logos, layout and motion design in existing and new projects. Codex coordinates
and implements; Claude is the main design worker through the installed
`ai-collaborate consult` channel. This supersedes optional consultation and
Codex-led design. It does not change the no-repository-sharing constraint.

## Plan with Claude

Inspect the authorized app, existing design decisions and relevant global skills
locally. Prepare a deliberately sanitized prose brief: audience, tasks, constraints,
existing design conventions, relevant capabilities, unknowns and acceptance goals.
Do not send code, diffs, file paths, repository links, raw logs/transcripts, private
customer information, credentials, screenshots or attachments. Public design
references may be named if they contain no private context. Read the brief before
sending it; automated filters are incomplete.

Ask Claude for an end-to-end design specification: information architecture,
journeys and states, hierarchy, typography, color roles, spacing, shared controls,
responsive/accessibility behavior, motion, and ordered implementation steps with
clear acceptance checks. Include only the parts relevant to the task. For new UI
or a major redesign/logo, request three distinct directions and common scoring
criteria from the existing Build Usable Apps design checkpoint. Codex renders
the previews locally; Claude's descriptions are not rendered evidence. Preserve
the user's chosen design; a small repair needs one scoped step.

Example, with generic prose only:

```sh
ai-collaborate consult --question "Lead the UI/UX design for a mobile appointment selector. Provide the complete design approach and ordered steps with acceptance checks. Preserve a simple existing brand, support keyboard access and recoverable booking errors. Do not implement or claim to inspect any application." --allow-inference
```

Use `--brief` for additional sanitized prose; only its contents are transmitted.
The consultation has no global skill files, project tools or MCP access. Codex must
translate relevant skill principles into the brief instead of assuming Claude
loaded them. Figma and actual app/browser operations remain local to Codex.

## Implement, review, rework, then advance

1. Record Claude's plan and ordered step IDs in the app's existing design record.
   Distinguish requirements, assumptions and user decisions. Surface conflicts;
   Claude cannot expand the authorized scope, spend money or overrule the user.
2. Implement one step using Claude's direction. If infeasible, explain the precise
   constraint in sanitized prose and ask Claude to revise that step; do not
   silently replace its design. Complete local functional and visual checks.
3. Prepare a fresh sanitized review brief with the step ID/revision, intended
   design, implemented behavior, relevant measured observations, test outcomes,
   discrepancies and unresolved concerns. Summarize evidence; never copy raw logs,
   repository material, screenshots or conversation transcripts.
4. Ask Claude to review that exact step and return **APPROVED**, **CHANGES_REQUIRED**
   or **BLOCKED**, with reasons and required revisions. Each call is independent:
   include a concise safe summary of the plan and open findings, not a raw prior
   transcript. A successful CLI request is not approval. Conditional approval,
   missing verdict, required fixes or essential missing evidence do not pass.
5. Apply requested changes, repeat the affected local checks and resubmit the
   same step. Advance to dependent work only after explicit approval of the current
   revision **and** passing local checks. Changes after approval invalidate it for
   affected work. Additional local specialists can help; they do not replace Claude.
6. After two consecutive unresolved review rounds on a step, report the specific
   blocker and stop dependent work. Continue independent authorized work. Resume
   with clarified constraints or an explicit user override; never silently waive
   the gate, reset the count to force approval, or incur an unbounded review loop.

Example review question:

```sh
ai-collaborate consult --question "Review step one revision two against the acceptance criteria in the sanitized brief. Return APPROVED, CHANGES_REQUIRED or BLOCKED for the described design only, with reasons and required revisions. You have not seen the rendered application." --brief /private/sanitized-design-review.txt --allow-inference
```

The sample brief path is local, not sent. On Windows use an actual local Windows
path. Keep private scratch files ignored and do not put app-specific records into
the public central library.

## Completion and failure behavior

Keep step ID/revision, consultation ID, actual verdict, findings/resolutions,
local evidence and remaining limitations together in the app's existing record.
Do not invent a verdict or use approval of an earlier revision. At the end request
a holistic Claude review of the sanitized combined design to catch inconsistencies
between individually approved steps. Rework affected steps when necessary; use
the same bounded review rule. The user retains final aesthetic acceptance.

Claude's approval is limited to supplied prose; it is not direct visual inspection,
source review, accessibility certification or a test result. Codex still verifies
rendered outputs, responsive and interaction states, and shares viewable evidence
with the user. This channel cannot visually review screenshots. Do not bypass its
privacy restrictions to pretend otherwise.

If Claude authentication, quota, model or transport fails, record BLOCKED rather
than APPROVED; recover the configured subscription path where possible. Never
silently substitute another provider or switch to API billing. Do not advance
dependent design work until Claude is available or the user explicitly waives it.
Backend-only work without a design decision does not require this consultation.

Global rules and skills route this workflow; they are not a mechanical lock on
every client. Both installer entrypoints ship the same content through
`learning,custom,rules`. Existing projects need no imports. Other machines must
sync a published revision and use their own authenticated Claude account.
