# Portable AI setup

For an existing machine, use `ai-setup sync --dry-run`, then `ai-setup sync` to
fetch and apply the published full setup, including new default tools and previously
installed optional components. `ai-setup update` remains a lighter shared-content
refresh. See [machine setup and synchronization](docs/MACHINE_SYNC.md) for all
platform commands, migration from older installers and verification limits.
See the [Mac-to-laptop audit](docs/MACHINE_PARITY.md) for component coverage,
organization-owned tools and recovery after another installer changes discovery.

[Development quality](docs/DEVELOPMENT_QUALITY.md) adds shared React skills,
agent evaluation, AST/API testing and optional profiling/output tools. Included
in new installs; existing machines use `--only quality,docs` (`-Only` on Windows).

[Selected ECC workflows](docs/ECC.md) add read-only AI-configuration audits,
reviewed Git-history learning and targeted specialist context retrieval. Included
in new installs; existing machines use `sync --only ecc` (`-Action sync -Only ecc`
on Windows). No full ECC plugin, observation hooks or background learning.

Recreate the documented Claude Code + Codex environment on another machine. Provider skills, agents, plugins, binaries, and runtimes are downloaded from their original publishers. This repository contains the installer, pinned source manifest, personal rules, adapters, tests, and local custom skills.

[Anti Slop](docs/ANTISLOP.md) adds six globally shared quality-check skills through
both installers, with central routing instead of per-project rule copies.

Browse the [custom skill catalog](custom/skills/README.md) to share or install an individual skill.

[Verified agent learning](docs/VERIFIED_LEARNING.md) adds `ai-learn` and a global
skill to the default macOS/Linux/native Windows installation. It runs bounded
agent tasks, checks real artifacts, compares matched results and exports reviewed
training conversations. Use installed Claude/Codex now or configure a self-hosted
OpenAI-compatible tool-calling endpoint later. No model is silently trained, and
private traces stay outside repositories. Existing machines can add it with
`bash install.sh install --only learning` or `.\install.ps1 -Only learning`.

[Cross-model quality](docs/CROSS_MODEL_QUALITY.md) extends that same component
with `ai-collaborate`: Claude leads UI/UX and visual design; Codex implements one
step at a time, verifies locally, obtains Claude's review and reworks it before
advancing. Other domains use optional consultation. Only sanitized prose is sent;
no repository contents, diffs
or project access are shared. Codex reviews and verifies locally before retaining
useful lessons. No project imports or new service are required.

Maintain shared content once and reuse it across projects and machines with the
[central AI hub](docs/CENTRAL_AI_HUB.md). The walkthrough covers the architecture,
installation, central updates, contributions and rollback. Existing installations
can add it with `bash install.sh install --only custom,docs,hub` or
`.\install.ps1 -Only 'custom,docs,hub'`.

[Speech to task](docs/SPEECH_TO_TASK.md) adds optional local desktop dictation with
`bash install.sh install --only voice` or `.\install.ps1 -Only voice`, then
`ai-dictate`. Handy and its multilingual model come from pinned original-provider
downloads. The global `speech-to-task` skill also works with native dictation or
typed notes: **“Refine this”** produces a brief only; **“Do this”** follows normal
authorized execution. Microphone/desktop permissions are a one-time user action.

The [central authoring policy](config/CENTRAL_LIBRARY.md) requires agents to search before
creating reusable AI skills, roles or learning docs. Application architecture and
product/release docs stay in their own repositories. `ai-setup search "TOPIC"` searches central and
installed content; `ai-setup library` locates authoring checkouts. The hub also installs
a global Git commit guard, preserving existing hooks. Check its effective coverage with
`ai-setup guard status`; local overrides and bypasses require the supplied CI gate.
This is not filesystem write isolation. The guard permits application documentation;
private reusable AI material requires an authorized private source.

Use the [frontend development guide](docs/FRONTEND_DEVELOPMENT.md) for visual
references, design tokens, purposeful motion and browser checks from the first
screen. It extends the shared `build-usable-apps` skill for new and existing apps.

[Logo Design](docs/FRONTEND_DEVELOPMENT.md#logo-design-and-local-context-tools)
adds original SVG logo design, audits and delivery variants. [Context Mode](docs/CONTEXT_MODE.md)
adds local MCP tools for large output processing and indexed retrieval. Both are
included by default for Claude/Codex, fetched from their pinned original providers;
no Context Mode capture/routing hooks or extra model account are enabled.

Use the [project catalog](docs/PROJECT_CATALOG.md) to locate existing apps' current
architecture and operations, and the [learning workflow](docs/LEARNING_WORKFLOW.md)
to capture failed attempts, successful fixes and superseded decisions centrally.
The [case catalog](docs/case-studies/README.md) preserves reviewed experience;
apps retain their current architecture, cron, CI/CD and release docs.

[Hermes Agent](docs/HERMES.md) is included in the normal one-click setup:
`bash install.sh` or `.\install.ps1`. Its shared agent skill is included in `custom`;
its runtime is downloaded directly from pinned NousResearch source. Use
`--only hermes` or `-Only hermes` only for selective installation or repair.

[Shared developer knowledge](docs/SHARED_DEVELOPER_KNOWLEDGE.md) adds Entire's
Git-native Claude/Codex evidence capture and an optional central Agent Wiki MCP.
Entire is installed by default but remains disabled in every repository until its
owner opts in. Agent Wiki is one self-hosted server; developer machines register
its MCP automatically during the default install when an individual key is configured.

For model selection, use the shared [AI model comparison skill](custom/skills/ai-model-comparison/SKILL.md) to keep exact-product scores separate from unmatched model references. See the [agentic model comparison](docs/AGENTIC_AI_MODELS.md) and [decision AI comparison](docs/DECISION_AI_MODELS.md): quality evidence, pricing, CPU/GPU sizing, and SemIf/Laya options from 4 GB systems to large GPU deployments.

## Install

On **Ubuntu 24.04+, Debian 12+, or macOS with Homebrew**, run as the user who will use the tools:

```bash
git clone https://github.com/hiakki/ai_setup.git
cd ai_setup
bash install.sh
```

The single-command entry point is:

```bash
curl -fsSL https://raw.githubusercontent.com/hiakki/ai_setup/main/bootstrap.sh | bash
```

Allow at least **12 GiB free disk space** for packages, builds, caches and browsers. Linux asks for sudo only for OS packages. The AI environment is installed for the invoking user, not globally for every server account. macOS needs Homebrew and its command-line tools first. Start a new shell/client after installation so PATH, skills, roles, and hooks reload.

On **native Windows x64 (Windows 10/11 or Server 2022+)**, run `install.ps1` from the checkout in PowerShell 5.1 or 7. **No Ubuntu or WSL is required.** Tools, skills, roles and configuration install into your Windows user profile:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

Allow **20 GiB free disk space** for a fresh Windows setup. The launcher installs Python 3.12 and Git for Windows if needed, then native Node, clients, graph tools, FFmpeg and browsers. Git Bash supplies the shell needed by some provider scripts. Graft's native parser requires Microsoft C++ Build Tools; if missing, the installer downloads Microsoft's signed installer and Windows asks for elevation. If Windows requests a reboot, reboot and rerun the same command. Windows ARM64 is not currently supported by this launcher.

After pushing this native-Windows change, the download-and-run command is:

```powershell
& ([scriptblock]::Create((Invoke-WebRequest -UseBasicParsing 'https://raw.githubusercontent.com/hiakki/ai_setup/main/install.ps1').Content))
```

Start a fresh terminal after installation to load the user PATH. Existing WSL installations remain separate; run `install.sh` inside a chosen WSL distribution if that is your intended environment. Actual Windows execution is pending. The included GitHub workflow exercises Windows PowerShell 5.1 and PowerShell 7 after you push.

## What gets installed

| Component | Contents / source |
| --- | --- |
| Clients and runtimes | Pinned Codex, Claude Code, Node, Bun, Skills CLI, Graft, Playwright MCP; OS FFmpeg |
| Shared provider skills | Emil, Taste, Impeccable, Addy Osmani engineering, Anthropic incident response, marketing, ECC video editing, ScrapeCreators, Superpowers, TypeSafe, Vercel discovery, OpenAI utilities, PowerShell Windows CLI |
| Specialist roles | 32 selected roles fetched from `msitarzewski/agency-agents`; two VoltAgent PowerShell roles; three Codebase Memory roles; five blog roles |
| Blog | All 32 upstream skills, both clients' role adapters, isolated Python runtime and Chromium rendering |
| gstack | Pinned official suite, built tools, prefixed Claude/Codex skills, shared source checkout; no optional learning or automatic upgrades |
| Graph integration | Codebase Memory and Graft for routine code intelligence; on-demand Graphify for mixed code/docs/schema/PDF/Office graphs |
| Minimal implementation review | Ponytail's six upstream skills, installed without its lifecycle hooks |
| Design/browser | Isolated headless Playwright MCP; Figma remote MCP and official Codex Figma plugin |
| Rules | Portable global preferences, workflow/release evidence rules, project-onboarding reference, local AI Git exclusions |
| Custom additions | Laya, SRE incident investigation, HyperDX regression memory, build-usable-apps, social-rights-review, india-card-research, auditable-business-workflows, reliable-web-app-operations, Hermes agent guidance, ai-model-comparison, api-docs-governance, service-architecture-and-extraction |
| Shared hub and docs | Per-user `ai-setup` status/sync/update/contribute/rollback command and local documentation bundle; pinned dotagents stages custom skills in isolation |
| Hermes | Included by default: pinned NousResearch runtime, shared-skill discovery and Claude/Codex guidance; provider login is separate |
| Context7 | Default remote documentation MCP for both clients; anonymous access, existing authentication preserved |
| Entire | Default checksum-pinned native CLI; repository capture remains opt-in and raw checkpoints stay project-private |
| Agent Wiki (optional) | Central Git-backed proposal/discussion MCP registration; server deployment helper fetches the pinned upstream source |
| UI skills | Default `create-design-md` and `fixing-metadata`, from pinned `ibelick/ui-skills` |
| Strix (optional) | Native checksum-verified CLI and nine upstream security skills; no automatic scans or Docker installation |
| SkillUI (optional) | Pinned global `skillui` CLI for project design context; local directory mode needs no browser or API key |

See [manifest.json](manifest.json) for exact provider URLs, revisions, selections and package versions, and [the inventory](docs/INVENTORY.md) for migration decisions. Research-only model benchmarks and the 72-repository recommendation list are not installed.

## Layout and ownership

```text
~/.agents/skills/<name>/           Shared skills, read directly by Codex
~/.claude/skills/<name>            Claude links/adapters
~/.agents/skills/.sources/         Downloaded provider checkouts and suite runtimes
~/.codex/agents/                  Codex TOML roles
~/.claude/agents/                 Claude Markdown roles
~/.local/bin/                    Tool launchers
~/.local/share/ai-setup/          Node/npm/bootstrap runtime and reference docs
~/.local/share/ai-setup/docs/     Shared documentation bundle; open README.md
~/.local/state/ai-setup/          Installation state, config backups, verification
```

Downloaded payloads live on the destination machine, outside this Git repository. `.work/` is an ignored development/test area and must never be published. Provider licenses remain in their source checkouts and skill assets. The bundled local instructions have distinct provenance: [custom/README.md](custom/README.md).

Reusable project skills are now shared globally: [scope, sources and migration](docs/GLOBAL_SKILLS.md). The skills component also downloads Anthropic testing strategy and document co-authoring, Vercel web design guidelines and Wshobson quantitative research skills from pinned original providers. Application context and documentation stay in the application's own repository. Reusable AI skills, roles and generic learning are maintained centrally; private shared AI material needs an authorized private source. Projects consume the global installation without duplicating its skill/agent libraries.

The installer preserves unrelated configuration. It refuses conflicting existing skill folders, edited managed files, unexpected source revisions during `install`, duplicate role names, and conflicting MCP definitions. Use `sync` for runtime/provider pin changes and new components, or `update` for shared-content changes only; older checkouts are retained. It backs up files before merging configuration and does not automatically delete or replace an older setup that it cannot prove it owns.

On Windows, an existing local Playwright MCP entry is reused with its configured browser. For example, `npx -y @playwright/mcp@latest --browser chrome` keeps using Chrome and skips the installer's Chromium download. Each client's existing Playwright entry is preserved; a client without one receives the existing launch settings. With no existing local entry, the installer sets up its managed Chromium browser. The full installation smoke check still tests the configured browser.

Rerun the same command after a failed download; installed component state is retained. Review a reported collision before relocating that specific old file. Do not delete your entire client configuration. Backups are under `~/.local/state/ai-setup/backups/`.

Browser downloads use a five-minute socket timeout instead of Playwright's 30-second default. This applies to Playwright MCP, blog/Patchright and gstack through their shared installer environment. An explicit `PLAYWRIGHT_DOWNLOAD_CONNECTION_TIMEOUT` value is preserved. To recover an older checkout from a browser download timeout, rerun from PowerShell with:

```powershell
$env:PLAYWRIGHT_DOWNLOAD_CONNECTION_TIMEOUT = '300000'
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

Keep the original `-HomeDirectory` argument if you used one. Completed browser downloads are reused; an incomplete archive may need to download again. This timeout controls inactivity during download, not the maximum total download duration. See [Playwright's download configuration](https://playwright.dev/docs/browsers#install-behind-a-firewall-or-a-proxy).

If the native Windows Playwright MCP download still reports a timeout after this increase, rerun `./install.ps1` from the updated checkout. The pinned downloader can hit Node's five-second connection timeout before IPv6-to-IPv4 fallback completes, while its error prints the much longer configured timeout. The Windows integration step now preloads `config/playwright-download-timeout.cjs` for the download command and its workers so that the configured timeout also applies during connection establishment. This leaves TLS verification, proxy settings, address selection, and browser extraction with the provider and does not persist Node options.

## Preview, verify, and selective recovery

```bash
bash install.sh plan                      # No writes/downloads; Python 3.11+ needed
bash install.sh verify                    # Installed paths, rules and config
bash install.sh install --only skills,agents,custom,rules
ai-setup status                           # Installed shared content and local edits
ai-setup search "deployment rollback"     # Search before authoring central material
ai-setup library                          # Canonical authoring paths
ai-setup guard status                     # Check effective Git enforcement here
ai-setup sync --dry-run                   # Preview full machine refresh and local-edit blockers
ai-setup sync                            # Refresh runtimes, defaults and installed optional tools
ai-setup update                           # Fetch central revision; update installed shared components
~/.local/share/ai-setup/venv/bin/python smoke.py  # Actual local graph/browser flows
```

Default components: `runtime,skills,agents,custom,blog,gstack,integrations,graphify,context7,contextmode,quality,ecc,learning,agentreach,openrig,rules,figma,hermes,entire,docs,hub`.

[`openrig`](docs/OPENRIG.md) supplies a central lead and 13 specialist roles through
`ai-team`, reusing shared skills for existing and new projects. macOS/Linux run
teams locally; native Windows installs an SSH entrypoint to a macOS/Linux host,
without WSL. Existing installations: `bash install.sh install --only openrig` or
`.\install.ps1 -Only openrig`. No agents or daemon start during installation.
Both entry points select `all` by default, using the shared default profile in
`setup.py`. Optional components are `strix,skillui,hindsight,agentwiki,obscura,voice`. Agent Wiki
is added to `all` automatically when `AGENT_WIKI_TOKEN` or `AGENT_WIKI_API_KEY` is
available in the process environment or `~/.config/ai-setup/secrets.env`; the other
optional components remain explicit.
[`obscura`](docs/OBSCURA.md) adds checksum-pinned web extraction and its upstream
global skill for macOS, Linux and native Windows x64. Install with
`bash install.sh install --only obscura` or `.\install.ps1 -Only obscura`; use
`all,obscura` for a fresh full setup that includes it. Later full sync retains it.
It runs on demand; Chromium remains the browser for UI and media/editor testing.
Use `--only all,strix,skillui` or `-Only 'all,strix,skillui'` for the default profile plus both tools.
Hermes provisions its own upstream runtime.
[`agentreach`](docs/AGENT_REACH.md) installs the pinned Agent Reach research CLI,
shared skill, isolated video/RSS dependencies and OpenCLI. Existing machines use
`bash install.sh install --only agentreach` or `.\install.ps1 -Only agentreach`.
No social accounts, Browser Bridge, model keys or background services are configured.
`skills` installs Ponytail's upstream implementation, review and audit skills without its lifecycle hooks. `graphify` installs the pinned upstream CLI with PDF, Office, SQL and Terraform readers plus its generic global skill. It intentionally does not register another MCP server, search guard or project-local integration; use it only when mixed artifacts justify a third graph.
`hindsight` connects Claude/Codex to your selected remote memory bank through MCP.
Set `HINDSIGHT_MCP_URL` and select `--only all,hindsight` / `-Only 'all,hindsight'`,
or add only `hindsight,docs,hub` to an existing setup. Codex can load its bearer
credential from the private user-level file described in the guide; Claude keeps
an environment-variable reference. No key or personal server is bundled. See
[Hindsight setup](docs/HINDSIGHT.md) for credential loading and live verification.
`entire` installs the native CLI without enabling any repository, and the full smoke
test checks its executable. Enable it only in
an approved private project with a dedicated private checkpoint remote. `agentwiki`
registers the operator-selected central `/api/mcp` endpoint for both clients; it
does not start a per-developer server. See the
[shared developer knowledge guide](docs/SHARED_DEVELOPER_KNOWLEDGE.md).
`docs` installs the shared Markdown reference bundle; `hub` installs the central
search/update/contribution command, Agent Wiki server deployment helper, client
guidance and global Git commit guard.
The guard forwards existing hooks and preserves an explicit operator disable.
dotagents is an isolated
staging dependency of `custom`; the existing installer remains the sole owner of
real global skills and client files. `ai-setup update` updates already-installed
shared components only. `bash install.sh update` / `-Action update` instead applies
the current checkout. See the [hub walkthrough](docs/CENTRAL_AI_HUB.md) before rollout.
Install `runtime` before the other runtime-dependent components. `--home /absolute/path`
selects a separate installation home; it is useful for testing, not a way to install
into another user's account with the wrong ownership. Hermes on Windows requires
the current user's home because its upstream installer registers that user's PATH.

Windows equivalents, from the checkout:

```powershell
.\install.ps1 -Action plan
.\install.ps1 -Action verify
.\install.ps1 -Action sync
.\install.ps1 -Only 'skills,agents,custom,rules'
# Isolated installation (does not persist that home's PATH in your user profile):
.\install.ps1 -HomeDirectory 'C:\AI setup test' -Only 'skills,agents,custom,rules'
& "$HOME/.local/share/ai-setup/venv/Scripts/python.exe" smoke.py
```

`plan` needs an existing Python 3.12–3.13 on Windows and makes no downloads. Directory junctions share Windows skill folders without requiring Developer Mode. Native MCP registrations use executables directly; terminal commands have Windows and Git Bash launchers.

To repair only these tools on an existing installation:

```bash
bash install.sh install --only entire
bash install.sh install --only agentwiki
```

```powershell
.\install.ps1 -Only 'entire'
.\install.ps1 -Only 'agentwiki'
```

`skills` installs the provider skill selection, including the two new UI skills.
SkillUI needs Node 18+ and npm (already supplied by `runtime`). Strix installs a native
CLI on Windows; local scans additionally need a Docker Linux-container backend.
See [web development tools](docs/WEB_DEVELOPMENT_TOOLS.md) for agent discovery,
usage, authentication, preservation behavior and runtime limits.

The installer pins top-level npm versions and Git commits. OS packages and upstream Python dependency ranges remain platform/resolver dependent; this is not a byte-identical OS image. Review and change pins deliberately. Do not run a generic `skills update` over the separately managed blog/gstack adapters. The shared `update` action fetches changed provider pins into separate checkouts, preserves older source caches, and refuses locally edited managed destinations. The installed `ai-setup update` command additionally creates a recovery snapshot before applying the selected central revision. Retired skills are not automatically deleted.

Graft uses a separate Node 20 runtime because its pinned native parser failed to build with Node 24 on Linux ARM. Other tools use Node 24. The installer trusts only the exact provider hooks it installs, using hashes reported by Codex itself. It does not enable optional gstack learning, desktop-browser integration or automatic upgrades.

Playwright's Chromium sandbox is enabled by default. Run under an unprivileged account with browser sandbox support. In an isolated container that cannot support it, explicitly use `AI_SETUP_BROWSER_NO_SANDBOX=1 bash install.sh`; this disables that browser sandbox and relies on the container's isolation. Keep the same option when rerunning the installer in that container.

## Account and private service setup

Installation does not transfer authentication, authorize spending, or copy secrets. Log into Codex (`codex login`) and Claude (`claude`) on the new machine. Figma authorization is separate for each client (`codex mcp login figma`; Claude `/mcp`).

Client model choices and permission policies remain account-specific. The observed local choices were Codex `gpt-6-astra` with medium reasoning and Claude `opus[1m]`; choose available models after login. Existing choices are preserved.

For Laya, provide `LAYA_ENDPOINT` and `LAYA_API_TOKEN` through your private environment, or provision `~/.config/laya/config.json` containing `endpoint` and `token`. Use mode `0600` on Unix; on Windows the file must belong to your current user and grant access only to that user, SYSTEM and Administrators. Then run the bundled synthetic check:

```bash
python3 ~/.agents/skills/laya-decisions/scripts/predict.py \
  --input ~/.agents/skills/laya-decisions/assets/smoke-request.json
```

In PowerShell, use the installed interpreter:

```powershell
& "$HOME/.local/share/ai-setup/venv/Scripts/python.exe" "$HOME/.agents/skills/laya-decisions/scripts/predict.py" --input "$HOME/.agents/skills/laya-decisions/assets/smoke-request.json"
```

TypeSafe and ScrapeCreators need their own credentials before live use. Private HyperDX, Servinoza and Stripe integrations are account/project-specific; they are not silently pointed at the original workstation's services. See [connections](docs/CONNECTIONS.md). No model weights, benchmark environments, paid services, production endpoints or authentication caches are replicated.

## Development checks

```bash
python3 -m venv .work/venv
.work/venv/bin/pip install -r requirements.txt
.work/venv/bin/python -m unittest discover -s tests -v
python3 custom/skills/laya-decisions/scripts/test_predict.py
bash -n bootstrap.sh install.sh
# Optional, with PowerShell installed: simulated native bootstrap/process boundaries
python3 tests/check_windows_launcher.py --pwsh /absolute/path/to/pwsh
```

Actual platform results and remaining limits are recorded in [verification](docs/VERIFICATION.md). Installation, local runtime checks, account authorization, and paid/provider-backed workflows are separate evidence levels.
