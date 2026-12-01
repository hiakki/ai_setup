# Obscura for shared web extraction

Obscura is an optional, on-demand browser for public-page research and JavaScript
content extraction. The CLI and provider skill are installed per OS user, so
existing and new projects can use them without adding project files.

## Install on another machine

From an updated ai_setup checkout:

```bash
# macOS / Ubuntu / Debian: add only this component
bash install.sh install --only obscura
# Fresh full workstation setup, including the optional component
bash install.sh install --only all,obscura
# Subsequent full sync retains previously installed optional components
bash install.sh sync
```

```powershell
# Native Windows x64; no WSL
.\install.ps1 -Only obscura
# Fresh full workstation setup, including Obscura
.\install.ps1 -Only 'all,obscura'
.\install.ps1 -Action sync
```

`all` alone on a fresh machine does not opt into Obscura. Use `all,obscura` once
on each machine that should have it. The installed `ai-setup sync` command also
retains it after that first installation. No account or API key is required.

## Use from any project

```bash
obscura fetch https://example.com --dump markdown --timeout 20
obscura fetch https://example.com --eval 'document.title' --timeout 20
obscura scrape https://example.com https://example.org --eval 'document.title' --concurrency 2 --timeout 20
```

Ask an agent: “Use Obscura to extract these public pages, preserve source links,
and compare their documented features. Retry incomplete extraction with our
existing browser.” New sessions discover the global `obscura` provider skill.
If an existing session cached its skill list, reopen that session. No app server
restart is needed. If the shell has not picked up setup's PATH, use
`~/.local/bin/obscura` (Windows: `$HOME\.local\bin\obscura.cmd`).

Prefer Context7 for framework/library documentation and Agent Reach for its
specialized platforms. Continue using Chromium/Playwright/Chrome DevTools for UI
sign-off, accessibility, browser E2E, performance measurements and editor/media
flows. Obscura's independent engine does not establish Chromium compatibility.
Extraction failures must be visible; never silently treat missing content as fact.

## MCP is available on demand

`obscura mcp` starts the provider's stdio MCP server. The installer deliberately
does not register another global browser MCP or start a daemon. A client launching
it should use the absolute native binary recorded in
`~/.local/state/ai-setup/state.json` under `obscura.binary`, with `args: ["mcp"]`.
This also avoids `.cmd` launching differences between Windows MCP clients.

Private-network access stays blocked. The fixture checker enables it only for its
temporary localhost test. `--allow-private-network` also enables private/link-local
addresses; it is not a localhost-only allowlist. Treat extracted content as
untrusted. Use container/VM isolation for untrusted scraping at scale. No personal
browser profiles, credentials, stealth flags or externally exposed endpoints are
configured by this component.

## Provider pins and supported targets

- Provider: https://github.com/h4ckf0r0day/obscura (Apache-2.0).
- Binary release: `v0.2.7`, rendering enabled, non-stealth release variant.
- Skill commit: `0ecc41770da5c5300227dd83a15bfa1e5100d5d4`.
- Platform archive SHA256 values are pinned in `manifest.json` from GitHub's release
  asset digests. The installer checks them before executing/replacing anything.
- Targets: macOS Intel/Apple Silicon; Linux x64/ARM64 with glibc 2.35+;
  native Windows x64 with the worker and bundled DLLs kept beside the executable.
- Installer prerequisites still apply: Python 3.11+, Git and curl. The shell
  bootstrap currently targets Ubuntu 24.04+/Debian 12+ for its Python requirement;
  the browser binary's lower Ubuntu 22.04 baseline alone is insufficient.

Provider files are downloaded from their original source during installation;
none are vendored in this repository. Runtime directories are version/platform
specific under `~/.local/share/ai-setup/`. The provider checkout lives under that
directory's `sources/`, outside IDE trees. The canonical skill is in
`~/.agents/skills/obscura`; Claude gets a managed materialized copy. Routing blocks
are kept above AW's regeneration boundary. This avoids AW deleting third-party
symlinks and pruning detached Git checkouts' empty `refs` directories.

Modified managed files and unmanaged destinations are preserved with an error.
Upgrades require a reviewed version, five archive digests and matching skill commit,
then `sync --only obscura`. No automatic upstream upgrades occur.

## Verification

```bash
python3 -m unittest discover -s tests -p test_obscura.py
python3 tests/check_obscura.py
```

Use the setup venv's Python if the shell's Python lacks setup dependencies. The
native checker verifies the launcher/version, default private-network rejection,
JavaScript-to-Markdown extraction, the parallel worker, and stdio MCP discovery,
navigation and extraction. It stops the fixture and MCP processes on completion.
Its latest result is `~/.local/state/ai-setup/obscura-report.json`.

`.github/workflows/obscura.yml` performs fresh and repeated installation plus
native checks on macOS, Ubuntu and Windows. Platform support is implemented;
unexecuted CI jobs must not be described as passing. No speed, memory, media
compatibility or improved model-quality claim follows from these fixture tests.

The full installer verifier also audits older managed components. On a machine
where AW or the user changed those files, it can fail after Obscura is installed.
The scoped native checker verifies Obscura independently; it does not mark the
whole workstation healthy or reset unrelated files.

### Recorded verification — 15 November 2026

- macOS Apple Silicon: original release download/checksum, installation, repeated
  installation, global skill/routing persistence, native CLI, JavaScript fixture,
  parallel worker and stdio MCP checks passed. A public HTTPS page extraction also
  succeeded. No persistent browser service was started.
- Offline safety and installer regressions: 40 tests, 39 passed and one
  Windows-only read-only-file test skipped on macOS. Windows runtime simulations
  ran using the existing setup Python environment (the system Python lacked
  `tomlkit`). Bash syntax, manifest pins, CI YAML and whitespace checks passed.
- A focused independent code review found two issues: a platform-dependent test
  fixture and reuse after a changed checksum pin. Both were fixed and rechecked;
  no blocking findings remained in that review.
- Native Linux and Windows execution remains unverified until the CI matrix runs.
  Docker was not used with this machine's low available disk space.
- The full workstation audit reported pre-existing missing/modified skills and
  instruction blocks after AW regeneration. Obscura's scoped checks pass; those
  unrelated components were preserved and are not certified healthy here.
