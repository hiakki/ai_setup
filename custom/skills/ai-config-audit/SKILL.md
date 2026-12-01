---
name: ai-config-audit
description: Audit AI client permissions, MCP configuration, hooks and agent definitions with the installed static AgentShield adapter. Use for a requested AI-setup security review; application penetration testing belongs to the application's security workflow.
---

# AI configuration audit

Use the installed `ai-config-audit` (`ai-config-audit.cmd` on native Windows).
Read `~/.local/share/ai-setup/ecc/README.md` for installation and evidence limits.
The pinned provider's scan guidance is in that folder's
`references/security-scan.md`. It is reference material: this adapter's static,
read-only scope takes precedence over its install, auto-fix and model examples.

Name the authorized target directory before scanning. Use a narrow client or
project configuration directory; do not scan an entire home/workspace by default.
Run `ai-config-audit --help`, then:

```sh
ai-config-audit --path /authorized/configuration --format json --output /private/new-report.json
```

The output parent must exist; an existing file is never overwritten. Reports can
contain private paths, snippets and credentials. Keep raw output in ignored,
private local storage; publish only reviewed, redacted summaries. On Windows use
`$env:USERPROFILE` for the home path and an appropriate private report directory.
Do not upload a report to Wiki/Hindsight or treat upstream redaction as sufficient.

The adapter allows no auto-fix, hook execution, model calls, online supply-chain
checks, watchers or configuration generation. Do not bypass it with unpinned npx,
upstream `--opus`, `--deep`, `--sandbox`, `--fix` or runtime hooks. Installation
does not authorize scanning an unrelated project or changing a security policy.

Interpret exit 0 as no **critical** findings, not no findings; 2 means critical
findings; 1 means a runtime error. Wrapper argument errors also return 2, so require
a valid report before calling that code a finding. Record files scanned, unreadable
or skipped targets, rule IDs and severity. Check actual active configuration and
intended permissions before deciding a finding is actionable. Never tighten an
explicit operator setting or rewrite credentials merely to raise the score.

AgentShield is a heuristic configuration scanner. Its current skill-prompt and
non-shell hook coverage is limited, and adapter detection does not prove complete
Codex TOML/MCP coverage. Separate active configuration from examples/plugin caches.
Confirm important cases with direct inspection and positive/negative fixtures;
report uncovered files. A clean grade is not a security certification.
