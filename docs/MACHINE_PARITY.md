# What moves between developer machines

`ai-setup sync` fetches the central repository and applies the current default
components plus optional components already recorded on **that machine**.
It does not clone the source Mac's home directory or transfer its credentials.
`ai-setup update` refreshes shared content only; it does not install new runtimes.

## December 2026 Mac audit

| Content found on the Mac | Distribution and limits |
| --- | --- |
| Cross-model consultation, Claude-led design checkpoints, verified learning, coordinated delivery and evidence-led debugging | Central custom skills/rules and the default `learning` component; included in full sync |
| `ai-config-audit`, `learning-from-git`, `iterative-context-retrieval` | Default `ecc` component; pinned original ECC references and AgentShield, with local adapters |
| Obscura CLI and its skill | Optional `obscura`; original provider release and pinned checksums |
| Speech-to-task skill | Shared custom skills; optional `voice` adds Handy, the bilingual model and `ai-dictate` |
| Public UI/design, logo, animation, testing, blog and agency skills/agents | Original providers in `manifest.json`, plus component-generated adapters; no copied provider caches |
| OpenRig `openrig-skills`, `refocusing`, `rigs` | Exact matches to the pinned OpenRig package. Upstream daemon startup seeds these global skills. `openrig-team` is available at install time. Windows runs the team through an SSH host; it does not install a local OpenRig daemon |
| Organization AW registry skills (199 shared skills on the audited Mac) and AW/ECC stage skills | Separate organization-managed installation through the original AW provider and authorized account. They are not public `ai_setup` assets. Use the organization's AW bootstrap, then `aw status` / `aw doctor` to verify; do not copy the registry or credentials into this repository |
| Figma/client plugins, MCP integrations, subscription logins | Install/configuration support is component-specific. OAuth, organization access and per-machine login remain necessary |
| Project-specific cloud, observability, payment and diagnostic MCP servers | Keep in their authorized project/organization configuration. Do not turn private endpoints or credentials into a public global default |

The Mac had four unpublished custom skill directories and three unpublished
component bundles (ECC, Obscura, voice). Those bundles must travel together with
their runtimes, manifest entries, bootstrap changes, docs and tests.
The audit also found 108 absent managed skill links (107 Claude, one Codex) and
21 missing client instruction blocks. The canonical skill content remained intact.
The Mac's existing edited aggregate docs, RTK launcher, global Git ignore block
and AW-owned Git hook setting were preserved. These are separate reconciliation
items; repaired discovery and a refreshed hub do not certify a full-home sync.

## Install and refresh

On a fresh checkout, use `./install.sh` on macOS/Linux or `./install.ps1` in native
Windows PowerShell. After installation, run:

```text
ai-setup sync
ai-setup status
```

For the optional desktop voice and web extraction tools on a new laptop:

```text
ai-setup sync --only all,obscura,voice
```

Voice downloads roughly 2.2 GB of model data and needs a desktop session plus
microphone/accessibility permission. Do not add it to a headless server profile.
See [voice platform evidence and limits](SPEECH_TO_TASK.md),
[Obscura](OBSCURA.md), [ECC](ECC.md), and [Windows](WINDOWS.md).
Optional selections on one laptop do not automatically opt in another laptop.
Keep the same explicit component list when onboarding matching machines.

## When another installer removes discovery

The audited AW CLI's `linkWorkspace` calls a cleanup that removes all symlinks in
client discovery directories before recreating its own. This can remove another
installer's links. This source inspection establishes a collision mechanism;
it does not prove which historical command removed every missing entry.
The first repair was undone again during the audit. The corrected integration
detects AW and materializes managed client skill copies instead of symlinks;
future sync refreshes those copies while preserving local edits. Managed rules
are inserted above AW's generated-section boundary so regeneration preserves them.

After AW initialization, pulling or relinking, check and repair:

```text
ai-setup status
ai-setup repair-discovery
ai-setup repair-discovery --apply
ai-setup status
```

Repair is local and does not download or publish anything. It restores only absent
skill discovery paths whose source still matches the recorded managed content,
and completely absent managed blocks in Codex/Claude instruction files. It backs
up instruction files and preserves all other text. Existing edited paths, altered
blocks, broken existing links and unavailable/unowned sources are reported and
left unchanged. Run sync to obtain current canonical content; repair restores
the last installed version recorded on that machine.
Repair leaves intact links and existing blocks alone. Run the updated installer
or sync to migrate healthy existing links/blocks into the AW-compatible layout.

This is recovery, not continuous enforcement. Other tools that delete real
directories or the whole instruction file can still cause drift. Restart/reopen the AI client after installing or restoring skills so
its discovery list refreshes. No daemon/service restart is needed for this repair.

## Evidence boundaries

For an older Windows hub affected by the inherited-lock bug, pull the updated
checkout and run `.\install.ps1 -Only hub` before using `ai-setup sync`. An old
parent process cannot delegate its legacy Windows lock to the corrected installer.

The audit used skill contents, provider/install-state ownership, package sources,
managed hashes, client discovery paths and CI failure logs. It did not export
secrets, raw conversations, private organization skills or application repositories.
Local unit tests cover missing-link recovery, edited-content preservation,
repeat repairs and Windows backup collisions. The native CI workflows exercise
their own platform paths; a submitted workflow is not a passing result. Voice
unit tests do not prove microphone capture, desktop permissions or paste behavior
on another operating system. Consult each workflow result before claiming native
end-to-end parity.
