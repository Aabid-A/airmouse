---
name: agent-wave
use_case: single-frame SaaS or AI landing with a video backdrop and three proof stats
type: hero
mood: [dark, sleek, metallic]
stack: vanilla, single file, background video
weight: medium
source: https://motionsites.ai/?prompt=agent-wave
---

# Vesper.ai - Operational AI Infrastructure

Full prompt: [../prompts/agent-wave.md](../prompts/agent-wave.md)

One locked viewport, no scroll on desktop: a full-bleed video behind a centred
headline anchored to the bottom, a four-link nav of metal pills, a badge, two
buttons and a row of three stats in the footer. Everything is staggered in on load,
with a film-grain overlay on top.

## Use this when
- You need a hero that is the whole page: one pitch, two buttons, three numbers.
- You have one moody looping video and want type to carry the rest.

## Don't use when
- Entrances run to about 2.5s (last stat starts at 1.44s, runs 1.05s), past the 1.4s content limit; shorten delays.
- Content needs to scroll; desktop locks `overflow: hidden`.

## Parts worth reusing
- **Liquid-metal nav pill** (Navigation): dark gradient, 1px silver border, shine bar sweeps on hover (0.6s).
- **Liquid-glass buttons** (Primary call to action): white solid with blue glow on hover; ghost with `blur(16px)` frost.
- **Serif accent in sans headline**: one phrase in Instrument Serif italic, 1.08em, grey `#9a9a9a`.
- **Masked line rise**: each headline line in an `overflow:hidden` box, text `translateY(40%)` to 0.
- **Animation-safe fallback**: resting opacity is 1; JS adds `.is-in` if animations never run.
- **Stats row**: three small icons plus one-line labels at the bottom (Data display).
- **Grain layer** (Texture and finish) at z-index 100.

## Tokens
- Fonts: Inter 100-900 (headline 500, tracking -0.045em); Instrument Serif italic 400 for "AI agents".
- Colours: bg `#000`, text `#fff`, muted `#9a9a9a`, stat `#d8d8d8`, border `rgba(255,255,255,.16)`.
- Motion: 1.05s `cubic-bezier(.16,1,.3,1)`; delays 0.08s to 1.44s; reduced-motion turns all off.
- Scale: h1 48px at 1440, 64 at 1600, 76 at 1920, 36 on phones.

## Your take
<!-- Yours to fill in: what you like, what you'd skip. This steers every build. -->
- Like:
- Skip:

## Screenshot
<!-- img/agent-wave.png -->
