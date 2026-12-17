# Style

> **Direction: set by the owner on 2026-12-14.** Everything under "Details" is
> still an agent's draft, drawn from what the 13 references have in common.
> Edit it, and fill in "Your take" in each `sites/` file.

Agents use this as the default look unless the project has its own design
system. A project picks one **mode** below, records it in its `AGENTS.md`
Conventions, and sticks to it.

## Direction

**Motion design and 3D visuals lead. The interface around them is clean,
typographic and still.**

1. **One lead per screen.** A 3D scene, a film or one designed motion sequence
   is what the screen is about. Nothing else moves for attention while it does.
2. **Clean structure.** One grid, an obvious hierarchy, generous space. The
   interface is quiet so the lead can be loud.
3. **Clean type.** Few faces, each with one job, set with care.
4. **Smooth, never showy.** Every input answers at once. Nothing jumps,
   stutters, or waits without saying so.
5. **Light.** Every asset earns its bytes. A beautiful scene that arrives late
   is a broken scene.
6. **Rigour.** What can be measured is measured on every change
   (`scripts/ui-check.sh`); what can't is looked at before it ships
   (`design-review`). "Looks fine to me" is not evidence.

A screen for getting something done (a form, settings, a table) has no lead.
Its quality is in the type, the spacing and how fast it answers.

## Details (draft)

### Composition

- **Contrast of scale.** One very large element per screen (the lead, or one
  display line); everything else small. No medium-sized clutter.
- **Restraint.** A near-neutral background, one ink colour, one accent at most.
  The lead supplies the colour.
- **Hairlines over boxes.** Separate with 1px lines and space, not with borders
  and shadows everywhere.
- **Calm first frame.** The page arrives quietly (fade, rise, blur to sharp);
  then the lead begins.

### Type

- **Two typefaces with clear roles:** a display face with character
  (condensed, serif or wide) and a plain sans for reading. A mono for labels is
  the optional third.
- **Display is large and tight:** line-height about 1, tracking -0.02 to
  -0.05em, one display line per screen.
- **Labels are small and tracked wide:** 12 to 13px, uppercase, letter-spacing
  .12 to .2em, often mono. Never under 12px.
- **Reading text** is 16px at 1.5, in lines of 45 to 75 characters, left-aligned.
- Fonts are self-hosted: one variable woff2 per family, subset to what is used.

### Motion

- **One curve to arrive** (a long, soft deceleration:
  `cubic-bezier(.16,1,.3,1)`) and one to travel between two places. No others.
- **The interface answers in 120 to 200ms.** Content arrives in 0.8s, 1.4s at
  most. Only the lead runs longer.
- **One source.** Scroll or drag drives one value and everything reads from it;
  scrolling back reverses it cleanly. Scrolling itself stays native.
- **Everything but the lead comes to rest** within two seconds. At most one
  quiet ambient loop (grain, a slow drift) may sit beside the lead.
- **Stillness on request.** Reduced motion gets a still frame, and anything
  that moves on its own can be paused.

### 3D and film

- **A rendered still holds the scene's place** from the first paint, and stays
  whenever the scene cannot run. Nothing waits on WebGL or a video.
- **One scene per page, lit simply:** an environment map and one key light,
  shadows baked where they can be.
- **Film when nobody steers it.** A pre-rendered loop is lighter and smoother
  than real-time 3D; real-time is for what answers the pointer or the scroll.
- **Type stays HTML**, set over the scene, never baked into it.
- Product shots are transparent cut-outs on calm backgrounds. Optional film
  grain at about 6% opacity for warmth.

### Over media

- **The page background is the media's edge colour:** black footage on
  black, a white studio on off-white. Then no overlay is needed and nothing
  flashes on load.
- **The text sits in the media's empty zone.** Move the media
  (`object-position`, oversize to 110-120%) before shrinking the text.
- **Protect text with light, not boxes:** a soft text-shadow
  (`0 2px 18px rgba(0,0,0,.4)`), a gradient fading into the background, or
  glass behind small controls. Never a flat 50% black wash.
- **Display is 5 to 6 times the body size:** 72 to 96px on desktop, 36 to 48px
  on phones, weight 400 to 500 (300 for large numerals), broken by hand into
  2 or 3 lines.
- **Hierarchy over media comes from opacity:** ink at 100, 80, 60 and 40%;
  hairlines at 10 to 20%.
- **One material, reused:** define the glass or frosted surface once and use
  it for the nav, chips and secondary buttons.
- **Entrance order:** nav, eyebrow, headline, sub, actions, then the quiet
  strip, each a stagger apart, all done by 1.4s.
- **The first screen holds one idea:** mark, nav, one headline, one sub, one
  or two actions, the media, and at most one quiet strip (logos, stats or
  socials). Everything else goes below.

## Modes

### A. Quiet light (default)
For products, services, studios, shops.
- Background white or warm off-white (`#ffffff`, `#f6f7f4`, `#e9e7df`).
- Ink near-black with a tint (`#151413`, `#16191f`, `#051A24`).
- Muted text 50 to 60% ink. Hairlines `#c8c8c8`-ish.
- Display: a serif accent (Instrument Serif, Newsreader, PP Mondwest) or a
  wide face (Michroma). Body: Inter, Inter Tight or Helvetica.
- References: vortex-studio-hero, outfit-carousel, vell-lookbook, balloon-drop,
  orvante-agency, wild-pill-hero, vasari-vhs-hero, smoothie-slider, reelmark-v2.

### B. Cinematic dark
For portfolios, launches, immersive heroes.
- Background near-black (`#0a0a0b`, `#0b0b0c`, `#090807`), never pure grey.
- Ink warm off-white (`#f4f1ea`, `#f1efec`, `#f5efe2`).
- Display: tall condensed (Antonio, Aalto) or tight sans (Inter Tight, -.05em).
  Labels: IBM Plex Mono or JetBrains Mono.
- One accent only if any: red `#b3121b`, lime `#c6f35c`, or orange `#E88654`.
- References: vante-ribbon-hero, fernhollow, clothing-rail, fastshot, space-voyage,
  agent-wave, axon, facet-glass-hero, folio-books-hero, lumen-roof-hero,
  freight-scroll-hero, laptop-portfolio.

## Layout

- Content pages: max width about 1180px; side gutters 16px on phones, up to
  48px on wide screens.
- Full-screen designs may scale from one fluid unit
  (`--u: min(100vw/1600, 100vh/900)`, `1px` at 820px and below), defined in the
  token file. Text never scales below 12px.
- Generous space between sections; tight grouping within them.
- Every layout works at 375px wide with no sideways scroll.

## Components

- Buttons: pill (99px radius) with a 1px outline that inverts on hover, or
  solid ink with a soft layered shadow. Square corners elsewhere.
- Tags: small, uppercase, mono, solid accent or outline.
- Glass only over imagery or video (`backdrop-filter: blur`), never on flat colour.

## Avoid

- A second thing moving for attention while the lead does: autoplaying
  carousels, bouncing arrows, shimmering buttons, looping badges.
- Gradients as decoration, drop shadows everywhere, emoji icons.
- More than two typefaces plus a mono.
- Bouncy or fast easing on large elements.
- Centring long paragraphs.
- Taking over the scroll: changed speed, forced snapping, a wheel that the
  page answers late.
- A scene or film that misses its budget on a phone. Lighten it until it
  fits, or show the rendered still there.
