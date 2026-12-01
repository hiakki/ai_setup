# Selected ECC workflows

Reviewed 22 October 2026. This integration adds static AI-configuration auditing,
reviewed learning drafts from Git history, and targeted context retrieval for
specialists. It preserves ai_setup as the distribution library, app-owned current
docs, Hindsight retrieval and Wiki proposals. It does not install the ECC plugin,
its full agent roster, observation hooks, background observer or evaluation engine.

## Install and sync

New default installations include the `ecc` component. Existing machines with
this repository revision can install or update only this selection:

```sh
bash install.sh sync --only ecc
```

```powershell
.\install.ps1 -Action sync -Only ecc
```

The ordinary `ai-setup sync` path also includes new default components. Publication
and running sync on each target machine remain necessary. `ai-setup update` is a
lighter shared-content operation and does not install/upgrade this runtime.
No scheduled sync, account connection, service restart or inference key is needed.
Reload the AI client session if its skill catalog has not refreshed.

Supported installer targets: macOS/Linux x64 and ARM64, native Windows x64, without
WSL. The Python installer and pinned Node runtime execute the same audit adapter.
Ubuntu/Debian use the existing installer's prerequisites. Native Windows ARM64 is
outside the repository's supported installer targets.

## Global workflows

| Skill | Purpose | Required evidence |
|---|---|---|
| `ai-config-audit` | Static permissions, hooks, MCP and agent-config review | Named authorized target, valid report, actual-file triage and uncovered-file disclosure |
| `learning-from-git` | Recover missed lessons and draft an existing central skill/case improvement | Bounded history plus diffs/current source; reasons and test outcomes need supporting evidence |
| `iterative-context-retrieval` | Improve incomplete specialist handoffs | Exact sources/revisions, graph coverage, remaining gaps and a bounded next query |

Skills install into `~/.agents/skills` for Codex discovery, with Claude links (native
Windows directory junctions) in `~/.claude/skills`. `~` means the installing user's
home; PowerShell commands can use `$env:USERPROFILE`. The `ecc` component installs
its own skills and guidance, and refreshes ECC routing in `development-quality`
and `openrig-team` only if already installed. It preserves personal edits and other
client settings. The normal
`custom` component also distributes these small adapter skills; their downloaded
references and audit runtime require `ecc`. Missing dependencies must be reported,
not silently installed per project.

The original references and license are fetched at installation into
`~/.local/share/ai-setup/ecc/references/`. They are not copied into this Git repo.
The installed `README.md` is this guide. Its adjacent `runtime.json` records the
actual provider pins and local executable paths; it contains no credentials.

Examples of requests to Claude/Codex:

- “Use ai-config-audit to review this project's AI configuration without fixing it.”
- “Use learning-from-git on this repository's last release; propose generic lessons
  missing from the existing central case and identify unsupported reasoning.”
- “Use iterative-context-retrieval to give the backend specialist the exact current
  retry contract, relevant tests and unresolved coverage gaps.”

Skills guide selection; installation does not prove that a client invoked them.
There is no measured productivity or model-quality improvement yet. For comparative
testing use the existing Promptfoo pilot in `docs/DEVELOPMENT_QUALITY.md`, with
authorized repeated model runs and independent graders. ECC's current evaluation
engine explicitly disables candidate execution; it is not installed here.

## Static audit command

```sh
ai-config-audit --help
ai-config-audit --path "$HOME/.claude" --format json --output /private/new-audit.json
```

```powershell
ai-config-audit.cmd --path "$env:USERPROFILE/.codex" --format json --output "$env:TEMP/new-audit.json"
```

Choose an existing private output directory and a new filename. On POSIX reports
are created with mode 0600; Windows inherits the destination directory's ACL.
Reports can contain sensitive snippets: keep them out of Git and do not upload
them wholesale to shared memory or Wiki. Redact and review before sharing.

The maintained wrapper accepts only path, format, output and version. It invokes
AgentShield's static scan without auto-fixes, sandbox hook execution, active
injection, model analysis, online lookups, custom rule execution or watchers.
The package is not an OS sandbox; review changes to the pin and keep target scope
narrow. Installation/verification runs help/version only, never a personal scan.
Exit 0 means no critical findings, 2 means critical findings; 1 is a runtime failure.
Wrapper argument errors also return 2: a valid JSON report distinguishes findings
from a failed invocation. Existing output files are never overwritten.

AgentShield's grades are heuristic. Its freeform skill-prompt and non-shell hook
coverage is incomplete, and recognizing a Codex adapter does not prove complete
TOML/MCP inspection. Check files scanned and distinguish active config from examples
or cached plugins. A zero-finding report on an unsupported/empty target is not a
pass. False positives need direct-file review; do not weaken intentional workflows
or copy template policies simply to increase the grade.

## Provenance and maintenance

- AgentShield: original npm `ecc-agentshield@1.6.0`, root tarball SHA512 integrity
  pinned in `manifest.json`; lifecycle scripts and npm audit disabled. Transitive
  npm dependencies resolve at install time; this is not a full dependency lock.
- Workflow references: original `affaan-m/ECC` commit
  `90606c8315ee09cafc303515c5f33024db6b9882`, source ID `ecc-workflows`.
  Selected files: `commands/skill-create.md`, `skills/security-scan/SKILL.md`,
  `skills/iterative-retrieval/SKILL.md`, plus upstream MIT license.
- Existing `video-editing` remains at its separate reviewed ECC pin. Selecting new
  workflows does not silently upgrade that unrelated skill.
- Our three adapter skills, static wrapper and integration policy are maintained
  here. Upstream references cannot override our scope or publication boundaries.

Sources: [ECC](https://github.com/affaan-m/ECC),
[AgentShield](https://github.com/affaan-m/agentshield),
[scanner limitations](https://github.com/affaan-m/agentshield#scanner-accuracy-notes),
[skill extraction](https://github.com/affaan-m/ECC/blob/90606c8315ee09cafc303515c5f33024db6b9882/commands/skill-create.md),
[retrieval](https://github.com/affaan-m/ECC/blob/90606c8315ee09cafc303515c5f33024db6b9882/skills/iterative-retrieval/SKILL.md).

## Verification record

Observed on 22 October 2026:

- macOS ARM64, Ubuntu 24.04 ARM64 and Debian 12 ARM64: fresh installation and
  repeat sync through `install.sh` passed. The real pinned scanner passed broad
  shell-allow and restricted-deny controls, read-only target preservation, rejected
  active flags, private report handling and global skill/reference discovery.
- A real critical-finding report larger than 64 KiB passes JSON parsing. The first
  personal pilot exposed upstream stdout truncation at exactly 65,536 bytes:
  `process.exit(2)` can precede pipe flush. The adapter now asks upstream for a
  synchronous report in a private temporary directory, validates JSON, then emits
  the complete report. Missing, malformed and wrong-type reports fail without
  creating a destination. Do not infer completeness from exit code or a small fixture.
- Local Claude and Codex configuration scans completed with valid reports. Raw
  output stays private and ignored. Manual triage confirmed many false positives
  on npm SHA512 integrity values and cached/template content. Findings still need
  source/context review; no permissions or credentials were changed. This is not
  a complete security assessment, and no application scan was performed.
- The current Mac's ECC component passes its dedicated verification. Whole-home
  installer verification still reports a pre-existing edited aggregate docs
  directory; those edits were preserved. This is not a fully verified global sync.
- Independent review and three skill scenario walkthroughs covered incomplete
  scan coverage, unsupported Git-history reasoning and stale retrieval. These are
  bounded behavior checks, not measured client skill triggering or productivity.
- Managed-Python regression suite: 192 tests, 188 passed and four existing
  platform/optional skips. Focused ECC tests include wrong-type/malformed reports,
  missing provider, user-edit preservation, native Windows launcher rendering and
  default/sync selection. Launcher rendering is not native Windows execution.
- Native Windows x64: implementation and launcher unit checks are present, with
  fresh-install/sync and real-fixture CI in `.github/workflows/ecc.yml`; actual
  Windows execution remains unverified. x64 macOS/Linux execution and comparative
  model runs were not performed. No additional model provider was used.

The provider's install emits a deprecated `glob@11.1.0` dependency warning. A
separate npm advisory audit timed out; dependency vulnerability clearance is
unverified. Installation verifies the root tarball integrity and skips lifecycle
scripts, but does not make a dependency-security certification.

The Ubuntu public-image pull initially stalled in Docker Desktop's credential
helper. An isolated empty Docker client config fetched the public image through
the existing local daemon; no account credentials or daemon restart were needed.
The first full unit invocation used an unrelated system Python missing `tomlkit`;
use the installer's managed Python/requirements for the suite. A stale default-
component test mock was also extended for `ecc`, preserving its network-free intent.

Git publication and target-machine synchronization remain separate from local
installation. Tests use synthetic fixtures; no personal report is uploaded by CI.
