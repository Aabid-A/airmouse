---
name: axon
use_case: studio or research hub that shows off real-time work, not a sales page
type: landing
mood: [dark, technical, monospace]
stack: three-js, webgl, vanilla
weight: heavy
source: https://motionsites.ai/?prompt=axon
---

# AXON - Motion Research Hub

Full prompt: [../prompts/axon.md](../prompts/axon.md)

A fixed black screen filled by 262,144 GPU particles shaped like a hollow twisted
ring. The cursor stirs them through a fluid simulation and they heal back in about
two seconds. A thin uppercase monospace layer sits on top: brand, ten tag chips,
a column of four video cards, a text column and a round counter. The page never scrolls.

## Use this when
- The work is the product: a lab, a toolmaker, a research logbook.
- You can spend a full GPU budget on one hero object.

## Don't use when
- Particles, fluid and four looping card videos all move together, breaking the one-lead-one-ambient rule.
- The visitor must act or buy; there is no call to action beyond a mailto.
- Phones or weak GPUs; the cloud drops to 16,384 points and the cards hide below 760px.

## Parts worth reusing
- **Particles on a signed-distance shape** (3D and WebGL): positions in a float texture, curl noise plus spring back to origin.
- **Cursor fluid as a mask** (3D and WebGL): splat velocity and density, push points only where the cursor has been.
- **Gaze camera**: camera lerps 0.05 toward cursor offset.
- **Mono tag chips and thumb list** (Cards and galleries): 11px chips, 160px video thumbs, two-line meta.
- **Additive text**: `mix-blend-mode: plus-lighter` makes copy glow over the cloud.

## Tokens
- Fonts: system mono (SF Mono, Menlo, Consolas), all uppercase, 13px, tracking .02em.
- Colours: bg `#000`, accent `#aa88ff`, text `#ddd`, muted `#8a8a8a`, chip `#1c1c1c`, line `#2a2a2a`.
- Motion: no entrance; cloud forms over ~3s; link hover to 70% over 300ms.

## Your take
<!-- Yours to fill in: what you like, what you'd skip. This steers every build. -->
- Like:
- Skip:

## Screenshot
<!-- img/axon.png -->
