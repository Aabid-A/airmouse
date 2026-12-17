# Media: choosing, generating, preparing

Read before choosing an image, a cut-out or a film for a screen. Choose the
media before the layout: the layout makes room for it, not the other way round.
How a film plays (`mountFilm`, no `autoplay`, the weight budget) is in `3d.md`.

## Where it comes from, in order

1. **The owner's assets** named in the spec or the issue.
2. **Generated**, if you have an image or video tool. Formulas below.
3. **The media shelf:** `design-references/media/MEDIA.md`. Open the contact
   sheets (`sheet-N.jpg`) and pick by eye, then copy the exact URL. Match:
   - the **edge colour** to the page background, so no overlay is needed;
   - the **subject's position** to the side opposite the text;
   - the **palette** to the brand;
   - the **kind of motion**: an ambient loop, or something you will scrub.
   Shelf media is hosted by its author: download it into the project and serve
   your own copy. "Site preview" entries are screenshots of finished designs,
   for portfolio grids only. Say in the PR which shelf items stand in for the
   owner's own.
4. **None:** a type-led screen. A giant word, mono labels, grain, one soft
   still light falloff. Never grey placeholder boxes or random stock.

Check every URL answers before relying on it. Never invent one.

## What makes hero media work

- **One subject, one continuous shot, no cuts.** Slow: an orbit, a drift, a
  turn in place, a slow push-in. Nothing enters or leaves the frame.
- **It loops:** the end matches the start, or the seam is hidden by a fade,
  a ping-pong or a crossfade.
- **Its edges fall off to one flat colour,** which becomes the page background.
- **An empty zone** (the left half, the top 35-40%, a bottom band) holds the
  copy for the whole loop.
- **A small palette:** 2-3 hues and one luminous highlight against a dark or
  neutral field. No text, logos, UI or watermark in the footage.
- **Paired stills** (a spotlight reveal, parallax layers) are pixel-aligned.

## Placing it

- **Background film:** `position:absolute; inset:0; object-fit:cover`, started
  by `mountFilm`, with a `poster`.
- **Aim the subject** with `object-position` (`70% center`), by oversizing to
  110-120%, or with a translate, before you shrink the text.
- **Phones:** re-aim `object-position`, or move the media below the copy in a
  square or 4:5 frame.
- **Cut-outs:** `object-fit:contain; object-position:bottom`, sized by
  viewport height, `draggable="false"`, `pointer-events:none`.
- **Decorative media** gets `alt=""` or `aria-hidden="true"`; meaningful
  images get real alt text.

## Generating it

1. A still keyframe, 16:9, 2K or more:
   ```
   [shot type] of [ONE subject], [material], [pose],
   placed in the [right third | lower half | centre-bottom], ~30% of frame,
   [seamless backdrop] falling off to pure [#000000 | #FFFFFF | brand hex] at all edges,
   [soft rim light | volumetric haze | single warm key], palette of [2-3 colours],
   [photoreal CGI render | cinematic 35mm still, shallow depth of field | high-key studio],
   empty space on the [left half | top 40%] for a headline,
   no text, no logos, no UI, no watermark, 16:9.
   ```
2. Animate it image-to-video, 5-10s:
   ```
   Single continuous shot, no cuts. Camera: [locked | slow ~5% push-in | slow 15° orbit].
   Subject: [turns slowly in place | floats | fabric ripples | light pulses softly].
   Nothing enters or leaves frame; background stays flat [colour]; lighting constant.
   Slow, about half real time. 24 fps, seamless loop: last frame matches first.
   ```
3. Check frames at 0%, 50% and 100%: the text zone is empty in all three, the
   edges equal the page background, the seam is invisible. If not, re-aim or
   regenerate; don't hide it under a dark overlay.

Cut-out sets: "full body [subject] isolated on flat [chroma colour], even
studio light, 3:4, one style across the set", remove the background, export
WebP with alpha.

## Preparing film for the web

Stay inside the weight budget in `tests/ui/budgets.json` (2 MB of video by
default): shorten the loop or lower the resolution before raising it.

```bash
# H.264, 24fps, no audio, fast start
ffmpeg -i in.mp4 -an -vf "scale=1920:-2,fps=24" -c:v libx264 -preset slow -crf 28 -pix_fmt yuv420p -movflags +faststart hero.mp4
# Phone version
ffmpeg -i in.mp4 -an -vf "scale=960:-2,fps=24" -c:v libx264 -preset slow -crf 30 -pix_fmt yuv420p -movflags +faststart hero-mobile.mp4
# Poster: the first frame
ffmpeg -i hero.mp4 -frames:v 1 -vf "scale=1920:-2" -q:v 80 poster.webp
# Seamless loop: crossfade the last second into the first (8s clip)
ffmpeg -i in.mp4 -filter_complex "[0]split[a][b];[a]trim=1:8,setpts=PTS-STARTPTS[main];[b]trim=0:1,setpts=PTS-STARTPTS[head];[main][head]xfade=transition=fade:duration=1:offset=6[v]" -map "[v]" -an loop.mp4
```
