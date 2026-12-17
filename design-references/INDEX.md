# Index

Read this and `STYLE.md` first, then open only the summaries that match the
task. Each summary links its full prompt in `prompts/`. Open a full prompt only
when you need exact values. They are long (5–78 KB).

**Weight** is build and performance cost: light (fast, simple), medium, heavy
(WebGL, many videos or scroll-scrubbing). Heavy is where the house direction
lives, and it still has to pass `scripts/ui-check.sh`: read the `ui-design`
skill's `3d.md` before starting from one.

## By use case

| Use case | Reference | Mood | Stack | Weight |
|---|---|---|---|---|
| **Hero: AI or dev tool with a prompt box** | [fastshot](sites/fastshot.md) | dark, sleek | vanilla | light |
| **Hero: portfolio or agency, work on scroll** | [vante-ribbon-hero](sites/vante-ribbon-hero.md) | dark, technical | three.js | heavy |
| **Hero: immersive brand moment** | [fernhollow](sites/fernhollow.md) | dark, nature, glow | 3D engine | heavy |
| **Hero: explore destinations or chapters** | [space-voyage](sites/space-voyage.md) | dark, sci-fi | canvas + video | heavy |
| **Landing: person or small studio selling a service** | [vortex-studio-hero](sites/vortex-studio-hero.md) | light, clean | React + Tailwind | light |
| **Landing: friendly consumer product** | [balloon-drop](sites/balloon-drop.md) | light, warm | vanilla | medium |
| **Landing: luxury or fashion series** | [vell-lookbook](sites/vell-lookbook.md) | light, airy | vanilla | medium |
| **Landing: editorial catalogue or archive** | [building-atlas](sites/building-atlas.md) | dark, editorial | vanilla | heavy |
| **Story: long scroll with data moments** | [moss-island](sites/moss-island.md) | light, misty | scroll video | heavy |
| **Shop: complete looks and bundles** | [outfit-carousel](sites/outfit-carousel.md) | light, minimal | vanilla | heavy |
| **Shop: bold streetwear hero** | [clothing-rail](sites/clothing-rail.md) | dark, edgy | CSS 3D | medium |
| **Hero: AI or SaaS, one frame over a film** | [agent-wave](sites/agent-wave.md) | dark, sleek, metallic | vanilla + video | medium |
| **Hero: material or dev-tool product** | [facet-glass-hero](sites/facet-glass-hero.md) | dark, glassy, premium | three.js | heavy |
| **Hero: catalogue of items (books, records)** | [folio-books-hero](sites/folio-books-hero.md) | dark, editorial, tactile | three.js | heavy |
| **Hero: two states with a fog swap (day/night)** | [lumen-roof-hero](sites/lumen-roof-hero.md) | dark, misty, calm | WebGL2 | heavy |
| **Hero: creator platform, row of playing cards** | [reelmark-v2](sites/reelmark-v2.md) | light, mint, playful | vanilla + video | medium |
| **Hero: product flavours, one colour per screen** | [smoothie-slider](sites/smoothie-slider.md) | light, pastel, bold | vanilla | medium |
| **Hero: logotype that opens onto a film** | [wild-pill-hero](sites/wild-pill-hero.md) | light, airy, minimal | vanilla + video | medium |
| **Landing: research or studio hub** | [axon](sites/axon.md) | dark, technical, mono | three.js | heavy |
| **Landing: monochrome agency** | [orvante-agency](sites/orvante-agency.md) | light, monochrome, editorial | vanilla | medium |
| **Portfolio: 3D or visual creator** | [3d-jack-portfolio-hero](sites/3d-jack-portfolio-hero.md) | dark, bold, playful | React + Tailwind | medium |
| **Portfolio: dive into a laptop that plays the work** | [laptop-portfolio](sites/laptop-portfolio.md) | dark, green, playful | vanilla + video | heavy |
| **Portfolio: filmography on a shelf** | [vasari-vhs-hero](sites/vasari-vhs-hero.md) | light, paper, tactile | CSS 3D | medium |
| **Story: B2B service over a scrubbed film** | [freight-scroll-hero](sites/freight-scroll-hero.md) | cinematic, industrial | scroll video | heavy |
| **Story: launch with a 3D mascot** | [honey-bee](sites/honey-bee.md) | light, lavender, whimsical | three.js | heavy |
| **Footer: glass over video** | [lumina-footer](sites/lumina-footer.md) | dark, glass | React + Tailwind | light |
| **Footer: story moment** | [offline-footer](sites/offline-footer.md) | cinematic | one video | medium |

## Reusable parts, by kind

Where to look when you need one piece rather than a whole page.

| Need | Look at |
|---|---|
| Navigation | balloon-drop (rounded nav, mega-menu), vante-ribbon-hero (pills, hanging pager), fernhollow (minimal tracked links + pill), agent-wave (liquid-metal pills), smoothie-slider (sliding underline) |
| Primary call to action | fastshot (prompt composer), vortex-studio-hero (layered-shadow button), fernhollow (round arrow), agent-wave (liquid-glass buttons), lumen-roof-hero (glass day/night toggle), reelmark-v2 (dashed-ring button) |
| Scroll-driven motion | vante-ribbon-hero, moss-island, vell-lookbook (one variable drives everything), freight-scroll-hero (scrubbed film), orvante-agency (words fill grey to white), honey-bee (flight path) |
| Cards and galleries | building-atlas (book-cards, shelf), clothing-rail (CSS 3D hover), vante-ribbon-hero (grid landing), reelmark-v2 (curved drag row), vasari-vhs-hero (turning spines), 3d-jack-portfolio-hero (stacking cards) |
| Product and commerce | outfit-carousel (panel, size sheet, bundle), clothing-rail (detail view) |
| Data display | moss-island (count-up, sparkline, glass card, hotspots), space-voyage (fact list), orvante-agency (stats frame, counters) |
| Footers | lumina-footer, offline-footer, building-atlas (giant outline wordmark), wild-pill-hero (drop cap, rule drawn from the centre) |
| Texture and finish | building-atlas (film grain), lumina-footer (liquid glass), clothing-rail (chrome gradient), facet-glass-hero (smoked glass), vasari-vhs-hero (paper grain) |
| Custom cursor | outfit-carousel, vell-lookbook, vasari-vhs-hero (ring that becomes "OPEN"), 3d-jack-portfolio-hero (magnetic portrait) |
| 3D and WebGL | axon (particles stirred by the cursor), folio-books-hero (pointer wave with springs), honey-bee (scroll keyframes), lumen-roof-hero (fog shader) |
| Video | wild-pill-hero (pill window), laptop-portfolio (speed-curved transition), reelmark-v2 (one 5x2 video grid for ten cards) |
| Marquee | clothing-rail, vortex-studio-hero, 3d-jack-portfolio-hero (two scroll-linked rows) |

## Adding one

1. Save the full prompt as `prompts/<slug>.md`.
2. Copy `_template.md` to `sites/<slug>.md` and fill it in.
3. Add a row to both tables above.
4. Fill in **Your take**, and update `STYLE.md` if it shows a trait you want everywhere.
