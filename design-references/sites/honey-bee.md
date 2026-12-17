---
name: honey-bee
use_case: course, studio or launch story with a 3D mascot that follows the scroll
type: story
mood: [light, lavender, whimsical]
stack: three-js, webgl, vanilla, single file
weight: heavy
source: https://motionsites.ai/?prompt=honey-bee
---

# Melli - Master 3D Artistry (flying honeybee)

Full prompt: [../prompts/honey-bee.md](../prompts/honey-bee.md)

A five-screen lavender page for a 3D animation academy: hero, three numbered
sections (the middle one deep violet) and a footer. A fixed canvas holds a
photoreal 3D bumblebee that flies to a new spot for each section, drops mid-move,
banks into turns and flaps procedural wings. Flower cut-outs drift with the scroll.

## Use this when
- One character can carry the story and each section is one beat.
- The tone is friendly and the brand can own a mascot.

## Don't use when
- Reveals run longer than 1.4s: `.reveal` is 1.1s plus up to 0.34s delay, and the hero side text starts at 0.7s and takes 1s.
- Bee wings, hover bob and flower parallax all move at once, past one lead and one ambient loop.
- Bandwidth matters; the bee model is about 19MB (a 2.5s loader timeout covers it).

## Parts worth reusing
- **Scroll keyframe flight path** (3D and WebGL): one pose per section, holds still, eases between, dips `sin(t*PI)*-.22` mid-move.
- **Lagging follow**: `1 - exp(-dt*3.2)` so the model trails the scroll; velocity drives pitch and bank.
- **Procedural wings**: photo on black turned into alpha, plus two faint copies for motion blur.
- **Parallax with rotation** (Scroll-driven motion): `data-speed` and `data-rot` on flowers, plain scroll listener.
- **Nav that flips colour** on dark sections via `body.on-dark`.
- **Giant pale section numbers** with reveal fade-ups (Texture and finish).

## Tokens
- Fonts: Poppins 300-800; headline 800, -.035em; titles 700.
- Colours: ink `#0d0b1a`, muted `#4a4568`, lilac `#e7e3fb`, number `#cfc6f6`, violet `#5b3bd1`.
- Motion: headline rise 1.1s `cubic-bezier(.2,.8,.15,1)`; wing beat 17-22 Hz; bee about 30% of viewport height.

## Your take
<!-- Yours to fill in: what you like, what you'd skip. This steers every build. -->
- Like:
- Skip:

## Screenshot
<!-- img/honey-bee.png -->
