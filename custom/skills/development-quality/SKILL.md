---
name: development-quality
description: Verify changes and review readiness with revision-specific evidence, applicable-rule findings and independent checks. Evaluate or maintain reusable AI skills, and select structural/API/browser/performance checks. Use for testing, reviews, skill authoring and quality workflows; tool availability does not authorize scans or releases.
---

# Development quality

Start from the application's current docs and existing checks. Read only the
reference matching the task. Installation is availability, not permission to run
scans, spend on model calls, start services or modify other applications.

| Task | Read / use |
|---|---|
| Verify work, audit applicable rules or review readiness | [Evidence and review](references/evidence-and-review.md); distinguish tests, findings and release authorization |
| Create, improve, publish or retire reusable skills/roles/rules | [Reusable artifacts](references/reusable-artifacts.md); validate triggers, dependencies and actual behavior |
| Diagnose an unconfirmed defect before repair | `evidence-led-debugging`; production incident causality uses `sre-incident-investigation` |
| Coordinate substantial implementation, ownership or handoffs | `coordinated-delivery`; use the existing project record and relevant checks below |
| AI client permissions, MCP and hook configuration audit | `ai-config-audit`; static findings require human/agent triage, not automatic fixes |
| Evaluate a coding agent, skill or instruction change | [Agent evaluation](references/agent-evaluation.md), `promptfoo-evals`, `promptfoo-provider-setup` |
| React/Next performance or reusable components | `vercel-react-best-practices`, `vercel-composition-patterns`; verify framework version in Context7 |
| Accessible, responsive or visual UI checks | [Browser quality](references/browser-quality.md), `build-usable-apps` and the existing Playwright runner |
| Syntax patterns and safe structural rewrites | [Structural and API checks](references/structural-api.md), `ast-grep` |
| API contract/property/stateful checks | [Structural and API checks](references/structural-api.md), `schemathesis` |
| Chrome performance investigation or Storybook component context | [Browser quality](references/browser-quality.md) |
| Excessive CLI output | [Output handling](references/output-handling.md), explicit `rtk` or existing Context Mode |

Use Codebase Memory first for code relationships; ast-grep is for syntax matching.
Do not load every design skill or add another memory/browser service. Keep tests,
screenshots and API schemas with their application; generic lessons belong in the
central library. Preserve exact commands, exit codes and raw failures. Separate
static checks, synthetic fixtures, real app checks and measured improvement.

The `quality` installer component provides these CLIs globally on supported
macOS/Linux and native Windows x64. Run a tool's `--help` before unfamiliar usage.
On Windows, use `.cmd` launchers for Promptfoo, ast-grep, Schemathesis and Chrome
DevTools; RTK is `rtk.exe`. No WSL is required. Missing tools: use the central
installer's `--only quality`, not per-project copies or floating `npx @latest`.
