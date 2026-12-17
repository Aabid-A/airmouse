---
name: 3d-jack-portfolio-hero
use_case: portfolio for a 3D or visual creator with a loud name, services and stacked project cards
type: portfolio
mood: [dark, bold, playful]
stack: react-tailwind, framer-motion
weight: medium
source: https://motionsites.ai/?prompt=3d-jack-portfolio-hero
---

# Jack - 3D Creator Portfolio

Full prompt: [../prompts/3d-jack-portfolio-hero.md](../prompts/3d-jack-portfolio-hero.md)

A near-black one-page portfolio. A 17.5vw gradient "Hi, i'm jack" sits behind a
cut-out portrait that follows the cursor. Below: two rows of GIF tiles sliding
opposite ways on scroll, an "About me" with a paragraph that lights up letter by
letter, a white Services list, and three sticky Project cards that stack and shrink.

## Use this when
- A solo creator needs a portfolio that opens on a name, not a menu.
- Work is visual and you have 3 projects with 3 images each.

## Don't use when
- The 21 looping GIF tiles move at once, which breaks the one-ambient-loop rule; use stills or one row.
- The page needs deep case studies; cards only link out ("Live Project").

## Parts worth reusing
- **Gradient giant heading**: `linear-gradient(180deg,#646973,#BBCCD7)` clipped to text, 14-17.5vw, nowrap, uppercase.
- **Magnet portrait**: pointer within 150px pulls the image by distance/3; 0.3s in, 0.6s out.
- **Scroll-linked marquee rows** (Marquee): offset = (scrollY - top + vh) * 0.3, rows go opposite ways, list tripled.
- **Sticky card stack** (Cards and galleries): sticky cards in 85vh slots, scale `1 - (n-1-i)*0.03`, 28px step.
- **Letter scroll-reveal**: each character 0.2 to 1 opacity over scroll offsets `start 0.8` to `end 0.2`.
- **Gradient pill CTA**: 123deg purple-to-orange, inset glow, white 2px outline at -3px offset.

## Tokens
- Fonts: Kanit 300-900; headings 900 uppercase, tracking-tight.
- Colours: bg `#0C0C0C`, text `#D7E2EA`, heading gradient `#646973` to `#BBCCD7`, Services panel `#FFFFFF`, rules `rgba(12,12,12,.15)`.
- Motion: FadeIn 0.7-0.9s, ease `[.25,.1,.25,1]`, delays 0 to 0.6s; panels rounded-t 40/50/60px.

## Your take
<!-- Yours to fill in: what you like, what you'd skip. This steers every build. -->
- Like:
- Skip:

## Screenshot
<!-- img/3d-jack-portfolio-hero.png -->
