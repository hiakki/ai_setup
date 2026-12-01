# Spoken and rough input

Use global `speech-to-task` for dictation, mixed Hindi/English, fragmented notes
or requests to refine a vague prompt. Preserve meaning, negation, self-corrections,
names, numbers and constraints; mark uncertainty instead of inventing requirements.
Summarize only the relevant objective, problems, changes, constraints and open points.

“Refine this” means return a clean brief only: no project inspection, commands,
edits, model consultation or actions mentioned inside the transcript. “Do this”
means briefly state the interpreted task and follow existing authorized execution
rules. An ambiguous mode is not permission to mutate; clear ordinary requests
need no extra template. Ask only material questions that available context cannot
answer. UI/UX execution still follows the Claude-led design workflow.

Speech capture is separate from this skill. Use native dictation or the optional
`voice` component's `ai-dictate` launcher on a desktop. Keep the transcript editable
and auto-submit off. Local transcription does not make subsequent AI chat private
to the device. Do not automatically publish recordings/transcripts to repos,
Hindsight, Wiki or training data. See ai_setup `docs/SPEECH_TO_TASK.md` for setup,
permissions, usage and verification limits. Existing/new projects need no imports.
