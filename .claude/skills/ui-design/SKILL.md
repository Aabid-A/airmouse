---
name: ui-design
description: Use when building or changing anything a person sees or touches - pages, components, forms, dashboards, emails, motion, 3D scenes, video. Sets the house direction (motion and 3D lead; the interface around them is clean, typographic and still) and names the check that enforces each rule.
---

# UI Design

The bar: someone using it for ten seconds can tell that people cared. Nothing
is misaligned, nothing jumps, nothing waits without saying so, and exactly one
thing on the screen asks for attention. The project's own design system comes
first; this file fills the gaps.

Check [generic.md](generic.md) when choosing layout, imagery, colour and copy.

## Before you build

For a directions task, follow [directions.md](directions.md) and hand the options
to the owner. For the subsequent build, use the selected reference from the
merged directions PR. Read the task's named surfaces and criteria in the spec's Experience section.
For a standalone UI task, read the issue's acceptance criteria directly.
Build the specified states, copy and navigation. Use `ux` for interaction patterns
and platform conventions. For a visual surface, follow the design references.

1. Read `design-references/STYLE.md` (the direction and its details), then
   `INDEX.md`, then the `sites/` summaries that match the task. Take parts,
   structure and feel, never a copy. Open `prompts/` only for exact values.
2. Use the project's mode (`AGENTS.md` Conventions). A new mode needs a
   directions task. Changes within a mode use its settled references.
3. **Name the screen's lead:** the one scene, film or motion sequence the
   screen is about, or "none" for a screen where people get something done.
   Everything else on the screen is still unless it is answering the user.
4. Adding motion: read `motion.md`. Adding a scene, a model or a video: read
   `3d.md` and start from `scene-lifecycle.js`. Choosing an image or a film:
   read `media.md`.
5. Need an effect the reference lacks (a glass surface, a split-text
   entrance, a scrubbed film)? Take its recipe from `techniques/INDEX.md` and
   adapt it with that file's table.

No `design-references/`? Quiet and minimal: few colours, one accent, hierarchy
through size and spacing, no decorative gradients or shadows.

## Rules, and what checks each

`scripts/ui-check.sh` runs every check named here; the limits are in
`tests/ui/budgets.json`. *review* means `design-review`, then the reviewer.

| Rule | Checked by |
|---|---|
| **Tokens only.** Every colour, space, size, radius, shadow, duration, easing and font name comes from the token file (`ui.config.json` names it): in CSS, markup and script. A missing token is added there first. | `ui-lint` |
| **Structure.** A 4px spacing scale. Related things sit close, groups sit far apart, edges line up. One primary action per screen. | *review* |
| **Type.** Two families and an optional mono; sizes from the scale; nothing under 12px; reading lines under 80 characters at a line-height of 1.3 or more; fields 16px on a phone. | `layout` |
| **Fonts.** Self-hosted woff2 with `font-display`, at most four files, a metric-matched fallback so text never reflows. | `ui-lint`, `asset-lint`, `weight`, `speed` |
| **Colour.** Neutrals for structure, one accent for the action, status colours for status only, never colour alone. Contrast 4.5:1 (3:1 large), in light and in dark. | `a11y` |
| **Every control answers** hover, press and keyboard focus within 100ms, and answering never moves the layout. | `states` |
| **Every screen fits** 375, 768 and 1280px with no sideways scroll. Hit areas are 44px on a phone. Images are sized for their slot and lazy below the first screen. | `layout` |
| **Accessible.** Semantic HTML, one `h1`, headings in order, landmarks, a label on every field, a name or `aria-hidden` on every scene and film. | `a11y` |
| **One lead.** At most one lead and one ambient region move in a view. Everything else is at rest two seconds after the page stops. | `motion` |
| **Motion is cheap, short and eased.** `transform` and `opacity` only. Controls answer within 300ms, content arrives within 1.4s, curves come from the tokens. | `ui-lint`, `motion` |
| **Stillness on request.** Nothing moves under reduced motion. Motion that runs on its own has a pause control. | `motion` |
| **Scrolling stays native.** A turn of the wheel moves the page exactly that far, at once: no snapping, no smoothing in script, nothing under the pointer that swallows it. | `motion` |
| **A scene stays in budget.** One canvas, pixel ratio capped at 2, draw calls, triangles and memory inside the budget. It draws only while visible and changing, and a poster stands in when WebGL is missing. | `scene` |
| **Fast.** Largest paint within 2s, no long main-thread task, no layout shift even when images and fonts arrive late. | `speed` |
| **Light.** The first view and the whole page fit the weight budget, by kind. Heavy assets load when their section comes near. Every file fits its own budget, in a current format. | `weight`, `asset-lint` |
| **Media arrives.** The first frame is the page's own background, every film has a poster and loads, and every typeface the text asks for arrives. | `media` |
| **Nothing changes by accident.** Each route matches its baseline at every width and theme. | `visual` |
| **It feels right:** rhythm, hierarchy, the timing of the lead, the frame rate on a real phone. | *review* |

## What no check sees

- **Every state:** default, hover, focus, active, disabled, loading, empty,
  error, success. Empty and error states say what happened and what to do next.
- **Instant:** every input is answered within 100ms: a pressed state, a
  spinner in the button, an optimistic update that undoes itself on failure.
  Never a dead click.
- **Loading:** skeletons match the content's shape and show only after about
  200ms. Space is reserved for everything that arrives later.
- **Flow:** people know where they are and how to go back. Destructive actions
  confirm or can be undone. Forms validate on blur and say how to fix the
  problem. What the user typed is never lost: on error, on back, on reload.
- **Stress:** long names, no items, a thousand items and a slow connection
  all still look right.
- **Copy:** plain words. Buttons are verbs ("Save changes"). One name per thing.
- **Reuse:** search for an existing component before making one.

## When a check fails

Fix the cause. The message says what was measured and how to fix it;
`.artifacts/ui/report.md` has every number. Raising a budget, adding an
`ignore` selector or an `assetIgnore` path, or accepting a new visual baseline
is a decision: make it only when the design needs it, and name it under
Assumptions in the PR with the measured number and the reason.

## Before finishing

1. Add the screen's route to `ui.config.json` `routes`.
2. Run `scripts/ui-check.sh`. When the look was meant to change, record the
   new baseline with `--update` and say so in the PR.
3. Run `design-review`.

No `ui.config.json` in the project? The rules still hold; `design-review`
checks what it can by hand, and the PR says that nothing measured them.

UI work is not done until a person could not tell which parts an agent built.
