---
name: vasari-vhs-hero
use_case: filmography, catalogue or archive shown as a shelf where one item turns out to show its cover
type: portfolio
mood: [light, paper, tactile, editorial]
stack: vanilla, single file, CSS 3D, SVG filters
weight: medium
source: https://motionsites.ai/?prompt=vasari-vhs-hero
---

# Leon Vasari - VHS Filmography Shelf

Full prompt: [../prompts/vasari-vhs-hero.md](../prompts/vasari-vhs-hero.md)

A warm off-white page with an endless shelf of worn VHS spines. The active tape is
pulled forward and turned in 3D so its cover faces you; the caption slides up under
it. Click opens a paper sheet that grows out of the cover into a detail page, with
the poster spreading in like ink blots. A big ring cursor follows the mouse.

## Use this when
- You have 8-20 items with strong art (films, records, books, projects) and a decade or category to filter by.
- You want touch and texture: paper grain, shadows, a physical object.

## Don't use when
- Scrolling must stay native: the wheel (both axes) drives the shelf, with a snap after 160 ms.
- Content animations must finish within 1.4s: the sheet open is 1.05 s, then text rises from 620 ms to over 1.5 s and the ink blots run to about 1.8 s.
- Touch users matter most; the custom cursor does not show on touch.

## Parts worth reusing
- **Turning-spine shelf**: tape x from one smooth step `B(r)`; openness `o` drives rotateY, lift, shade; 12 films tripled to 36 for an endless loop.
- **Sprite crops**: 24 images cut from four transparent sheets by pixel box.
- **Paper grain**: 220 px `feTurbulence` tile, `multiply` at .55 opacity. (Texture and finish)
- **Ring cursor**: 58 px ring that shrinks over spines and becomes a cobalt "OPEN" disc over the cover.
- **Masked line reveals**: every reveal is a slide through a mask; no opacity fades.
- **Ink-blot reveal**: circles through `feDisplacementMap` (scale 120) grow to 720 px.

## Tokens
- Fonts: Newsreader 400 and italic (titles, synopsis); Inter Tight 500/600 (labels); Noto Sans JP 500 and Noto Serif SC 700 for kanji and the logo.
- Colours: paper `#EDEBE6`, sheet `#F4F2ED`, ink `#141414`, muted `#6D6A63`, cobalt `#1F3FB0`.
- Motion: perspective 2200 px; spring scroll; hover lift 4.5% of H at `1 - e^(-12dt)`; reveal ease `cubic-bezier(.2,.8,.2,1)`; sheet `cubic-bezier(.76,0,.18,1)`.

## Your take
- Like:
- Skip:

## Screenshot
<!-- img/vasari-vhs-hero.png -->
