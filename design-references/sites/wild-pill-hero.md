---
name: wild-pill-hero
use_case: brand opening where the logotype splits to reveal a video in a pill
type: hero
mood: [light, airy, minimal, travel]
stack: vanilla, single file, looping video
weight: medium
source: https://motionsites.ai/?prompt=wild-pill-hero
---

# Wild - Pill Reveal Hero

Full prompt: [../prompts/wild-pill-hero.md](../prompts/wild-pill-hero.md)

A white page with the word WILD and a hairline between the I and the L. The line
opens into a slit, a circle, then a wide stadium pill that pushes "WI" and "LD"
apart and shows a looping video of a floating island. A paper background with
white flowing lines fades in, the nav drops from the top and the footer rises.

## Use this when
- The brand name is short and strong, and one video is the whole pitch.
- You want a single, memorable opening and then a calm page.

## Don't use when
- Content animations must finish within 1.4s: the reveal is one 2.1 s timeline.
- The name is long or the logotype is not the hero.

## Parts worth reusing
- **Word splits for the pill**: flex row `WI - pill - LD` with the gap animated, so the letters are pushed out.
- **One timeline, percent-keyed**: pill width, clip, nav, footer, rule and icons are all keyed to 0-100% of one 2.1 s animation.
- **Hairline overlay**: a grey overlay fades off the pill, never the video.
- **Replay by reversing** the same timeline from the button.
- **Hard-loop video**: 4.25 s clip with no crossfade, cover-fit, top-anchored.
- **Drop-cap footer** with a rule that draws from the centre.

## Tokens
- Fonts: Inter 400-800; word at 800, tracking -.045em, line-height .8.
- Colours: white to paper `#f2f2f1`, ink `#1d1d1d`, secondary `#3a3a3a`, rule `#a9a9a6`, button `#1b1b1b`.
- Motion: pill width stops 0.012 / 0.16 / 1.81 fs / final; easings `(.5,0,.3,1)`, `(.45,0,.3,1)`, `(.4,0,.2,1)`. Unit `--fs = min(19.6vh, 13.2vw)`.

## Your take
- Like:
- Skip:

## Screenshot
<!-- img/wild-pill-hero.png -->
