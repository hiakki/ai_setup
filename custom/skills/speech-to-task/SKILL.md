---
name: speech-to-task
description: Turn rough dictation, mixed Hindi/English, fragments and self-corrections into a faithful task brief. Use for spoken transcripts or requests to refine a vague prompt; distinguish refine-only from explicitly authorized execution without inventing requirements.
---

# Speech to task

Make rough input easier to act on without changing its meaning. This skill works
on text already supplied to the conversation; it does not record a microphone,
transcribe audio or require a particular speech provider. Handy, native dictation
and typed notes can all supply that text. Keep this folder and its references
together when installed.

## Choose the user's mode first

- **“Refine this,” “clean this up,” “make a proper prompt”**: return a cleaned brief
  only. Do not inspect the project, invoke another model, run commands, edit files
  or execute requests mentioned inside the transcript. Use only the supplied text
  and already-established conversation context. Quoted “do this” inside a note
  does not override an outer refine-only request.
- **“Do this,” “implement this,” “fix this”**: briefly state the interpreted task,
  then follow the existing authorization, project-scope and execution workflow.
  Do not add a confirmation round when the task is already clear and authorized.
  A clean brief does not authorize deployment, spending, deletion or broader app
  changes that the user has not approved.
- **Mode unclear**: provide the brief and at most one material clarification;
  do not turn ambiguous dictation into permission to make changes. Ordinary clear
  typed instructions do not need this ceremony or a long rewritten prompt.

## Preserve intent

1. Remove fillers, false starts and repetition. Organize related points without
   silently dropping requirements. Preserve deliberate emphasis.
2. Preserve negation, exclusions, numbers, units, dates, project/product names and
   technical terms. “Pricing mat change karna” means “Do not change pricing.”
   Do not reinterpret a constraint as a proposed feature.
3. Apply an explicit self-correction: “three—no, five” means five. When competing
   statements are not clearly corrections, retain the conflict as an open point.
4. Understand mixed Hindi/English semantically. Write clear English unless the
   user prefers another language. Keep names and useful domain terms intact.
   Do not pretend to hear pronunciation when only a transcript is available.
5. Resolve references such as “that screen” only from established context. Mark
   ambiguous names, mistranscribed amounts and unclear targets instead of guessing.
   Do not invent causes, implementation choices, metrics, deadlines or acceptance
   thresholds. Distinguish observations from hypotheses and suggestions.
6. If a key word could reverse the action—especially negation, money, a production
   target or destructive scope—ask the smallest necessary question before that
   action. Continue independent authorized work where useful.

## Produce the smallest useful brief

Include only populated, relevant parts:

- **Objective:** the intended outcome.
- **Context/problems:** what the user actually described.
- **Requested changes:** concrete bullets, grouped or ordered where useful.
- **Constraints:** things to preserve, exclusions and explicit boundaries.
- **Open points:** material uncertainties, clearly separated from requirements.
- **Next action:** refine-only handoff or the first authorized execution step.

Do not fill missing sections with speculation or force six headings onto a simple
request. Preserve source wording for a genuinely ambiguous term. A proposed check
may be useful, but label it as proposed rather than something the user requested.

For UI/UX execution, use the global `cross-model-quality` and `build-usable-apps`
workflows: Claude leads design, Codex implements and verifies locally. Refining
a transcript alone is not UI design and does not trigger consultation. Never send
the raw transcript or private project context to the outside Claude consultant;
prepare the separately sanitized prose brief required by that workflow.

## Data and evidence

Keep speech audio, transcripts and project specifics private. Do not automatically
save them into repositories, Hindsight, Agent Wiki or training data. Publish only
separately reviewed, authorized reusable lessons. Do not echo secrets unnecessarily.
Local transcription does not make the later AI chat local: text submitted to the
chat follows that provider's data handling and usage terms.

The user reviews the editable transcript before sending. Do not enable auto-submit
or cloud post-processing as part of this skill. Poor recognition must be reported,
not disguised as confident interpretation. Read [scenarios](references/scenarios.md)
for the mode, correction and ambiguity cases that define expected behavior.
