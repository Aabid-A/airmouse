# Techniques

58 tested recipes in 7 files, from the MotionSites web builder skill
(motionsites.ai). Each has what and when, the values that make it look
expensive, a single-file implementation, often a React variant, and notes for
reduced motion and touch. Open the one file you need, not all of them.

The recipes are written for a standalone page. In a project, they follow this
house: **adapt every recipe with the table below before it lands**, and keep
its reduced-motion and touch branches. `scripts/ui-check.sh` fails the raw
values.

## Adapting a recipe to this house

| The recipe has | Write instead |
|---|---|
| `--ease-out-expo`, `--ease-out-quint`, `--ease-reveal`, `cubic-bezier(.16,1,.3,1)`, `(.22,1,.36,1)`, `(.25,.1,.25,1)`, `(.215,.61,.355,1)` | `var(--ease-out)` |
| `--ease-material`, `cubic-bezier(.4,0,.2,1)`, `(.32,.72,0,1)` | `var(--ease-in-out)` |
| A spring overshoot, `cubic-bezier(.34,1.56,.64,1)` | Only on a small control (a check, a chip). Never on anything large |
| Hover and press times, 150-350ms | `var(--duration-fast)` |
| Menus, toggles, button text rolls, 280-500ms | `var(--duration-base)` |
| Panels, sheets, wipes, carousels, 400-800ms | `var(--duration-slow)` |
| Entrances and reveals, 0.6-1.1s | `var(--duration-enter)` |
| A stagger in ms | `var(--stagger)`, six siblings at most |
| A count-up of 1.5-2s, an orbit fly-in to 2.3s | Content: done within 1.4s |
| A media settle (`scale 1.06-1.12 → 1` over 1.8s) | Allowed only on the lead, as part of its entrance |
| `<video autoplay ...>` | `mountFilm(video)` from `3d.md`, inside the video budget |
| A marquee, an orbit, a shader backdrop, an auto-cycling list | `data-motion="ambient"` (or `"lead"`): one of each in a view, with a pause control |
| Lerp or spring smoothing | On the effect only, never on the page's scroll position. Off under reduced motion |
| `scroll-snap-type: ... mandatory`, a `wheel` listener that calls `preventDefault` | Not allowed: scrolling stays native. Use a plain overflow rail, buttons, drag or pinch |
| A recipe's own colours, fonts and radii | The project's tokens and its `STYLE.md` mode |

## Choosing

Pick **one signature** per page (the lead): a real 3D object, a scrubbed film,
a giant word behind a cut-out, a pinned stage. Add 2-4 quiet supporting
techniques: an entrance, one material, one type move, a reveal for the
sections below. Never two techniques fighting for the same attention, and at
most one heavy one. Typical sets:

- **Cinematic video hero:** background film + edge-blend scrim + liquid glass + blur-rise + serif accent.
- **Product object:** 3D model hero + floating pill nav + blur-rise + count-up stats.
- **Editorial portfolio:** giant display type + split-text entrance + magnetic hover + scroll-linked word reveal + stacking cards.

**Cost** is the runtime weight on a mid-range phone: light (CSS or a little
JS), medium (per-frame work, filters, extra media), heavy (WebGL, frame caches,
several videos, SVG filters on bitmaps). **House** says what the table above
changes: *as is*, *adapt* (tokens and timings only) or a named change.

| Technique | File | Use it when | Cost | House |
|---|---|---|---|---|
| Cinematic background video layer | video-and-media.md | Footage carries the mood | medium | `mountFilm` instead of `autoplay` |
| Seamless video loop with rAF opacity fades | video-and-media.md | A loop shows a hard cut | light | adapt |
| Background-video framing and art direction | video-and-media.md | The subject collides with the copy | light | as is |
| Edge-blend scrims and text protection | video-and-media.md | Copy needs contrast over footage | light | as is |
| Progressive bottom blur | video-and-media.md | Bottom-anchored titles over footage | medium | as is |
| Cursor-scrubbed video | video-and-media.md | A turntable clip should feel like a live object (desktop) | medium | the lead |
| Scroll-scrubbed video with canvas frame cache | video-and-media.md | Scrolling drives a transformation clip | heavy | the lead; mind the weight budget |
| Boomerang (ping-pong) video loop | video-and-media.md | A clip that doesn't loop must; pre-render it | light | adapt |
| Crossfading multi-video scene switcher | video-and-media.md | Visitors pick a mood from 3-5 | heavy | the lead; one film loaded at a time |
| Liquid-glass surface | surfaces-and-buttons.md | UI floats over moving footage | light | over footage only, not on flat colour |
| Frosted glass UI kit | surfaces-and-buttons.md | Text sits on glass over video | light | over footage only |
| Premium button finishes (liquid metal, halo, jewel) | surfaces-and-buttons.md | The CTA should feel machined | light | sweep shine on hover only |
| Text-roll button with rotating arrow chip | surfaces-and-buttons.md | A studio CTA needs a tactile hover | light | adapt |
| Sliding-fill buttons | surfaces-and-buttons.md | A colour-wipe hover | light | adapt |
| Animated gradient border ring | surfaces-and-buttons.md | One CTA must pull the eye | light | ambient, or on hover only |
| Media card hover | surfaces-and-buttons.md | Case-study and work grids | light | adapt |
| Texture overlays (grain, halftone, dot grid) | surfaces-and-buttons.md | Flat colour or video banding looks digital | light | still grain is fine; moving grain is the ambient |
| Staggered blur-rise load choreography | type-and-text-motion.md | Every hero entrance | light | adapt |
| Fail-safe entrance system | type-and-text-motion.md | Rich choreography that must never leave a blank page | light | adapt |
| Word-by-word blur-in headline | type-and-text-motion.md | A big serif headline over video | light | adapt |
| Split-text entrances | type-and-text-motion.md | Giant display words rising out of a slot | light | adapt |
| Serif-italic accent words | type-and-text-motion.md | A headline with a natural key phrase | light | as is |
| Gradient-clipped text | type-and-text-motion.md | Name-as-hero metal type | light | the shine sweep runs once |
| Scramble / decode text | type-and-text-motion.md | Tech brands with mono type | light | adapt |
| Typewriter with zero-reflow caret | type-and-text-motion.md | An assistant voice | light | adapt; done within 1.4s or it's the lead |
| Rotating word slot | type-and-text-motion.md | One word should cycle | light | ambient, with a pause control |
| Scroll-linked word reveal | type-and-text-motion.md | A manifesto read at scroll pace | medium | as is |
| Giant display type as image | type-and-text-motion.md | A word as architecture | light | as is |
| Geometric SVG wordmark assembly | type-and-text-motion.md | A constructed studio mark | light | adapt |
| Count-up stats and counter preloader | type-and-text-motion.md | Proof numbers | light | done within 1.4s |
| Depth carousel with role slots | depth-and-interaction.md | 3-6 products, each with its own colour | medium | adapt |
| Magnetic hover | depth-and-interaction.md | A subject or CTA should feel weighted | light | off on touch and under reduced motion |
| Pointer parallax depth layers | depth-and-interaction.md | A layered still needs depth | light | off on touch and under reduced motion |
| Cursor-following spotlight reveal | depth-and-interaction.md | Two aligned images, the hidden one is the point | medium | the lead |
| Cursor image trail | depth-and-interaction.md | A closing CTA block sprays thumbnails | medium | adapt |
| Exclusion-blend overlay UI and custom cursor | depth-and-interaction.md | Fixed UI over video, black and white | light | keep the system cursor on fields |
| Orbit rings with counter-rotating avatars | depth-and-interaction.md | A community or integrations visual | medium | ambient; fly-in within 1.4s |
| Sand-dissolve transition with auto-cycling list | depth-and-interaction.md | Cycling chapter images | heavy | the lead, with a pause control |
| Viewport-triggered staggered reveal | scroll.md | Every section below the hero | light | adapt |
| Sticky cinematic stage | scroll.md | Layered photography across one pinned scroll | heavy | the lead |
| Panel slide-over and scattered gallery | scroll.md | Fashion or archive pages | medium | adapt |
| Pinned heading with parallax columns | scroll.md | A gallery orbiting a pinned title | medium | adapt |
| Sticky stacking cards | scroll.md | 3-5 case studies or steps | medium | as is |
| Scroll-linked opposing marquee rows | scroll.md | A wall of work after a portfolio hero | medium | ambient |
| 3D tilted text crawl | scroll.md | A manifesto over video like a film opening | medium | smoothing on the crawl only |
| Hero composition patterns | layout-and-ui.md | Where copy sits over a full-bleed visual | light | as is |
| Viewport-locked single-frame hero | layout-and-ui.md | A poster hero identical on every screen | light | as is |
| Floating pill navigation | layout-and-ui.md | The nav for most heroes | light | adapt |
| Expanding glass capsule menu | layout-and-ui.md | Minimal heroes | light | adapt |
| Mobile menu | layout-and-ui.md | Every page with navigation | light | adapt |
| Overlapping avatar trust cluster | layout-and-ui.md | Social proof above a headline | light | as is |
| Selectable chip group with spring check | layout-and-ui.md | Conversational forms | light | adapt |
| In-page product UI mockup | layout-and-ui.md | SaaS, instead of a screenshot | light | as is |
| Desktop grid to mobile rail | layout-and-ui.md | 3-4 large cards | light | drop `scroll-snap`: a plain rail |
| Seamless infinite marquee | layout-and-ui.md | Logo, image or giant-text band | light | ambient, with a pause control |
| Infinite looping card slider | layout-and-ui.md | Locations or testimonials | light | adapt; no autoplay without a pause control |
| Real 3D model hero (Three.js + GLB) | 3d-and-webgl.md | The object is the story | heavy | `mountScene` from `3d.md`; drop wheel zoom, keep pinch and keys |
| Animated shader backdrop | 3d-and-webgl.md | A living, refractive background | heavy | `mountScene`; the lead or the ambient |
