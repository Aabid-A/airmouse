---
name: smoothie-slider
use_case: flavour or colourway product slider where each option floods the screen with one colour
type: hero
mood: [light, pastel, juicy, bold]
stack: vanilla, single file, sprite-sheet crops
weight: medium
source: https://motionsites.ai/?prompt=smoothie-slider
---

# Blendy - Smoothie Flavour Slider

Full prompt: [../prompts/smoothie-slider.md](../prompts/smoothie-slider.md)

A full-viewport slider with four flavours (Berry, Kiwi, Banana, Strawberry). Each
is one flat pastel backdrop with a huge white flavour word behind a centred bottle,
five sharp fruit pieces bobbing around it and two large blurred ones in the
corners. Changing flavour wipes the old slide away right to left in 970 ms.

## Use this when
- You sell a small set of variants (flavours, colours, scents) and each deserves a whole screen.
- You can generate one transparent sheet per variant.

## Don't use when
- Content animations must finish within 1.4s: the opening UI rise starts up to 650 ms late and runs 1 s.
- The page needs to scroll; it is one screen with `overflow:hidden`. (It does not capture the wheel.)

## Parts worth reusing
- **Sprite-sheet crops**: every bottle and fruit is a CSS background crop of one 2048 px sheet, so four images cover everything.
- **Measured wipe table**: coverage curve over 970 ms (slow start, rush, soft settle) with the old slide drifting and the new one arriving with parallax.
- **Fit-the-word rule**: long words drop in size and tracking so ink width stays at 1330-1400 px, on one shared cap line.
- **Sliding underline** under the active tab (0.6 s).
- **Idle bob**: each fruit gets its own 3.2-5.0 s duration and negative delay so nothing moves in sync.
- **Autoplay with pause**: advances every 2.6 s, pauses 6 s after any input.

## Tokens
- Fonts: Poppins 500/600/700; Baloo 2 800 for the logo. All text white with a 0 1px 6px shadow.
- Colours: lilac `#C2B0DC`, mint `#B4D58A`, butter `#F3DA8A`, pink `#F2AFC0`; floor shadows `rgba(60,40,80,.22)`.
- Motion: opening 900 ms `cubic-bezier(.22,.8,.3,1)`; bob +/-7u and +/-3 deg; wipe by `clip-path: inset`. Units `--u = min(vw/1440, vh/900)`.

## Your take
- Like:
- Skip:

## Screenshot
<!-- img/smoothie-slider.png -->
