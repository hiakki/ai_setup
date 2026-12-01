# UI and logo design checkpoint

Apply this to new frontends, substantial visual redesigns and new/replaced logos.
Use the app's existing design record and evidence location; do not create a local
skill copy or upload private app evidence to the central library. This is an agent
workflow requirement, not an automatic client hook or a guarantee of good taste.

**Design ownership:** Claude leads the plan and reviews each step through global
`cross-model-quality/references/claude-led-design.md`. Codex renders concepts,
implements and tests locally. Ask Claude for the directions and ordered plan,
then implement/review/rework each step until explicit approval of that revision.
Do not move to dependent work with a failed call or unresolved verdict. Claude's
approval covers the sanitized prose it received, not direct visual inspection;
local rendered verification remains required. Small-change scope reduces the
work, not the requirement to consult Claude.

## 1. Inspect and select relevant capabilities

Read the brief, existing design system and rendered app. Search the central
library and read the retained [reel notebook](ui-logo-reel-notes.md) and
[provider catalog](frontend-reference-catalog.md). Consider the full retained
range before narrowing by audience, task, device, brand, accessibility and cost.
Do not apply every style or install every provider. Preserve all central candidates;
record why the shortlist fits this project and why other relevant options do not.
Unavailable sources remain unverified, never silently replaced by a guess.

Select the skills needed: `frontend-design` or `ui-ux-pro-max` for direction,
`logo-design` for marks, `brandkit` for brand consistency, and relevant motion or
Anti Slop modules for specific concerns. Read selected skills before using them.
Use the connected Figma workflow for design exploration when available and suited
to the task; check its tools and current instructions first. If unavailable, use
rendered local concepts and report the fallback. Do not claim Figma work was done
without an actual artifact. Install additional selected skills only from their
original provider through the central manifest/installer, retaining license and
supporting files. App effect libraries belong only in apps that select them.

## 2. Show three meaningful directions

Use the same brief, realistic content and constraints for each. Render three
small concept previews: a representative screen for UI, a mark/wordmark sheet
for logos. They must differ in composition, hierarchy, typography or brand idea,
not only color. Label concepts as concepts. Describe what each optimizes and its
tradeoffs. Show the previews or link viewable artifacts before expanding the
selected direction. Do not invent screenshots or call text descriptions previews.

For combined UI and logo work, provide three UI directions and three logo
directions; one comparison sheet can contain both sets, but score each set on its
own criteria. Do not combine unrelated UI and logo scores into a single ranking.

Respect a user's explicitly selected design, supplied Figma frame or existing
brand constraints: compare only the unresolved choices. A small repair may use
before/after evidence and the relevant checks. Record the reason for this scoped
path; do not manufacture three redesigns for a spacing fix. These exceptions do
not waive verification of the changed result.

## 3. Compare fairly and choose

Declare weights before scoring. Use these defaults unless the brief justifies a
different weighting. Score each criterion 0–5, then calculate
`total = sum(weight * criterion_score / 5)` where weights sum to 100; display
the result as `total/100`. For example, all criteria at 4/5 produce 80/100.
These are evidence-backed design judgments, not measured user-study results.

| Criterion | UI weight | Logo weight |
| --- | ---: | ---: |
| Fit to audience, primary task and brand brief | 30 | 30 |
| Hierarchy/readability or mark recognition at intended sizes | 25 | 25 |
| Accessibility/usability or monochrome/light/dark versatility | 20 | 20 |
| Distinctiveness and coherent visual idea | 15 | 15 |
| Implementation/maintenance or reproduction simplicity | 10 | 10 |

Keep one canonical comparison table per set, sorted by total descending. Include
each criterion score, total /100, preview link, concrete strengths/weaknesses and
evidence status. Use N/A for an unassessed concept; never invent scores. Rank N/A
last and explain the missing evidence. Tie-break by brief fit, then readability.
Retain all directions and project-specific adopt/adapt/reject reasoning.

Explain the selected direction. If it is not highest-scoring, state the concrete
constraint or user preference that overrides the ranking. Continue within the
authorized scope; do not add a mandatory approval pause unless the user requested
one or the choice changes scope, costs or access.

## 4. Implement, inspect and review

For multi-screen or shared-component work, apply [design delivery](design-delivery.md)
inside these existing steps: identify state coverage and ownership, version shared
contracts and check consistency after integration. Do not add a second approval flow.

Prove one representative screen before expanding. For UI, inspect the rendered
app on narrow and wide viewports and exercise its main interaction, keyboard
focus, loading, empty and error states where relevant. Check contrast and motion
including reduced-motion behavior. Capture current screenshots of the changed
states; passing DOM tests alone are insufficient.

For logos, inspect actual rendered assets at favicon/small-header and large sizes,
monochrome, light/dark backgrounds, mark-only and wordmark where applicable.
Check exports for clipping, spacing and reproducibility. Record asset sources and
license restrictions; do not claim trademark clearance from a visual review.

For substantial work, use an independent UI Finish-Gate Reviewer or Brand Guardian
when delegation is available and permitted; supply the brief and actual rendered
evidence. UI Designer/Visual Storyteller can assist concept work. Do not substitute
an agent role title for an executed review. If independent review is unavailable,
perform and label a self-review and state that limitation. This optional specialist
fallback does not waive the required Claude design review. Fix blocking findings
and repeat affected checks. An unavailable renderer leaves visual verification
pending; do not call the design complete.

## Completion record

Keep this compact in the existing app design record:

- Brief, scope and constraints; selected skills/providers actually used.
- Three preview links and the score-sorted comparison, or justified scoped path.
- Selection and tradeoffs, including any override of the ranking.
- Final screenshots/exports, tested viewports/states, date and build/revision.
- Reviewer identity/mode, findings, fixes and remaining unverified items.

Summarize that evidence for the user. Retain reusable lessons centrally only after
review and sanitization; leave current app architecture, designs and private
assets with the app. Existing/new projects inherit the rule through updated
global client instructions; clients must load those instructions and skills.
