---
name: freight-scroll-hero
use_case: B2B service page where reasons to choose you scroll over a cinematic video
type: story
mood: [dark-to-light, industrial, cinematic]
stack: vanilla, single file, scroll-scrubbed video
weight: heavy
source: https://motionsites.ai/?prompt=freight-scroll-hero
---

# Freight - "Logistics that works as hard as you do."

Full prompt: [../prompts/freight-scroll-hero.md](../prompts/freight-scroll-hero.md)

A sticky full-viewport aerial video of a freight train. Scrolling scrubs the clip
(it is never played): the camera climbs, mist and then white cloud roll in. A
centred headline and five mirrored feature blocks scroll over it, then the cloud
fades into a plain grey testimonials section.

## Use this when
- You have one strong aerial or product clip and 4-6 short claims to hang on it.
- You want the end of the story to land on ordinary readable content.

## Don't use when
- Visitors want facts at once; the claims arrive only as you scroll.
- You have no way to encode a clip with a keyframe every 4 frames; seeking will stutter.

## Parts worth reusing
- **Scrubbed clip with sticky scene** (Scroll-driven motion, Video): `currentTime` eased `cur += (target-cur)*0.22`, set only when not seeking.
- **Two-part progress map**: first 46% of the clip while text is on screen, the rest after the last block.
- **Mirrored feature rows** (Cards and galleries): icon, uppercase title, 3-line body, left and right of the axis.
- **Fluid unit** `u = min(100vh/800, 100vw/716)`: positions written in design px.
- **Cloud-to-page handoff**: 34vh gradient into `#e2dedd`, then a quotes table (Data display).
- **720p source** for widths 900px or less and Save-Data.

## Tokens
- Fonts: Exo 2 800 uppercase headline (56u on 62u line); Public Sans 700 titles, 400 body.
- Colours: cream `#F7F5EF`, white `#F9F9F9`, track `#0a0b0c`, cloud grey `#e2dedd`, ink `#141516`, muted grey `#8f8b8a`.
- Motion: no timed animation; everything rides scroll. Text shadow 0 12u 32u black at 50%.

## Your take
<!-- Yours to fill in: what you like, what you'd skip. This steers every build. -->
- Like:
- Skip:

## Screenshot
<!-- img/freight-scroll-hero.png -->
