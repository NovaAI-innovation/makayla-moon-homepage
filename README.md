# Makayla Moon · Lyra

The fourth homepage variant, matching the Maison, Prive and Signature family — plus the pieces the family didn't have: the full Moon Letters signup flow and the Creator Studio authoring tool.

## Live

- Site: https://novaai-innovation.github.io/makayla-moon-homepage/
- Studio: https://novaai-innovation.github.io/makayla-moon-homepage/studio.html

## Layout of this repo

```
index.html  studio.html  newsletter.html   deployable pages (generated)
dist/                                            build output (gitignored)
src/                                             generator sources
  site.js site.css         shared visitor layout
  editorial.js/.css        collections + colour-from-photograph scenes
  shared.js                colour sampling used by site and studio
  studio.html/.js/.css     the Studio editor
  content.json             copy, links, page slots, photo library, collections
  media/                   photos, crescent + fern art, webfonts
  index.html               page shell (@@DATA@@ / @@STYLE@@ / @@SCRIPT@@ hooks)
  newsletter.html          standalone signup (copied verbatim to dist)
  OFL-*.txt                font licences, embedded into the pages
look/                                            the "Lyra" identity layer
  looks.css looks.js       look-specific layout + masthead/hero functions
  Lyra.svg                 crest vector
  Lyra.png                 crest rendered by tools/carve.py (gold relief)
  gold.js                  shared crest shader (carve() in JS)
  reference/               sibling crests (Eclipse, Diadem, Cygnus) for family consistency
tools/
  build.py                 src/ + look/  ->  dist/ (stdlib only)
  carve.py                 SVG  ->  gold-relief PNG (needs playwright)
tests/
  check_index.py           18 functional checks against dist/index.html
  check_studio.py          22 checks incl. metrics + export round trip
  shoot.py                 preview screenshots into preview/
patches/                                         historical one-shot edits, kept for provenance
preview/                                         screenshots of the built site
.nojekyll                                        serve dist files as-is on Pages
```

The deployable pages at the repo root **are generated** — regenerate them, don't hand-edit:

```sh
python tools/build.py          # writes dist/
# then copy dist/*.html to the repo root when publishing
```

The crest can be re-rendered after edits to `look/Lyra.svg`:

```sh
python tools/carve.py          # look/Lyra.png (needs: pip install playwright)
```

Both are deterministic: rebuilding from unchanged sources reproduces the committed pages byte-for-byte.

## The site itself

| Page | Purpose |
| --- | --- |
| `index.html` | Seven sections — Home, Platforms, Gallery, Services, Etiquette, Booking, **Moon Letters**. Self-contained: fonts and photographs embedded as data URIs; the Content-Security-Policy allows no network requests. |
| `newsletter.html` | Full opt-in flow: email **and** SMS, age confirmation, consent copy, double-opt-in and unsubscribe deep links. Calls `/api/newsletter/` when that API exists; on `file://` it runs a clearly-labelled local preview mode. |
| `studio.html` | Creator Studio — a **Metrics** dashboard (weekly audience readings, KPI cards, series trend chart, CSV export), plus the CMS: edit collections, captions, alt text, page images, colour direction, page copy and platform links; preview (incl. phone view) and export the website. Drafts and readings live in the browser (IndexedDB); nothing is uploaded. Exports include the `#letters` section. |

### The three ways to sign up

1. **`#letters`** — the newsletter section on the homepage. Email address, consent checkbox, confirmation state. A **preview**: nothing is sent or stored.
2. **`newsletter.html`** — the full flow described above.
3. **Studio exports** — "Export website" produces an `index.html` that already contains the `#letters` section.

## Notes

- The page is an age-gated (18+) adult-content concept; entry requires confirming age in the browser.
- `index.html` is ~8 MB and `studio.html` ~8.2 MB because the artwork and the Cormorant Garamond and Inter webfonts are inlined. There is no build step on the serving side.
- Fonts: Cormorant Garamond and Inter, SIL Open Font License 1.1 (licence text embedded in each page).
- All booking, scheduling and signup behaviour is a demonstration. No request is submitted and no payment is taken.
- Studio drafts live in the browser. Download a backup before switching browser or device.
- The crest ("Lyra") matches the family of the sibling variants; visual tuning of it is planned separately.

## Local preview

```sh
python -m http.server 8080
```

Then visit `http://localhost:8080/`. The standalone signup flow uses its local-preview mode until a `/api/newsletter/` endpoint is available.

## Verification

```sh
python -m pip install playwright && python -m playwright install chromium   # once
python -I tools/build.py
python -I tests/check_index.py     # 18/18
python -I tests/check_studio.py    # 22/22 incl. metrics + export round trip
python -I tests/shoot.py           # refresh preview/
```
