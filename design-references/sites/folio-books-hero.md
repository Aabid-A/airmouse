---
name: folio-books-hero
use_case: hero for a bookshop, press or any catalogue of covers or products
type: hero
mood: [dark, editorial, tactile]
stack: three-js, webgl, vanilla
weight: heavy
source: https://motionsites.ai/?prompt=folio-books-hero
---

# Folio - 3D Bookshop Hero

Full prompt: [../prompts/folio-books-hero.md](../prompts/folio-books-hero.md)

A black page with a giant thin serif "Folio" across the upper middle. A diagonal
row of 32 real 3D hardcover books runs from the bottom right off the left edge.
Books near the cursor rise in a springy wave and pass in front of the wordmark.
Unused, a virtual cursor sweeps the row. The page never scrolls.

## Use this when
- You sell or show things that come in a set of similar items (books, records, posters).
- You want the cursor to be the whole interaction.

## Don't use when
- Wordmark fade is 1.4s after a 150ms delay (1.55s) and the books rise in a stagger to about 1.4s; trim both to stay under the 1.4s limit.
- The idle sweep and the pointer wave are two movers; keep only one when the pointer is active.
- Visitors need to browse by scroll or filter.

## Parts worth reusing
- **Pointer wave** (3D and WebGL): `influence = exp(-d^2/s^2)` on projected screen distance, lift .78, neighbours taper.
- **Per-item spring**: K 70, C 12.5, 4 sub-steps per frame, tilt from velocity.
- **Cover sheet atlas** (Product and commerce): two 6x3 sheets, cells cropped by texture repeat/offset, 3px trimmed.
- **Book box materials**: striped page texture on fore-edge and top, tinted spine colour per cover.
- **Idle sweep**: after 4s without movement, a virtual cursor oscillates `sin(t*.45)` along the row.
- **Wordmark under the objects**: text at z 1, canvas at z 2, nav at z 5.

## Tokens
- Fonts: Libre Caslon Display 400 (wordmark `min(46vh,32vw)`, tracking -.02em); Inter 400/500 for UI.
- Colours: bg `#000`, text `#fff`, logo tile `#b8a58a` with `#16120d` bar, white pill CTA.
- Motion: row rises back to front, 0.035s per book; wordmark 1400ms blur 14px to 0, `cubic-bezier(.2,.8,.2,1)`.
- Lighting: ACES, exposure 1.05, warm key `#fff3e4`, cool rim `#bfd2ff`.

## Your take
<!-- Yours to fill in: what you like, what you'd skip. This steers every build. -->
- Like:
- Skip:

## Screenshot
<!-- img/folio-books-hero.png -->
