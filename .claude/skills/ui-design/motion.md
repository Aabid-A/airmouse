# Motion

Read before adding or changing anything that moves. `scripts/ui-check.sh motion`
measures these rules on every route, and `.artifacts/ui/report.md` lists
everything that moved ("What moves"), for the PR.

## Four kinds of motion

Everything that moves is one of these. If it is none of them, it does not move.

| Kind | What it is | How long | Limit |
|---|---|---|---|
| **Lead** | What the screen is about: a 3D scene, a film, a hero sequence | As long as it needs; may loop | One moving in a view |
| **Ambient** | A quiet background loop: grain, a slow drift, a marquee | Loops; slow, small, low in contrast | One moving in a view |
| **Content** | Things arriving: reveals on load and on scroll, panels, dialogs, page transitions | Up to 1.4s each; at rest 2s after the trigger | Once. It does not replay |
| **Control** | A control answering: hover, press, focus, toggle, menu | Up to 300ms | Starts on the same frame as the input |

**Declare what keeps moving.** Put `data-motion="lead"` or
`data-motion="ambient"` on the smallest element that holds it. Anything else
still moving two seconds after the page stops fails the check.

**A loading indicator is the exception.** Inside `[aria-busy="true"]` (or
`role="progressbar"`) it loops on `--duration-busy` for as long as the wait
lasts. Under reduced motion it fades in place instead of turning.

**One lead means one.** A second lead further down the page is fine once the
first has left the screen and stopped. Two in one view compete: stop one, or
make it a still.

## One language

- **Curves:** `--ease-out` for everything that arrives or answers;
  `--ease-in-out` for something travelling between two places on screen.
  Never linear for movement that starts and stops. Never a bounce on
  anything large.
- **Durations:** `--duration-fast` (hover, press, focus), `--duration-base`
  (menus, toggles), `--duration-slow` (panels, dialogs, page transitions),
  `--duration-enter` (content arriving). Exits are quicker than entrances.
- **Stagger:** siblings arrive `--stagger` apart. Stagger six at most; the
  rest arrive together.
- **In script** (GSAP, Motion, the Web Animations API) read the same tokens,
  so the numbers stay in one place and drop to zero under reduced motion:

  ```js
  const css = getComputedStyle(document.documentElement);
  const ms = (name) => parseFloat(css.getPropertyValue(name)); // "800ms" -> 800
  const ease = css.getPropertyValue('--ease-out').trim();
  el.animate({ opacity: [0, 1] }, { duration: ms('--duration-enter'), easing: ease });
  ```

## Choreography

- **From where it came.** A menu grows from its button; a panel slides from
  the edge it lives on; a removed row collapses and its neighbours slide.
- **Small distances.** Content rises 8 to 24px as it fades in. The larger the
  element, the less it travels.
- **One thing at a time.** While the lead makes its entrance, everything else
  is already at rest or has not started.
- **Interruptible.** State changes are transitions, not keyframe animations,
  so a second click reverses from where it is. Nothing queues or restarts.
- **Scroll drives; it is never driven.** Scroll-linked motion reads one
  progress value (`animation-timeline: view()`, or one passive listener that
  sets one custom property), and scrolling back reverses it. Never change the
  speed or direction of scrolling, never smooth it in script, and never snap
  people to a section. The check turns the wheel and measures where the page went.
- **Pages keep their place.** Shared elements persist between views (the View
  Transitions API where it exists); the scroll position survives going back.

## Cheap to draw

- Animate `transform` and `opacity`. Width, height, top, left, margin, padding
  and font-size recalculate the layout on every frame, and stutter. To change
  a size, animate a transform and swap the layout at the end.
- Blur, `backdrop-filter` and large shadows are expensive to animate. Fade a
  blurred layer in; don't animate the blur.
- `will-change` only on the element about to move, removed afterwards.
- Never `transition: all`.
- Script moves things inside `requestAnimationFrame` only, reading layout
  before writing it.

## Stillness on request

- **Reduced motion.** The duration tokens drop to 0, so token-driven motion
  stops by itself. Script-driven motion checks
  `matchMedia('(prefers-reduced-motion: reduce)')`; scroll-linked motion sits
  inside `@media (prefers-reduced-motion: no-preference)`. A scene or a film
  shows its poster. A short fade may stay; movement may not.
- **A pause control.** Motion that starts by itself and runs for more than
  five seconds needs one (WCAG 2.2.2):
  `<button data-motion-toggle aria-pressed="false">Pause motion</button>`.
  `motionToggle` in `scene-lifecycle.js` wires it. It sets
  `data-motion-paused` on `<html>`, which stops CSS animations (the token file
  carries the rule) and every scene and film mounted by that module.

## What the check does, and what it cannot

It scrolls each route a screen at a time, waits, and compares two screenshots:
whatever changed outside a declared region is "still moving". It records every
CSS animation, transition and `element.animate()` with its properties, length
and curve, presses the pause control, turns the wheel, and repeats the
stillness checks under reduced motion. `UI_VIDEO=1 scripts/ui-check.sh motion`
also records a video of each test.

It cannot tell whether motion feels right: whether the timing has weight,
whether the lead is worth watching, whether it holds a steady frame rate on a
phone. `design-review` looks at that, and the PR marks it "(needs you)".
