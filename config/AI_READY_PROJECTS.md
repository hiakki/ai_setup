# Make a repository or directory AI-ready

For a persistent specialist team, use the global `openrig-team` skill and
`ai-team prepare --project PATH`, then start its lead on demand. The central roster
is shared; each project's runtime context remains separate. See `docs/OPENRIG.md`.

Updated 2026-09-28. Scope: **central AI guidance, project-owned application docs, global Claude Code and Codex tooling**.

## The request to use in any project

Open Claude or Codex in the intended directory and send:

> Make this directory AI-ready using {{REFERENCE}}/AI_READY_PROJECTS.md. Search the central library and reuse global Claude/Codex agents and skills, Graft, gstack and Codebase Memory. Add the local-AI ignore rules before creating setup files. Inspect the actual project and preserve its existing instructions. Keep reusable AI skills, roles and learning centrally; keep application docs in this repository. Build/index this project when it contains supported code, verify discovery, the Git guard and exclusions, and report passed/skipped checks. Do not reinstall global tools, restart services or change application behavior.

This authorizes onboarding the chosen directory. It does not authorize changing other projects or publishing anything. In this setup, “memorybase” refers to the already-installed **Codebase Memory MCP**; do not install a new memory product because of that shorthand.

## What is already global, and what is per project

For UI/UX and design work, use the global `cross-model-quality` skill and its
`references/claude-led-design.md`: Claude provides the design plan and reviews
each step; Codex implements and verifies locally before progressing. Global rule
16 and the collaboration block apply to existing and new projects without local
skill copies. Claude's prose-only approval does not replace actual visual checks.

| Capability | Reuse globally | Project-specific work |
| --- | --- | --- |
| Shared skills | `~/.agents/skills`; Claude discovery links under `~/.claude/skills` | Choose the relevant skill; no project copies or links needed just to discover it |
| Specialist roles | Codex `~/.codex/agents`; Claude `~/.claude/agents` | Record a useful lead/reviewer only when needed; use exact installed role names |
| gstack | Existing global source, runtime and host adapters | Invoke the matching workflow from the project root; no `gstack init` step |
| Graft | CLI, MCP registration and existing global integration | Build this project's structural graph |
| Codebase Memory MCP | Binary, MCP registration and machine-local graph storage | Index the exact project root and verify coverage |
| Ponytail | Six provider-managed implementation/review skills | Invoke for the smallest complete safe change; no project copy or hook install |
| Graphify | CLI plus global Agent Skills package; no MCP or search guards | Run only for mixed code/docs/schema/PDF/Office investigations; keep output local |
| Agent Reach | Global research skill, CLI, video/RSS helpers and OpenCLI | Select for relevant social/video research; account/browser access is personal and optional |
| Product context | Reusable AI guidance only | Read and maintain application facts in the project's own canonical docs |

Inspect the global skill and role directories listed above to confirm discovery. On native Windows, `~` denotes the Windows user profile; consult [the Windows command reference](WINDOWS.md) for PowerShell equivalents. For installation repair, use the ai_setup repository's README and `bash install.sh verify` (Unix) or `.\install.ps1 -Action verify` (Windows). Do not rerun global installers as ordinary project onboarding.

## 1. Inspect the intended directory

Confirm the absolute path and, if present, Git root. For a directory inside another repository, identify whether onboarding is for the whole repository or one component before changing its root instructions.

Read existing instructions and inspect the working tree, manifests, lockfiles and CI definitions. Preserve shared/team instructions. Do not invent test commands, framework choices or product requirements.

An empty directory can be prepared for instructions and Git exclusions. Defer graphs until code exists. A notes/media-only directory may never need a code graph. Do not initialize Git or scaffold an application merely to make a directory AI-ready.

## 2. Add Git protection before generating AI files

Merge the exact block from [ai-local.gitignore](ai-local.gitignore) into the project's `.gitignore`, once, preserving existing entries. Keep it even when a machine-wide ignore file also covers these names. The `.gitignore` change itself may be committed; the excluded personal setup remains local.

The block covers Claude/Codex directories, legacy local skill/context directories, personal instruction files, MCP configuration and graph caches. Reusable AI guidance belongs in the central library; application plans and decisions stay in project docs. Personal AI-only scratch notes, logs, screenshots and runtime caches remain ignored locally. Add exact exclusions for other generated paths actually observed. An ignore entry does not authorize creating a duplicate skill library.

Do not use broad patterns such as `agents*`, `memory*`, `*.json` or `*.md`: they can hide application code and real documentation. Confirm `graft/` is the generated cache before applying that entry to a repository with a similarly named source directory.

**Already tracked files remain tracked.** Inspect them with `git ls-files`; adding an ignore entry cannot untrack them or remove old commits. Report existing tracked personal AI files and obtain authorization before removing them from the index. Do not remove team-owned instructions, run a blanket `git rm --cached`, force-add excluded files, or rewrite history. [Git ignore behavior](https://git-scm.com/docs/gitignore).

For a directory without Git, the `.gitignore` can be prepared now. Git exclusion checks are pending until it is a repository.

“Local-only” here means excluded from source control. It does not change what a remote AI model or connected service receives.

## 3. Reuse central AI guidance and project-owned context

Run `ai-setup search "PROJECT TOPIC"`, inspect relevant results, then run `ai-setup library`.
Use [CENTRAL_LIBRARY.md](CENTRAL_LIBRARY.md) for binding, freshness and authoring rules.
Read and maintain application context in the project's own documentation. Use
[PROJECT_INSTRUCTIONS_TEMPLATE.md](PROJECT_INSTRUCTIONS_TEMPLATE.md) only to fill
actual gaps; do not create a second version of existing architecture or runbooks.
Application docs require no private central-library binding. Do not copy private
project facts to the public AI library when improving a reusable skill.

Search `ai-setup search "project catalog"` for relevant existing apps and
`ai-setup search "learning workflow"` for the capture process. Read matching
historical cases before recommendations; inspect the referenced owner's current
docs/source within authorized access when borrowing an implementation. Do not
assume central search or refresh reads sibling repos.

Locate the target's current architecture, cron/background-work, CI/CD and
operating docs; report missing or stale coverage. Fill actual documentation gaps
only within the task's scope, distinguishing unknown from not applicable. Do not
invent jobs or pipelines to complete a template. Retain original decisions with
the app and capture reusable failures/switches centrally after significant work.

Keep only minimal routing in ignored `AGENTS.override.md` and/or `CLAUDE.local.md` when
needed: the instruction to search the library, pointers to the project's own
docs, and a reminder to read existing team instructions. Preserve existing
content. Do not copy shared skills into `.agents/project-context.md` or create a
project-level skill/agent registry. Verify in a fresh session that the route is usable.

### Frontend projects: establish design guidance early

For a new frontend or substantive UI work, search `ai-setup search "frontend-design-workflow"`
and read the global `build-usable-apps` skill with its
`references/frontend-design-workflow.md` and relevant provider-catalog entries.
Inspect existing design docs, tokens and rendered screens before selecting a new
direction. Keep the app's design contract and acceptance evidence in its own docs;
reuse global skills without local copies. Prove one representative screen and
its interaction states before expanding. Reference galleries, paid research and
component libraries are optional; onboarding alone does not authorize app changes.

For relevant evaluation, React performance, API/AST or browser-quality tasks,
select the global `development-quality` skill. It routes Vercel's React and
composition guidance, Promptfoo, ast-grep, Schemathesis and optional Chrome/RTK
use. Reuse app-owned Playwright/axe tests and Storybook when available. Installed
examples are under `~/.local/share/ai-setup/quality/`; inspect and adapt only within
an authorized app task. Do not start scans/servers, spend model quota or add app
dependencies during onboarding. See `docs/DEVELOPMENT_QUALITY.md` centrally.

## 4. Build only this project's graphs

Once the root contains supported source code:

```bash
cd '/absolute/path/to/project'

# Structural graph; no paid deep-model pass.
# Avoid Graft creating a separate .ignore file.
graft build --no-ignore
graft check

# Keep the graph in local storage; do not emit the team-sharing artifact.
codebase-memory-mcp cli index_repository \
  --repo-path "$PWD" --mode full --persistence false
codebase-memory-mcp cli list_projects
```

These flags were checked against the installed CLI help. Select the returned project whose root matches the intended absolute path; do not guess from a similarly named project.

Then check its state:

```bash
PROJECT='exact-name-returned-by-list_projects'
codebase-memory-mcp cli index_status --project "$PROJECT"
```

Use the active MCP session to find one known symbol, read its source, and call `check_index_coverage` for every evidence path. Inspect missed/stale ranges directly. A successful index command alone is not complete discovery verification.

Do not run `graft init` by default: global MCP/hooks already provide the integration. If a concrete integration is missing, inspect that missing piece before adding any local wiring. Do not add another MCP server, hook representation or graph product automatically.

## 5. Use the tools according to the task

| Task | First choice |
| --- | --- |
| Architecture, symbols, callers and impact | Codebase Memory MCP; confirm project/freshness, then check evidence coverage |
| Fast source pack or graph fallback | `graft ask "specific question" --source`, `graft callers <symbol>`, or `graft map` |
| Smallest complete implementation/review | `ponytail` or the focused `ponytail-review` / `ponytail-audit` skill |
| Relationships across code and non-code artifacts | `graphify`; use its local output only for the current investigation |
| Config values, literals, unsupported files | Direct source reads / `rg` |
| Planning a substantial change | Existing `gstack-plan-eng-review`, when the task benefits from it |
| Reviewing a diff | Existing `gstack-review` |
| Browser QA report | Existing `gstack-qa-only`; use the project's intended browser/session |
| Recurring bug investigation | Existing debugging skill or `gstack-investigate`, choosing one workflow |
| Specialized work | Relevant global skill and, when useful and authorized, an existing specialist role |
| Durable project facts / handoff | Application's own canonical docs; personal scratch notes ignored locally; no secrets |

Claude invocation example: `/gstack-review`. Codex example: `$gstack-review`. State the diff, project and scope. Shipping, deployment and service-changing workflows require the corresponding task authorization.

Use one discovery tool per question unless the second resolves a real gap. Graphify is not the default code-discovery tool and its MCP/search guards are intentionally not installed. Codebase Memory is a structural graph, not a guarantee that every chat decision is remembered. gstack's optional gbrain/learning features are separate and are not enabled by this guide.

## 6. Verify readiness

In a fresh Claude/Codex session, verify the project root, one loaded local rule, and the availability of one relevant global skill/role. Verify one real graph query and its coverage if indexing applies. Run an existing lightweight baseline check when available; record pre-existing failures. No app restart is needed just to write instructions.

Run `ai-setup guard status --project /absolute/project/path` and
`ai-setup check-project --project /absolute/project/path`. If local `core.hooksPath`
overrides the guard, report that gap and integrate the checker into the existing hook or
required CI within the authorized scope. Do not claim repository enforcement from global
instructions alone. Existing local documents are not automatically migrated.

For Git:

```bash
git check-ignore -v --no-index -- \
  .claude/settings.json .codex/config.toml .agents/project-context.md \
  AGENTS.override.md CLAUDE.local.md agency-agents.json \
  .mcp.json graft/graph.json .codebase-memory/graph.db.zst .ai-local/handoff.md

# These commands only inspect; check for existing tracked/staged AI setup.
git ls-files -- .claude .codex .agents AGENTS.md AGENTS.override.md \
  CLAUDE.md CLAUDE.local.md 'agency-agents*.json' .mcp.json graft .codebase-memory .ai-local
git diff --cached --name-only
git status --short
```

Check **each** expected path in the ignore output; one matching path does not prove all patterns work. `--no-index` tests patterns even for tracked files, so the separate tracked-file inspection is necessary.

Report: root; context files; ignored paths; any already tracked AI files; available skills/roles; Graft and Codebase Memory checks; baseline test; skipped checks and reasons. A plain directory can be instruction-ready while Git/graphs remain not applicable or pending.
