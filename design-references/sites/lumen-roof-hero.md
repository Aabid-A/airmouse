---
name: lumen-roof-hero
use_case: product hero with a two-state toggle (day/night, before/after) that changes the whole scene
type: hero
mood: [dark, misty, calm, glass]
stack: vanilla, single file, WebGL2 fog shader
weight: heavy
source: https://motionsites.ai/?prompt=lumen-roof-hero
---

# Lumen Roof - Morning / Night Fog Hero

Full prompt: [../prompts/lumen-roof-hero.md](../prompts/lumen-roof-hero.md)

A charcoal farmhouse with solar panels under a centred headline, "$0 Electricity
Bills for the next 7 Years". A glass Morning / Night toggle sits at the bottom.
Clicking it sinks the house a quarter of the screen into rising fog, swaps the
house at the deepest point and brings it back up in the other light. About 1.06 s.

## Use this when
- One product or place has two states and the switch itself is the demo.
- You can make matching sky, ground and cutout images for each state.

## Don't use when
- You need more than two states or a long page; it is a single screen with `overflow:hidden`.
- The device is weak: the fog is a live fragment shader (capped at 960 px wide).

## Parts worth reusing
- **One clock**: a single rAF computes sink, fog surge, colours and writes CSS variables and uniforms; no CSS transitions on the scene.
- **Swap under cover**: the scene changes on the frame fog fully hides it (`SINK=240`, `RISE=820`, `DEPTH=.27`).
- **`--k` colour mixing**: every text colour is `color-mix()` on one 0-1 variable, so day to night is a crossfade.
- **Glass toggle**: two buttons whose highlights crossfade (`--on`) instead of sliding.
- **Fog shader**: five-octave warped value noise, upscaled by CSS, premultiplied alpha.
- **Cutout over masked ground**: a clean house outline against a blurred sky.

## Tokens
- Fonts: Instrument Sans 400/500/600.
- Colours: base `#0b1426`, ink `#14202f` to `#fff`, button `#0d1117`, muted `#7c8794`, toggle glow `#f7f8dc` to `#e2ee9f`, logo `#6d8f2a` to `#d8ee8e`.
- Motion: sink 240 ms smoothstep, rise 820 ms with `pow(1-x,3.4)`; UI dips to about 20% mid-switch. Unit `--u: min(100vw/1600, 100vh/900)`.

## Your take
- Like:
- Skip:

## Screenshot
<!-- img/lumen-roof-hero.png -->
