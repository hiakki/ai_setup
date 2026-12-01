# Verified agent learning

For evaluating agents, improving skills from failures or preparing self-hosted
model training data, use the global `verified-agent-learning` skill and `ai-learn`.
Freeze the exact model artifact, quantization, context and tool budget before a
comparison. Grade actual artifacts independently; count failed and timed-out runs.
Keep raw traces private. Export only reviewed, shareable, passing training runs;
never validation/holdout runs. The included six public tasks are a workflow pilot,
not proof of general capability or a genuinely unseen benchmark.

Use the workflow when relevant to an authorized task; installation starts no
background collection, inference, training, publication or service. Learning from
retrieved lessons/skills does not change model weights. Keep existing application
architecture in its project; publish only reviewed reusable lessons through the
existing central-library workflow. See ai_setup `docs/VERIFIED_LEARNING.md` or
`~/.local/share/ai-setup/learning/README.md` for usage and evidence limits.
