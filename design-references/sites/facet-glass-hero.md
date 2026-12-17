---
name: facet-glass-hero
use_case: hero for a material, graphics or dev-tool product that wants to feel physical
type: hero
mood: [dark, glassy, premium]
stack: three-js, webgl, vanilla
weight: heavy
source: https://motionsites.ai/?prompt=facet-glass-hero
---

# Facet - "Designed in glass"

Full prompt: [../prompts/facet-glass-hero.md](../prompts/facet-glass-hero.md)

The whole page is cut into five thick smoked-glass shards on black, with a nav
slab above. Text is printed on the glass. The slab tilts toward the cursor, the
shard under it lifts and tips, and "Read paper" shatters everything to reveal a
second view of definitions; "Back" reassembles it.

## Use this when
- The product is about light, material or rendering, and the page can prove it.
- One page needs a second view without a route change.

## Don't use when
- You need broad device support; it needs WebGL, with a static HTML fallback for reduced motion.
- Text must stay crisp and cheap; copy is mapped onto a tilted panel with `matrix3d`.

## Parts worth reusing
- **Smoked-glass material** (Texture and finish): physical material, roughness .36, clearcoat .7, iridescence .55 rising on hover.
- **Spring hover lift**: raycast picks a shard; spring k 170, c 19 lifts 50 units and tips up to 0.24 rad.
- **Shatter and reassemble** (Scroll-driven motion, as a click transition): 0.72s fly-off with stagger, back with ease-out-back.
- **Live cut pattern**: five cells whose points drift on slow sines and are pushed away by the cursor.
- **DOM text layer on 3D**: transparent copy mapped by homography so text stays selectable and clickable.
- **Cursor glow**: lavender emission in the glass shader, 300-unit falloff.

## Tokens
- Fonts: Inter 500 headline (tracking -.045em, leading .97), Inter 650 for the second view title.
- Colours: bg `#050507`, glass `#17171b`, headline gradient `#dcdce0` to `#bdbdc3`, hover green `#36d67e`, lavender `#b9abff`.
- Motion: tilt rotateY x*7deg, rotateX -y*5.5deg, 0.3s smoothing; drift periods 10-20s; geometry rebuilt ~45x/s.

## Your take
<!-- Yours to fill in: what you like, what you'd skip. This steers every build. -->
- Like:
- Skip:

## Screenshot
<!-- img/facet-glass-hero.png -->
