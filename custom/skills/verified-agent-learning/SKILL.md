---
name: verified-agent-learning
description: Evaluate exact agent deployments, repair bounded synthetic tasks, review verified traces and prepare training data without treating memory as model training.
---

# Verified agent learning

Use for requests to improve agent reliability, compare a self-hosted deployment
with an installed coding CLI, or prepare reviewed learning examples. Read the
installed guide at `~/.local/share/ai-setup/learning/README.md` (`$HOME` on Windows)
before running `ai-learn`. The executable is supplied by ai_setup's `learning`
component on macOS, Linux and native Windows.

1. Define the actual task and improvement hypothesis. Record exact deployment
   identity, including quantization, context window and skill/prompt revision.
2. Copy a profile template to private storage and replace all example identities.
   Reference authentication by environment-variable name; never store the secret
   in the profile, run record, prompt or repository.
3. Run bounded tasks only with explicit execution authorization. The CLI can call
   an installed Codex/Claude agent or an OpenAI-compatible tool-calling endpoint.
   Installation itself authorizes no paid inference. Use an isolated VM/container
   for untrusted generated code: a temporary fixture is not OS isolation.
4. Inspect independent checks and traces. A model saying “passed” is not evidence.
   Retain failed/time-out attempts in the comparison. Repair within the fixed
   budget; never silently grant the candidate more attempts than the baseline.
5. Review successful examples for correctness, provenance, secrets and permission
   to share. Approval binds the saved run hash. Export only approved, shareable
   training split runs with portable conversations. Opaque CLI logs do not become
   fabricated training conversations; validation and holdout cannot be exported.
6. Compare matching protocols on separately collected validation tasks. The six
   public examples are a pilot only; relabeling them “holdout” does not make them
   unseen. Require fresh private tasks before a real promotion decision.
7. Promote a reusable lesson through the existing central-library review flow.
   Do not silently upload traces to Hindsight, Agent Wiki or a training service.

Memory, skills and retrieval improve the agent's supplied context; they do not
update model weights. Actual fine-tuning is a separate, reviewed job using an
appropriate trainable checkpoint, tokenizer/chat template and hardware. Serve a
versioned candidate, re-evaluate it, then decide whether to adopt it. Do not claim
automatic learning, frontier parity or universal score gains from pilot results.
