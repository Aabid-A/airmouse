---
name: reelmark-v2
use_case: marketplace or SaaS hero with a curved, draggable row of video cards under the headline
type: hero
mood: [light, mint, friendly, playful]
stack: vanilla, single file, video sprite grid
weight: medium
source: https://motionsites.ai/?prompt=reelmark-v2
---

# Reelmark - Snackable Reels Hero

Full prompt: [../prompts/reelmark-v2.md](../prompts/reelmark-v2.md)

A soft mint hero for a short-form video marketplace: badge, two-line headline,
subline, a "Make a Reel" button in a dashed ring and hand-drawn notes. Under the
headline ten tall video cards drift right to left along a curve like the inside of
a cylinder; centre cards are upright, edge cards grow taller and lean. Drag to fling.

## Use this when
- You sell video, creators or clips and want the proof to move.
- You have one 5 s loop you can tile as a 5x2 grid of different scenes.

## Don't use when
- One lead and one ambient loop at most: the card drift and ten playing clips both run, plus the doodle strokes on entrance.
- The page needs to scroll on to more content; it is one 1440x1080 frame.

## Parts worth reusing
- **Curved card row**: width `170 + 48*d^2`, edge height `280 + 92*q^2.6`, centre y `687 - 12*d^2`, each card a `clip-path: path()` quad redrawn per frame.
- **One video for ten cards**: a single 5x2 grid clip, each card shows its own tile offset inside the clip.
- **Drag with momentum**: follows 1:1, coasts (about 95% decay per second), then auto-scroll resumes.
- **Hand-drawn notes**: Caveat notes with doodle arrows that draw themselves in.
- **Dashed ring button**: forest-green pill inside a dashed outline ring.

## Tokens
- Fonts: Inter Tight 700 for the headline (88u on 92u, tracking -.035em); Inter 400/500 for UI; Caveat 600 for notes.
- Colours: page `#F5F8EF`, forest `#08482D`, ink `#101410`, subline `#5E5E61`, mint badge.
- Motion: drift about 50u per second on a long Web Animations clock; entrance is one WAAPI sequence (nav drop, badge pop, headline rise from blur). Unit `--u = min(100vw/1440, 100vh/1080)`.

## Your take
- Like:
- Skip:

## Screenshot
<!-- img/reelmark-v2.png -->
