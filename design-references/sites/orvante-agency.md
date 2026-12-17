---
name: orvante-agency
use_case: monochrome editorial landing for an agency or studio, with a statement and proof
type: landing
mood: [light, monochrome, editorial, sharp]
stack: vanilla, single file
weight: medium
source: https://motionsites.ai/?prompt=orvante-agency
---

# Orvante - Pure Design Agency Page

Full prompt: [../prompts/orvante-agency.md](../prompts/orvante-agency.md)

A three-section page on a 1440 px artboard. A light grey hero holds a black and
white photo of a man from behind, a huge "PURE DESIGN" title and a dense set of
small cards. Below it a black bar, a statement whose words fill from grey to white
as you scroll, and a bordered "Trusted by" panel with counters and avatars.

## Use this when
- You want a quiet, strict, monochrome page where type and small data cards carry it.
- The proof section matters: stats, avatars, awards, partner marks.

## Don't use when
- The brand is warm or colourful; this only works in black, white and grey.
- The hero must be one clean focal point; it packs about a dozen small elements around the photo.
- The load stagger (55 ms per hero element, 1.4 s count-ups) is left as written; trim it so every content animation ends by 1.4 s.

## Parts worth reusing
- **Scroll-filled statement**: each word is a span that goes #6f6f6f to white in reading order, with a 3-word soft edge. Native scroll.
- **Segmented nav pill**: white pill with a black pill that slides to the hovered link.
- **Count-up stats** and **avatar pop-in** (scale .4 to 1, staggered) when the trust panel enters.
- **Photo melt**: left and right edges masked over 6% so the cutout blends into the paper.
- **Photo drift**: hero image moves at 0.12x scroll.
- **Bar strip**: "EST 2019 / SCROLL DOWN / LIVE IN DETAILS" in wide Archivo.

## Tokens
- Fonts: Inter Tight 100-900 (UI, 13-15u, 500); Archivo with width axis 62-125 (title at 104% width, weight 640, 90u, tracking -.06em).
- Colours: paper `#dadada`, ink `#111`, black `#000`, text `#f4f4f4`, statement grey `#6f6f6f`, frame `#cdcdcd`, cards `#d6d6d6` and `#262626`, hairlines white at 14-28%.
- Motion: title lines rise 1 s, 110 ms stagger; photo rises 40 px and un-blurs over 1.3 s; hover lifts 1 px (buttons) or 6u (cards). Unit `u = min(100vw/1440, 1.333px)`.

## Your take
- Like:
- Skip:

## Screenshot
<!-- img/orvante-agency.png -->
