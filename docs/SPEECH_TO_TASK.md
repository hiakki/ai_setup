# Speak naturally, then give AI a clear task

The workflow is **speak → review editable text → send → refine or execute**.
The global `speech-to-task` skill turns rough words into useful context and bullets
inside your existing Codex or Claude conversation. No separate model API key or
prompt-refinement service is needed. Normal chat usage still applies.

## Use it

1. Open Handy with `ai-dictate` and complete its microphone/desktop permissions.
   Use Qwen3-ASR 1.7B Q8_0 for Hindi-primary and English dictation. Fresh installs
   preselect it; existing preferences are preserved, so check the active model once.
2. Focus the Codex, Claude or other text input where you want the transcript.
3. Use Handy's **Transcribe** shortcut, speak, then stop recording using its current
   hold/toggle mode. See Handy Settings for the actual shortcut; existing personal
   shortcuts are preserved.
4. Read the inserted text, especially names, numbers and “do not” constraints.
   Correct recognition mistakes and send the message yourself.
5. Start with **“Refine this:”** for a clean brief only, or **“Do this:”** for the
   brief followed by work within your existing authorized scope.

Example:

> Refine this: booking screen pe too much stuff, date select confusing, mobile pe
> button neeche chala jaata hai, pricing mat change karna.

Expected result:

- **Objective:** Simplify the booking screen.
- **Problems:** Clutter, confusing date selection and mobile button positioning.
- **Constraint:** Preserve pricing.
- **Open point:** Check whether the button is clipped or simply below the fold.

The AI must not invent the cause or start editing from a refine-only request.
With “Do this,” it briefly states the interpretation and follows the normal project
workflow. UI/UX changes still use Claude-led planning and per-step review; Codex
implements and checks actual renders locally. A simple request gets a simple brief.

## Installation and other machines

Shared intent guidance comes through the normal `custom,rules` components. Native
dictation and typed notes can use it without Handy. Handy is the optional **voice**
desktop component; it is not added to headless servers by the default profile.

From an updated ai_setup checkout on macOS or Ubuntu/Debian desktop:

```sh
bash install.sh install --only voice
ai-dictate
```

On native Windows:

```powershell
.\install.ps1 -Only voice
ai-dictate
```

For a machine that also needs the shared skill/rules refresh, select
`voice,custom,rules` instead of `voice`. The ordinary supported sync path can refresh
an already installed component. Changes must first be committed/published and the
other checkout updated; installing on this Mac does not synchronize other machines.

Handy **0.10.2** is fetched from its
[original release](https://github.com/cjpais/Handy/releases/tag/v0.10.2), with platform
checksums recorded in the manifest. The selected local transcription model is
Qwen3-ASR 1.7B Q8_0, 2,185,030,624 bytes, fetched from Handy's Hugging Face provider
at a pinned revision and verified by SHA256 rather than stored in this repository.
Fresh defaults select Hindi and English, automatic language detection and no English
translation. The installer preserves existing
Handy preferences. Application/model availability is separate from granted OS
permissions and successful recognition of your voice.

macOS and Windows use native applications; Ubuntu/Debian uses the upstream Linux
AppImage through the launcher. Linux needs a graphical desktop, microphone/audio
services and its desktop's supported shortcut/paste facilities. Desktop-specific
restrictions can affect Wayland. Headless SSH sessions have no local microphone:
dictate on your workstation and send the resulting text to the remote session.

The installer writes only within the selected user's home. Linux `XDG_DATA_HOME`
and Windows `APPDATA` redirects are supported only when their resolved data paths
remain inside that home. External volumes, redirected roaming folders and links
that escape the home are rejected without writing model/settings data there.
The app payload may already have been staged inside the home before that rejection.
For an external app-data layout, use the provider's manual setup and the shared
`speech-to-task` guidance; do not override the installer safety boundary.

## One-time permissions and model checks

### Hindi-first model choice — corrected 28 November 2026

The earlier Whisper Medium recommendation was wrong for this Hindi-primary use
case. Language support alone did not establish useful recognition quality. The
actual installed Handy model chooser showed the following grades, sorted by Hindi
grade, then English grade. These are Handy's reported ratings, not measurements
of this user's speech or guarantees for mixed Hindi/English sentences.

| Model shown in Handy | Hindi grade | English grade | Choice |
| --- | --- | --- | --- |
| Qwen3-ASR 1.7B Q8_0 | B | A | Default trial for Hindi + English |
| Voxtral Mini 3B | B− | A | Larger alternative; exact download not tested here |
| Nemotron Streaming 3.5 | B− | B | Alternative when live preview matters |
| Whisper Medium | D | A− | Superseded for Hindi-primary use |

The [Handy release catalog](https://github.com/cjpais/Handy/blob/v0.10.2/src-tauri/src/catalog/catalog.json)
pins the Q8_0 artifact. Do not transfer these ratings to smaller quantizations.
The old installer also used a legacy GGML file; current Handy consumes the catalog's
GGUF artifact. Both the filename and selected model registry ID are now corrected.
The [upstream model manager](https://github.com/cjpais/Handy/blob/v0.10.2/src-tauri/src/managers/model.rs)
accepts catalog GGUF files in its app-data `models` directory as well as HF cache.
An independent reviewer checked the recommendation and exact Q8_0 pin. Actual voice
quality, latency, shortcut insertion and Windows/Linux desktop use need separate
verification; no benchmark or end-to-end speech pass is claimed.

- **macOS:** grant Handy Microphone access and the Accessibility access needed for
  its shortcut/text insertion when macOS requests it. The installer cannot grant
  these privacy permissions on your behalf.
- **Windows:** permit microphone access for desktop apps. Pasting into an elevated
  application may be blocked; use an ordinary non-elevated chat/editor where possible.
- **Linux:** use a desktop session with a working input device. Check Handy's
  [upstream troubleshooting](https://github.com/cjpais/Handy#readme) for your desktop.

Use **Transcribe**, with auto-submit and cloud post-processing off. The existing
chat model does the contextual cleanup after you send text. If you already changed
Handy's settings, inspect them rather than assuming the installer replaced them.
Test a short sentence in your actual mix of Hindi/English before relying on longer
notes. Recognition quality depends on model, accent, microphone and background
noise; installing a multilingual model is not proof of accurate Hinglish.

Claude Code's built-in `/voice` is also usable when supported by your account and
client. See [Claude's voice documentation](https://code.claude.com/docs/en/voice-dictation).
Use whichever input works well; the shared refinement behavior is independent of it.

## Privacy and verification boundaries

Handy transcribes locally with the selected model. Text you subsequently send to
Codex/Claude is sent through that chat's normal provider; local transcription does
not make the whole workflow offline. Handy may keep local history according to its
settings—review its retention controls. No recordings or raw transcripts belong
in public ai_setup, Hindsight or Agent Wiki by default. New installations do not
start recording or grant permission to capture conversations.

The [skill](../custom/skills/speech-to-task/SKILL.md) and its
[intent scenarios](../custom/skills/speech-to-task/references/scenarios.md) define
the required behavior. Passing installer or text-scenario checks does not establish
microphone capture, hotkey/paste behavior, transcription quality or native execution
on another OS. Report those results separately when testing a particular machine.

## Verification — 28 November 2026

On this Mac ARM64, the app signature check passed, the global skill and launcher
installed, and Handy opened. The original model checksum check only proved a file
download: it did not prove app recognition or Hindi suitability. The model choice
and artifact were subsequently corrected as above. Microphone and Accessibility
permissions remain OS/user actions. No microphone recording, hotkey insertion or
real Hindi/English recognition claim is made at this checkpoint.

Follow-up on the same Mac: Qwen3-ASR 1.7B Q8_0 finished downloading through Handy;
its bytes match the manifest SHA256. Onboarding completed, and the live settings
screen showed Qwen active, Hindi and English enabled, Auto language and Option +
Space. Saved settings confirmed translation and auto-submit off. Optional microphone
practice was skipped; setup completion is not a voice accuracy or insertion test.

Eight focused installer tests cover platform selection, preserved preferences,
checksum rejection, archive traversal, fresh/repeat mocked Linux installation,
edited binary protection, custom XDG data placement and Windows MSI extraction
command construction. The setup regression suite passed 12 tests with one Windows
skip. Seven text-only skill scenarios were exercised and checked for intent,
negation, correction and ambiguity; these simulate routing, not app execution.
An independent code review caught the Linux data-folder mismatch; both model and
settings now use AppData and the Linux launcher pins the same XDG_DATA_HOME.

Native Windows and Linux desktop execution remain unverified. Windows uses an
administrative MSI extraction into the managed user directory, with no machine-wide
installation; Linux uses the upstream AppImage without requiring FUSE mounting.
No app, model, audio or raw transcript is cached in this repository. Publication
and synchronization to other machines are separate from local installation.

The `Voice installer unit checks` workflow (`.github/workflows/voice.yml`) runs
the isolated tests on macOS, Ubuntu and native Windows. App/model downloads and
MSI extraction are mocked; the POSIX bootstrap fixture records package commands
without installing packages. It also covers retained voice prerequisites during
full sync and rejection of app-data paths outside the home. It downloads no speech
model and launches no desktop app or microphone. Passing this workflow does not
verify native installation, desktop launch, recognition or shortcut insertion.
