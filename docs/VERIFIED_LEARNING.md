# Verified learning for our agents

`ai-learn` makes improvement measurable: give an agent a bounded task, check its
actual output, allow limited repairs, review successful examples and compare the
next deployment under the same conditions. Existing and new projects discover
this workflow through the global `verified-agent-learning` skill. No project
needs its own copy of the tool or these instructions.

It supports installed Codex/Claude CLIs today and an OpenAI-compatible
tool-calling endpoint for a future self-hosted model. It does not train a model,
capture every conversation, start a daemon or upload findings automatically.

## What is shared and what stays private

| Item | Location and purpose |
| --- | --- |
| Workflow, skill and profile templates | Versioned in ai_setup; distributed by installers and sync |
| Installed executable and guide | `~/.local/share/ai-setup/learning/`, launched as `ai-learn` |
| Runs, attempts and review records | Private local state under `~/.local/state/ai-setup/learning/` by default |
| Reviewed reusable lessons | Published separately through the existing central-library workflow |
| Application architecture and operational truth | Remain in the owning project |

On Windows these paths are relative to the user's home directory. The launcher
is `ai-learn.cmd`; no WSL distribution is required. The selected coding client or
model endpoint must be available separately. Installer verification is local and
does not spend model credits.

## Install or refresh

The `learning` component is included in the default setup. For an existing
installation, run the relevant command from your ai_setup checkout:

```sh
./install.sh sync --only learning
ai-learn --version
```

```powershell
.\install.ps1 -Action sync -Only learning
ai-learn --version
```

Use the same repository revision on other machines, then sync. This distributes
the implementation and instructions, not private run records or provider keys.
Templates are in `evaluations/learning/` and the installed `learning/profiles/`
directory. Copy one to private storage before editing it.

## Run an actual agent task

Replace every `REPLACE_WITH_...` identity in the selected template. Supply the
exact served model ID, model/checkpoint revision, quantization and context window.
For hosted clients, record what the provider discloses and explicitly label
undisclosed values; a label cannot make a mutable provider alias reproducible.
Context-window metadata does not reconfigure a model server: configure and verify
the actual server/client settings too.

For an authenticated compatible endpoint, set `api_key_env` in the private
profile to an environment variable name such as `AI_LEARNING_API_KEY`, and inject
its value through your existing secret-loading mechanism. Omit it for an
unauthenticated loopback endpoint. Never put a literal key in the profile.

```sh
ai-learn run --profile /path/to/private/profile.json --case bug --split train --attempts 3 --timeout 120 --max-turns 8 --context-label reviewed-config-v1 --allow-execution
```

The CLI prints the run evidence path. `--case all` runs the six included tasks:
bug fixing, refactoring, responsive HTML structure, current versus superseded
advice, avoiding irrelevant work and recovery from a missing input path. The
responsive test does not replace browser, accessibility or visual review.

The OpenAI-compatible driver performs a real tool loop with fixture-scoped file
listing, reading and writing. The installed CLI drivers delegate actual editing
to the respective client. Client configuration can affect behavior; neither a
task prompt nor a temporary directory is OS isolation. Generated Python is
executed by the independent grader. Run untrusted models in an isolated
VM/container without personal credentials or access to sensitive files.

Treat the timeout, turn and repair limits as experiment controls. Codex currently
has no supported turn-count flag: its driver enforces the wall-clock limit and
records `turn_limit_enforced=false`; Claude and HTTP use turn limits. Independent
Python checks can take up to an additional 20 seconds after agent execution.
A failed call,
missing output or timeout remains a failed attempt. Do not rerun only failures
and present the selected successes as the overall score. Keep requested token
limits consistent; reported usage may be unavailable and is not a billing cap.

## Review and export a successful example

Inspect the run, files, traces and independent checks before approving anything:

```sh
ai-learn review /path/to/run.json --reviewer your-name --note "Checked correctness, provenance and shareability" --approve --shareable
ai-learn export /path/to/run.json --output /path/to/private/training.jsonl
```

Only passing training-split runs with an approval matching the saved run hash
and an explicit shareability review can be exported. Validation and holdout runs
are rejected. Edits after approval invalidate that approval. A review record is
an audit aid and a human attestation; it is not an authenticated independent
signature or proof that all sensitive information was detected.

Training export requires a portable conversation trace. An opaque Codex/Claude
CLI log is omitted; execution status, client version, artifacts and independent
check results are retained. It is not converted into an invented training
conversation. The HTTP driver provides exportable tool traces. Check support before planning
a training dataset. Review exported tool traces for the intended trainer's chat
template and tool schema; different training stacks accept different formats.

## Compare a baseline and candidate

Collect matching runs with the same cases, split, limits and protocol, then:

Use `--split validation` or `--split holdout` for those runs. Set an explicit
`--context-label` identifying the reviewed skill/configuration snapshot; comparisons
reject the default unfrozen label. This label is an operator declaration, not an
automatic snapshot of every installed client setting. Keep the referenced
configuration fixed and inspect actual client/model settings separately.

```sh
ai-learn compare --baseline /path/to/baseline/run.json --candidate /path/to/candidate/run.json
```

The common success score is the percentage of evaluated cases that passed their
independent checks, on a 0–100 scale. Failures remain in the denominator. Examine
individual regressions and latency alongside the score. A stronger score on
these six small public tasks is evidence about this pilot only. It is not a
general coding score, a model leaderboard or proof of Codex/Claude equivalence.

All six fixtures are public and fixed. Labeling one `holdout` prevents its export
but does **not** make it unseen. Before promotion, collect fresh private tasks
representing your projects and validate them independently. The current bundled
CLI exercises the fixed pilot suite; a genuine private benchmark requires an
additional reviewed suite. No comparison automatically changes the active model.

For model comparisons, keep the harness and instructions fixed. For workflow or
skill comparisons, keep the model fixed and record the intentional intervention.
Do not attribute a score change solely to weights when prompts, tools, context or
budgets also changed. Small samples cannot support reliable universal rankings.

## Future self-hosted models

For an OpenAI-compatible tool-calling server, reuse the workflow and edit the
profile's `driver`, `base_url`, `model`, artifact/revision, quantization and context
metadata. Optional authentication stays in an environment variable. Verify that
the served model and its chat template actually support the tool protocol; an
OpenAI-compatible URL alone does not guarantee agent behavior. An incompatible
API needs a driver adapter.

There are two separate improvement paths:

1. **Context and workflow improvements:** reviewed lessons, retrieval, better
   skills and corrected tool use. These can help immediately without retraining.
2. **Weight updates:** curate the reviewed examples, provision a trainable
   checkpoint and suitable hardware, run a separate fine-tuning job, serve a
   versioned candidate and evaluate it on fresh tasks before adopting it.

A deployment GGUF file is not automatically a suitable training checkpoint.
Fine-tuning needs the original compatible weights/tokenizer, an appropriate
training recipe and enough compute. This repository prepares reviewed examples
and evaluation evidence; it does not currently orchestrate GPU training, select
a trainer, guarantee measurable gains or turn a small model into a frontier one.

## Verification boundaries

Offline unit tests cover distribution, profile/record gates and mock agent/tool
flows. A mock endpoint proves orchestration, not real model capability. Native
Windows and Linux execution require their respective runners; a generated `.cmd`
launcher tested on a Mac alone is not Windows runtime proof. Record real-model
results with the exact deployment before making performance claims.
