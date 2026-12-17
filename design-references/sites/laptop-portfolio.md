---
name: laptop-portfolio
use_case: one-screen portfolio hero that dives into a laptop and plays the work on its screen
type: portfolio
mood: [dark, green, playful, photographic]
stack: vanilla, single file, video transition
weight: heavy
source: https://motionsites.ai/?prompt=laptop-portfolio
---

# Haldoren - Laptop Dive Portfolio

Full prompt: [../prompts/laptop-portfolio.md](../prompts/laptop-portfolio.md)

A photo hero of a motion designer holding a laptop, with a huge wordmark behind
him and a lanyard badge hanging from the top right. Scrolling plays a 5 s camera
push (sped up to about 1.7 s) into the laptop, whose screen then plays case videos
beside a punched-paper ticket and prev/next buttons. The page itself never scrolls.

## Use this when
- A person is the brand and a few cases (three here) matter more than a long list.
- You can generate a hero photo, a cutout, a matching end frame and one transition clip.

## Don't use when
- Scrolling must stay native: wheel, touch and keys are all captured and `html, body` is `overflow:hidden`.
- Content animations must finish within 1.4s: the badge drop runs 1.5 s after a 0.7 s delay and the dive takes about 1.7 s.
- One lead and one ambient loop at most: badge sway, the drip hint and the case video all run together.
- The content is long or needs search; there is no page to scan.

## Parts worth reusing
- **Frame fitting**: one 1440x810 frame placed with a single `translate(x,y) scale(s)`; hero and case are two poses of it.
- **Subject cutout over wordmark**: SVG wordmark between plate and cutout, so his head overlaps the letters.
- **Speed-curved clip**: `playbackRate = max(1.2, 1.8 + 2.4 * sin(pi * p))` squeezes a 5 s clip into about 1.7 s.
- **Ticket card**: white card with four punch holes, Anton title, dotted-rule rows; drops in like a hung tag.
- **Nav tags**: white rectangles with a hard 3n ledge shadow that lift and tilt on hover.
- **Masked edge fades**: one mask on registered `@property` lengths, animated with the camera.

## Tokens
- Fonts: Inter Tight 100-900 (UI, wordmark at 900); Caveat Brush for the handwriting; Anton for ticket titles.
- Colours: green-900 `#0b2f20`, green-800 `#11402c`, green-700 `#1a5a40`, mint `#cfeee0`, ink `#0d0f0e`; stage gradient `#0c3523` to `#14503a` to `#9fd8bf`.
- Motion: entrance ease `cubic-bezier(.2,.8,.2,1)`, springy tags `(.3,1.5,.5,1)`; camera glide 1.6 s `(.65,0,.35,1)`.

## Your take
- Like:
- Skip:

## Screenshot
<!-- img/laptop-portfolio.png -->
